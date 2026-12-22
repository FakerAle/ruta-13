using System;
using System.Collections.Generic;
using System.Globalization;

namespace Ruta13.Servicios
{
    public enum TipoDeAviso
    {
        /// <summary>Pago confirmado: hay que entregar.</summary>
        Comprada,
        Cancelada,
        /// <summary>El pago está en trámite: no entregar todavía.</summary>
        Pendiente,
        /// <summary>No hubo conexión o la tienda dio error.</summary>
        Fallida,
        /// <summary>Un pago que estaba en trámite al final no se hizo.</summary>
        Anulada,
        Reembolsada
    }

    /// <summary>Lo que cuenta la tienda sobre una transacción. Puede repetirse o llegar tarde.</summary>
    public sealed class AvisoDeTienda
    {
        public TipoDeAviso Tipo;
        public string Transaccion;
        public string Producto;
        /// <summary>Viene de «Restaurar compras».</summary>
        public bool Restaurada;
        /// <summary>Recibo para verificar.</summary>
        public string Recibo;
    }

    /// <summary>La tienda del teléfono: <c>Ruta13.Nube.TiendaUnity</c> (App Store y Google Play) o la simulada de las pruebas.</summary>
    public interface ITienda
    {
        bool Disponible { get; }
        /// <summary>Precio tal como lo da la tienda, o null si no está confirmado (entonces no se muestra ninguno).</summary>
        string Precio(string producto);
        void Comprar(string producto);
        void Restaurar();
        /// <summary>Le dice a la tienda que lo comprado ya está entregado y guardado. Sin esto, vuelve a avisar.</summary>
        void ConfirmarEntrega(string transaccion);
        event Action<AvisoDeTienda> Aviso;
        /// <summary>Terminó «Restaurar compras». Verdadero si se pudo consultar la tienda.</summary>
        event Action<bool> RestauracionTerminada;
        event Action CambioDisponible;
    }

    public enum ResultadoTienda
    {
        /// <summary>Entregado y guardado: aquí sí suena la compra.</summary>
        Entregada,
        Restaurada,
        /// <summary>Esa transacción ya estaba entregada: no se da nada.</summary>
        Repetida,
        Cancelada,
        Procesando,
        Anulada,
        Fallida,
        Reembolsada,
        /// <summary>El recibo no pasó la verificación.</summary>
        ReciboNoValido,
        /// <summary>Pagado, pero no se pudo guardar. La tienda volverá a avisar y se entregará entonces.</summary>
        EntregaAplazada
    }

    /// <summary>
    /// Une la tienda con el perfil. Verifica, entrega y guarda antes de confirmarle la entrega a la tienda; el
    /// libro de transacciones del perfil impide entregar dos veces la misma.
    /// </summary>
    public sealed class Caja
    {
        readonly Progreso progreso;
        readonly ITienda tienda;
        readonly Func<AvisoDeTienda, bool> reciboValido;

        /// <summary>
        /// Todo lo que pasa con un producto, también lo que llega mucho después de tocar «Comprar» (un pago que se
        /// confirma o se anula, un reembolso) o antes de que haya pantalla: lo que nadie escuchó se entrega al primero
        /// que se suscriba. Basta una suscripción para toda la app. <see cref="ResultadoTienda.Repetida"/> no se guarda para después y no hay que contársela a nadie.
        /// </summary>
        public event Action<ResultadoTienda, Producto> Resultado
        {
            add
            {
                resultado += value;
                while (resultado != null && sinOir.Count > 0)
                {
                    (ResultadoTienda r, Producto p) = sinOir.Dequeue();
                    resultado(r, p);
                }
            }
            remove => resultado -= value;
        }
        Action<ResultadoTienda, Producto> resultado;
        readonly Queue<(ResultadoTienda, Producto)> sinOir = new Queue<(ResultadoTienda, Producto)>();
        readonly HashSet<string> abiertas = new HashSet<string>(); // compras pedidas a la tienda que aún no contestó
        public event Action<bool> RestauracionTerminada;
        /// <summary>Hay que volver a pintar precios.</summary>
        public event Action CambioPrecios;

