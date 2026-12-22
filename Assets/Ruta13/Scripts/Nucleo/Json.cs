using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Ruta13.Nucleo
{
    /// <summary>
    /// Lector y escritor JSON mínimo, sin dependencias. Los objetos salen como
    /// <c>Dictionary&lt;string, object&gt;</c>, las listas como <c>List&lt;object&gt;</c>, los enteros como
    /// <c>long</c>, los decimales como <c>double</c> y lo demás como <c>string</c>, <c>bool</c> o <c>null</c>.
    /// Un texto mal formado lanza <see cref="FormatException"/> con la posición.
    /// </summary>
    public static class Json
    {
        const int HondoMaximo = 64;

        public static object Leer(string texto)
        {
            if (texto == null) throw new ArgumentNullException(nameof(texto));
            int i = 0;
            if (texto.Length > 0 && texto[0] == '\uFEFF') i = 1; // marca de orden de bytes
            object valor = Valor(texto, ref i, 0);
            Blancos(texto, ref i);
            if (i != texto.Length) throw Error("sobra texto", i);
            return valor;
        }

        public static Dictionary<string, object> LeerObjeto(string texto) =>
            Leer(texto) as Dictionary<string, object> ?? throw new FormatException("JSON: se esperaba un objeto");

        // ---- Ayudas para sacar datos con tipo ----

        public static int Entero(Dictionary<string, object> o, string clave) => AEntero(Pedir(o, clave), clave);

        public static int Entero(Dictionary<string, object> o, string clave, int siFalta) =>
            o.TryGetValue(clave, out object v) && v != null ? AEntero(v, clave) : siFalta;

        public static double Decimal(Dictionary<string, object> o, string clave, double siFalta) =>
            !o.TryGetValue(clave, out object v) || v == null ? siFalta
            : v is double d ? d
            : v is long n ? n
            : throw new FormatException("JSON: «" + clave + "» no es un número");

        public static bool Booleano(Dictionary<string, object> o, string clave, bool siFalta) =>
            !o.TryGetValue(clave, out object v) || v == null ? siFalta
            : v is bool b ? b
            : throw new FormatException("JSON: «" + clave + "» no es verdadero o falso");

        public static string Texto(Dictionary<string, object> o, string clave) =>
            Pedir(o, clave) as string ?? throw new FormatException("JSON: «" + clave + "» no es un texto");

        public static string Texto(Dictionary<string, object> o, string clave, string siFalta) =>
            !o.TryGetValue(clave, out object v) || v == null ? siFalta
            : v as string ?? throw new FormatException("JSON: «" + clave + "» no es un texto");

        public static List<object> Lista(Dictionary<string, object> o, string clave) =>
            Pedir(o, clave) as List<object> ?? throw new FormatException("JSON: «" + clave + "» no es una lista");

        public static Dictionary<string, object> Objeto(Dictionary<string, object> o, string clave) =>
            Pedir(o, clave) as Dictionary<string, object> ?? throw new FormatException("JSON: «" + clave + "» no es un objeto");

        public static int AEntero(object v, string que = "valor")
        {
            if (v is long n && n >= int.MinValue && n <= int.MaxValue) return (int)n;
            if (v is int i) return i; // datos que aún no han pasado por el disco
            throw new FormatException("JSON: «" + que + "» no es un entero");
        }

        public static int[] Enteros(Dictionary<string, object> o, string clave)
        {
            List<object> l = Lista(o, clave);
            var r = new int[l.Count];
            for (int i = 0; i < r.Length; i++) r[i] = AEntero(l[i], clave);
            return r;
        }

        static object Pedir(Dictionary<string, object> o, string clave) =>
            o.TryGetValue(clave, out object v) ? v : throw new FormatException("JSON: falta «" + clave + "»");

        // ---- Lectura ----

        static object Valor(string s, ref int i, int hondo)
        {
            if (hondo > HondoMaximo) throw Error("demasiados niveles anidados", i);
            Blancos(s, ref i);
            if (i >= s.Length) throw Error("texto cortado", i);
            switch (s[i])
            {
                case '{':
                {
                    var o = new Dictionary<string, object>();
                    i++;
                    Blancos(s, ref i);
                    if (Es(s, ref i, '}')) return o;
                    while (true)
                    {
                        Blancos(s, ref i);
                        string clave = Cadena(s, ref i);
                        Blancos(s, ref i);
                        if (!Es(s, ref i, ':')) throw Error("falta «:»", i);
                        o[clave] = Valor(s, ref i, hondo + 1);
                        Blancos(s, ref i);
                        if (Es(s, ref i, ',')) continue;
                        if (Es(s, ref i, '}')) return o;
                        throw Error("falta «,» o «}»", i);
                    }
                }
                case '[':
                {
                    var l = new List<object>();
                    i++;
                    Blancos(s, ref i);
                    if (Es(s, ref i, ']')) return l;
                    while (true)
                    {
                        l.Add(Valor(s, ref i, hondo + 1));
                        Blancos(s, ref i);
                        if (Es(s, ref i, ',')) continue;
                        if (Es(s, ref i, ']')) return l;
                        throw Error("falta «,» o «]»", i);
                    }
                }
                case '"': return Cadena(s, ref i);
                case 't': Palabra(s, ref i, "true"); return true;
                case 'f': Palabra(s, ref i, "false"); return false;
                case 'n': Palabra(s, ref i, "null"); return null;
                default: return Numero(s, ref i);
            }
        }

        static string Cadena(string s, ref int i)
        {
            if (!Es(s, ref i, '"')) throw Error("falta una comilla", i);
            var b = new StringBuilder();
            while (i < s.Length)
            {
                char c = s[i++];
                if (c == '"') return b.ToString();
                if (c < ' ') throw Error("carácter de control dentro de un texto", i - 1);
                if (c != '\\') { b.Append(c); continue; }
                if (i >= s.Length) break;
                switch (s[i++])
                {
                    case '"': b.Append('"'); break;
                    case '\\': b.Append('\\'); break;
                    case '/': b.Append('/'); break;
                    case 'b': b.Append('\b'); break;
                    case 'f': b.Append('\f'); break;
                    case 'n': b.Append('\n'); break;
                    case 'r': b.Append('\r'); break;
                    case 't': b.Append('\t'); break;
                    case 'u':
                        if (i + 4 > s.Length || !ushort.TryParse(s.Substring(i, 4), NumberStyles.AllowHexSpecifier,
                                CultureInfo.InvariantCulture, out ushort u)) throw Error("\\u mal escrito", i);
                        b.Append((char)u);
                        i += 4;
                        break;
                    default: throw Error("escape desconocido", i - 1);
                }
            }
            throw Error("texto sin cerrar", i);
        }

        static object Numero(string s, ref int i)
        {
            int a = i;
            bool entero = true;
            while (i < s.Length && "+-.eE0123456789".IndexOf(s[i]) >= 0)
            {
                if (s[i] == '.' || s[i] == 'e' || s[i] == 'E') entero = false;
                i++;
            }
            string t = s.Substring(a, i - a);
            if (entero && long.TryParse(t, NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out long n)) return n;
            if (!entero && double.TryParse(t, NumberStyles.Float, CultureInfo.InvariantCulture, out double d)) return d;
            throw Error("número mal escrito", a);
        }

        static void Palabra(string s, ref int i, string palabra)
        {
            if (string.CompareOrdinal(s, i, palabra, 0, palabra.Length) != 0) throw Error("palabra desconocida", i);
            i += palabra.Length;
        }

        static bool Es(string s, ref int i, char c)
        {
            if (i >= s.Length || s[i] != c) return false;
            i++;
            return true;
        }

        static void Blancos(string s, ref int i)
        {
            while (i < s.Length && (s[i] == ' ' || s[i] == '\n' || s[i] == '\r' || s[i] == '\t')) i++;
        }

        static FormatException Error(string que, int donde) => new FormatException("JSON: " + que + " en la posición " + donde);

        // ---- Escritura ----

        /// <summary>Escribe diccionarios con clave de texto, listas, textos, números, booleanos y nulos.</summary>
        public static string Escribir(object valor)
        {
            var b = new StringBuilder();
            Escribir(b, valor);
            return b.ToString();
        }

        static void Escribir(StringBuilder b, object v)
        {
            switch (v)
            {
                case null: b.Append("null"); break;
                case string t: Cadena(b, t); break;
                case bool si: b.Append(si ? "true" : "false"); break;
                case int n: b.Append(n.ToString(CultureInfo.InvariantCulture)); break;
                case long n: b.Append(n.ToString(CultureInfo.InvariantCulture)); break;
                case float f: Escribir(b, (double)f); break;
                case double d:
                    if (double.IsNaN(d) || double.IsInfinity(d)) throw new FormatException("JSON: número sin valor");
                    string e = d.ToString("R", CultureInfo.InvariantCulture);
                    b.Append(e);
                    if (e.IndexOfAny(new[] { '.', 'e', 'E' }) < 0) b.Append(".0"); // que al leerlo siga siendo decimal
                    break;
                case IDictionary<string, object> o:
                {
                    b.Append('{');
                    bool primero = true;
                    foreach (KeyValuePair<string, object> par in o)
                    {
                        if (!primero) b.Append(',');
                        primero = false;
                        Cadena(b, par.Key);
                        b.Append(':');
                        Escribir(b, par.Value);
                    }
                    b.Append('}');
                    break;
                }
                case IEnumerable l:
                {
                    b.Append('[');
                    bool primero = true;
                    foreach (object x in l)
                    {
                        if (!primero) b.Append(',');
                        primero = false;
                        Escribir(b, x);
                    }
                    b.Append(']');
                    break;
                }
                default: throw new FormatException("JSON: no sé escribir " + v.GetType().Name);
            }
        }

        static void Cadena(StringBuilder b, string t)
        {
            b.Append('"');
            foreach (char c in t)
                switch (c)
                {
                    case '"': b.Append("\\\""); break;
                    case '\\': b.Append("\\\\"); break;
                    case '\n': b.Append("\\n"); break;
                    case '\r': b.Append("\\r"); break;
                    case '\t': b.Append("\\t"); break;
                    default:
                        if (c < ' ') b.Append("\\u").Append(((int)c).ToString("x4", CultureInfo.InvariantCulture));
                        else b.Append(c);
                        break;
                }
            b.Append('"');
        }
    }
}
