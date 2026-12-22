using System;
using System.Collections.Generic;
using System.Globalization;
using System.Threading.Tasks;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using Unity.Services.Authentication;
using Unity.Services.Leaderboards;
using Unity.Services.Leaderboards.Exceptions;
using Unity.Services.Leaderboards.Models;

namespace Ruta13.Nube
{
    /// <summary>
    /// Las tres tablas en Unity Leaderboards (ruta13-historia, ruta13-curva y ruta13-futuro, en
    /// <c>Assets/Ruta13/Servicios/Ranking</c>). Cada jugador tiene una fila por tabla. La puntuación ordena: niveles ganados y,
    /// en empate, primero quien llegó antes. Nombre, bus, niveles y fecha viajan en los metadatos.
    /// </summary>
    public sealed class RankingUnity : IServicioRanking
    {
        public int PorPagina = 50;
        readonly CuentaUnity cuenta;

        public RankingUnity(CuentaUnity cuenta)
        {
            this.cuenta = cuenta;
            cuenta.AntesDeBorrar = Vaciar;
        }

        /// <summary>La tabla guarda la fila: lo enviado sigue ahí mañana.</summary>
        public bool Recuerda => true;

        static string Tabla(Viaje v) => v switch { Viaje.Historia => "ruta13-historia", Viaje.Curva32 => "ruta13-curva", _ => "ruta13-futuro" };

        /// <summary>ClaudeX, la cuenta con la que se prueba el juego: no manda su avance y, si quedara una fila suya, no se enseña.</summary>
        internal const string CuentaDePruebas = "RxyOlQcR2rqxzK0ZIDSTB4QVbvpo";

        // ---- La puntuación ----

        const double PorNivel = 1e10;
        const long TopeSegundos = 9_999_999_999L;
        static readonly DateTime Base = new DateTime(2026, 1, 1, 0, 0, 0, DateTimeKind.Utc);

        /// <summary>Niveles × 10¹⁰ más lo que falta para el tope desde que llegó: a más niveles, más arriba; a igual, quien llegó antes.</summary>
        internal static double Puntos(int ganados, DateTime llego)
        {
            long s = (long)Math.Max(0, (llego.ToUniversalTime() - Base).TotalSeconds);
            return ganados * PorNivel + (TopeSegundos - Math.Min(s, TopeSegundos - 1));
        }

        static Dictionary<string, object> Metadatos(FilaDeRanking f, int ganados, DateTime llego) => new Dictionary<string, object>
        {
            ["n"] = f.Nombre, ["g"] = ganados, ["l"] = llego.ToUniversalTime().ToString("o", CultureInfo.InvariantCulture), ["b"] = f.Vehiculo, ["v"] = 1
        };

        // ---- Enviar ----

        public async void Enviar(Viaje viaje, string jugador, FilaDeRanking fila, Action<bool> listo)
        {
            if (cuenta.Jugador == CuentaDePruebas) { listo(true); return; }
            string para = cuenta.Jugador; // la fila es de esta cuenta: si al llegarle el turno hay otra, no se manda
            listo(await cuenta.EnTurno(async () =>
            {
                if (para == null || !await cuenta.Asegurar() || cuenta.Jugador != para) return false;
                try
                {
                    string t = Tabla(viaje);
                    LeaderboardEntry antes = await Mia(t);
                    int ganados = fila.Ganados;
                    DateTime llego = fila.Llego;
                    if (antes != null && Leer(antes, viaje) is FilaDeRanking a)
                    {
                        if (a.Ganados > ganados) { ganados = a.Ganados; llego = a.Llego; } // nunca se baja a nadie: cambian nombre y bus
                        else if (a.Ganados == ganados) llego = a.Llego; // en empate cuenta cuando llegó primero
                    }
                    await LeaderboardsService.Instance.AddPlayerScoreAsync(t, Puntos(ganados, llego), new AddPlayerScoreOptions { Metadata = Metadatos(fila, ganados, llego) });
                    return true;
                }
                catch (Exception e)
                {
                    CuentaUnity.Anotar("ranking enviar", e);
                    return false;
                }
            }));
        }