        public Caja(Progreso progreso, ITienda tienda, Func<AvisoDeTienda, bool> reciboValido = null)
        {
            this.progreso = progreso;
            this.tienda = tienda;
            this.reciboValido = reciboValido ?? (_ => true);
            tienda.Aviso += Atender;
            tienda.RestauracionTerminada += bien => RestauracionTerminada?.Invoke(bien);
            tienda.CambioDisponible += () => CambioPrecios?.Invoke();
        }

        /// <summary>Un pago en trámite que nunca se pagó (efectivo vencido, permiso negado) deja de bloquear el producto: la tienda no avisa de eso.</summary>
        public static readonly TimeSpan EsperaMaxima = TimeSpan.FromDays(7);

        public bool Disponible => tienda.Disponible;
        /// <summary>Precio localizado o null: con null se oculta el precio y se apaga el botón.</summary>
        public string Precio(string producto) => tienda.Precio(producto);

        /// <summary>El dúo desaparece en cuanto se tiene uno de los dos.</summary>
        public bool DuoVisible
        {
            get
            {
                foreach (string v in progreso.Economia.Duo.Vehiculos)
                    if (progreso.Tiene(v)) return false;
                return true;
            }
        }

        /// <summary>Ya lo tiene (paquetes, buses y peajes): en la tienda sale como «Es tuyo».</summary>
        public bool EsMio(Producto p) => progreso.YaEsMio(p);

        /// <summary>Hay un pago en trámite de ese producto, o de otro que trae el mismo vehículo (el dúo y cada uno de los dos).</summary>
        public bool Procesando(string producto)
        {
            Producto p = progreso.Economia.BuscarProducto(producto);
            if (p == null) return false;
            foreach (string id in abiertas)
                if (SonLoMismo(p, id)) return true;
            foreach (Transaccion t in progreso.Transacciones)
                if (t.Estado == EstadoTransaccion.Pendiente && progreso.Ahora - t.Fecha < EsperaMaxima && SonLoMismo(p, t.Producto)) return true;
            return false;
        }

        bool SonLoMismo(Producto p, string otro)
        {
            if (p.Id == otro) return true;
            Producto q = progreso.Economia.BuscarProducto(otro);
            if (q != null)
                foreach (string v in p.Vehiculos)
                    foreach (string w in q.Vehiculos)
                        if (v == w) return true;
            return false;
        }

        public bool SePuedeComprar(string producto)
        {
            Producto p = progreso.Economia.BuscarProducto(producto);
            if (p == null || p.Retirado || !tienda.Disponible || tienda.Precio(producto) == null) return false;
            if (Procesando(producto)) return false; // también las monedas: pagar dos veces por esperar es un cobro duplicado
            if (p.Consumible) return true;
            if (p == progreso.Economia.Duo) return DuoVisible;
            // Los peajes van en orden: el de una temporada a la que no se puede llegar sería cobrar por nada.
            return !progreso.YaEsMio(p) && (p.Temporada == 0 || progreso.TieneTemporada(p.Temporada - 1));
        }

        /// <summary>Abre la compra en la tienda. La respuesta llega por <see cref="Resultado"/>.</summary>
        public bool Comprar(string producto)
        {
            if (!SePuedeComprar(producto)) return false;
            abiertas.Add(producto); // un segundo toque antes de que conteste la tienda no abre otra compra
            tienda.Comprar(producto);
            return true;
        }

        public void Restaurar()
        {
            pidio = progreso.Ahora;
            tienda.Restaurar();
        }

        DateTime? pidio;
        /// <summary>La persona acaba de tocar «Restaurar compras»: lo que llegue en estos minutos lo pidió ella.</summary>
        bool Pedida => pidio != null && progreso.Ahora - pidio.Value < TimeSpan.FromMinutes(3);

