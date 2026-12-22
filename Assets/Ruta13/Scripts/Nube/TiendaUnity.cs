using System;
using System.Collections.Generic;
using System.Globalization;
using Ruta13.Servicios;
using UnityEngine;
using UnityEngine.Purchasing;

namespace Ruta13.Nube
{
    /// <summary>
    /// La tienda de verdad: App Store en el iPhone y Google Play en Android, con Unity IAP 5. El juego nunca ve datos de
    /// pago: la tienda cobra y avisa, y <see cref="Caja"/> entrega, guarda y solo entonces confirma la entrega aquí. Lo
    /// que la tienda no alcanzó a confirmar vuelve a llegar en el próximo arranque y el libro de transacciones del perfil
    /// impide entregarlo dos veces. Las compras para siempre (vehículos, peajes) se restauran solas al abrir el juego y con
    /// «Restaurar compras».
    /// </summary>
    public sealed class TiendaUnity : ITienda
    {
        readonly Dictionary<string, bool> consumible = new Dictionary<string, bool>(); // id -> se puede comprar muchas veces
        readonly Dictionary<string, PendingOrder> pedidos = new Dictionary<string, PendingOrder>(); // aviso -> pedido por confirmar
        readonly Dictionary<PendingOrder, HashSet<string>> faltan = new Dictionary<PendingOrder, HashSet<string>>();
        StoreController tienda;
        bool lista, conectando, restaurando;
        string comprando; // por si la tienda falla sin decir qué producto era

        public event Action<AvisoDeTienda> Aviso;
        public event Action<bool> RestauracionTerminada;
        public event Action CambioDisponible;

        public TiendaUnity(Economia economia)
        {
            foreach (Producto p in economia.Productos) consumible[p.Id] = p.Consumible;
            Conectar();
        }

        public bool Disponible => lista;

        async void Conectar()
        {
            if (conectando) return;
            conectando = true;
            try
            {
                if (tienda == null)
                {
                    tienda = UnityIAPServices.StoreController();
                    // Todo se escucha ANTES de conectar: lo que quedó sin terminar en otra sesión puede llegar enseguida.
                    tienda.OnStoreConnected += () => { };
                    tienda.OnStoreDisconnected += Desconectada;
                    tienda.OnProductsFetched += ProductosListos;
                    tienda.OnProductsFetchFailed += ProductosFallaron;
                    tienda.OnPurchasesFetched += ComprasListas;
                    tienda.OnPurchasesFetchFailed += f => Debug.LogWarning("[Ruta 13] Tienda: no se leyeron las compras: " + f.Message);
                    tienda.OnPurchasePending += Pagada;
                    tienda.OnPurchaseConfirmed += Confirmada;
                    tienda.OnPurchaseFailed += Fallo;
                    tienda.OnPurchaseDeferred += EnEspera;
                }
                await tienda.Connect();
                var definiciones = new List<ProductDefinition>();
                foreach (KeyValuePair<string, bool> p in consumible)
                    definiciones.Add(new ProductDefinition(p.Key, p.Value ? ProductType.Consumable : ProductType.NonConsumable));
                tienda.FetchProducts(definiciones);
            }
            catch (Exception e)
            {
                Debug.LogWarning("[Ruta 13] Tienda no disponible: " + e.Message);
                Cambiar(false);
            }
            finally { conectando = false; }
        }

        void Cambiar(bool ahora)
        {
            if (lista == ahora) return;
            lista = ahora;
            CambioDisponible?.Invoke();
        }

        void Desconectada(StoreConnectionFailureDescription d)
        {
            Debug.LogWarning("[Ruta 13] Tienda desconectada: " + d.Message);
            Cambiar(false);
        }

        void ProductosListos(List<Product> productos)
        {
            Cambiar(true);
            CambioDisponible?.Invoke(); // los precios ya llegaron
            tienda.FetchPurchases();    // lo que quedó sin confirmar vuelve por OnPurchasePending; lo ya comprado, por ComprasListas
        }

        void ProductosFallaron(ProductFetchFailed f)
        {
            Debug.LogWarning("[Ruta 13] Tienda: faltan productos (" + f.FailureReason + ", " + f.FailedFetchProducts.Count + ")");
            Cambiar(tienda.GetProducts().Count > 0);
            if (lista) tienda.FetchPurchases();
        }

        /// <summary>Lo que la cuenta de la tienda ya tiene. Con un teléfono nuevo, devuelve los vehículos y peajes sin tocar nada.</summary>
        void ComprasListas(Orders o)
        {
            foreach (ConfirmedOrder c in o.ConfirmedOrders)
            {
                if (c.CartOrdered == null) continue;
                string tx = c.Info?.TransactionID;
                foreach (CartItem item in c.CartOrdered.Items())
                {
                    string id = item.Product.definition.id;
                    // Sin número (pasa con algunas tiendas): uno fijo por producto, que es para siempre y solo se entrega una vez.
                    if (consumible.TryGetValue(id, out bool usar) && !usar)
                        Avisar(TipoDeAviso.Comprada, string.IsNullOrEmpty(tx) ? "tienda." + id : tx, id, true, c.Info?.Receipt);
                }
            }
        }

