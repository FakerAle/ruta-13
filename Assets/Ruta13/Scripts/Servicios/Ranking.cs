using System;
using System.Collections.Generic;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    /// <summary>Lo que se envía y lo que se enseña de cada quien en una tabla.</summary>
    public sealed class FilaDeRanking
    {
        /// <summary>1 para quien va más lejos. Lo pone el servicio.</summary>
        public int Puesto { get; internal set; }
        public string Nombre { get; internal set; }
        /// <summary>Niveles ganados de ese viaje: con esto se ordena.</summary>
        public int Ganados { get; internal set; }
        /// <summary>Cuándo ganó el último. En empate va primero quien llegó antes.</summary>
        public DateTime Llego { get; internal set; }
        public string Vehiculo { get; internal set; }
        public bool SoyYo { get; internal set; }
        internal string jugador;
        internal int total;
        /// <summary>El nivel por el que va: el siguiente al último que ganó.</summary>
        public int Nivel => Math.Min(Ganados + 1, total);
        public bool Termino => Ganados >= total;
    }

    /// <summary>Una tabla tal como llegó.</summary>
    public sealed class TablaDeRanking
    {
        public Viaje Viaje { get; internal set; }
        public IReadOnlyList<FilaDeRanking> Filas { get; internal set; } = Array.Empty<FilaDeRanking>();
        /// <summary>Mi fila, esté o no entre las de arriba. Null si todavía no he ganado ninguno de ese viaje.</summary>
        public FilaDeRanking Yo { get; internal set; }
        /// <summary>No hubo conexión: <see cref="Filas"/> es lo último que se vio, o está vacía.</summary>
        public bool SinRed { get; internal set; }
        /// <summary>La tabla vive en este teléfono, todavía no hay servidor: enseñar «ranking.prueba».</summary>
        public bool DePrueba { get; internal set; }
    }

    /// <summary>
    /// Donde viven las tablas. Hoy solo existe la simulada. Una de verdad tiene que comprobar ella el nombre
    /// (<see cref="Nombres"/>) y lo ganado, guardar por jugador la fila de más niveles y contestar en el hilo principal.
    /// </summary>
    public interface IServicioRanking
    {
        /// <summary>Lo enviado sigue ahí la próxima vez que se abra el juego.</summary>
        bool Recuerda { get; }
        /// <summary>Pone al día la fila de ese jugador. Falso si no hubo conexión: se volverá a intentar.</summary>
        void Enviar(Viaje viaje, string jugador, FilaDeRanking fila, Action<bool> listo);
        /// <summary>Las primeras filas, en orden y con su puesto, y la de ese jugador aunque vaya más abajo. Null si no hubo conexión.</summary>
        void Pedir(Viaje viaje, string jugador, Action<TablaDeRanking> listo);
        /// <summary>Borra al jugador de todas las tablas.</summary>
        void Borrar(string jugador, Action<bool> listo);
    }

    /// <summary>
    /// Una tabla por viaje. Se entra con cuenta vinculada y nombre puesto: sin las dos cosas no se envía ni se pide nada. Se
    /// envía sola al ganar, al cambiar de bus o de nombre, al abrir la pantalla y al volver a la app; sin red no se pierde
    /// nada, porque siempre se envía el estado de ahora.
    /// </summary>
    public sealed class Ranking
    {
        readonly Progreso progreso;
        readonly IServicioRanking servicio;
        readonly ICuenta cuenta;
        readonly bool[] enCamino = new bool[Viajes.Todos.Count];
        readonly TablaDeRanking[] ultima = new TablaDeRanking[Viajes.Todos.Count];
        readonly string[] enviadoHoy = new string[Viajes.Todos.Count]; // para un servicio que no recuerda
        bool borrando;

        public Ranking(Progreso progreso, IServicioRanking servicio, ICuenta cuenta)
        {
            this.progreso = progreso;
            this.servicio = servicio;
            this.cuenta = cuenta;
            progreso.Cambio += Sincronizar;
        }

        /// <summary>Lo primero que hace falta: así el puesto queda guardado aunque se cambie de teléfono.</summary>
        /// <remarks>Y que el viaje de este teléfono sea de esa cuenta: el avance de una nunca sale en la fila de otra.</remarks>
        public bool ConCuenta => cuenta.Vinculada && cuenta.Jugador != null && progreso.Dueno == cuenta.Jugador;
        /// <summary>Null hasta que la persona lo escriba: pedirlo al entrar, con la cuenta ya vinculada.</summary>
        public string Nombre => progreso.Perfil.Nombre;
        /// <summary>Tiene cuenta y nombre: puede ver las tablas y salir en ellas.</summary>
        public bool Listo => ConCuenta && Nombre != null;
        /// <summary>Monedas que costaría cambiar ahora el nombre. Ponerlo y cambiarlo una vez es gratis. Enseñarlo antes de cobrar.</summary>
        public int CosteDelNombre => progreso.CosteDelNombre;

        /// <summary>Lo limpia, lo revisa, lo guarda y cobra lo que valga. El primero y los cambios van por aquí.</summary>
        public ResultadoDeNombre PonerNombre(string texto)
        {
            ResultadoDeNombre r = Nombres.Revisar(texto, out string limpio);
            if (r != ResultadoDeNombre.Listo) return r;
            if (limpio != Nombre && progreso.Saldo < CosteDelNombre) return ResultadoDeNombre.SinSaldo;
            return progreso.PonerNombre(limpio) ? r : ResultadoDeNombre.NoGuardado; // guardar ya avisa y se envía
        }

        /// <summary>Mi fila con lo que hay ahora en el teléfono, sin puesto. Null si no he ganado ninguno de ese viaje.</summary>
        public FilaDeRanking Mia(Viaje v)
        {
            int ganados = progreso.Superados(v);
            return ganados == 0 ? null : new FilaDeRanking
            {
                Nombre = Nombre, Ganados = ganados, Llego = progreso.Perfil.llego[(int)v], Vehiculo = progreso.Equipado, SoyYo = true, total = Viajes.Niveles(v)
            };
        }

        /// <summary>Hay algo mío que el servicio todavía no tiene.</summary>
        public bool Pendiente(Viaje v) => Listo && Mia(v) is FilaDeRanking f && Firma(f) != (servicio.Recuerda ? progreso.Perfil.enviado : enviadoHoy)[(int)v];

        /// <summary>Lo enviado, con una huella de la cuenta: si se entra con otra, se vuelve a enviar a su fila.</summary>
        string Firma(FilaDeRanking f) => f.Ganados + "|" + f.Vehiculo + "|" + f.Nombre + "|" + Huella(cuenta.Jugador);

        /// <summary>FNV-1a de 32 bits en hexadecimal: no guarda la cuenta en la partida, solo si cambió.</summary>
        static string Huella(string s)
        {
            uint h = 2166136261;
            foreach (char c in s ?? "") h = (h ^ c) * 16777619;
            return h.ToString("x8");
        }

        /// <summary>Envía lo que falte. Se puede llamar las veces que sea: si no hay nada nuevo no hace nada.</summary>
        public void Sincronizar()
        {
            BorrarViejos();
            foreach (Viaje v in Viajes.Todos) Enviar(v, null);
        }

        void Enviar(Viaje v, Action despues)
        {
            if (enCamino[(int)v] || !Pendiente(v)) { despues?.Invoke(); return; }
            FilaDeRanking f = Mia(v);
            string firma = Firma(f), jugador = progreso.Perfil.Id;
            enCamino[(int)v] = true;
            servicio.Enviar(v, jugador, f, bien =>
            {
                enCamino[(int)v] = false;
                if (bien && progreso.Perfil.Id == jugador)
                {
                    enviadoHoy[(int)v] = firma;
                    progreso.AnotarEnvio(v, firma);
                }
                if (bien && Mia(v) is FilaDeRanking ahora && Firma(ahora) != firma) Enviar(v, despues); // ganó otro mientras iba este
                else despues?.Invoke();
            });
        }

        /// <summary>Filas de perfiles que ya no existen en este teléfono (se borró la partida o se adoptó la de la cuenta).</summary>
        void BorrarViejos()
        {
            if (borrando || progreso.Perfil.porBorrar.Count == 0) return;
            string jugador = progreso.Perfil.porBorrar[0];
            borrando = true;
            servicio.Borrar(jugador, bien =>
            {
                borrando = false;
                if (bien && progreso.OlvidarBorrado(jugador)) BorrarViejos();
            });
        }

        /// <summary>Para la pantalla, con <see cref="Listo"/>: envía lo mío y trae la tabla. Contesta siempre, con lo último visto si no hay red.</summary>
        public void Abrir(Viaje v, Action<TablaDeRanking> listo)
        {
            BorrarViejos();
            Enviar(v, () => servicio.Pedir(v, progreso.Perfil.Id, t =>
            {
                if (t != null) ultima[(int)v] = t;
                else
                {
                    TablaDeRanking vieja = ultima[(int)v];
                    t = new TablaDeRanking { Viaje = v, SinRed = true, Filas = vieja?.Filas ?? Array.Empty<FilaDeRanking>(), Yo = vieja?.Yo ?? Mia(v) };
                }
                listo(t);
            }));
        }
    }

    /// <summary>
    /// Ranking de prueba: vive en este teléfono y empieza vacío. Solo lo usan las partidas de prueba del editor.
    /// </summary>
    public sealed class RankingSimulado : IServicioRanking
    {
        public bool HayRed = true;
        /// <summary>Filas que se enseñan de una vez.</summary>
        public int PorPagina = 50;
        readonly List<FilaDeRanking>[] filas = new List<FilaDeRanking>[Viajes.Todos.Count];

        public RankingSimulado()
        {
            for (int v = 0; v < filas.Length; v++) filas[v] = new List<FilaDeRanking>();
        }

        /// <summary>Al cerrar el juego se olvida de quien juega: hay que volver a enviarlo.</summary>
        public bool Recuerda => false;

        public void Enviar(Viaje viaje, string jugador, FilaDeRanking fila, Action<bool> listo)
        {
            if (!HayRed) { listo(false); return; }
            List<FilaDeRanking> t = filas[(int)viaje];
            FilaDeRanking antes = t.Find(x => x.jugador == jugador);
            if (antes != null && antes.Ganados > fila.Ganados) { listo(true); return; } // nunca se baja a nadie
            t.Remove(antes);
            t.Add(new FilaDeRanking { jugador = jugador, Nombre = fila.Nombre, Ganados = fila.Ganados, Llego = antes != null && antes.Ganados == fila.Ganados ? antes.Llego : fila.Llego, Vehiculo = fila.Vehiculo, total = fila.total });
            listo(true);
        }

        public void Pedir(Viaje viaje, string jugador, Action<TablaDeRanking> listo)
        {
            if (!HayRed) { listo(null); return; }
            List<FilaDeRanking> t = filas[(int)viaje];
            t.Sort((a, b) => a.Ganados != b.Ganados ? b.Ganados - a.Ganados : a.Llego != b.Llego ? a.Llego.CompareTo(b.Llego) : string.CompareOrdinal(a.jugador, b.jugador));
            for (int i = 0; i < t.Count; i++)
            {
                t[i].Puesto = i + 1;
                t[i].SoyYo = t[i].jugador == jugador;
            }
            listo(new TablaDeRanking { Viaje = viaje, DePrueba = true, Filas = t.GetRange(0, Math.Min(PorPagina, t.Count)).AsReadOnly(), Yo = t.Find(x => x.SoyYo) });
        }

        public void Borrar(string jugador, Action<bool> listo)
        {
            if (HayRed)
                foreach (List<FilaDeRanking> t in filas) t.RemoveAll(x => x.jugador == jugador);
            listo(HayRed);
        }
    }
}
