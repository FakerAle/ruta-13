using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    public enum ResultadoCobro
    {
        /// <summary>Era de las del nivel o de las guardadas.</summary>
        Gratis,
        Pagada,
        /// <summary>No alcanza: el intento sigue igual y se ofrece reiniciar.</summary>
        SinSaldo,
        /// <summary>La ayuda no servía ahora mismo (nada que deshacer, la solución no cabe): no se cobró.</summary>
        NoAplica,
        /// <summary>La pista ya estaba marcada y sigue valiendo: no se cobra otra vez.</summary>
        YaActiva,
        /// <summary>No se pudo guardar: no se cobró nada.</summary>
        NoGuardado
    }

    /// <summary>Qué pasó al empezar un nivel o al volver a empezarlo.</summary>
    public enum CobroDeEnergia
    {
        /// <summary>Se gastó la energía del nivel.</summary>
        Pagada,
        /// <summary>No costó: seguía donde iba, no se había movido nada o era de las que trae el paquete de mejoras.</summary>
        Gratis,
        SinEnergia,
        NoGuardada
    }

    public enum ResultadoCompraMonedas { Comprado, YaEsTuyo, SinSaldo, NoSeVendeConMonedas, NoGuardado }

    public enum MotivoCierre
    {
        /// <summary>Se puede jugar.</summary>
        Ninguno,
        /// <summary>Falta ganar <see cref="Cierre.Anterior"/>.</summary>
        FaltaAnterior,
        /// <summary>El viaje llegó a la caseta de <see cref="Cierre.Temporada"/> y no se ha abierto (pagando o gratis: <see cref="Economia.EsGratis"/>).</summary>
        Peaje,
        /// <summary>La curva 32 se abre al ganar <see cref="Cierre.Anterior"/> (N030).</summary>
        TerrorCerrado,
        /// <summary>Ruta 3013 se abre al ganar <see cref="Cierre.Anterior"/> (N020).</summary>
        FuturoCerrado,
        NoExiste
    }

    /// <summary>Por qué no se puede jugar un nivel.</summary>
    public readonly struct Cierre
    {
        public readonly MotivoCierre Motivo;
        /// <summary>Nivel que hay que ganar antes, o null.</summary>
        public readonly string Anterior;
        /// <summary>Temporada cuyo peaje falta pagar, o 0. También va cuando el motivo es que falta el anterior.</summary>
        public readonly int Temporada;
        public bool Abierto => Motivo == MotivoCierre.Ninguno;

        internal Cierre(MotivoCierre motivo, string anterior = null, int temporada = 0)
        {
            Motivo = motivo;
            Anterior = anterior;
            Temporada = temporada;
        }
    }

    /// <summary>Lo que pasó al llegar. Queda guardado hasta que la pantalla de llegada se cierre.</summary>
    public sealed class Llegada
    {
        public string Nivel { get; internal set; }
        public int Giros { get; internal set; }
        /// <summary>Primera vez que se gana.</summary>
        public bool Primera { get; internal set; }
        /// <summary>Monedas entregadas por esta victoria (0 en repeticiones y rutas extra).</summary>
        public int Premio { get; internal set; }
        /// <summary>Energía que devolvió esta llegada.</summary>
        public int Energia { get; internal set; }
        public int MejorMarca { get; internal set; }
        public bool MejoroMarca { get; internal set; }
        /// <summary>Esta vez se resolvió con el mínimo.</summary>
        public bool ConMinimo { get; internal set; }
        /// <summary>Es la primera vez que consigue la insignia de este nivel.</summary>
        public bool InsigniaNueva { get; internal set; }
        /// <summary>Capítulo que se abrió, o 0.</summary>
        public int CapituloAbierto { get; internal set; }
        /// <summary>Ruta extra que se abrió («X01»), o null.</summary>
        public string ExtraAbierta { get; internal set; }
        public string VehiculoNuevo { get; internal set; }
        public string PostalNueva { get; internal set; }
        /// <summary>Temporada que se terminó con esta primera victoria (1 en N130, 2 en N300, 3 en N700, 4 en N1000), o 0.</summary>
        public int FinDeTemporada { get; internal set; }
        /// <summary>Temporada que sigue y cuyo peaje no está pagado, o 0. Solo al terminar una.</summary>
        public int PeajeSiguiente { get; internal set; }
        /// <summary>
        /// Final al que se llegó por primera vez, o null. Es también su postal: «curva» (T100, los trece nombres), «vuelta»
        /// (T150, cada uno en su casa) o «futuro» (F100, de vuelta al presente). Los de la historia van en <see cref="FinDeTemporada"/>.
        /// </summary>
        public string Final { get; internal set; }
        /// <summary>Con esta victoria se abrió La curva 32 (N030 por primera vez).</summary>
        public bool SeAbrioElTerror { get; internal set; }
        /// <summary>Con esta victoria se abrió Ruta 3013 (N020 por primera vez).</summary>
        public bool SeAbrioElFuturo { get; internal set; }
        /// <summary>Nivel cuya hoja («T001») o cuyo registro («F001») se acaba de recoger, o null.</summary>
        public string HojaNueva { get; internal set; }
        /// <summary>La victoria ya está en el disco. Si es falso, se puede volver a intentar sin riesgo de premio doble.</summary>
        public bool Guardada { get; internal set; } = true;

        internal Dictionary<string, object> ADatos() => new Dictionary<string, object>
        {
            ["nivel"] = Nivel, ["giros"] = Giros, ["primera"] = Primera, ["premio"] = Premio, ["energia"] = Energia, ["mejor"] = MejorMarca, ["mejoro"] = MejoroMarca,
            ["minimo"] = ConMinimo, ["insignia"] = InsigniaNueva, ["capitulo"] = CapituloAbierto, ["extra"] = ExtraAbierta,
            ["vehiculo"] = VehiculoNuevo, ["postal"] = PostalNueva, ["temporada"] = FinDeTemporada, ["peaje"] = PeajeSiguiente,
            ["final"] = Final, ["abre_terror"] = SeAbrioElTerror, ["abre_futuro"] = SeAbrioElFuturo, ["hoja"] = HojaNueva
        };

        internal static Llegada DeDatos(Dictionary<string, object> o) => new Llegada
        {
            Nivel = Json.Texto(o, "nivel"), Giros = Json.Entero(o, "giros"), Primera = Json.Booleano(o, "primera", false), Premio = Json.Entero(o, "premio"), Energia = Json.Entero(o, "energia", 0),
            MejorMarca = Json.Entero(o, "mejor"), MejoroMarca = Json.Booleano(o, "mejoro", false), ConMinimo = Json.Booleano(o, "minimo", false),
            InsigniaNueva = Json.Booleano(o, "insignia", false), CapituloAbierto = Json.Entero(o, "capitulo", 0), ExtraAbierta = Json.Texto(o, "extra", null),
            VehiculoNuevo = Json.Texto(o, "vehiculo", null), PostalNueva = Json.Texto(o, "postal", null),
            FinDeTemporada = Json.Entero(o, "temporada", Json.Booleano(o, "fin", false) ? 1 : 0), PeajeSiguiente = Json.Entero(o, "peaje", 0), // «fin»: perfiles de la 0.1
            Final = Json.Texto(o, "final", Json.Booleano(o, "fin_terror", false) ? Progreso.PostalCurva : null), // «fin_terror»: hasta la 0.2
            SeAbrioElTerror = Json.Booleano(o, "abre_terror", false), SeAbrioElFuturo = Json.Booleano(o, "abre_futuro", false), HojaNueva = Json.Texto(o, "hoja", null)
        };
    }

    public enum EstadoMensaje
    {
        /// <summary>Todavía no ha sonado: en la lista de Radio sale cerrado.</summary>
        Bloqueado,
        /// <summary>Desbloqueado y sin oír.</summary>
        Nuevo,
        Oido,
        /// <summary>Lo saltó: queda en Radio para oírlo después.</summary>
        Omitido
    }

    /// <summary>
    /// Dueño del perfil. Cada método público es una operación: cambia la memoria y la guarda de una vez; si
    /// no se puede guardar, la memoria vuelve a como estaba y lo dice.
    /// </summary>
    public sealed class Progreso
    {
        /// <summary>Postal que cierra la primera temporada.</summary>
        public const string PostalFinal = "final";
        /// <summary>La que da cada temporada al acabarla, en orden.</summary>
        static readonly string[] PostalDeTemporada = { PostalFinal, "mar", "saca", "nueva" };
        /// <summary>La que cierra la lista de los nombres (T100), la que cierra La curva 32 (T150) y la que cierra Ruta 3013 (F100).</summary>
        public const string PostalCurva = "curva", PostalVuelta = "vuelta", PostalFuturo = "futuro";

        /// <summary>Todas las que se pueden tener, en el orden en que llegan: diez de rutas extra, cuatro de temporada, dos de la curva y la de Ruta 3013.</summary>
        public static readonly IReadOnlyList<string> TodasLasPostales = Enumerable.Range(1, Viajes.Extras).Select(IdExtra).Concat(PostalDeTemporada).Concat(new[] { PostalCurva, PostalVuelta, PostalFuturo }).ToArray();
        const string Victoria = "victoria", Video = "video", TipoKit = "kit", Regalo = "regalo";

        public Perfil Perfil { get; private set; }
        public Economia Economia { get; }
        public Catalogo Catalogo { get; }
        /// <summary>De dónde salió el perfil al abrir. Si es Respaldo o Perdido conviene contárselo a la persona.</summary>
        public Origen Origen { get; private set; }
        /// <summary>Algo del perfil cambió y ya está guardado.</summary>
        public event Action Cambio;
        /// <summary>No se pudo guardar (disco lleno, por ejemplo). La partida sigue; avisar una vez.</summary>
        public event Action<Exception> FalloAlGuardar;

        readonly ArchivoAtomico archivo;
        readonly IReloj reloj;
        readonly Func<string> nuevoId;
        /// <summary>Sube cada vez que el perfil entero se cambia por otro (copia de la cuenta o borrado). Lo que se abrió con el anterior ya no debe escribir.</summary>
        public int Vida { get; private set; }
        string seguro; // el perfil tal como estaba en el último punto al que se puede volver
        bool operando;

        public Progreso(ArchivoAtomico archivo, Economia economia, Catalogo catalogo, IReloj reloj = null, Func<string> nuevoId = null)
        {
            this.archivo = archivo ?? throw new ArgumentNullException(nameof(archivo));
            Economia = economia ?? throw new ArgumentNullException(nameof(economia));
            Catalogo = catalogo ?? throw new ArgumentNullException(nameof(catalogo));
            this.reloj = reloj ?? new RelojDelSistema();
            this.nuevoId = nuevoId ?? (() => Guid.NewGuid().ToString("N").Substring(0, 12));
            Abrir();
        }

        /// <summary>El archivo del perfil, con su formato.</summary>
        public static ArchivoAtomico Archivo(string ruta, IDisco disco = null) => new ArchivoAtomico(ruta, Perfil.Formato, disco);

        void Abrir()
        {
            Dictionary<string, object> datos = archivo.Abrir(out int formato);
            Origen = archivo.Origen;
            if (datos != null)
                try
                {
                    Perfil = Perfil.DeDatos(datos);
                    seguro = archivo.Cuerpo;
                    if (Origen != Origen.Principal || formato < Perfil.Formato) Operar(() =>
                    {
                        AlDia();
                        return true;
                    }, fechar: false); // deja el principal en su sitio y al día
                    return;
                }
                catch (FormatException)
                {
                    Origen = Origen.Perdido;
                }
            Estrenar();
        }

        /// <summary>Perfil nuevo con su kit. Vale en memoria aunque el disco falle: se guardará con el próximo cambio.</summary>
        /// <param name="borrado">El anterior lo eliminó la persona. Si no, sigue vivo en su cuenta.</param>
        void Estrenar(Perfil viejo = null, bool borrado = true, string dueno = null)
        {
            DateTime ahora = reloj.Ahora;
            Perfil = new Perfil { Id = nuevoId(), Creado = ahora, Cambiado = ahora, Saldo = Economia.Inicio, Energia = Economia.TopeDeEnergia, EnergiaDesde = ahora, Dueno = dueno };
            // El kit entra con su clave: ni otra apertura ni vincular una cuenta lo entregan dos veces.
            Perfil.premios.Add(Perfil.Clave(Perfil.Id, "inicio", TipoKit));
            for (int i = 0; i < 3; i++) Perfil.ayudas[i] = Economia.Kit[i];
            Perfil.vehiculos.Add(Vehiculo.Ruta13);
            Perfil.seleccionado[0] = IdHistoria(1);
            if (viejo != null) Perfil.Reemplaza(viejo, borrado);
            for (int i = 0; i < Perfil.llego.Length; i++) Perfil.llego[i] = ahora;
            seguro = Json.Escribir(Perfil.ADatos());
            Operar(() => true);
        }

        // ---- La operación ----

        /// <summary>
        /// Ejecuta un cambio y lo guarda entero. Si <paramref name="cambio"/> devuelve falso no se guarda nada;
        /// si falla (o falla el disco) el perfil vuelve a como estaba antes.
        /// </summary>
        /// <param name="fechar">Falso solo para lo que no cambia la partida, como anotar qué copia hay en la cuenta.</param>
        internal bool Operar(Func<bool> cambio, bool duradero = true, bool avisar = true, bool fechar = true)
        {
            if (operando) throw new InvalidOperationException("una operación del perfil dentro de otra");
            operando = true;
            bool hecho = false;
            try
            {
                if (!cambio()) return false;
                if (fechar) Fechar();
                hecho = archivo.Guardar(Perfil.ADatos(), duradero);
                if (hecho) seguro = archivo.Cuerpo;
            }
            finally
            {
                if (!hecho) Perfil = Perfil.DeDatos(Json.LeerObjeto(seguro));
                operando = false;
            }
            if (!hecho) FalloAlGuardar?.Invoke(archivo.UltimoFallo);
            else if (avisar) Cambio?.Invoke();
            return hecho;
        }

        /// <summary>Dos cambios seguidos en el mismo milisegundo no pueden quedar con la misma fecha: es parte del sello de la copia.</summary>
        void Fechar()
        {
            DateTime ahora = reloj.Ahora, antes = Perfil.Cambiado;
            Perfil.Cambiado = ahora <= antes && antes - ahora < TimeSpan.FromSeconds(1) || Perfil.Fecha(ahora) == Perfil.Fecha(antes) ? antes.AddMilliseconds(1) : ahora;
        }

        // ---- Los viajes ----

        public static string IdHistoria(int numero) => Viajes.Id(Viaje.Historia, numero);
        public static string IdTerror(int numero) => Viajes.Id(Viaje.Curva32, numero);
        public static string IdFuturo(int numero) => Viajes.Id(Viaje.Futuro, numero);
        public static string IdExtra(int capitulo) => "X" + capitulo.ToString("00", CultureInfo.InvariantCulture);

        /// <summary>Arma el tablero la primera vez que se pide. Null si no existe.</summary>
        public Nivel BuscarNivel(string id) => id == null ? null : Catalogo.Buscar(id);
        public bool Ganado(string id) => id != null && Perfil.marcas.ContainsKey(id);

        /// <summary>Giros = 0 si no hay marca en el tablero de ahora: porque no se ha ganado o porque se ganó en otro.</summary>
        public Marca MarcaDe(string id)
        {
            if (id == null || !Perfil.marcas.TryGetValue(id, out Marca m)) return default;
            return m.Giros > 0 && m.Tablero == Huella(id) ? m : new Marca(0, m.Victorias, null);
        }

        /// <summary>Se ha ganado alguna vez con el mínimo de giros del tablero de ahora.</summary>
        public bool Insignia(string id)
        {
            int giros = MarcaDe(id).Giros;
            return giros > 0 && giros <= BuscarNivel(id).Minimo;
        }

        readonly Dictionary<string, string> huellas = new Dictionary<string, string>();

        /// <summary>Distingue el tablero de otro que lleve el mismo número en otra versión del juego.</summary>
        string Huella(string id)
        {
            if (huellas.TryGetValue(id, out string h)) return h;
            Nivel n = BuscarNivel(id);
            if (n == null) return huellas[id] = "";
            uint s = 2166136261;
            void Sumar(int x) => s = unchecked((s ^ (uint)x) * 16777619);
            foreach (int x in new[] { n.Ancho, n.Alto, n.Salida, n.Meta, n.Minimo, n.Limite }) Sumar(x);
            for (int c = 0; c < n.Celdas; c++) Sumar((int)n.Clases[c] << 4 | n.Mascaras[c]);
            foreach (int p in n.Paradas) Sumar(p);
            foreach (IReadOnlyList<int> cadena in n.Cadenas)
                foreach (int c in cadena) Sumar(c);
            foreach ((int a, int b) in n.Agujeros) Sumar(a * 997 + b);
            return huellas[id] = s.ToString("x8", CultureInfo.InvariantCulture);
        }

        /// <summary>1 siempre; las demás, con su caseta abierta (pagando, o gratis con <see cref="AbrirGratis"/>).</summary>
        public bool TieneTemporada(int temporada) => temporada == 1 || Perfil.temporadas.Contains(temporada);

        /// <summary>Levanta la talanquera de una temporada que no se cobra. Falso si se cobra o si no se pudo guardar.</summary>
        public bool AbrirGratis(int temporada)
        {
            if (TieneTemporada(temporada)) return true;
            return Economia.EsGratis(temporada) && Operar(() =>
            {
                Perfil.temporadas.Add(temporada);
                return true;
            });
        }

        /// <summary>El viaje ya se puede empezar. La historia, siempre.</summary>
        public bool Empezado(Viaje v) => Viajes.SeAbreEn(v) == 0 || Ganado(IdHistoria(Viajes.SeAbreEn(v)));
        public bool TerrorAbierto => Empezado(Viaje.Curva32);
        public bool FuturoAbierto => Empezado(Viaje.Futuro);

        public bool Abierto(string id) => PorQueCerrado(id).Abierto;

        /// <summary>
        /// Los tres viajes van en orden; cada temporada pide además su caseta, y cada ruta extra se abre al
        /// completar el último nivel de su capítulo. No arma ningún tablero.
        /// </summary>
        public Cierre PorQueCerrado(string id)
        {
            if (!Catalogo.Existe(id)) return new Cierre(MotivoCierre.NoExiste);
            int numero = int.Parse(id.Substring(1), CultureInfo.InvariantCulture);
            string anterior;
            Viaje viaje = Viajes.De(id);
            if (viaje != Viaje.Historia)
            {
                if (!Empezado(viaje)) return new Cierre(viaje == Viaje.Curva32 ? MotivoCierre.TerrorCerrado : MotivoCierre.FuturoCerrado, IdHistoria(Viajes.SeAbreEn(viaje)));
                anterior = numero > 1 ? Viajes.Id(viaje, numero - 1) : null;
                return anterior == null || Ganado(anterior) ? default : new Cierre(MotivoCierre.FaltaAnterior, anterior);
            }
            if (id[0] == 'X')
            {
                anterior = IdHistoria(Viajes.Rango(Viaje.Historia, numero).hasta);
                return Ganado(anterior) ? default : new Cierre(MotivoCierre.FaltaAnterior, anterior);
            }
            if (numero == 1) return default;
            Temporada t = Viajes.TemporadaDe(numero);
            int debe = TieneTemporada(t.Numero) ? 0 : t.Numero;
            if (debe > 0 && Ganado(IdHistoria(t.Desde - 1))) return new Cierre(MotivoCierre.Peaje, null, debe); // el viaje ya está en la caseta
            anterior = IdHistoria(numero - 1);
            return Ganado(anterior) ? default : new Cierre(MotivoCierre.FaltaAnterior, anterior, debe);
        }

        /// <summary>
        /// Próximo nivel de historia sin ganar, o null si ya se ganaron los mil. Puede estar detrás de un peaje: mirar
        /// <see cref="PorQueCerrado"/> antes de ofrecer «Jugar».
        /// </summary>
        public string ProximoPendiente => Proximo(Viaje.Historia);
        /// <summary>Próximo nivel de La curva 32 sin ganar, o null si ya se terminó. «T001» también mientras esté cerrada.</summary>
        public string ProximoTerror => Proximo(Viaje.Curva32);
        /// <summary>Lo mismo en Ruta 3013.</summary>
        public string ProximoFuturo => Proximo(Viaje.Futuro);

        public string Proximo(Viaje v)
        {
            Contar();
            return frontera[(int)v] > Viajes.Niveles(v) ? null : Viajes.Id(v, frontera[(int)v]);
        }

        /// <summary>Niveles ganados de ese viaje (sin las rutas extra).</summary>
        public int Superados(Viaje v)
        {
            Contar();
            return superados[(int)v];
        }

        // Se recorre una vez y se guarda: un nivel ganado no deja de estarlo mientras el perfil sea el mismo objeto.
        Perfil contado;
        int marcasContadas;
        readonly int[] frontera = new int[Viajes.Todos.Count], superados = new int[Viajes.Todos.Count];

        void Contar()
        {
            if (contado == Perfil && marcasContadas == Perfil.marcas.Count) return;
            if (contado != Perfil)
                for (int v = 0; v < frontera.Length; v++) frontera[v] = 1;
            contado = Perfil;
            marcasContadas = Perfil.marcas.Count;
            Array.Clear(superados, 0, superados.Length);
            foreach (string id in Perfil.marcas.Keys)
                if (id[0] != 'X') superados[(int)Viajes.De(id)]++;
            for (int v = 0; v < frontera.Length; v++)
                while (frontera[v] <= Viajes.Niveles((Viaje)v) && Ganado(Viajes.Id((Viaje)v, frontera[v]))) frontera[v]++;
        }

        public bool CapituloAbierto(Viaje v, int capitulo) => Abierto(Viajes.Id(v, Viajes.Rango(v, capitulo).desde));

        /// <summary>Niveles ganados del capítulo (sin la ruta extra). El total es <see cref="NivelesDe"/>.</summary>
        public int Superados(Viaje v, int capitulo) => Contar(v, capitulo, Ganado);
        /// <summary>Rutas perfectas del capítulo. Arma los tableros que se hayan ganado: no llamar en cada cuadro.</summary>
        public int Insignias(Viaje v, int capitulo) => Contar(v, capitulo, Insignia);

        public static int NivelesDe(Viaje v, int capitulo)
        {
            (int desde, int hasta) = Viajes.Rango(v, capitulo);
            return hasta - desde + 1;
        }

        static int Contar(Viaje v, int capitulo, Func<string, bool> si)
        {
            int cuantos = 0;
            (int desde, int hasta) = Viajes.Rango(v, capitulo);
            for (int i = desde; i <= hasta; i++)
                if (si(Viajes.Id(v, i))) cuantos++;
            return cuantos;
        }

        /// <summary>Las que ya se tienen, de <see cref="TodasLasPostales"/>.</summary>
        public IReadOnlyList<string> Postales => Perfil.postales;

        /// <summary>
        /// Recuerda (y guarda) el nivel elegido y dónde quedó el mapa de su viaje. Se leen con
        /// <see cref="Servicios.Perfil.Seleccionado"/> y <see cref="Servicios.Perfil.PosicionMapa"/>.
        /// </summary>
        public bool Seleccionar(string nivel, double posicionMapa)
        {
            if (!Catalogo.Existe(nivel)) return false;
            int v = (int)Viajes.De(nivel);
            if (Perfil.seleccionado[v] == nivel && Math.Abs(Perfil.mapa[v] - posicionMapa) < 1e-4) return false;
            return Operar(() =>
            {
                Perfil.seleccionado[v] = nivel;
                Perfil.mapa[v] = posicionMapa;
                return true;
            }, false, false);
        }

        // ---- Llegada y premios ----

        /// <summary>
        /// Guarda la victoria, el premio y todo lo que abre en una sola operación. El premio de historia se
        /// entrega una vez por perfil y nivel; repetir solo puede mejorar la marca.
        /// </summary>
        public Llegada RegistrarVictoria(Nivel nivel, int giros)
        {
            if (nivel == null || BuscarNivel(nivel.Id) == null) throw new ArgumentException("ese nivel no es del juego");
            if (giros < 1) throw new ArgumentOutOfRangeException(nameof(giros));
            Marca antes = MarcaDe(nivel.Id);
            bool primera = !Ganado(nivel.Id);
            var l = new Llegada
            {
                Nivel = nivel.Id,
                Giros = giros,
                Primera = primera,
                MejorMarca = antes.Giros > 0 ? Math.Min(antes.Giros, giros) : giros,
                MejoroMarca = antes.Giros > 0 && giros < antes.Giros,
                ConMinimo = giros <= nivel.Minimo,
                InsigniaNueva = giros <= nivel.Minimo && !Insignia(nivel.Id)
            };
            l.Guardada = Operar(() =>
            {
                Perfil.marcas[nivel.Id] = new Marca(l.MejorMarca, antes.Victorias + 1, Huella(nivel.Id));
                if (!nivel.EsExtra && Perfil.premios.Add(Perfil.Clave(Perfil.Id, nivel.Id, Victoria)))
                {
                    l.Premio = Economia.PremioDe(nivel.Viaje);
                    Perfil.Saldo += l.Premio;
                }
                AlDia();
                l.Energia = Economia.EnergiaPorGanar;
                Perfil.Energia += l.Energia; // lo que costó empezar vuelve, aunque el tanque esté lleno
                if (primera && !nivel.EsExtra) Perfil.llego[(int)nivel.Viaje] = reloj.Ahora;
                if (primera && nivel.EsExtra) l.PostalNueva = Postal(nivel.Id);
                else if (primera && nivel.Viaje == Viaje.Historia) AbrirDeHistoria(nivel.Numero, l);
                else if (primera) AbrirDe(nivel.Viaje, nivel.Numero, l);
                foreach (Dictionary<string, int> x in new[] { Perfil.deshechos, Perfil.pistasUsadas, Perfil.repetidos }) x.Remove(nivel.Id);
                QuitarIntento(nivel.Id);
                Perfil.llegada = l.ADatos();
                return true;
            });
            return l;
        }

        void AbrirDeHistoria(int numero, Llegada l)
        {
            int capitulo = Viajes.CapituloDe(l.Nivel);
            Temporada t = Viajes.TemporadaDe(numero);
            if (numero == t.Hasta)
            {
                l.FinDeTemporada = t.Numero;
                l.PostalNueva = Postal(PostalDeTemporada[t.Numero - 1]);
                if (numero < Viajes.NivelesHistoria && !TieneTemporada(t.Numero + 1)) l.PeajeSiguiente = t.Numero + 1;
            }
            if (numero == Viajes.Rango(Viaje.Historia, capitulo).hasta)
            {
                if (capitulo <= Viajes.Extras) l.ExtraAbierta = IdExtra(capitulo);
                if (numero < Viajes.NivelesHistoria && l.PeajeSiguiente == 0) l.CapituloAbierto = capitulo + 1;
            }
            l.SeAbrioElTerror = numero == Viajes.TerrorSeAbreEn;
            l.SeAbrioElFuturo = numero == Viajes.FuturoSeAbreEn;
            Regalar(FormaDeObtener.Nivel, numero, l);
        }

        /// <summary>La curva 32 y Ruta 3013: cada nivel deja una página que leer y cada final, una postal.</summary>
        void AbrirDe(Viaje v, int numero, Llegada l)
        {
            int capitulo = Viajes.CapituloDe(l.Nivel);
            bool ultimo = numero == Viajes.Niveles(v);
            l.Final = v == Viaje.Futuro ? ultimo ? PostalFuturo : null : ultimo ? PostalVuelta : numero == Viajes.FinDeLosNombres ? PostalCurva : null;
            if (l.Final != null) l.PostalNueva = Postal(l.Final);
            if (!ultimo && numero == Viajes.Rango(v, capitulo).hasta) l.CapituloAbierto = capitulo + 1;
            l.HojaNueva = l.Nivel;
            if (!Perfil.mensajes.ContainsKey(ClaveDeHoja(l.Nivel))) Perfil.mensajes[ClaveDeHoja(l.Nivel)] = EstadoMensaje.Nuevo;
            Regalar(v == Viaje.Curva32 ? FormaDeObtener.Terror : FormaDeObtener.Futuro, numero, l);
        }

        internal static string ClaveDeHoja(string nivel) => "hoja." + nivel;

        void Regalar(FormaDeObtener forma, int numero, Llegada l)
        {
            foreach (Vehiculo v in Economia.Vehiculos)
                if (v.Forma == forma && v.Nivel == numero && !Perfil.vehiculos.Contains(v.Id))
                {
                    Perfil.vehiculos.Add(v.Id);
                    l.VehiculoNuevo = v.Id;
                }
        }

        string Postal(string id)
        {
            if (Perfil.postales.Contains(id)) return null;
            Perfil.postales.Add(id);
            return id;
        }

        /// <summary>Llegada que no se alcanzó a cerrar (la app se cortó en la animación), o null. El premio ya está dado.</summary>
        public Llegada LlegadaPendiente => Perfil.llegada == null ? null : Llegada.DeDatos(Perfil.llegada);

        /// <summary>Llamar al salir de la pantalla de llegada.</summary>
        public void CerrarLlegada()
        {
            if (Perfil.llegada != null)
                Operar(() =>
                {
                    Perfil.llegada = null;
                    return true;
                }, false, false);
        }

        // ---- Energía ----
        // Empezar un nivel cuesta; llegar lo devuelve. Se carga sola con el reloj hasta el tope; los videos y las llegadas pueden pasarlo.

        /// <summary>Compró ese paquete (<see cref="Producto.Mejoras"/> o <see cref="Producto.VideosLibres"/>).</summary>
        public bool TienePaquete(string paquete) => Perfil.paquetes.Contains(paquete);

        /// <summary>Hasta dónde se carga sola.</summary>
        public int TopeDeEnergia => TienePaquete(Producto.Mejoras) ? Economia.TopeConMejoras : Economia.TopeDeEnergia;
        /// <summary>La de ahora mismo, con lo que se ha cargado sola.</summary>
        public int Energia => EnergiaEn(reloj.Ahora, out _);
        /// <summary>Lo que falta para el próximo punto, o cero si no se está cargando.</summary>
        public TimeSpan ProximoPunto
        {
            get
            {
                DateTime ahora = reloj.Ahora;
                return EnergiaEn(ahora, out DateTime desde) >= TopeDeEnergia ? TimeSpan.Zero : desde + Economia.CadaPunto - ahora;
            }
        }

        int EnergiaEn(DateTime ahora, out DateTime desde)
        {
            int hay = Perfil.Energia, tope = TopeDeEnergia;
            desde = Perfil.EnergiaDesde;
            if (hay == Perfil.SinEnergiaTodavia) hay = tope;
            if (hay >= tope || desde > ahora) // con el reloj del teléfono atrasado se vuelve a contar desde ahora
            {
                desde = ahora;
                return hay;
            }
            long puntos = (ahora - desde).Ticks / Economia.CadaPunto.Ticks;
            if (puntos >= tope - hay)
            {
                desde = ahora;
                return tope;
            }
            desde = desde.AddTicks(puntos * Economia.CadaPunto.Ticks);
            return hay + (int)puntos;
        }

        /// <summary>Apunta lo que se cargó sola. Va antes de sumar o gastar, dentro de la misma operación.</summary>
        void AlDia()
        {
            Perfil.Energia = EnergiaEn(reloj.Ahora, out DateTime desde);
            Perfil.EnergiaDesde = desde;
        }

        /// <summary>Si alguien adelantó el reloj y lo devolvió, la carga no se queda esperando a esa fecha. Se llama al volver a la app.</summary>
        public void PonerEnHora()
        {
            if (Perfil.EnergiaDesde > reloj.Ahora) Operar(() =>
            {
                AlDia();
                return true;
            }, false);
        }

        /// <summary>Hay con qué empezar un nivel.</summary>
        public bool AlcanzaLaEnergia => Energia >= Economia.EnergiaPorJuego;
        /// <summary>Se puede entrar: hay energía o el nivel ya estaba empezado (y pagado).</summary>
        public bool SePuedeEntrar(string nivel) => AlcanzaLaEnergia || HayIntento(nivel);

        /// <summary>Energía por monedas, las veces que se quiera. Como los videos, puede pasar el tope.</summary>
        public ResultadoCompraMonedas ComprarEnergia()
        {
            if (Perfil.Saldo < Economia.CosteDeEnergia) return ResultadoCompraMonedas.SinSaldo;
            return Operar(() =>
            {
                AlDia();
                Perfil.Saldo -= Economia.CosteDeEnergia;
                Perfil.Energia += Economia.EnergiaPorMonedas;
                return true;
            }) ? ResultadoCompraMonedas.Comprado : ResultadoCompraMonedas.NoGuardado;
        }

        /// <summary>Giros de más que dan los paquetes en cada nivel.</summary>
        public int BonoDeGiros
        {
            get
            {
                int suma = 0;
                foreach (string x in Perfil.paquetes) suma += Economia.GirosDe(x);
                return suma;
            }
        }

        /// <summary>Veces que todavía se puede volver a empezar ese nivel sin gastar energía (con el paquete de mejoras).</summary>
        public int RepetirGratis(string nivel)
        {
            if (nivel == null || !TienePaquete(Producto.Mejoras)) return 0;
            Perfil.repetidos.TryGetValue(nivel, out int usadas);
            return Math.Max(0, Economia.RepetirDeMejoras - usadas);
        }

        /// <summary>
        /// Cobra la energía de un intento nuevo y lo deja guardado en la misma operación: salir y volver a entrar no cobra otra vez.
        /// </summary>
        /// <param name="deNuevo">Vuelve a empezar un nivel que ya estaba empezado: primero van las gratis del paquete.</param>
        internal CobroDeEnergia Empezar(Intento i, bool deNuevo)
        {
            bool gratis = deNuevo && RepetirGratis(i.Nivel.Id) > 0;
            if (!gratis && !AlcanzaLaEnergia) return CobroDeEnergia.SinEnergia;
            return Operar(() =>
            {
                AlDia();
                if (gratis) Perfil.repetidos[i.Nivel.Id] = Economia.RepetirDeMejoras - RepetirGratis(i.Nivel.Id) + 1;
                else Perfil.Energia -= Economia.EnergiaPorJuego;
                PonerIntento(i);
                return true;
            }, avisar: false) ? gratis ? CobroDeEnergia.Gratis : CobroDeEnergia.Pagada : CobroDeEnergia.NoGuardada;
        }

        // ---- El regalo ----

        /// <summary>El regalo por llevar un rato en la carretera todavía no se ha entregado.</summary>
        public bool RegaloPendiente => !Perfil.premios.Contains(Perfil.Clave(Perfil.Id, "inicio", Regalo));

        /// <summary>Entrega el regalo, una vez por perfil. Devuelve las monedas, o 0 si ya se había dado o no se pudo guardar.</summary>
        public int CobrarRegalo() => RegaloPendiente && Operar(() =>
        {
            Perfil.premios.Add(Perfil.Clave(Perfil.Id, "inicio", Regalo));
            Perfil.Saldo += Economia.MonedasDeRegalo;
            return true;
        }) ? Economia.MonedasDeRegalo : 0;

        // ---- Videos con premio ----

        /// <summary>El día del teléfono: a medianoche vuelven los videos del día.</summary>
        string Hoy => reloj.Ahora.ToLocalTime().ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);

        /// <summary>Cuántos quedan hoy de energía o de monedas (<see cref="Videos.Energia"/>, <see cref="Videos.Monedas"/>).</summary>
        public int VideosQueQuedan(string que)
        {
            bool hoy = Perfil.DiaDeVideos == Hoy;
            return que == Videos.Energia ? Math.Max(0, Economia.VideosDeEnergia - (hoy ? Perfil.VideosDeEnergia : 0))
                : que == Videos.Monedas ? Math.Max(0, Economia.VideosDeMonedas - (hoy ? Perfil.VideosDeMonedas : 0)) : 0;
        }

        /// <summary>Con el paquete de videos los premios se dan sin verlos.</summary>
        public bool VideosLibres => TienePaquete(Producto.VideosLibres);
        /// <summary>Cuántos videos van de los que pide el próximo bus gratis.</summary>
        /// <summary>El bus de monedas que llega con el próximo premio completo, o null si ya están todos.</summary>
        public string BusDeRegalo => Economia.BusDeMonedas(Tiene)?.Id;
        public int VideosParaElBus => Perfil.VideosVistos % Economia.VideosPorBus;

        /// <summary>
        /// Ese premio se puede pedir ahora. En un nivel: da monedas (las rutas extra no), está ganado y su video no se ha cobrado.
        /// Energía y monedas: quedan de los del día.
        /// </summary>
        public bool VideoElegible(string nivel)
        {
            if (nivel == Videos.Energia || nivel == Videos.Monedas) return VideosQueQuedan(nivel) > 0;
            return Catalogo.Existe(nivel) && Perfil.premios.Contains(Perfil.Clave(Perfil.Id, nivel, Victoria)) &&
                   !Perfil.premios.Contains(Perfil.Clave(Perfil.Id, nivel, Video));
        }

        /// <summary>Anota el identificador del anuncio antes de mostrarlo, para reconocer su premio aunque llegue tarde.</summary>
        internal bool AnotarVideo(string idAnuncio, string nivel)
        {
            if (string.IsNullOrEmpty(idAnuncio) || !VideoElegible(nivel)) return false;
            return Operar(() =>
            {
                Perfil.videos[idAnuncio] = nivel;
                return true;
            }, true, false);
        }

        internal void OlvidarVideo(string idAnuncio)
        {
            if (Perfil.videos.ContainsKey(idAnuncio)) Operar(() => Perfil.videos.Remove(idAnuncio), false, false);
        }

        /// <summary>Los del día se cuentan al cobrarlos: un video cerrado antes de tiempo no gasta ninguno.</summary>
        void ContarDelDia(string que)
        {
            string hoy = Hoy;
            if (Perfil.DiaDeVideos != hoy)
            {
                Perfil.DiaDeVideos = hoy;
                Perfil.VideosDeEnergia = Perfil.VideosDeMonedas = 0;
            }
            if (que == Videos.Energia) Perfil.VideosDeEnergia++;
            else Perfil.VideosDeMonedas++;
        }

        /// <summary>Lo que suma ese video: en un nivel, lo mismo que su primera victoria.</summary>
        public int PremioDelVideo(string que) => que == Videos.Energia ? Economia.EnergiaPorVideo : que == Videos.Monedas ? Economia.MonedasPorVideo : Economia.PremioDe(Viajes.De(que));

        internal string NivelDelVideo(string idAnuncio) => idAnuncio != null && Perfil.videos.TryGetValue(idAnuncio, out string n) ? n : null;

        /// <summary>Entrega un premio verificado: una sola vez por anuncio (y por nivel), se esté donde se esté. Null si no había nada que dar.</summary>
        internal PremioDeVideo AbonarVideo(string idAnuncio)
        {
            string que = NivelDelVideo(idAnuncio);
            if (que == null) return null;
            PremioDeVideo premio = null;
            bool hecho = Operar(() =>
            {
                Perfil.videos.Remove(idAnuncio);
                bool delDia = que == Videos.Energia || que == Videos.Monedas;
                // Los del día se piden de uno en uno, así que uno que llega tarde se da igual aunque ya no queden.
                if (delDia) ContarDelDia(que);
                else if (!VideoElegible(que) || !Perfil.premios.Add(Perfil.Clave(Perfil.Id, que, Video))) return true;
                premio = new PremioDeVideo { Para = que, Cantidad = PremioDelVideo(que) };
                if (que == Videos.Energia)
                {
                    AlDia();
                    Perfil.Energia += premio.Cantidad;
                }
                else Perfil.Saldo += premio.Cantidad;
                if (++Perfil.VideosVistos % Economia.VideosPorBus != 0) return true;
                Vehiculo bus = Economia.BusDeMonedas(Tiene);
                if (bus == null) Perfil.Saldo += premio.MonedasDeMas = Economia.MonedasSinBus;
                else Perfil.vehiculos.Add(premio.Bus = bus.Id);
                return true;
            });
            return hecho ? premio : null;
        }

        // ---- Ayudas ----

        public int Saldo => Perfil.Saldo;
        // Cada nivel trae sus propias ayudas. Se gastan antes que las guardadas; volver a empezar no las devuelve, ganar sí.

        /// <summary>Las que quedan de las que trae el propio nivel: «deshacer» siempre; con el paquete de mejoras, más y también pistas. Con null, ninguna.</summary>
        public int DelNivel(Ayuda a, string nivel)
        {
            if (nivel == null || a == Ayuda.Extra) return 0;
            (a == Ayuda.Pista ? Perfil.pistasUsadas : Perfil.deshechos).TryGetValue(nivel, out int gastados);
            return Math.Max(0, TraeElNivel(a) - gastados);
        }

        int TraeElNivel(Ayuda a)
        {
            bool mejoras = TienePaquete(Producto.Mejoras);
            return a == Ayuda.Pista ? mejoras ? Economia.PistasDeMejoras : 0 : a == Ayuda.Deshacer ? Economia.DeshacerPorNivel + (mejoras ? Economia.DeshacerDeMejoras : 0) : 0;
        }
        /// <summary>Las guardadas: kit del comienzo y morral. Sirven en cualquier nivel.</summary>
        public int Guardadas(Ayuda a) => Perfil.ayudas[(int)a];
        /// <summary>Todas las que se pueden usar ahora sin pagar: las del nivel y las guardadas.</summary>
        public int Gratis(Ayuda a, string nivel) => DelNivel(a, nivel) + Guardadas(a);
        /// <summary>Lo que costaría ahora mismo en ese nivel: 0 mientras queden gratis. Mostrarlo antes de cobrar.</summary>
        public int Precio(Ayuda a, string nivel) => Gratis(a, nivel) > 0 ? 0 : Economia.Coste(a);
        public bool Alcanza(Ayuda a, string nivel) => Perfil.Saldo >= Precio(a, nivel);

        /// <summary>
        /// Cobra una ayuda: primero las del nivel, después las guardadas y al final monedas. <paramref name="aplicar"/> hace
        /// el efecto dentro de la misma operación y devuelve el intento ya cambiado (o null si al final no se pudo: no cobra).
        /// </summary>
        public ResultadoCobro Cobrar(Ayuda a, string nivel, Func<Intento> aplicar = null)
        {
            if (!Alcanza(a, nivel)) return ResultadoCobro.SinSaldo;
            bool delNivel = DelNivel(a, nivel) > 0, gratis = delNivel || Guardadas(a) > 0, aplicada = true;
            bool hecho = Operar(() =>
            {
                if (aplicar != null)
                {
                    Intento i = aplicar();
                    aplicada = i != null;
                    if (!aplicada) return false;
                    PonerIntento(i);
                }
                if (delNivel) (a == Ayuda.Pista ? Perfil.pistasUsadas : Perfil.deshechos)[nivel] = TraeElNivel(a) - DelNivel(a, nivel) + 1;
                else if (gratis) Perfil.ayudas[(int)a]--;
                else Perfil.Saldo -= Economia.Coste(a);
                return true;
            });
            return !aplicada ? ResultadoCobro.NoAplica : !hecho ? ResultadoCobro.NoGuardado : gratis ? ResultadoCobro.Gratis : ResultadoCobro.Pagada;
        }

        // ---- Partidas a medias ----

        /// <summary>Se llama después de cada toque aceptado. No espera al disco: si la app se cierra el dato ya está a salvo.</summary>
        public bool GuardarIntento(Intento i) => Operar(() =>
        {
            PonerIntento(i);
            return true;
        }, false, false);

        /// <summary>El intento a medias de ese nivel, o null si no hay, está dañado o es de otro tablero.</summary>
        public Intento RecuperarIntento(Nivel n)
        {
            if (n == null) return null;
            foreach (KeyValuePair<string, string> x in Perfil.intentos)
                if (x.Key == n.Id)
                {
                    Intento i = Intento.Cargar(n, x.Value);
                    return i != null && !i.Ganado ? i : null;
                }
            return null;
        }

        /// <summary>Hay una partida a medias de ese nivel y sirve en el tablero de ahora.</summary>
        public bool HayIntento(string nivel) => Perfil.intentos.Exists(x => x.Key == nivel) && RecuperarIntento(BuscarNivel(nivel)) != null;

        public void OlvidarIntento(string nivel)
        {
            if (Perfil.intentos.Exists(x => x.Key == nivel)) Operar(() => QuitarIntento(nivel), false, false);
        }

        void PonerIntento(Intento i)
        {
            QuitarIntento(i.Nivel.Id);
            Perfil.intentos.Add(new KeyValuePair<string, string>(i.Nivel.Id, i.Guardar()));
            while (Perfil.intentos.Count > Perfil.IntentosGuardados) Perfil.intentos.RemoveAt(0);
        }

        bool QuitarIntento(string nivel) => Perfil.intentos.RemoveAll(x => x.Key == nivel) > 0;

        // ---- Garaje ----

        public bool Tiene(string vehiculo) => Perfil.vehiculos.Contains(vehiculo);
        public string Equipado => Perfil.Equipado;

        public ResultadoCompraMonedas Comprar(string vehiculo)
        {
            Vehiculo v = Economia.BuscarVehiculo(vehiculo);
            if (v == null || v.Forma != FormaDeObtener.Monedas) return ResultadoCompraMonedas.NoSeVendeConMonedas;
            if (Tiene(vehiculo)) return ResultadoCompraMonedas.YaEsTuyo;
            if (Perfil.Saldo < v.Monedas) return ResultadoCompraMonedas.SinSaldo;
            return Operar(() =>
            {
                Perfil.Saldo -= v.Monedas;
                Perfil.vehiculos.Add(v.Id);
                return true;
            }) ? ResultadoCompraMonedas.Comprado : ResultadoCompraMonedas.NoGuardado;
        }

        public bool Equipar(string vehiculo)
        {
            if (!Tiene(vehiculo)) return false;
            if (Perfil.Equipado == vehiculo) return true;
            return Operar(() =>
            {
                Perfil.Equipado = vehiculo;
                return true;
            });
        }

        // ---- Ranking ----

        /// <summary>Lo que costaría ahora cambiar el nombre: ponerlo y el primer cambio son gratis.</summary>
        public int CosteDelNombre => Perfil.Nombre == null || Perfil.CambiosDeNombre == 0 ? 0 : Economia.CambioDeNombre;

        /// <summary>
        /// Pone o cambia el nombre y cobra lo que valga, todo en la misma operación. No cobra si es el que ya tenía.
        /// Falso si no alcanzan las monedas o si no se pudo guardar.
        /// </summary>
        internal bool PonerNombre(string nombre)
        {
            if (Perfil.Nombre == nombre) return true;
            int coste = CosteDelNombre;
            return Perfil.Saldo >= coste && Operar(() =>
            {
                if (Perfil.Nombre != null) Perfil.CambiosDeNombre++;
                Perfil.Nombre = nombre;
                Perfil.Saldo -= coste;
                return true;
            });
        }

        internal void AnotarEnvio(Viaje v, string firma) => Operar(() =>
        {
            Perfil.enviado[(int)v] = firma;
            return true;
        }, false, false, false);

        internal bool OlvidarBorrado(string jugador) => Operar(() => Perfil.porBorrar.Remove(jugador), false, false, false);

        // ---- Radio ----

        public EstadoMensaje EstadoDelMensaje(string id) => Perfil.mensajes.TryGetValue(id, out EstadoMensaje e) ? e : EstadoMensaje.Bloqueado;

        /// <summary>Un mensaje oído no vuelve a ser nuevo ni omitido.</summary>
        internal void PonerMensaje(string id, EstadoMensaje estado)
        {
            EstadoMensaje antes = EstadoDelMensaje(id);
            if (antes == estado || antes == EstadoMensaje.Oido || estado == EstadoMensaje.Bloqueado || estado == EstadoMensaje.Nuevo && antes != EstadoMensaje.Bloqueado) return;
            Operar(() =>
            {
                Perfil.mensajes[id] = estado;
                return true;
            }, false);
        }

        // ---- Transacciones de la tienda ----

        public IEnumerable<Transaccion> Transacciones => Perfil.transacciones.Values;
        public Transaccion BuscarTransaccion(string id) => id != null && Perfil.transacciones.TryGetValue(id, out Transaccion t) ? t : null;

        /// <summary>Anota un pago sin confirmar. No entrega nada.</summary>
        internal bool AnotarPendiente(string id, Producto p)
        {
            if (BuscarTransaccion(id) != null) return false;
            return Operar(() =>
            {
                Perfil.transacciones[id] = new Transaccion { Id = id, Producto = p.Id, Estado = EstadoTransaccion.Pendiente, Fecha = reloj.Ahora };
                return true;
            });
        }

        internal bool AnularPendiente(string id)
        {
            Transaccion t = BuscarTransaccion(id);
            if (t == null || t.Estado != EstadoTransaccion.Pendiente) return false;
            return Operar(() =>
            {
                Perfil.transacciones[id].Estado = EstadoTransaccion.Anulada;
                return true;
            });
        }

        /// <summary>Esa compra ya se entregó en este teléfono a un viaje anterior.</summary>
        internal bool YaCobrada(string id) => id != null && Perfil.cobradas.Contains(id);

        internal enum Entrega { Entregada, YaEstaba, NoGuardada }
        internal DateTime Ahora => reloj.Ahora;

        /// <summary>Entrega una compra confirmada, una sola vez por transacción. Restaurar nunca vuelve a dar monedas.</summary>
        internal Entrega Entregar(string id, Producto p, bool restaurada)
        {
            Transaccion t = BuscarTransaccion(id);
            if (t != null && (t.Estado == EstadoTransaccion.Entregada || t.Estado == EstadoTransaccion.Reembolsada)) return Entrega.YaEstaba;
            if (YaCobrada(id))
            {
                if (p.Consumible) return Entrega.YaEstaba; // esas monedas ya se dieron en el viaje que había antes aquí
                restaurada = true; // el bus o el paquete sí vuelve, sin sus monedas
            }
            if (restaurada && p.Consumible) return Entrega.YaEstaba;
            return Operar(() =>
            {
                Abonar(new Transaccion { Id = id, Producto = p.Id, Fecha = reloj.Ahora, Monedas = restaurada ? 0 : p.Monedas }, p);
                if (p.Paquete == Producto.Mejoras && !restaurada)
                {
                    AlDia();
                    Perfil.Energia = Math.Max(Perfil.Energia, TopeDeEnergia); // el tanque queda lleno hasta el tope nuevo
                }
                // Un pago en trámite del mismo producto que llegó pagado con otro número (Apple lo numera al aprobarlo) ya está resuelto.
                foreach (Transaccion otra in Perfil.transacciones.Values)
                    if (otra.Id != id && otra.Producto == p.Id && otra.Estado == EstadoTransaccion.Pendiente) otra.Estado = EstadoTransaccion.Anulada;
                return true;
            }) ? Entrega.Entregada : Entrega.NoGuardada;
        }

        /// <summary>Las monedas que da van en <see cref="Transaccion.Monedas"/>: una compra para siempre las trae solo la primera vez.</summary>
        void Abonar(Transaccion t, Producto p)
        {
            t.Estado = EstadoTransaccion.Entregada;
            Perfil.transacciones[t.Id] = t;
            Perfil.Saldo += t.Monedas;
            if (p.Paquete != null && !Perfil.paquetes.Contains(p.Paquete))
            {
                AlDia(); // lo que se cargó hasta aquí se cuenta con el tope de antes
                Perfil.paquetes.Add(p.Paquete);
            }
            for (int i = 0; i < 3; i++) Perfil.ayudas[i] += p.Ayudas[i];
            foreach (string v in p.Vehiculos)
                if (!Perfil.vehiculos.Contains(v)) Perfil.vehiculos.Add(v);
            if (p.Temporada > 0 && !Perfil.temporadas.Contains(p.Temporada)) Perfil.temporadas.Add(p.Temporada);
        }

        /// <summary>Ya se tiene todo lo que da esa compra permanente. Con las que se pueden repetir, siempre falso.</summary>
        public bool YaEsMio(Producto p)
        {
            if (p.Consumible) return false;
            if (p.Paquete != null) return TienePaquete(p.Paquete);
            if (p.Temporada > 0) return TieneTemporada(p.Temporada);
            foreach (string v in p.Vehiculos)
                if (!Tiene(v)) return false;
            return true;
        }

        /// <summary>
        /// La tienda devolvió el dinero. Se retiran las monedas o las ayudas que queden (nunca por debajo de cero), el
        /// vehículo o la temporada, salvo que otra compra vigente también lo incluya. Los niveles ganados siguen ganados.
        /// </summary>
        internal bool Reembolsar(string id)
        {
            Transaccion t = BuscarTransaccion(id);
            if (t == null || t.Estado == EstadoTransaccion.Reembolsada || t.Estado == EstadoTransaccion.Anulada) return false;
            return Operar(() =>
            {
                Transaccion r = Perfil.transacciones[id];
                bool entregada = r.Estado == EstadoTransaccion.Entregada;
                r.Estado = EstadoTransaccion.Reembolsada;
                if (!entregada) return true;
                Perfil.Saldo = Math.Max(0, Perfil.Saldo - r.Monedas);
                Producto p = Economia.BuscarProducto(r.Producto);
                if (p == null) return true;
                for (int i = 0; i < 3; i++) Perfil.ayudas[i] = Math.Max(0, Perfil.ayudas[i] - p.Ayudas[i]);
                if (p.Paquete != null && !PagadoPorOtra(q => q.Paquete == p.Paquete))
                {
                    AlDia();
                    Perfil.paquetes.Remove(p.Paquete);
                    if (Perfil.Energia >= TopeDeEnergia) Perfil.EnergiaDesde = reloj.Ahora;
                }
                if (p.Temporada > 0 && !PagadoPorOtra(q => q.Temporada == p.Temporada)) Perfil.temporadas.Remove(p.Temporada);
                foreach (string v in p.Vehiculos)
                {
                    if (PagadoPorOtra(q => Contiene(q.Vehiculos, v))) continue;
                    Perfil.vehiculos.Remove(v);
                    if (Perfil.Equipado == v) Perfil.Equipado = Vehiculo.Ruta13;
                }
                return true;
            });
        }

        bool PagadoPorOtra(Func<Producto, bool> loIncluye)
        {
            foreach (Transaccion t in Perfil.transacciones.Values)
            {
                Producto p = t.Estado == EstadoTransaccion.Entregada ? Economia.BuscarProducto(t.Producto) : null;
                if (p != null && loIncluye(p)) return true;
            }
            return false;
        }

        static bool Contiene(IReadOnlyList<string> lista, string x)
        {
            foreach (string y in lista)
                if (y == x) return true;
            return false;
        }

        // ---- Copias para la cuenta ----

        /// <summary>De qué cuenta es el viaje de este teléfono, o null si es de un invitado.</summary>
        public string Dueno => Perfil.Dueno;
        /// <summary>El viaje pasa a ser de esa cuenta. Desde aquí solo se sube a ella.</summary>
        internal bool PonerDueno(string jugador) => Perfil.Dueno == jugador || Operar(() =>
        {
            Perfil.Dueno = jugador;
            return true;
        }, fechar: false);
        /// <summary>No ha ganado ni comprado nada: cambiarlo por otro no pierde nada.</summary>
        internal bool SinEstrenar => Perfil.marcas.Count == 0 && Perfil.transacciones.Count == 0;
        /// <summary>Nada cambió desde la última copia que se subió o se bajó: en este teléfono no hay nada que no esté en la cuenta.</summary>
        internal bool TodoGuardado => Perfil.CopiaConocida != null && Perfil.CopiaConocida == Perfil.Sello;

        /// <summary>El perfil entero como texto, para subirlo.</summary>
        public string Exportar() => Json.Escribir(Perfil.ADatos());

        /// <summary>La cuenta tiene esa copia y este teléfono lo sabe: la próxima vez no es un conflicto.</summary>
        internal bool ConocerCopia(string sello) => Perfil.CopiaConocida == sello && Perfil.CopiaEnCamino == null || Operar(() =>
        {
            Conocer(sello);
            return true;
        }, false, false, false);

        void Conocer(string sello)
        {
            Perfil.CopiaConocida = sello;
            Perfil.CopiaEnCamino = null;
        }

        internal bool AnunciarCopia(string sello) => Operar(() =>
        {
            Perfil.CopiaEnCamino = sello;
            return true;
        }, false, false, false);

        /// <summary>Esa copia de la cuenta la subió, la adoptó o la descartó este teléfono: ponerla al día no borra nada ajeno.</summary>
        internal bool EsConocida(Perfil copia) => copia.Sello == Perfil.Sello || copia.Sello == Perfil.CopiaConocida || copia.Sello == Perfil.CopiaEnCamino;

        /// <summary>Lee una copia sin aplicarla. Null si no es un perfil que se entienda.</summary>
        internal static Perfil LeerCopia(string texto)
        {
            if (string.IsNullOrEmpty(texto)) return null;
            try
            {
                return Perfil.DeDatos(Json.LeerObjeto(texto));
            }
            catch (FormatException)
            {
                return null;
            }
        }

        /// <summary>
        /// Cambia el perfil de este teléfono por la copia elegida, entera: saldos, kit y premios no se suman.
        /// Solo se rescatan por identificador las compras pagadas que la copia no conozca.
        /// </summary>
        /// <param name="dueno">La cuenta de esa copia.</param>
        /// <param name="rescatar">
        /// Falso si el viaje que se deja es de otra cuenta: sus compras son de allá y pasarlas sería copiarlas de cuenta en cuenta.
        /// </param>
        internal bool Reemplazar(string copia, string dueno, bool rescatar = true)
        {
            Perfil otro = LeerCopia(copia);
            if (otro == null) return false;
            bool hecho = Operar(() =>
            {
                Perfil viejo = Perfil;
                Perfil = otro;
                Perfil.Dueno = dueno;
                Conocer(otro.Sello);
                if (rescatar && RescatarCompras(viejo) > 0) Fechar(); // sin nada que rescatar es la misma copia: no hace falta subirla
                Perfil.Reemplaza(viejo, false);
                Vida++;
                return true;
            }, fechar: false);
            if (!hecho) Vida--;
            return hecho;
        }

        /// <summary>La persona se queda con la partida de este teléfono: recoge las compras que solo estaban en la otra y la da por vista.</summary>
        internal bool Descartar(string copia)
        {
            Perfil otro = LeerCopia(copia);
            return otro != null && Operar(() =>
            {
                RescatarCompras(otro);
                Conocer(otro.Sello);
                return true;
            });
        }

        int RescatarCompras(Perfil de)
        {
            int cuantas = 0;
            foreach (Transaccion t in new List<Transaccion>(de.transacciones.Values))
            {
                Transaccion mia = BuscarTransaccion(t.Id);
                if (mia != null && mia.Estado != EstadoTransaccion.Pendiente) continue;
                Producto p = Economia.BuscarProducto(t.Producto);
                if (p == null || mia != null && t.Estado == EstadoTransaccion.Pendiente) continue;
                var nueva = new Transaccion { Id = t.Id, Producto = t.Producto, Fecha = t.Fecha, Estado = t.Estado, Monedas = t.Monedas };
                if (t.Estado == EstadoTransaccion.Entregada) Abonar(nueva, p);
                else Perfil.transacciones[t.Id] = nueva;
                cuantas++;
            }
            return cuantas;
        }

        /// <summary>Borra el perfil y sus copias y empieza uno nuevo. No se puede deshacer: pedir confirmación antes.</summary>
        public void Eliminar() => Otro(true, null);

        /// <summary>El viaje queda guardado en su cuenta y este teléfono empieza de cero. Llamar solo con la copia ya subida.</summary>
        /// <param name="dueno">La cuenta que lo estrena, o null para un invitado.</param>
        internal void EmpezarDeNuevo(string dueno = null) => Otro(false, dueno);

        void Otro(bool borrado, string dueno)
        {
            Perfil viejo = Perfil;
            archivo.Borrar();
            Origen = Origen.Vacio;
            Vida++;
            Estrenar(viejo, borrado, dueno);
        }
    }
}
