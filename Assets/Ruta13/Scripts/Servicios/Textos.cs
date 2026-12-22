using System;
using System.Collections.Generic;
using System.Globalization;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    /// <summary>
    /// Todos los textos del juego por clave (Resources/Datos/textos.json), en español, inglés y portugués.
    /// <c>Textos.De("tablero.giros", 3)</c>. Las claves terminadas en «.uno» son el singular de la misma
    /// clave sin ese final: se elige sola cuando el primer dato es 1.
    /// </summary>
    public static class Textos
    {
        static Dictionary<string, string[]> tabla = new Dictionary<string, string[]>();
        static int idioma;

        /// <summary>Se cambió de idioma: volver a pedir los textos que estén en pantalla.</summary>
        public static event Action CambioDeIdioma;

        public static string Idioma
        {
            get => Ajustes.Idiomas[idioma];
            set
            {
                for (int i = 0; i < Ajustes.Idiomas.Count; i++)
                    if (Ajustes.Idiomas[i] == value)
                    {
                        if (i == idioma) return;
                        idioma = i;
                        CambioDeIdioma?.Invoke();
                        return;
                    }
            }
        }

        public static IEnumerable<string> Claves => tabla.Keys;
        public static bool Existe(string clave) => tabla.ContainsKey(clave);

        public static void Cargar(string json)
        {
            var t = new Dictionary<string, string[]>();
            foreach (KeyValuePair<string, object> x in Json.LeerObjeto(json))
            {
                if (!(x.Value is Dictionary<string, object> o)) throw new FormatException("textos.json: " + x.Key);
                var v = new string[Ajustes.Idiomas.Count];
                for (int i = 0; i < v.Length; i++) v[i] = Json.Texto(o, Ajustes.Idiomas[i]);
                t[x.Key] = v;
            }
            tabla = t;
        }

        /// <summary>El texto en el idioma actual. Si falta la clave devuelve «[clave]» para que se note al probar.</summary>
        public static string De(string clave, params object[] datos)
        {
            if (datos != null && datos.Length > 0 && datos[0] is int n && n == 1 && tabla.ContainsKey(clave + ".uno")) clave += ".uno";
            if (clave == null || !tabla.TryGetValue(clave, out string[] v)) return "[" + clave + "]";
            string t = v[idioma];
            if (datos == null || datos.Length == 0) return t;
            var escritos = new object[datos.Length];
            for (int i = 0; i < datos.Length; i++) escritos[i] = datos[i] is int e ? Numero(e) : datos[i];
            return string.Format(CultureInfo.InvariantCulture, t, escritos);
        }

        /// <summary>1.840 en español y portugués; 1,840 en inglés.</summary>
        public static string Numero(int n)
        {
            string t = n.ToString("#,0", CultureInfo.InvariantCulture);
            return Idioma == "en" ? t : t.Replace(',', '.');
        }
    }
}
