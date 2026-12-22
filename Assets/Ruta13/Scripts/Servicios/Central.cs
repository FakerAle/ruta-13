using System;
using System.IO;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    /// <summary>
    /// Arma todos los servicios de una vez. En Unity:
    /// <code>
    /// Central.Crear(Application.persistentDataPath, n => Resources.Load&lt;TextAsset&gt;("Datos/" + n).text, idioma);
    /// </code>
    /// Todo corre en el hilo principal.
    /// </summary>
    public sealed class Central
    {
        public static Central Actual { get; private set; }

        /// <summary>Los 1.260 tableros. Cada uno se arma la primera vez que se pide.</summary>
        public Catalogo Catalogo { get; private set; }
        public Economia Economia { get; private set; }
        public Progreso Progreso { get; private set; }
        public Ajustes Ajustes { get; private set; }
        public Radio Radio { get; private set; }
        public Caja Caja { get; private set; }
        /// <summary>Los videos con premio: llegada, energía y monedas.</summary>
        public Videos Video { get; private set; }
        public Vinculacion Cuenta { get; private set; }
        public Ranking Ranking { get; private set; }

        /// <summary>Proveedores simulados, para el menú de pruebas. Null cuando haya uno real.</summary>
        public TiendaSimulada TiendaDePrueba { get; private set; }
        public AnunciosSimulados AnunciosDePrueba { get; private set; }
        public CuentaSimulada CuentaDePrueba { get; private set; }
        public RankingSimulado RankingDePrueba { get; private set; }

        /// <param name="carpeta">Carpeta de datos de la app.</param>
        /// <param name="dato">Devuelve el texto de «tableros», «economia», «textos» o «radio».</param>
        /// <param name="idiomaDelTelefono">Dos letras («es»); solo cuenta la primera vez.</param>
        public static Central Crear(string carpeta, Func<string, string> dato, string idiomaDelTelefono = "es",
            ITienda tienda = null, IAnuncios anuncios = null, ICuenta cuenta = null, IDisco disco = null, IReloj reloj = null, IServicioRanking ranking = null)
        {
            var c = new Central { Catalogo = Catalogo.Leer(dato("tableros")), Economia = Economia.Leer(dato("economia")) };
            Textos.Cargar(dato("textos"));
            c.Ajustes = new Ajustes(Path.Combine(carpeta, "ajustes.json"), idiomaDelTelefono, disco);
            Textos.Idioma = c.Ajustes.Idioma;
            c.Ajustes.Cambio += () => Textos.Idioma = c.Ajustes.Idioma;
            c.Progreso = new Progreso(Progreso.Archivo(Path.Combine(carpeta, "perfil.json"), disco), c.Economia, c.Catalogo, reloj);
            c.Radio = new Radio(dato("radio"), c.Progreso);
            if (tienda == null) (c.TiendaDePrueba = new TiendaSimulada(c.Economia)).Recordar(c.Progreso.Transacciones);
            c.Caja = new Caja(c.Progreso, tienda ?? c.TiendaDePrueba);
            c.Video = new Videos(c.Progreso, anuncios ?? (c.AnunciosDePrueba = new AnunciosSimulados()));
            c.Cuenta = new Vinculacion(c.Progreso, cuenta ?? (c.CuentaDePrueba = new CuentaSimulada(Path.Combine(carpeta, "cuenta_prueba.json"), disco)));
            c.Ranking = new Ranking(c.Progreso, ranking ?? (c.RankingDePrueba = new RankingSimulado()), c.Cuenta.Cuenta);
            Actual = c;
            return c;
        }

        /// <summary>Empieza o retoma un nivel.</summary>
        public Partida Jugar(string nivel) => new Partida(Progreso, Progreso.BuscarNivel(nivel) ?? throw new ArgumentException("no existe " + nivel));

        /// <summary>Al pasar a segundo plano: guarda los volúmenes y pone la cuenta al día.</summary>
        public void AlPausar()
        {
            Ajustes.Guardar();
            Cuenta.Reconciliar();
        }

        /// <summary>
        /// Al arrancar (ya suscrito a <see cref="Vinculacion.HayConflicto"/>), al volver de segundo plano y al recuperar la
        /// conexión: mira si otro teléfono guardó algo en la cuenta.
        /// </summary>
        public void AlVolver()
        {
            Progreso.PonerEnHora();
            Cuenta.Reconciliar();
            Ranking.Sincronizar();
        }
    }
}
