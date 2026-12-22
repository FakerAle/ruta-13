using System;
using System.Collections.Generic;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    /// <summary>Las tres ayudas, en el orden de economia.json y de saldos.csv.</summary>
    public enum Ayuda { Pista, Deshacer, Extra }

    public enum FormaDeObtener
    {
        /// <summary>Viene con el juego.</summary>
        Incluido,
        /// <summary>Se gana al completar un nivel de la historia.</summary>
        Nivel,
        Monedas,
        /// <summary>Compra permanente en la tienda.</summary>
        Compra,
        /// <summary>Se gana al completar un nivel de La curva 32.</summary>
        Terror,
        /// <summary>Se gana al completar un nivel de Ruta 3013.</summary>
        Futuro
    }

    public sealed class Vehiculo
    {
        public const string Ruta13 = "ruta13", Brisa = "brisa", Mirador = "mirador", Lucero = "lucero",
            Niebla = "niebla", Carnaval = "carnaval", Espanto = "espanto", Chiva = "chiva", Orbita = "orbita",
            Candela = "candela", Aguacero = "aguacero", Centella = "centella",
            Manigua = "manigua", Paletero = "paletero", Trasnocho = "trasnocho", Greca = "greca", Batiscafo = "batiscafo", Rugido = "rugido", Tuerca = "tuerca";

        public string Id { get; internal set; }
        /// <summary>Nombre propio: igual en todos los idiomas. La descripción está en <c>vehiculo.{id}.descripcion</c>.</summary>
        public string Nombre { get; internal set; }
        public FormaDeObtener Forma { get; internal set; }
        /// <summary>Precio en monedas (solo con <see cref="FormaDeObtener.Monedas"/>).</summary>
        public int Monedas { get; internal set; }
        /// <summary>Número del nivel que lo entrega: de historia con <see cref="FormaDeObtener.Nivel"/>, de La curva 32 con <see cref="FormaDeObtener.Terror"/> y de Ruta 3013 con <see cref="FormaDeObtener.Futuro"/>.</summary>
        public int Nivel { get; internal set; }
        /// <summary>Producto de tienda (solo con <see cref="FormaDeObtener.Compra"/>).</summary>
        public string Producto { get; internal set; }
        /// <summary>Precio propuesto en pesos. En pantalla va siempre el que diga la tienda.</summary>
        public int PesosPropuestos { get; internal set; }
    }

    public enum TipoProducto
    {
        Monedas,
        Vehiculos,
        /// <summary>El peaje de una temporada: abre sus niveles para siempre.</summary>
        Temporada,
        /// <summary>El morral: pistas, deshacer y giros que se guardan hasta usarlos. Ya no se vende; se entrega si llega tarde.</summary>
        Ayudas,
        /// <summary>Un paquete que cambia cómo se juega para siempre: <see cref="Producto.Mejoras"/> o <see cref="Producto.VideosLibres"/>.</summary>
        Paquete
    }

    public sealed class Producto
    {
        public string Id { get; internal set; }
        public TipoProducto Tipo { get; internal set; }
        /// <summary>Los dos paquetes de por vida, tal como quedan en el perfil.</summary>
        public const string Mejoras = "mejoras", VideosLibres = "videos";

        /// <summary>Se puede comprar muchas veces (monedas, morral) o una sola y se restaura (vehículos, peajes, paquetes).</summary>
        public bool Consumible => Tipo == TipoProducto.Monedas || Tipo == TipoProducto.Ayudas;
        /// <summary>Monedas que entrega al comprarlo. Al restaurar no se vuelven a dar.</summary>
        public int Monedas { get; internal set; }
        /// <summary><see cref="Mejoras"/>, <see cref="VideosLibres"/> o null.</summary>
        public string Paquete { get; internal set; }
        /// <summary>Cuántas veces lo que cuesta vale lo que trae (la chapa «x15»), o 0.</summary>
        public int Veces { get; internal set; }
        /// <summary>Se vendía en otra versión: ya no sale en la tienda, pero si llega pagado se entrega.</summary>
        public bool Retirado { get; internal set; }
        /// <summary>Vehículos que entrega.</summary>
        public IReadOnlyList<string> Vehiculos { get; internal set; } = Array.Empty<string>();
        /// <summary>Temporada que abre (3 o 4), o 0.</summary>
        public int Temporada { get; internal set; }
        /// <summary>Pistas, deshacer y «+1 giro» que entrega, en el orden de <see cref="Ayuda"/>.</summary>
        public IReadOnlyList<int> Ayudas { get; internal set; } = new int[3];
        public int PesosPropuestos { get; internal set; }
        /// <summary>Para títulos y avisos, en el idioma puesto: «5.500 monedas», «Órbita 13», «Hasta el mar», «Morral de ayudas».</summary>
        public string Nombre => Tipo == TipoProducto.Monedas ? Textos.De("comun.monedas", Monedas)
            : Tipo == TipoProducto.Temporada ? Textos.De("temporada." + Temporada + ".nombre")
            : Tipo == TipoProducto.Ayudas ? Textos.De("tienda.morral")
            : Tipo == TipoProducto.Paquete ? Textos.De("paquete." + Paquete + ".nombre") : propio ?? Textos.De("paquete.elementos.nombre");
        internal string propio;
    }

    /// <summary>Los números de economia.json. Nada de esto se escribe en otro sitio del código.</summary>
    public sealed class Economia
    {
        const string Prefijo = "com.jamstechnologies.ruta13.";

        public int Inicio { get; private set; }
        /// <summary>Primera victoria de un nivel de historia.</summary>
        public int Premio { get; private set; }
        /// <summary>Primera victoria de un nivel de La curva 32.</summary>
        public int PremioTerror { get; private set; }
        /// <summary>Primera victoria de un nivel de Ruta 3013.</summary>
        public int PremioFuturo { get; private set; }
        /// <summary>Cambiar el nombre del ranking, desde la segunda vez: ponerlo y el primer cambio son gratis.</summary>
        public int CambioDeNombre { get; private set; }
        /// <summary>«Deshacer» gratis que trae cada nivel.</summary>
        public int DeshacerPorNivel { get; private set; }

        // ---- Energía ----

        /// <summary>Hasta dónde se carga sola; con el paquete de mejoras, <see cref="TopeConMejoras"/>.</summary>
        public int TopeDeEnergia { get; private set; }
        public int TopeConMejoras { get; private set; }
        /// <summary>Lo que cuesta empezar un nivel, y también volver a empezarlo.</summary>
        public int EnergiaPorJuego { get; private set; }
        /// <summary>Lo que devuelve cada llegada.</summary>
        public int EnergiaPorGanar { get; private set; }
        /// <summary>Cada cuánto se carga un punto solo.</summary>
        public TimeSpan CadaPunto { get; private set; }
        public int EnergiaPorVideo { get; private set; }
        public int VideosDeEnergia { get; private set; }
        /// <summary>La que se compra con monedas, las veces que se quiera: cuánta y por cuántas monedas.</summary>
        public int EnergiaPorMonedas { get; private set; }
        public int CosteDeEnergia { get; private set; }

        // ---- Videos y regalo ----

        public int MonedasPorVideo { get; private set; }
        public int VideosDeMonedas { get; private set; }
        /// <summary>Cada cuántos videos vistos (de los que sean) sale un bus gratis.</summary>
        public int VideosPorBus { get; private set; }
        /// <summary>Lo que se da en su lugar cuando ya se tienen todos los buses de monedas.</summary>
        public int MonedasSinBus { get; private set; }
        /// <summary>El regalo por llevar un rato en la carretera: una vez por perfil.</summary>
        public int MonedasDeRegalo { get; private set; }
        public TimeSpan TiempoDelRegalo { get; private set; }

        // ---- Lo que traen los paquetes en cada nivel ----

        /// <summary>Giros de más que trae cada nivel por tener ese paquete.</summary>
        public int GirosDe(string paquete) => paquete == Producto.Mejoras ? girosMejoras : paquete == Producto.VideosLibres ? girosVideos : 0;
        int girosMejoras, girosVideos;
        /// <summary>Con el paquete de mejoras: pistas gratis, «deshacer» de más y veces que se puede volver a empezar sin gastar energía, en cada nivel.</summary>
        public int PistasDeMejoras { get; private set; }
        public int DeshacerDeMejoras { get; private set; }
        public int RepetirDeMejoras { get; private set; }
        public IReadOnlyList<int> Kit { get; private set; }
        public IReadOnlyList<int> Costes { get; private set; }
        public IReadOnlyList<Vehiculo> Vehiculos { get; private set; }
        /// <summary>Paquetes de monedas, del menor al mayor.</summary>
        public IReadOnlyList<Producto> Paquetes { get; private set; }
        public Producto Duo { get; private set; }
        public Producto Morral { get; private set; }
        /// <summary>El paquete de mejoras.</summary>
        public Producto Mejoras { get; private set; }
        /// <summary>El paquete de videos: todos los premios de video, sin verlos.</summary>
        public Producto VideosLibres { get; private set; }
        /// <summary>Los tres buses con fuego, agua y rayo.</summary>
        public Producto Elementos { get; private set; }
        public IReadOnlyList<Producto> Productos { get; private set; }

        public int Coste(Ayuda a) => Costes[(int)a];

        /// <summary>Lo que da la primera victoria, y otra vez lo mismo si se ve el video de la llegada.</summary>
        public int PremioDe(Viaje v) => v == Viaje.Curva32 ? PremioTerror : v == Viaje.Futuro ? PremioFuturo : Premio;

        readonly HashSet<int> sinPeaje = new HashSet<int>();
        /// <summary>Esa temporada se abre en la caseta sin pagar nada.</summary>
        public bool EsGratis(int temporada) => sinPeaje.Contains(temporada);

        /// <summary>El bus de monedas más barato que falta, o null.</summary>
        internal Vehiculo BusDeMonedas(Func<string, bool> loTiene)
        {
            Vehiculo m = null;
            foreach (Vehiculo v in Vehiculos)
                if (v.Forma == FormaDeObtener.Monedas && !loTiene(v.Id) && (m == null || v.Monedas < m.Monedas)) m = v;
            return m;
        }

        /// <summary>El producto que abre esa temporada (3 o 4), o null si no se vende: la primera y las gratis.</summary>
        public Producto Peaje(int temporada)
        {
            foreach (Producto p in Productos)
                if (p.Tipo == TipoProducto.Temporada && p.Temporada == temporada) return p;
            return null;
        }

        public Vehiculo BuscarVehiculo(string id)
        {
            foreach (Vehiculo v in Vehiculos)
                if (v.Id == id) return v;
            return null;
        }

        public Producto BuscarProducto(string id)
        {
            foreach (Producto p in Productos)
                if (p.Id == id) return p;
            return null;
        }

        public static Economia Leer(string json)
        {
            Dictionary<string, object> o = Json.LeerObjeto(json);
            var e = new Economia
            {
                Inicio = Json.Entero(o, "inicio"),
                Premio = Json.Entero(o, "premio"),
                PremioTerror = Json.Entero(o, "premio_terror"),
                PremioFuturo = Json.Entero(o, "premio_futuro"),
                CambioDeNombre = Json.Entero(o, "cambio_nombre"),
                DeshacerPorNivel = Json.Entero(o, "deshacer_por_nivel"),
                Kit = Json.Enteros(o, "kit"),
                Costes = Json.Enteros(o, "costes")
            };
            if (e.Kit.Count != 3 || e.Costes.Count != 3) throw new FormatException("economia.json: el kit y los costes llevan tres números");

            Dictionary<string, object> en = Json.Objeto(o, "energia"), vi = Json.Objeto(o, "videos"), re = Json.Objeto(o, "regalo"), me = Json.Objeto(o, "mejoras"), li = Json.Objeto(o, "videos_libres");
            e.TopeDeEnergia = Json.Entero(en, "tope");
            e.EnergiaPorJuego = Json.Entero(en, "jugar");
            e.EnergiaPorGanar = Json.Entero(en, "ganar");
            e.CadaPunto = TimeSpan.FromMinutes(Json.Entero(en, "minutos"));
            e.EnergiaPorVideo = Json.Entero(en, "video");
            e.VideosDeEnergia = Json.Entero(en, "videos_al_dia");
            e.EnergiaPorMonedas = Json.Entero(en, "compra");
            e.CosteDeEnergia = Json.Entero(en, "monedas");
            e.MonedasPorVideo = Json.Entero(vi, "monedas");
            e.VideosDeMonedas = Json.Entero(vi, "al_dia");
            e.VideosPorBus = Json.Entero(vi, "bus_cada");
            e.MonedasSinBus = Json.Entero(vi, "sin_bus");
            e.MonedasDeRegalo = Json.Entero(re, "monedas");
            e.TiempoDelRegalo = TimeSpan.FromMinutes(Json.Entero(re, "minutos"));
            e.TopeConMejoras = Json.Entero(me, "tope");
            e.girosMejoras = Json.Entero(me, "giros");
            e.girosVideos = Json.Entero(li, "giros");
            e.PistasDeMejoras = Json.Entero(me, "pistas");
            e.DeshacerDeMejoras = Json.Entero(me, "deshacer");
            e.RepetirDeMejoras = Json.Entero(me, "repetir");
            if (e.EnergiaPorJuego < 1 || e.TopeDeEnergia < e.EnergiaPorJuego || e.TopeConMejoras < e.TopeDeEnergia || e.EnergiaPorMonedas < e.EnergiaPorJuego || e.CosteDeEnergia < 1 || e.CadaPunto <= TimeSpan.Zero || e.VideosPorBus < 1) throw new FormatException("economia.json: energía imposible");

            var productos = new List<Producto>();
            foreach (object x in Json.Lista(o, "paquete_monedas"))
            {
                var par = (List<object>)x;
                productos.Add(new Producto { Id = Prefijo + (string)par[0], Tipo = TipoProducto.Monedas, Monedas = Json.AEntero(par[1]), PesosPropuestos = Json.AEntero(par[2]) });
            }
            e.Paquetes = productos.ToArray();
            foreach (object x in Json.Lista(o, "retirados"))
            {
                var par = (List<object>)x;
                productos.Add(new Producto { Id = Prefijo + (string)par[0], Tipo = TipoProducto.Monedas, Monedas = Json.AEntero(par[1]), Retirado = true });
            }
            e.Mejoras = new Producto { Id = Prefijo + "mejoras", Tipo = TipoProducto.Paquete, Paquete = Producto.Mejoras, Monedas = Json.Entero(me, "monedas"), PesosPropuestos = Json.Entero(me, "COP"), Veces = Json.Entero(me, "veces") };
            e.VideosLibres = new Producto { Id = Prefijo + "videos", Tipo = TipoProducto.Paquete, Paquete = Producto.VideosLibres, PesosPropuestos = Json.Entero(li, "COP"), Veces = Json.Entero(li, "veces") };
            productos.Add(e.Mejoras);
            productos.Add(e.VideosLibres);

            var vehiculos = new List<Vehiculo>();
            var elementos = new List<string>();
            foreach (object x in Json.Lista(o, "catalogo"))
            {
                var fila = (List<object>)x;
                string nombre = (string)fila[0], tipo = (string)fila[1];
                int valor = Json.AEntero(fila[2]);
                var v = new Vehiculo { Id = IdDe(nombre), Nombre = nombre };
                switch (tipo)
                {
                    case "base": v.Forma = FormaDeObtener.Incluido; break;
                    case "nivel": v.Forma = FormaDeObtener.Nivel; v.Nivel = valor; break;
                    case "terror": v.Forma = FormaDeObtener.Terror; v.Nivel = valor; break;
                    case "futuro": v.Forma = FormaDeObtener.Futuro; v.Nivel = valor; break;
                    case "monedas": v.Forma = FormaDeObtener.Monedas; v.Monedas = valor; break;
                    case "elementos": // se venden los tres juntos
                        v.Forma = FormaDeObtener.Compra;
                        v.Producto = Prefijo + "elementos";
                        elementos.Add(v.Id);
                        break;
                    case "COP":
                        v.Forma = FormaDeObtener.Compra;
                        v.PesosPropuestos = valor;
                        v.Producto = Prefijo + v.Id;
                        productos.Add(new Producto { Id = v.Producto, Tipo = TipoProducto.Vehiculos, Vehiculos = new[] { v.Id }, PesosPropuestos = valor, propio = nombre });
                        break;
                    default: throw new FormatException("economia.json: no conozco «" + tipo + "»");
                }
                vehiculos.Add(v);
            }
            e.Vehiculos = vehiculos.AsReadOnly();

            e.Elementos = new Producto { Id = Prefijo + "elementos", Tipo = TipoProducto.Vehiculos, Vehiculos = elementos.AsReadOnly(), PesosPropuestos = Json.Entero(Json.Objeto(o, "elementos"), "COP") };
            productos.Add(e.Elementos);

            Dictionary<string, object> oferta = Json.Objeto(o, "oferta");
            var incluye = new List<string>();
            foreach (object x in Json.Lista(oferta, "incluye")) incluye.Add(IdDe((string)x));
            e.Duo = new Producto { Id = Prefijo + "duo", Tipo = TipoProducto.Vehiculos, Vehiculos = incluye.AsReadOnly(), PesosPropuestos = Json.Entero(oferta, "COP"), propio = Json.Texto(oferta, "nombre") };
            productos.Add(e.Duo);

            foreach (object x in Json.Lista(o, "peajes"))
            {
                var par = (List<object>)x;
                int temporada = Json.AEntero(par[0]);
                if (Json.AEntero(par[1]) == 0) { e.sinPeaje.Add(temporada); continue; }
                productos.Add(new Producto { Id = Prefijo + "viaje" + temporada, Tipo = TipoProducto.Temporada, Temporada = temporada, PesosPropuestos = Json.AEntero(par[1]) });
            }
            Dictionary<string, object> morral = Json.Objeto(o, "morral");
            e.Morral = new Producto { Id = Prefijo + "morral", Tipo = TipoProducto.Ayudas, Ayudas = Json.Enteros(morral, "ayudas"), Retirado = true };
            if (e.Morral.Ayudas.Count != 3) throw new FormatException("economia.json: el morral lleva tres números");
            productos.Add(e.Morral);
            e.Productos = productos.AsReadOnly();
            return e;
        }

        static string IdDe(string nombre)
        {
            switch (nombre)
            {
                case "Ruta 13": return Vehiculo.Ruta13;
                case "Brisa": return Vehiculo.Brisa;
                case "Mirador": return Vehiculo.Mirador;
                case "Lucero": return Vehiculo.Lucero;
                case "Niebla": return Vehiculo.Niebla;
                case "Carnaval": return Vehiculo.Carnaval;
                case "Espanto": return Vehiculo.Espanto;
                case "Chiva Cafetera": return Vehiculo.Chiva;
                case "Órbita 13": return Vehiculo.Orbita;
                case "Manigua": return Vehiculo.Manigua;
                case "Paletero": return Vehiculo.Paletero;
                case "Trasnocho": return Vehiculo.Trasnocho;
                case "Greca": return Vehiculo.Greca;
                case "Batiscafo": return Vehiculo.Batiscafo;
                case "Rugido": return Vehiculo.Rugido;
                case "Tuerca": return Vehiculo.Tuerca;
                case "Candela": return Vehiculo.Candela;
                case "Aguacero": return Vehiculo.Aguacero;
                case "Centella": return Vehiculo.Centella;
                default: throw new FormatException("economia.json: vehículo sin id: " + nombre);
            }
        }
    }
}