        public string Precio(string producto)
        {
            if (!lista || tienda == null) return null;
            Product p = tienda.GetProductById(producto);
            string precio = p != null && p.availableToPurchase ? p.metadata?.localizedPriceString : null;
            return string.IsNullOrEmpty(precio) ? null : precio;
        }

        public void Comprar(string producto)
        {
            Product p = lista && tienda != null ? tienda.GetProductById(producto) : null;
            IAppleStoreExtendedService apple = tienda?.AppleStoreExtendedService;
            if (p == null || !p.availableToPurchase || (apple != null && !apple.canMakePayments))
            {
                Avisar(TipoDeAviso.Fallida, null, producto);
                if (!lista) Conectar();
                return;
            }
            comprando = producto;
            tienda.PurchaseProduct(p);
        }

        public void Restaurar()
        {
            if (!lista || tienda == null) { RestauracionTerminada?.Invoke(false); Conectar(); return; }
            restaurando = true;
            tienda.RestoreTransactions((bien, error) =>
            {
                restaurando = false;
                if (!bien) Debug.LogWarning("[Ruta 13] Tienda: no se pudo restaurar: " + error);
                tienda.FetchPurchases(); // lo ya comprado también vuelve por aquí (en Google es la forma de restaurar)
                RestauracionTerminada?.Invoke(bien);
            });
        }

        // Pagada: la Caja entrega y guarda, y después llama a ConfirmarEntrega. Nunca al revés.
        void Pagada(PendingOrder pedido)
        {
            string tx = pedido.Info?.TransactionID;
            if (pedido.CartOrdered == null) return;
            var ids = new List<string>();
            foreach (CartItem item in pedido.CartOrdered.Items()) ids.Add(item.Product.definition.id);
            if (ids.Count == 0) return;
            var avisos = new HashSet<string>();
            for (int i = 0; i < ids.Count; i++) avisos.Add(i == 0 ? tx : tx + "#" + i.ToString(CultureInfo.InvariantCulture));
            if (!string.IsNullOrEmpty(tx))
            {
                faltan[pedido] = new HashSet<string>(avisos);
                foreach (string a in avisos) pedidos[a] = pedido;
            }
            comprando = null;
            int n = 0;
            foreach (string id in ids)
            {
                bool para = consumible.TryGetValue(id, out bool usar) && !usar;
                Avisar(TipoDeAviso.Comprada, n == 0 ? tx : tx + "#" + n.ToString(CultureInfo.InvariantCulture), id, restaurando && para, pedido.Info?.Receipt);
                n++;
            }
        }

        public void ConfirmarEntrega(string transaccion)
        {
            if (string.IsNullOrEmpty(transaccion) || !pedidos.TryGetValue(transaccion, out PendingOrder pedido)) return;
            pedidos.Remove(transaccion);
            if (!faltan.TryGetValue(pedido, out HashSet<string> resto)) return;
            resto.Remove(transaccion);
            if (resto.Count > 0) return;
            faltan.Remove(pedido);
            tienda.ConfirmPurchase(pedido);
        }

        void Confirmada(Order pedido)
        {
            // Si la confirmación falla, la tienda lo devolverá: ya está entregado y guardado, y el libro impide darlo dos veces.
            if (pedido is FailedOrder f) Debug.LogWarning("[Ruta 13] Tienda: no se pudo confirmar: " + f.FailureReason + " " + f.Details);
        }

        void Fallo(FailedOrder pedido)
        {
            TipoDeAviso tipo = pedido.FailureReason == PurchaseFailureReason.UserCancelled ? TipoDeAviso.Cancelada : TipoDeAviso.Fallida;
            if (tipo == TipoDeAviso.Fallida) Debug.LogWarning("[Ruta 13] Tienda: compra fallida: " + pedido.FailureReason + " " + pedido.Details);
            bool dicho = false;
            if (pedido.CartOrdered != null)
                foreach (CartItem item in pedido.CartOrdered.Items()) { Avisar(tipo, null, item.Product.definition.id); dicho = true; }
            if (!dicho && comprando != null) Avisar(tipo, null, comprando);
            comprando = null;
        }

        // Pago en trámite (efectivo en Google, «Pedir permiso» en Apple): no se entrega nada hasta que llegue pagado.
        void EnEspera(DeferredOrder pedido)
        {
            string tx = pedido.Info?.TransactionID;
            bool dicho = false;
            if (pedido.CartOrdered != null)
                foreach (CartItem item in pedido.CartOrdered.Items())
                {
                    string id = item.Product.definition.id;
                    Avisar(TipoDeAviso.Pendiente, string.IsNullOrEmpty(tx) ? "espera." + id + "." + DateTime.UtcNow.ToString("yyyyMMdd", CultureInfo.InvariantCulture) : tx, id);
                    dicho = true;
                }
            if (!dicho && comprando != null) Avisar(TipoDeAviso.Pendiente, "espera." + comprando + "." + DateTime.UtcNow.ToString("yyyyMMdd", CultureInfo.InvariantCulture), comprando);
            comprando = null;
        }

        void Avisar(TipoDeAviso tipo, string tx, string producto, bool restaurada = false, string recibo = null) =>
            Aviso?.Invoke(new AvisoDeTienda { Tipo = tipo, Transaccion = tx, Producto = producto, Restaurada = restaurada, Recibo = recibo });
    }
}
