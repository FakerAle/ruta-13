using System;
using System.Collections.Generic;

namespace Ruta13.Servicios
{
    /// <summary>Videos con premio: la red de verdad es <c>Ruta13.Nube.AnunciosLevelPlay</c>; en las pruebas, el proveedor simulado.</summary>
    public interface IAnuncios
    {
        bool Cargado { get; }
        void Cargar();
        /// <summary>Muestra el video. El identificador lo pone el juego y vuelve en los avisos. Falso si no se pudo mostrar.</summary>
        bool Mostrar(string idAnuncio);
        /// <summary>Premio verificado. Puede llegar después del cierre, o mucho después.</summary>
        event Action<string> Premio;
        /// <summary>Se cerró el reproductor. Por sí solo no da nada.</summary>
        event Action<string> Cerrado;
        event Action CambioCarga;
    }

    /// <summary>Lo que se entregó por un video.</summary>
    public sealed class PremioDeVideo
    {
        /// <summary>Un nivel, <see cref="Videos.Energia"/> o <see cref="Videos.Monedas"/>.</summary>
        public string Para { get; internal set; }
        /// <summary>Monedas, o puntos de energía.</summary>
        public int Cantidad { get; internal set; }
        /// <summary>Bus gratis que salió con este video, o null.</summary>
        public string Bus { get; internal set; }
        /// <summary>Monedas en lugar del bus cuando ya se tienen todos los de monedas.</summary>
        public int MonedasDeMas { get; internal set; }
    }

    /// <summary>
    /// Todos los videos con premio: el de la llegada (las monedas del nivel otra vez), el de energía y el de monedas. Con el
    /// paquete de videos se entrega lo mismo sin ver nada.
    /// </summary>
    public sealed class Videos
    {
        /// <summary>Los que no son de un nivel. Van con su tope del día.</summary>
        public const string Energia = "energia", Monedas = "monedas";

        readonly Progreso progreso;
        readonly IAnuncios anuncios;
        readonly Func<string> nuevoId;
        string enPantalla;

        /// <summary>Se entregó un premio. Puede ser de un nivel distinto del que se está jugando, y llegar tarde.</summary>
        public event Action<PremioDeVideo> Abonado;
        /// <summary>Se cerró el reproductor: para qué era y si ya llegó el premio. Sin premio, «Si el premio tarda, llega solo».</summary>
        public event Action<string, bool> Cerrado;
        public event Action CambioDisponible;

        public Videos(Progreso progreso, IAnuncios anuncios, Func<string> nuevoId = null)
        {
            this.progreso = progreso;
            this.anuncios = anuncios;
            this.nuevoId = nuevoId ?? (() => Guid.NewGuid().ToString("N"));
            anuncios.Premio += id => AlPremio(id);
            anuncios.Cerrado += AlCierre;
            anuncios.CambioCarga += () => CambioDisponible?.Invoke();
        }

        /// <summary>Los premios se dan sin ver nada (paquete de videos).</summary>
        public bool Libres => progreso.VideosLibres;
        /// <summary>Hay un video listo, o no hace falta.</summary>
        public bool Listo => enPantalla == null && (Libres || anuncios.Cargado);
        /// <summary>Se puede pedir ahora mismo ese premio.</summary>
        public bool SePuede(string que) => Listo && progreso.VideoElegible(que);

        /// <summary>Mostrar el botón de la llegada: solo la primera vez que se gana, con video listo y sin haberlo cobrado.</summary>
        public bool Ofrecer(Llegada l) => l != null && l.Primera && l.Guardada && SePuede(l.Nivel);

        /// <summary>Muestra el video (o entrega ya, con el paquete). Lo que pase llega por <see cref="Abonado"/> y <see cref="Cerrado"/>.</summary>
        public bool Ver(string que)
        {
            if (!SePuede(que)) return false;
            string id = nuevoId();
            if (!progreso.AnotarVideo(id, que)) return false; // sin anotarlo no se reconocería un premio tardío
            enPantalla = id;
            if (Libres)
            {
                enPantalla = null;
                bool dado = AlPremio(id);
                if (!dado) progreso.OlvidarVideo(id);
                Cerrado?.Invoke(que, dado);
                return true;
            }
            if (anuncios.Mostrar(id)) return true;
            enPantalla = null;
            progreso.OlvidarVideo(id);
            return false;
        }

        bool AlPremio(string id)
        {
            PremioDeVideo p = progreso.AbonarVideo(id);
            if (p == null) return false;
            Abonado?.Invoke(p);
            return true;
        }

        void AlCierre(string id)
        {
            if (enPantalla != id) return;
            enPantalla = null;
            string que = progreso.NivelDelVideo(id); // null si el premio ya se abonó
            Cerrado?.Invoke(que, que == null);
            anuncios.Cargar();
        }
    }

    /// <summary>Sin red de anuncios: nunca hay video cargado, así que los botones de video no salen (salvo con el paquete de videos).</summary>
    public sealed class AnunciosApagados : IAnuncios
    {
        public bool Cargado => false;
        public void Cargar() { }
        public bool Mostrar(string idAnuncio) => false;
        public event Action<string> Premio { add { } remove { } }
        public event Action<string> Cerrado { add { } remove { } }
        public event Action CambioCarga { add { } remove { } }
    }

    /// <summary>Videos de mentira: con premio, cerrados antes de tiempo o con el premio que llega tarde.</summary>
    public sealed class AnunciosSimulados : IAnuncios
    {
        public enum Final { ConPremio, CierreSinPremio, PremioTardio, NoSeMuestra }

        public Final Proximo = Final.ConPremio;
        /// <summary>Si es falso, el video queda abierto hasta llamar a <see cref="Terminar"/> (para dibujar un reproductor falso).</summary>
        public bool TerminaSolo = true;
        public bool HayRed = true;
        public bool Cargado { get; private set; }
        public event Action<string> Premio;
        public event Action<string> Cerrado;
        public event Action CambioCarga;

        readonly List<string> tardios = new List<string>();
        string abierto;

        public AnunciosSimulados(bool cargado = true)
        {
            Cargado = cargado;
        }

        public void Cargar() => Poner(HayRed);
        public void Descargar() => Poner(false);

        public bool Mostrar(string idAnuncio)
        {
            if (!Cargado || Proximo == Final.NoSeMuestra) return false;
            Poner(false);
            abierto = idAnuncio;
            if (TerminaSolo) Terminar();
            return true;
        }

        public void Terminar()
        {
            string id = abierto;
            if (id == null) return;
            abierto = null;
            if (Proximo == Final.ConPremio) Premio?.Invoke(id);
            if (Proximo == Final.PremioTardio) tardios.Add(id);
            Cerrado?.Invoke(id);
        }

        /// <summary>Llegan ahora las confirmaciones atrasadas.</summary>
        public void EntregarTardios()
        {
            string[] ids = tardios.ToArray();
            tardios.Clear();
            foreach (string id in ids) Premio?.Invoke(id);
        }

        /// <summary>Repite un premio ya dado, como haría una red con mala conexión.</summary>
        public void RepetirPremio(string id) => Premio?.Invoke(id);

        void Poner(bool cargado)
        {
            if (Cargado == cargado) return;
            Cargado = cargado;
            CambioCarga?.Invoke();
        }
    }
}
