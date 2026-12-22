using System;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    /// <summary>
    /// Un nivel en juego: une el tablero con el perfil para que cada toque quede guardado y cada ayuda se
    /// cobre y haga efecto en la misma operación. Es lo único que necesita tocar la pantalla del tablero.
    /// </summary>
    public sealed class Partida
    {
        public Nivel Nivel { get; }
        public Progreso Progreso { get; }
        /// <summary>No guardar una referencia: cambia de objeto si el disco falla al cobrar una ayuda.</summary>
        public Intento Intento { get; private set; }
        /// <summary>Se retomó una partida a medias.</summary>
        public bool Retomada { get; }
        /// <summary>Qué costó entrar. Sin energía no se juega: hay que salir de la pantalla. Si no se pudo guardar se juega igual, sin cobrar.</summary>
        public CobroDeEnergia Entrada { get; }
        /// <summary>Lo que se ganó al llegar, o null mientras se juega.</summary>
        public Llegada Llegada { get; private set; }
        /// <summary>Falso si el perfil se cambió por otro (copia de la cuenta o borrado) con el nivel abierto: ya no guarda ni cobra. Hay que salir de la pantalla.</summary>
        public bool Vigente => Progreso.Vida == vida && Entrada != CobroDeEnergia.SinEnergia;
        readonly int vida;

        public Partida(Progreso progreso, Nivel nivel)
        {
            Progreso = progreso ?? throw new ArgumentNullException(nameof(progreso));
            Nivel = nivel ?? throw new ArgumentNullException(nameof(nivel));
            vida = progreso.Vida;
            Intento = progreso.RecuperarIntento(nivel);
            Retomada = Intento != null;
            if (Retomada)
            {
                Entrada = CobroDeEnergia.Gratis;
                if (Intento.SubirBono(progreso.BonoDeGiros)) progreso.GuardarIntento(Intento); // compró un paquete con el nivel a medias
                return;
            }
            Intento = new Intento(nivel, progreso.BonoDeGiros); // el que hubiera guardado es de otro tablero: este lo reemplaza
            Entrada = progreso.Empezar(Intento, false);
        }

        /// <summary>Toca una celda. Si con eso se llega, la victoria queda guardada antes de volver de aquí.</summary>
        public ResultadoGiro Girar(int celda) => Anotar(Intento.Girar(Vigente ? celda : -1)); // -1: no es una pieza, no pasa nada

        /// <summary>Lo mismo en La curva 32, donde se elige hacia dónde va la ficha.</summary>
        public ResultadoGiro Mover(int celda, Accion accion) => Anotar(Intento.Mover(Vigente ? celda : -1, accion));

        ResultadoGiro Anotar(ResultadoGiro r)
        {
            if (!r.Aceptado) return r;
            if (r.Gano) Llegada = Progreso.RegistrarVictoria(Nivel, Intento.GirosUsados);
            else Progreso.GuardarIntento(Intento);
            return r;
        }

        /// <summary>Ayudas que se pueden usar ahora sin pagar: las del nivel (3 «deshacer») y las guardadas.</summary>
        public int Gratis(Ayuda a) => Progreso.Gratis(a, Nivel.Id);
        /// <summary>De ellas, las que trae este nivel.</summary>
        public int DelNivel(Ayuda a) => Progreso.DelNivel(a, Nivel.Id);
        /// <summary>Monedas que costaría ahora mismo: 0 mientras queden gratis.</summary>
        public int Precio(Ayuda a) => Progreso.Precio(a, Nivel.Id);
        public bool Alcanza(Ayuda a) => Progreso.Alcanza(a, Nivel.Id);

        /// <summary>Vuelve a guardar la victoria si el disco falló al llegar. Verdadero si ya está a salvo.</summary>
        public bool AsegurarLlegada()
        {
            if (Llegada == null) return false;
            if (!Llegada.Guardada && Vigente) Llegada = Progreso.RegistrarVictoria(Nivel, Intento.GirosUsados);
            return Llegada.Guardada;
        }

        /// <summary>
        /// Marca la próxima pieza. Mientras siga siendo la marcada devuelve <see cref="ResultadoCobro.YaActiva"/> y no
        /// cobra, aunque se hayan tocado otras. Antes de cobrar comprueba que la solución quepa en los giros que quedan; si
        /// no cabe devuelve <see cref="ResultadoCobro.NoAplica"/> y el motivo va en <paramref name="pista"/>.
        /// </summary>
        public ResultadoCobro Pista(out EstadoPista pista)
        {
            pista = Intento.Pista();
            if (!pista.Disponible || !Vigente) return ResultadoCobro.NoAplica;
            if (Intento.PistaMarcada == pista.Celda) return ResultadoCobro.YaActiva;
            return Cobrar(Ayuda.Pista, i => i.MarcarPista() >= 0);
        }

        /// <summary>Devuelve la última pieza y su giro. <paramref name="celda"/> es -1 si no se hizo.</summary>
        public ResultadoCobro Deshacer(out int celda)
        {
            celda = -1;
            if (!Intento.PuedeDeshacer || !Vigente) return ResultadoCobro.NoAplica;
            int c = -1;
            ResultadoCobro r = Cobrar(Ayuda.Deshacer, i => i.Deshacer(out c));
            if (r == ResultadoCobro.Gratis || r == ResultadoCobro.Pagada) celda = c;
            return r;
        }

        /// <summary>Un giro más, las veces que haga falta.</summary>
        public ResultadoCobro MasGiros()
        {
            if (Intento.Ganado || !Vigente) return ResultadoCobro.NoAplica;
            return Cobrar(Ayuda.Extra, i => i.AgregarGiros());
        }

        /// <summary>Lo que costaría ahora volver a empezar: 0 si el tablero está como al entrar o si queda de las gratis del paquete de mejoras.</summary>
        public int EnergiaDeReiniciar => Intento.GirosUsados == 0 || Progreso.RepetirGratis(Nivel.Id) > 0 ? 0 : Progreso.Economia.EnergiaPorJuego;

        /// <summary>
        /// Tablero original. Vuelve a costar la energía del nivel; si no alcanza, todo sigue como estaba. Si no se puede
        /// guardar se vuelve a empezar igual, sin cobrar.
        /// </summary>
        public CobroDeEnergia Reiniciar()
        {
            if (!Vigente) return CobroDeEnergia.NoGuardada;
            if (Intento.GirosUsados == 0) return CobroDeEnergia.Gratis; // está como al entrar, y los giros sumados no se pierden
            var nuevo = new Intento(Nivel, Progreso.BonoDeGiros);
            CobroDeEnergia r = Progreso.Empezar(nuevo, true);
            if (r == CobroDeEnergia.SinEnergia) return r;
            Llegada = null;
            Intento = nuevo;
            return r;
        }

        ResultadoCobro Cobrar(Ayuda a, Func<Intento, bool> efecto)
        {
            string antes = Intento.Guardar();
            ResultadoCobro r = Progreso.Cobrar(a, Nivel.Id, () => efecto(Intento) ? Intento : null);
            if (r == ResultadoCobro.NoGuardado) Intento = Intento.Cargar(Nivel, antes);
            return r;
        }
    }
}
