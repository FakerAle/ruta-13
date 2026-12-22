using System;
using System.Collections.Generic;
using System.Globalization;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    /// <summary>Lo mejor que se ha hecho en un nivel ganado.</summary>
    public readonly struct Marca
    {
        /// <summary>
        /// Menos giros con los que se ha ganado (sin contar los deshechos). 0: sin marca, porque no se ha ganado o porque
        /// se ganó en un tablero que ya cambió (el nivel sigue ganado).
        /// </summary>
        public readonly int Giros;
        public readonly int Victorias;
        /// <summary>Huella del tablero donde se hizo. La marca solo vale en ese.</summary>
        internal readonly string Tablero;

        internal Marca(int giros, int victorias, string tablero)
        {
            Giros = giros;
            Victorias = victorias;
            Tablero = tablero;
        }
    }

    public enum EstadoTransaccion
    {
        /// <summary>El pago no está confirmado: mostrar «Procesando» y esperar.</summary>
        Pendiente,
        Entregada,
        Reembolsada,
        /// <summary>Estaba pendiente y la tienda la canceló.</summary>
        Anulada
    }

    public sealed class Transaccion
    {
        public string Id { get; internal set; }
        public string Producto { get; internal set; }
        public EstadoTransaccion Estado { get; internal set; }
        /// <summary>Monedas que entregó (0 en vehículos).</summary>
        public int Monedas { get; internal set; }
        public DateTime Fecha { get; internal set; }
    }

    /// <summary>
    /// Todo lo que se guarda de una persona. Desde fuera solo se lee: los cambios pasan por
    /// <see cref="Progreso"/>, que los guarda en la misma operación.
    /// </summary>
    public sealed class Perfil
    {
        /// <summary>
        /// 3 (22 dic 2026, 1.1.0): energía, paquetes, videos del día y «+1 giro» en vez de «+3». Lee también el 1 y el 2
        /// (20 dic 2026: temporadas, deshacer por nivel y marcas con la huella de su tablero).
        /// </summary>
        public const int Formato = 3;
        public const int IntentosGuardados = 8;

        public string Id { get; internal set; }
        public DateTime Creado { get; internal set; }
        public DateTime Cambiado { get; internal set; }
        /// <summary>
        /// De qué cuenta es este viaje (su jugador), o null si es de un invitado. Un viaje con dueño nunca se sube a otra cuenta:
        /// así una misma partida no termina copiada en muchos correos.
        /// </summary>
        public string Dueno { get; internal set; }
        /// <summary>
        /// Última copia de la cuenta que este teléfono conoce: la que subió, la que adoptó o la que la persona
        /// descartó. Es su <see cref="Sello"/>, o null. Si la de la cuenta es otra, hay que preguntar antes de pisarla.
        /// </summary>
        public string CopiaConocida { get; internal set; }
        /// <summary>Copia que se estaba subiendo. Si llegó pero la app se cerró antes de saberlo, también es de este teléfono.</summary>
        internal string CopiaEnCamino { get; set; }
        /// <summary>Distingue una copia de cualquier otra: de quién es y cuándo cambió por última vez.</summary>
        internal string Sello => Id + "|" + Fecha(Cambiado);
        public int Saldo { get; internal set; }
        /// <summary>La que había la última vez que se apuntó. La de ahora, con lo que se cargó sola, es <see cref="Progreso.Energia"/>.</summary>
        internal int Energia { get; set; }
        /// <summary>Desde cuándo se cuenta el próximo punto.</summary>
        internal DateTime EnergiaDesde { get; set; }
        /// <summary>Paquetes de por vida comprados: <see cref="Producto.Mejoras"/> y <see cref="Producto.VideosLibres"/>.</summary>
        internal readonly List<string> paquetes = new List<string>();
        /// <summary>Día (del teléfono) al que corresponden los dos contadores que siguen.</summary>
        internal string DiaDeVideos { get; set; }
        internal int VideosDeEnergia { get; set; }
        internal int VideosDeMonedas { get; set; }
        /// <summary>Premios de video cobrados en toda la vida del perfil: cada tantos sale un bus.</summary>
        public int VideosVistos { get; internal set; }
        public string Equipado { get; internal set; } = Vehiculo.Ruta13;
        /// <summary>Nombre del ranking, o null si todavía no se ha puesto.</summary>
        public string Nombre { get; internal set; }
        /// <summary>Veces que se cambió después de ponerlo por primera vez. El primer cambio es gratis.</summary>
        public int CambiosDeNombre { get; internal set; }
        /// <summary>Cuándo se ganó el nivel más lejano de cada viaje.</summary>
        internal readonly DateTime[] llego = new DateTime[Viajes.Todos.Count];
        /// <summary>Última fila de cada tabla que el ranking confirmó, o null.</summary>
        internal readonly string[] enviado = new string[Viajes.Todos.Count];
        /// <summary>Perfiles anteriores de este teléfono que siguen en el ranking y hay que quitar.</summary>
        internal readonly List<string> porBorrar = new List<string>();

        internal readonly string[] seleccionado = new string[Viajes.Todos.Count]; // por viaje
        internal readonly double[] mapa = new double[Viajes.Todos.Count];
        /// <summary>Nivel que estaba elegido en el mapa de ese viaje, o null si nunca se abrió.</summary>
        public string Seleccionado(Viaje v) => seleccionado[(int)v];
        /// <summary>Posición del desplazamiento del mapa de ese viaje.</summary>
        public double PosicionMapa(Viaje v) => mapa[(int)v];

        /// <summary>Ayudas guardadas: las del kit y las del morral.</summary>
        internal readonly int[] ayudas = new int[3];
        /// <summary>«Deshacer» gratis ya gastados en cada nivel sin terminar. Se borra al ganarlo.</summary>
        internal readonly Dictionary<string, int> deshechos = new Dictionary<string, int>();
        /// <summary>Lo mismo con las pistas y las veces de volver a empezar que trae el paquete de mejoras.</summary>
        internal readonly Dictionary<string, int> pistasUsadas = new Dictionary<string, int>(), repetidos = new Dictionary<string, int>();
        /// <summary>Temporadas con el peaje pagado. La primera es gratis y no va aquí.</summary>
        internal readonly List<int> temporadas = new List<int>();
        internal readonly Dictionary<string, Marca> marcas = new Dictionary<string, Marca>();
        /// <summary>Claves «perfil|nivel|tipo» de los premios ya entregados.</summary>
        internal readonly HashSet<string> premios = new HashSet<string>();
        internal readonly List<string> postales = new List<string>();
        internal readonly List<string> vehiculos = new List<string>();
        internal readonly Dictionary<string, EstadoMensaje> mensajes = new Dictionary<string, EstadoMensaje>();
        internal readonly Dictionary<string, Transaccion> transacciones = new Dictionary<string, Transaccion>();
        /// <summary>
        /// Compras que ya se entregaron en este teléfono a un viaje anterior. Cerrar la sesión o borrar el viaje no puede servir
        /// para que la tienda vuelva a dar sus monedas.
        /// </summary>
        internal readonly HashSet<string> cobradas = new HashSet<string>();
        /// <summary>Videos mostrados que aún no confirman premio: id del anuncio → para qué era (un nivel, <see cref="Videos.Energia"/> o <see cref="Videos.Monedas"/>).</summary>
        internal readonly Dictionary<string, string> videos = new Dictionary<string, string>();
        /// <summary>Partidas a medias, de la más vieja a la más nueva.</summary>
        internal readonly List<KeyValuePair<string, string>> intentos = new List<KeyValuePair<string, string>>();
        internal Dictionary<string, object> llegada;

        /// <summary>El perfil viene de antes de que hubiera energía: <see cref="Progreso"/> la llena al abrirlo.</summary>
        internal const int SinEnergiaTodavia = int.MaxValue;

        internal Perfil() { }

        internal static string Clave(string perfil, string nivel, string tipo) => perfil + "|" + nivel + "|" + tipo;

        internal Dictionary<string, object> ADatos()
        {
            var m = new Dictionary<string, object>();
            foreach (KeyValuePair<string, Marca> x in marcas) m[x.Key] = new object[] { x.Value.Giros, x.Value.Victorias, x.Value.Tablero };
            var r = new Dictionary<string, object>();
            foreach (KeyValuePair<string, EstadoMensaje> x in mensajes) r[x.Key] = (int)x.Value;
            var t = new List<object>();
            foreach (Transaccion x in transacciones.Values)
                t.Add(new Dictionary<string, object> { ["id"] = x.Id, ["producto"] = x.Producto, ["estado"] = (int)x.Estado, ["monedas"] = x.Monedas, ["fecha"] = Fecha(x.Fecha) });
            var v = new Dictionary<string, object>();
            foreach (KeyValuePair<string, string> x in videos) v[x.Key] = x.Value;
            var i = new List<object>();
            foreach (KeyValuePair<string, string> x in intentos) i.Add(new[] { x.Key, x.Value });
            // Casi todas las claves son de este mismo perfil: con mil niveles, repetir su id ocuparía más que el resto.
            var k = new List<object>(premios.Count);
            foreach (string x in premios) k.Add(x.StartsWith(Id + "|", StringComparison.Ordinal) ? x.Substring(Id.Length) : x);
            return new Dictionary<string, object>
            {
                ["id"] = Id,
                ["creado"] = Fecha(Creado),
                ["cambiado"] = Fecha(Cambiado),
                ["dueno"] = Dueno,
                ["copia"] = CopiaConocida,
                ["camino"] = CopiaEnCamino,
                ["saldo"] = Saldo,
                ["ayudas"] = ayudas,
                ["equipado"] = Equipado,
                ["seleccionado"] = seleccionado[0],
                ["mapa"] = mapa[0],
                ["seleccionado_terror"] = seleccionado[1],
                ["mapa_terror"] = mapa[1],
                ["seleccionado_futuro"] = seleccionado[2],
                ["mapa_futuro"] = mapa[2],
                ["nombre"] = Nombre,
                ["cambios_nombre"] = CambiosDeNombre,
                ["llego"] = new[] { Fecha(llego[0]), Fecha(llego[1]), Fecha(llego[2]) },
                ["enviado"] = enviado,
                ["por_borrar"] = porBorrar,
                ["temporadas"] = temporadas,
                ["deshechos"] = Cuentas(deshechos),
                ["pistas_usadas"] = Cuentas(pistasUsadas),
                ["repetidos"] = Cuentas(repetidos),
                ["energia"] = Energia,
                ["energia_desde"] = Fecha(EnergiaDesde),
                ["paquetes"] = paquetes,
                ["videos_dia"] = DiaDeVideos,
                ["videos_hoy"] = new[] { VideosDeEnergia, VideosDeMonedas },
                ["videos_vistos"] = VideosVistos,
                ["marcas"] = m,
                ["premios"] = k,
                ["postales"] = postales,
                ["vehiculos"] = vehiculos,
                ["mensajes"] = r,
                ["transacciones"] = t,
                ["cobradas"] = new List<object>(cobradas),
                ["videos"] = v,
                ["intentos"] = i,
                ["llegada"] = llegada
            };
        }

        static Dictionary<string, object> Cuentas(Dictionary<string, int> de)
        {
            var d = new Dictionary<string, object>();
            foreach (KeyValuePair<string, int> x in de) d[x.Key] = x.Value;
            return d;
        }

        static void Cuentas(Dictionary<string, object> o, string clave, Dictionary<string, int> a)
        {
            if (!o.ContainsKey(clave)) return;
            foreach (KeyValuePair<string, object> x in Json.Objeto(o, clave)) a[x.Key] = Json.AEntero(x.Value);
        }

        /// <summary>Lanza <see cref="FormatException"/> si algo no tiene sentido.</summary>
        internal static Perfil DeDatos(Dictionary<string, object> o)
        {
            var p = new Perfil
            {
                Id = Json.Texto(o, "id"),
                Creado = Fecha(Json.Texto(o, "creado")),
                Cambiado = Fecha(Json.Texto(o, "cambiado")),
                Saldo = Json.Entero(o, "saldo"),
                Equipado = Json.Texto(o, "equipado"),
                Dueno = Json.Texto(o, "dueno", null),
                CopiaConocida = Json.Texto(o, "copia", null),
                CopiaEnCamino = Json.Texto(o, "camino", null)
            };
            p.seleccionado[0] = Json.Texto(o, "seleccionado", null);
            p.seleccionado[1] = Json.Texto(o, "seleccionado_terror", null);
            p.mapa[0] = Json.Decimal(o, "mapa", 0);
            p.mapa[1] = Json.Decimal(o, "mapa_terror", 0);
            p.seleccionado[2] = Json.Texto(o, "seleccionado_futuro", null);
            p.mapa[2] = Json.Decimal(o, "mapa_futuro", 0);
            int[] a = Json.Enteros(o, "ayudas");
            if (string.IsNullOrEmpty(p.Id) || p.Saldo < 0 || a.Length != 3) throw new FormatException("perfil: datos imposibles");
            for (int i = 0; i < 3; i++)
            {
                if (a[i] < 0) throw new FormatException("perfil: ayudas negativas");
                p.ayudas[i] = a[i];
            }
            foreach (KeyValuePair<string, object> x in Json.Objeto(o, "marcas"))
            {
                var par = (x.Value as List<object>) ?? throw new FormatException("perfil: marca");
                if (par.Count != 2 && par.Count != 3) throw new FormatException("perfil: marca");
                p.marcas[x.Key] = new Marca(Json.AEntero(par[0]), Json.AEntero(par[1]), par.Count == 3 ? par[2] as string : null);
            }
            p.Nombre = Json.Texto(o, "nombre", null);
            p.CambiosDeNombre = Math.Max(0, Json.Entero(o, "cambios_nombre", 0));
            if (o.ContainsKey("llego"))
            {
                List<object> cuando = Json.Lista(o, "llego"), e = Json.Lista(o, "enviado");
                if (cuando.Count < 2 || cuando.Count > p.llego.Length || e.Count != cuando.Count) throw new FormatException("perfil: ranking");
                for (int i = 0; i < p.llego.Length; i++) // hasta la 0.2 solo había dos viajes
                {
                    p.llego[i] = i < cuando.Count ? Fecha(cuando[i] as string) : p.Cambiado;
                    p.enviado[i] = i < e.Count ? e[i] as string : null;
                }
                p.porBorrar.AddRange(Textos(o, "por_borrar"));
            }
            else for (int i = 0; i < p.llego.Length; i++) p.llego[i] = p.Cambiado; // formato 1: no se apuntaba, y después de esto no ganó nada
            if (o.ContainsKey("temporadas"))
                foreach (int x in Json.Enteros(o, "temporadas")) p.temporadas.Add(x);
            Cuentas(o, "deshechos", p.deshechos);
            Cuentas(o, "pistas_usadas", p.pistasUsadas);
            Cuentas(o, "repetidos", p.repetidos);
            if (o.ContainsKey("energia"))
            {
                p.Energia = Json.Entero(o, "energia");
                p.EnergiaDesde = Fecha(Json.Texto(o, "energia_desde"));
                foreach (string x in Textos(o, "paquetes"))
                    if (!p.paquetes.Contains(x)) p.paquetes.Add(x);
                p.DiaDeVideos = Json.Texto(o, "videos_dia", null);
                int[] hoy = Json.Enteros(o, "videos_hoy");
                p.VideosVistos = Json.Entero(o, "videos_vistos");
                if (p.Energia < 0 || hoy.Length != 2 || hoy[0] < 0 || hoy[1] < 0 || p.VideosVistos < 0) throw new FormatException("perfil: energía imposible");
                p.VideosDeEnergia = hoy[0];
                p.VideosDeMonedas = hoy[1];
            }
            else
            {
                // Hasta la 1.0.0 no había energía y cada «giros de más» sumaba 3: ahora suma 1, así que quien los tenía guardados recibe el triple.
                p.Energia = SinEnergiaTodavia;
                p.EnergiaDesde = p.Cambiado;
                p.ayudas[(int)Ayuda.Extra] *= 3;
            }
            foreach (string x in Textos(o, "premios")) p.premios.Add(x.StartsWith("|", StringComparison.Ordinal) ? p.Id + x : x);
            p.postales.AddRange(Textos(o, "postales"));
            p.vehiculos.AddRange(Textos(o, "vehiculos"));
            foreach (KeyValuePair<string, object> x in Json.Objeto(o, "mensajes")) p.mensajes[x.Key] = (EstadoMensaje)Json.AEntero(x.Value);
            foreach (object x in Json.Lista(o, "transacciones"))
            {
                var d = x as Dictionary<string, object> ?? throw new FormatException("perfil: transacción");
                var t = new Transaccion { Id = Json.Texto(d, "id"), Producto = Json.Texto(d, "producto"), Estado = (EstadoTransaccion)Json.Entero(d, "estado"), Monedas = Json.Entero(d, "monedas"), Fecha = Fecha(Json.Texto(d, "fecha")) };
                p.transacciones[t.Id] = t;
            }
            if (o.ContainsKey("cobradas"))
                foreach (string x in Textos(o, "cobradas")) p.cobradas.Add(x);
            foreach (KeyValuePair<string, object> x in Json.Objeto(o, "videos")) p.videos[x.Key] = x.Value as string ?? throw new FormatException("perfil: video");
            foreach (object x in Json.Lista(o, "intentos"))
            {
                var par = x as List<object>;
                if (par == null || par.Count != 2 || !(par[0] is string nivel) || !(par[1] is string datos)) throw new FormatException("perfil: intento");
                p.intentos.Add(new KeyValuePair<string, string>(nivel, datos));
            }
            p.llegada = o.TryGetValue("llegada", out object l) ? l as Dictionary<string, object> : null;
            return p;
        }

        /// <summary>El que se deja atrás (partida borrada o cambiada por la de la cuenta) no puede quedarse en el ranking.</summary>
        /// <param name="borrado">La persona lo eliminó. Si no, se respeta al que siga vivo en alguna cuenta.</param>
        internal void Reemplaza(Perfil viejo, bool borrado)
        {
            foreach (string x in viejo.porBorrar)
                if (x != Id && !porBorrar.Contains(x)) porBorrar.Add(x);
            if (viejo.Id != Id && (borrado || viejo.CopiaConocida == null) && Array.Exists(viejo.enviado, x => x != null) && !porBorrar.Contains(viejo.Id)) porBorrar.Add(viejo.Id);
            porBorrar.Remove(Id);
            cobradas.UnionWith(viejo.cobradas);
            foreach (Transaccion t in viejo.transacciones.Values)
                if (t.Estado == EstadoTransaccion.Entregada || t.Estado == EstadoTransaccion.Reembolsada) cobradas.Add(t.Id);
        }

        static IEnumerable<string> Textos(Dictionary<string, object> o, string clave)
        {
            foreach (object x in Json.Lista(o, clave)) yield return x as string ?? throw new FormatException("perfil: " + clave);
        }

        internal static string Fecha(DateTime d) => d.ToUniversalTime().ToString("yyyy-MM-dd'T'HH:mm:ss.fff'Z'", CultureInfo.InvariantCulture);

        internal static DateTime Fecha(string t) =>
            DateTime.TryParseExact(t, "yyyy-MM-dd'T'HH:mm:ss.fff'Z'", CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal, out DateTime d)
                ? d
                : throw new FormatException("fecha mal escrita: " + t);
    }
}
