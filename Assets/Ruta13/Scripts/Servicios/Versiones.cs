using System;
using System.Globalization;
using System.Text.RegularExpressions;

namespace Ruta13.Servicios
{
    /// <summary>
    /// Cuándo hay que pedir la actualización. Todo falla «abierto»: sin dato, con una errata o sin conexión se deja jugar. Un error
    /// de escritura no puede dejar a nadie fuera del juego.
    /// </summary>
    public static class Versiones
    {
        /// <summary>«1.2» y «1.2.0» son la misma. Null si no se entiende.</summary>
        static int[] Leer(string s)
        {
            if (string.IsNullOrWhiteSpace(s)) return null;
            string[] partes = s.Trim().Split('.');
            if (partes.Length > 3) return null;
            var n = new int[3];
            for (int i = 0; i < partes.Length; i++)
                if (!int.TryParse(partes[i], NumberStyles.None, CultureInfo.InvariantCulture, out n[i])) return null;
            return n;
        }

        public static bool EsVieja(string mia, string otra)
        {
            int[] a = Leer(mia), b = Leer(otra);
            if (a == null || b == null) return false;
            for (int i = 0; i < 3; i++)
                if (a[i] != b[i]) return a[i] < b[i];
            return false;
        }

        /// <summary>La versión que se le exige a quien tiene <paramref name="mia"/>, o null si puede seguir.</summary>
        /// <param name="minima">Suelo puesto a mano: exige ya.</param>
        /// <param name="tienda">La publicada en la App Store; se exige cuando pasa la espera desde que salió.</param>
        /// <param name="publicada">Fecha que informa la tienda, no el reloj del teléfono al enterarse.</param>
        public static string Exigida(string mia, string minima, string tienda, string publicada, bool automatico, double esperaHoras, DateTime ahora)
        {
            if (EsVieja(mia, minima)) return EsVieja(minima, tienda) ? tienda.Trim() : minima.Trim();
            if (!automatico || !EsVieja(mia, tienda)) return null;
            if (DateTime.TryParse(publicada, CultureInfo.InvariantCulture, DateTimeStyles.AdjustToUniversal | DateTimeStyles.AssumeUniversal, out DateTime salio) &&
                ahora.ToUniversalTime() < salio.AddHours(Math.Max(0, Math.Min(esperaHoras, 720)))) return null;
            return tienda.Trim();
        }

        /// <summary>Un campo de texto de una respuesta JSON, esté donde esté. Null si no aparece.</summary>
        public static string Campo(string json, string clave)
        {
            if (string.IsNullOrEmpty(json)) return null;
            Match m = Regex.Match(json, "\"" + Regex.Escape(clave) + "\"\\s*:\\s*\"([^\"\\\\]+)\"");
            return m.Success ? m.Groups[1].Value : null;
        }
    }
}