        static async Task<LeaderboardEntry> Mia(string tabla)
        {
            try
            {
                return await LeaderboardsService.Instance.GetPlayerScoreAsync(tabla, new GetPlayerScoreOptions { IncludeMetadata = true });
            }
            catch (LeaderboardsException e) when (e.Reason == LeaderboardsExceptionReason.EntryNotFound)
            {
                return null;
            }
        }

        // ---- Pedir ----

        public async void Pedir(Viaje viaje, string jugador, Action<TablaDeRanking> listo)
        {
            listo(await cuenta.EnTurno(() => PedirAhora(viaje)));
        }

        async Task<TablaDeRanking> PedirAhora(Viaje viaje)
        {
            if (!await cuenta.Asegurar()) return null;
            try
            {
                string t = Tabla(viaje), yo = AuthenticationService.Instance.PlayerId;
                LeaderboardScoresPage pagina = await LeaderboardsService.Instance.GetScoresAsync(t, new GetScoresOptions { Limit = PorPagina, IncludeMetadata = true });
                var filas = new List<FilaDeRanking>();
                FilaDeRanking mia = null;
                foreach (LeaderboardEntry e in pagina.Results)
                {
                    FilaDeRanking f = Leer(e, viaje);
                    if (f == null) continue;
                    f.SoyYo = e.PlayerId == yo;
                    if (f.SoyYo) mia = f;
                    filas.Add(f);
                }
                if (mia == null && await Mia(t) is LeaderboardEntry propia && Leer(propia, viaje) is FilaDeRanking p)
                {
                    p.SoyYo = true;
                    mia = p;
                }
                return new TablaDeRanking { Viaje = viaje, Filas = filas.AsReadOnly(), Yo = mia };
            }
            catch (Exception e)
            {
                CuentaUnity.Anotar("ranking pedir", e);
                return null;
            }
        }

        /// <summary>La fila tal como la guarda la tabla. Null si no se entiende (no se enseña).</summary>
        static FilaDeRanking Leer(LeaderboardEntry e, Viaje viaje)
        {
            if (e.PlayerId == CuentaDePruebas) return null;
            try
            {
                Dictionary<string, object> m = string.IsNullOrEmpty(e.Metadata) ? null : Json.LeerObjeto(e.Metadata);
                string nombre = m == null ? null : Json.Texto(m, "n", null);
                if (string.IsNullOrEmpty(nombre)) return null;
                int ganados = Json.Entero(m, "g", (int)Math.Floor(e.Score / PorNivel));
                string l = Json.Texto(m, "l", null);
                DateTime llego = l != null && DateTime.TryParse(l, CultureInfo.InvariantCulture, DateTimeStyles.RoundtripKind, out DateTime d) ? d.ToUniversalTime() : e.UpdatedTime;
                return new FilaDeRanking
                {
                    Puesto = e.Rank + 1, jugador = e.PlayerId, Nombre = nombre, Ganados = Math.Max(0, Math.Min(ganados, Viajes.Niveles(viaje))), Llego = llego,
                    Vehiculo = Json.Texto(m, "b", Vehiculo.Ruta13), total = Viajes.Niveles(viaje)
                };
            }
            catch
            {
                return null;
            }
        }

        /// <summary>
        /// Las filas son del jugador de la cuenta, no del perfil del teléfono: si se adopta otra partida, el siguiente envío la
        /// pone al día. Al borrar la cuenta las vacía <see cref="Vaciar"/>.
        /// </summary>
        public void Borrar(string jugador, Action<bool> listo) => listo(true);

        /// <summary>
        /// Antes de borrar la cuenta. Unity no quita las filas al borrar el jugador, y el juego no puede borrarlas: se dejan sin
        /// nombre ni datos y con 0 puntos, al fondo de la tabla, donde nadie las ve (<see cref="Leer"/> no enseña filas sin nombre).
        /// </summary>
        async Task Vaciar()
        {
            foreach (Viaje v in Viajes.Todos)
                if (await Mia(Tabla(v)) != null)
                    await LeaderboardsService.Instance.AddPlayerScoreAsync(Tabla(v), 0, new AddPlayerScoreOptions { Metadata = new Dictionary<string, object> { ["borrado"] = true } });
        }
    }
}
