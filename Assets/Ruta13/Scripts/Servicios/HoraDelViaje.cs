using System.Globalization;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    /// <summary>
    /// El reloj de la historia: la llamada entra a las 23:57 y cada nivel es un minuto, así que el bus llega a
    /// casa a las 02:07. Cada temporada es otra salida, con su hora. En La curva 32 el reloj no se
    /// mueve, y en Ruta 3013 marca una hora que no existe. Solo cuenta el viaje; no limita a nadie.
    /// </summary>
    public static class HoraDelViaje
    {
        /// <summary>Minuto del día en que empieza cada temporada: la primera en la llamada, las otras para llegar al amanecer.</summary>
        static readonly int[] Salidas = { 23 * 60 + 57, 3 * 60 + 10, 22 * 60 + 50, 60 };
        const int Curva32 = 3 * 60 + 32, Futuro = 30 * 60 + 13;

        /// <param name="llegada">Verdadero en la pantalla de llegada: ya pasó el minuto.</param>
        public static string De(Nivel n, bool llegada = false)
        {
            int numero = n.EsExtra ? Viajes.Rango(Viaje.Historia, n.Numero).hasta : n.Numero;
            Temporada t = Viajes.TemporadaDe(numero);
            int m = n.Viaje == Viaje.Curva32 ? Curva32 : n.Viaje == Viaje.Futuro ? Futuro : (Salidas[t.Numero - 1] + numero - t.Desde + (llegada || n.EsExtra ? 1 : 0)) % (24 * 60);
            return (m / 60).ToString("00", CultureInfo.InvariantCulture) + ":" + (m % 60).ToString("00", CultureInfo.InvariantCulture);
        }
    }
}