        void Atender(AvisoDeTienda a)
        {
            Producto p = progreso.Economia.BuscarProducto(a.Producto);
            if (p == null) return; // producto de otra versión: ni se entrega ni se confirma
            if (!a.Restaurada && a.Tipo != TipoDeAviso.Reembolsada) abiertas.Remove(p.Id);
            Transaccion antes = progreso.BuscarTransaccion(a.Transaccion);
            bool porResolver = antes == null || antes.Estado == EstadoTransaccion.Pendiente;
            switch (a.Tipo)
            {
                case TipoDeAviso.Cancelada: Decir(ResultadoTienda.Cancelada, p); break;
                case TipoDeAviso.Fallida: Decir(ResultadoTienda.Fallida, p); break;
                case TipoDeAviso.Pendiente:
                    progreso.AnotarPendiente(a.Transaccion, p);
                    if (antes == null) Decir(ResultadoTienda.Procesando, p); // la tienda puede repetirlo en cada arranque
                    break;
                case TipoDeAviso.Anulada:
                    progreso.AnularPendiente(a.Transaccion);
                    if (porResolver) Decir(ResultadoTienda.Anulada, p);
                    break;
                case TipoDeAviso.Reembolsada:
                    if (progreso.Reembolsar(a.Transaccion)) Decir(ResultadoTienda.Reembolsada, p);
                    break;
                case TipoDeAviso.Comprada:
                    if (a.Restaurada && !p.Consumible && antes == null && (progreso.YaEsMio(p) || !Pedida && progreso.YaCobrada(a.Transaccion)))
                    {
                        // La tienda devuelve lo que la persona ya tiene (pasa en cada arranque), o lo que compró en el viaje de
                        // otra cuenta de este teléfono (solo vuelve si toca «Restaurar compras»): nada que entregar ni que decir.
                        tienda.ConfirmarEntrega(a.Transaccion);
                        Decir(ResultadoTienda.Repetida, p);
                        break;
                    }
                    if (string.IsNullOrEmpty(a.Transaccion) || !reciboValido(a))
                    {
                        Decir(ResultadoTienda.ReciboNoValido, p);
                        break;
                    }
                    switch (progreso.Entregar(a.Transaccion, p, a.Restaurada))
                    {
                        case Progreso.Entrega.Entregada:
                            tienda.ConfirmarEntrega(a.Transaccion);
                            Decir(a.Restaurada ? ResultadoTienda.Restaurada : ResultadoTienda.Entregada, p);
                            break;
                        case Progreso.Entrega.YaEstaba:
                            tienda.ConfirmarEntrega(a.Transaccion);
                            Decir(ResultadoTienda.Repetida, p);
                            break;
                        default:
                            Decir(ResultadoTienda.EntregaAplazada, p);
                            break;
                    }
                    break;
            }
        }

        void Decir(ResultadoTienda r, Producto p)
        {
            if (resultado != null) resultado(r, p);
            else if (r != ResultadoTienda.Repetida) sinOir.Enqueue((r, p));
        }
    }

    /// <summary>
    /// Tienda de mentira para probar todos los casos sin cobrar. Los precios son los propuestos para Colombia.
    /// Guarda en memoria lo que «pagó» la persona, como haría la cuenta de la tienda.
    /// </summary>
    public sealed class TiendaSimulada : ITienda
    {
        public enum Respuesta { Exito, Cancelada, Pendiente, SinRed }

        /// <summary>Qué contestará a la próxima compra.</summary>
        public Respuesta Proxima = Respuesta.Exito;
        public event Action<AvisoDeTienda> Aviso;
        public event Action<bool> RestauracionTerminada;
        public event Action CambioDisponible;

        sealed class Venta
        {
            public string id, producto;
            public bool pagada, confirmada, devuelta;
        }

        readonly Economia economia;
        readonly List<Venta> ventas = new List<Venta>();
        readonly string serie;
        int numero;
        bool conectada = true;

        /// <param name="serie">Distingue las transacciones de cada sesión; en las pruebas conviene fijarla.</param>
        public TiendaSimulada(Economia economia, string serie = null)
        {
            this.economia = economia;
            this.serie = serie ?? Guid.NewGuid().ToString("N").Substring(0, 8);
        }

        /// <summary>La cuenta de una tienda de verdad recuerda lo que cobró; esta lo recupera del perfil al abrir la app.</summary>
        internal void Recordar(IEnumerable<Transaccion> transacciones)
        {
            foreach (Transaccion t in transacciones)
                if (economia.BuscarProducto(t.Producto) != null && (t.Estado == EstadoTransaccion.Pendiente || t.Estado == EstadoTransaccion.Entregada)) // «Hasta el mar» se vendía antes de ser gratis
                    ventas.Add(new Venta { id = t.Id, producto = t.Producto, pagada = t.Estado == EstadoTransaccion.Entregada, confirmada = t.Estado == EstadoTransaccion.Entregada });
        }

        public bool Disponible
        {
            get => conectada;
            set
            {
                if (conectada == value) return;
                conectada = value;
                CambioDisponible?.Invoke();
                if (value) Reenviar();
            }
        }

        public string Precio(string producto)
        {
            Producto p = conectada ? economia.BuscarProducto(producto) : null;
            return p == null || p.Retirado ? null : "$ " + p.PesosPropuestos.ToString("#,0", CultureInfo.InvariantCulture).Replace(',', '.');
        }

        public void Comprar(string producto)
        {
            if (!conectada || Proxima == Respuesta.SinRed) { Avisar(TipoDeAviso.Fallida, null, producto); return; }
            if (Proxima == Respuesta.Cancelada) { Avisar(TipoDeAviso.Cancelada, null, producto); return; }
            var v = new Venta { id = "SIM-" + serie + "-" + (++numero).ToString("0000", CultureInfo.InvariantCulture), producto = producto, pagada = Proxima == Respuesta.Exito };
            ventas.Add(v);
            Avisar(v.pagada ? TipoDeAviso.Comprada : TipoDeAviso.Pendiente, v.id, producto);
        }

        /// <summary>Resuelve los pagos en trámite: se confirman o se anulan.</summary>
        public void ResolverPendientes(bool pagadas)
        {
            foreach (Venta v in ventas.FindAll(x => !x.pagada && !x.devuelta))
            {
                if (pagadas) v.pagada = true;
                else ventas.Remove(v);
                Avisar(pagadas ? TipoDeAviso.Comprada : TipoDeAviso.Anulada, v.id, v.producto);
            }
        }

        /// <summary>La tienda repite el aviso de la última compra pagada.</summary>
        public void RepetirUltima()
        {
            Venta v = ventas.FindLast(x => x.pagada && !x.devuelta);
            if (v != null) Avisar(TipoDeAviso.Comprada, v.id, v.producto);
        }

        public void ReembolsarUltima()
        {
            Venta v = ventas.FindLast(x => x.pagada && !x.devuelta);
            if (v == null) return;
            v.devuelta = true;
            Avisar(TipoDeAviso.Reembolsada, v.id, v.producto);
        }

        public void Restaurar()
        {
            if (!conectada) { RestauracionTerminada?.Invoke(false); return; }
            foreach (Venta v in ventas.ToArray())
                if (v.pagada && !v.devuelta && !economia.BuscarProducto(v.producto).Consumible) Avisar(TipoDeAviso.Comprada, v.id, v.producto, true);
            RestauracionTerminada?.Invoke(true);
        }

        public void ConfirmarEntrega(string transaccion)
        {
            Venta v = ventas.Find(x => x.id == transaccion);
            if (v != null) v.confirmada = true;
        }

        /// <summary>Compras pagadas que el juego aún no confirmó.</summary>
        public int SinConfirmar => ventas.FindAll(x => x.pagada && !x.confirmada && !x.devuelta).Count;

        /// <summary>Lo que hace una tienda real al volver a conectarse: repetir lo que no se confirmó.</summary>
        public void Reenviar()
        {
            foreach (Venta v in ventas.FindAll(x => x.pagada && !x.confirmada && !x.devuelta)) Avisar(TipoDeAviso.Comprada, v.id, v.producto);
        }

        void Avisar(TipoDeAviso tipo, string id, string producto, bool restaurada = false) =>
            Aviso?.Invoke(new AvisoDeTienda { Tipo = tipo, Transaccion = id, Producto = producto, Restaurada = restaurada, Recibo = "simulado" });
    }
}
