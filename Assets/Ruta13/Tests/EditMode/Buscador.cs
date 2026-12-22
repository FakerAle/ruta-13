using System;
using System.Collections.Generic;
using System.Linq;

namespace Ruta13.Pruebas
{
    /// <summary>
    /// Resuelve un tablero por su cuenta, sin una sola línea de Ruta13.Nucleo: lee la línea de tableros.txt, prueba
    /// TODAS las formas de ganar (cada posición de las losas sueltas, cada salida de las redondas y cada lado de las
    /// dobles) y mide los movimientos de cada una buscando a lo ancho.
    /// </summary>
    /// <remarks>
    /// Ganar es recorrer toda la carretera, así que cada boca de cada losa toca la boca de otra. Yendo de arriba abajo y
    /// de izquierda a derecha, los lados norte y oeste de una celda ya se saben, y una recta o una curva solo tienen
    /// entonces una forma de quedar. Por eso se puede mirar todo sin dejar nada fuera.
    /// Lados: norte 1, este 2, sur 4, oeste 8. Meterse en un hoyo negro (o salir de él) es el «lado» 16.
    /// </remarks>
    sealed class Buscador
    {
        public sealed class Forma
        {
            /// <summary>Cómo se ve el tablero ganado: letra y máscara de cada celda.</summary>
            public string Aspecto;
            /// <summary>Movimientos desde donde se preguntó, o -1 si no se puede llegar hasta ahí.</summary>
            public int Movimientos;
        }

        public readonly string Id;
        public readonly int Ancho, Alto, Salida, Meta, Minimo, Limite, Dificultad;
        public readonly char[] Tipo;
        public readonly int[] Inicio;
        public readonly string AspectoFinal;
        public readonly int[] Paradas;
        public readonly int[][] Cadenas;
        /// <summary>De las que hay guardadas: de dónde a dónde va cada losa suelta.</summary>
        public readonly int[][] Viajes;
        public readonly bool Terror;
        /// <summary>El otro hoyo negro de la pareja, o -1.</summary>
        public readonly int[] Pareja;
        const int Hoyo = 16;
        public int Celdas => Ancho * Alto;

        static readonly int[] Codos = { 3, 6, 12, 9 };

        public Buscador(string linea)
        {
            string[] p = linea.Split('|');
            Id = p[0];
            Terror = Id[0] == 'T';
            int[] n = p.Skip(1).Take(6).Select(int.Parse).ToArray();
            (Ancho, Alto, Salida, Meta, Minimo, Limite) = (n[0], n[1], n[2], n[3], n[4], n[5]);
            Tipo = Enumerable.Range(0, Celdas).Select(i => p[7][3 * i]).ToArray();
            Inicio = Enumerable.Range(0, Celdas).Select(i => Convert.ToInt32(p[7].Substring(3 * i + 1, 1), 16)).ToArray();
            int[] fin = Enumerable.Range(0, Celdas).Select(i => Convert.ToInt32(p[7].Substring(3 * i + 2, 1), 16)).ToArray();
            Paradas = Numeros(p[8], ',');
            Cadenas = p[9] == "" ? new int[0][] : p[9].Split(',').Select(x => Numeros(x, '-')).ToArray();
            Viajes = p[10] == "" ? new int[0][] : p[10].Split(',').Select(x => Numeros(x, '>')).ToArray();
            Dificultad = int.Parse(p[11]);
            Pareja = Enumerable.Repeat(-1, Celdas).ToArray();
            if (p.Length > 12)
                foreach (int[] x in p[12].Split(',').Select(x => Numeros(x, '-'))) (Pareja[x[0]], Pareja[x[1]]) = (x[1], x[0]);
            char[] tipoFin = (char[])Tipo.Clone();
            foreach (int[] v in Viajes) (tipoFin[v[0]], fin[v[0]]) = ('h', 0);
            foreach (int[] v in Viajes) (tipoFin[v[1]], fin[v[1]]) = ('d', Convert.ToInt32(p[7].Substring(3 * v[0] + 2, 1), 16));
            AspectoFinal = Aspecto(tipoFin, fin);
        }

        static int[] Numeros(string t, char por) => t == "" ? new int[0] : t.Split(por).Select(int.Parse).ToArray();

        static bool Recta(int m) => m == 5 || m == 10;
        static bool Via(char t) => t != '.' && t != '~' && t != 'h';
        static bool Redonda(char t) => t == 'g' || t == 'c';

        int Vecina(int c, int lado)
        {
            int f = c / Ancho, k = c % Ancho;
            switch (lado)
            {
                case 1: return f > 0 ? c - Ancho : -1;
                case 2: return k < Ancho - 1 ? c + 1 : -1;
                case 4: return f < Alto - 1 ? c + Ancho : -1;
                default: return k > 0 ? c - 1 : -1;
            }
        }

        static int Enfrente(int lado) => lado < 4 ? lado * 4 : lado / 4;
        static int Derecha(int m) => (m << 1 | m >> 3) & 15;

        static string Aspecto(char[] tipo, int[] m)
        {
            var b = new System.Text.StringBuilder();
            for (int i = 0; i < tipo.Length; i++)
                b.Append(tipo[i]).Append(tipo[i] == 'b' ? "01"[Array.IndexOf(Codos, m[i]) % 2] : m[i].ToString("x")[0]); // una doble se ve igual dada media vuelta
            return b.ToString();
        }

        /// <summary>Las formas de ganar desde el principio.</summary>
        public List<Forma> Formas() => Formas(Tipo, Inicio, new bool[Celdas]);

        /// <summary>Las formas de ganar desde cualquier estado, también las que están fuera de alcance.</summary>
        public List<Forma> Formas(IReadOnlyList<char> tipo, IReadOnlyList<int> mascara, IReadOnlyList<bool> gastada)
        {
            var r = new Dictionary<string, Forma>();
            int[] sueltas = Enumerable.Range(0, Celdas).Where(c => tipo[c] == 'd').ToArray();
            foreach (KeyValuePair<string, int> sitio in Sitios(tipo, sueltas))
            {
                char[] t = tipo.ToArray();
                int[] m = mascara.ToArray(), donde = sitio.Key == "" ? new int[0] : sitio.Key.Split(' ').Select(int.Parse).ToArray();
                foreach (int c in sueltas) (t[c], m[c]) = ('h', 0);
                for (int i = 0; i < donde.Length; i++) (t[donde[i]], m[donde[i]]) = ('d', mascara[sueltas[i]]);
                foreach (int[] fin in Completos(t, m))
                {
                    int coste = Giros(t, m, fin, gastada), total = coste < 0 ? -1 : coste + sitio.Value;
                    string a = Aspecto(t, fin);
                    if (!r.TryGetValue(a, out Forma f)) r.Add(a, new Forma { Aspecto = a, Movimientos = total });
                    else if (total >= 0 && (f.Movimientos < 0 || total < f.Movimientos)) f.Movimientos = total;
                }
            }
            return r.Values.ToList();
        }

        /// <summary>Dónde puede estar cada losa suelta y cuántos deslizamientos pide, todas a la vez (se estorban entre ellas).</summary>
        Dictionary<string, int> Sitios(IReadOnlyList<char> tipo, int[] sueltas)
        {
            var vistos = new Dictionary<string, int> { [string.Join(" ", sueltas)] = 0 };
            var cola = new Queue<int[]>();
            cola.Enqueue(sueltas);
            while (cola.Count > 0)
            {
                int[] s = cola.Dequeue();
                int van = vistos[string.Join(" ", s)];
                for (int i = 0; i < s.Length; i++)
                    for (int lado = 1; lado < 16; lado *= 2)
                    {
                        int v = Vecina(s[i], lado);
                        if (v < 0 || (tipo[v] != 'h' && tipo[v] != 'd') || s.Contains(v)) continue;
                        int[] otra = (int[])s.Clone();
                        otra[i] = v;
                        string k = string.Join(" ", otra);
                        if (vistos.ContainsKey(k)) continue;
                        vistos.Add(k, van + 1);
                        cola.Enqueue(otra);
                    }
            }
            return vistos;
        }

        /// <summary>Todas las maneras de orientar las losas de ese tablero que ganan.</summary>
        IEnumerable<int[]> Completos(char[] t, int[] m)
        {
            var bocas = new int[Celdas];
            foreach (bool _ in Encajar(0, t, m, bocas))
                foreach (int[] fin in Recorridos(t, m, (int[])bocas.Clone()))
                    yield return fin;
        }

        /// <summary>Reparte las bocas celda por celda. Solo hay que elegir en las redondas.</summary>
        IEnumerable<bool> Encajar(int c, char[] t, int[] m, int[] bocas)
        {
            if (c == Celdas)
            {
                yield return true;
                yield break;
            }
            int arriba = Vecina(c, 1), izquierda = Vecina(c, 8);
            int norte = arriba >= 0 && (bocas[arriba] & 4) != 0 ? 1 : 0, oeste = izquierda >= 0 && (bocas[izquierda] & 2) != 0 ? 8 : 0;
            for (int resto = 0; resto < 4; resto++)
            {
                int b = norte | oeste | ((resto & 1) != 0 ? 2 : 0) | ((resto & 2) != 0 ? 4 : 0);
                if ((b & 2) != 0 && Vecina(c, 2) < 0 || (b & 4) != 0 && Vecina(c, 4) < 0) continue;
                if (!Vale(t[c], m[c], b)) continue;
                // Dos redondas pegadas siempre están unidas: las dos abren por todos los lados.
                if (Redonda(t[c]) && (arriba >= 0 && Redonda(t[arriba]) && norte == 0 || izquierda >= 0 && Redonda(t[izquierda]) && oeste == 0)) continue;
                bocas[c] = b;
                foreach (bool x in Encajar(c + 1, t, m, bocas)) yield return x;
            }
        }

        static bool Vale(char t, int m, int b)
        {
            switch (t)
            {
                case '.': case '~': case 'h': return b == 0;
                case 'f': case 'p': case 's': case 'o': return b == m;
                case 'x': case 'b': return b == 15;
                case 'g': case 'c': return b == 3 || b == 6 || b == 12 || b == 9 || b == 5 || b == 10;
                default: return Recta(m) ? Recta(b) : Codos.Contains(b); // m, r, d
            }
        }

        /// <summary>Sale el bus. En cada losa doble hay que probar los dos lados.</summary>
        IEnumerable<int[]> Recorridos(char[] t, int[] m, int[] bocas)
        {
            int[] dobles = Enumerable.Range(0, Celdas).Where(c => t[c] == 'b').ToArray();
            int hay = t.Sum(x => !Via(x) ? 0 : x == 'x' || x == 'b' ? 2 : 1);
            for (int caso = 0; caso < 1 << dobles.Length; caso++)
            {
                int[] fin = (int[])bocas.Clone();
                for (int i = 0; i < dobles.Length; i++) fin[dobles[i]] = (caso >> i & 1) == 0 ? 3 : 6;
                int c = Salida, entra = 0, pasos = 1, parada = 0;
                while (c != Meta && pasos <= hay)
                {
                    int sale;
                    if (t[c] == 'x') sale = Enfrente(entra);
                    else if (t[c] == 'b') sale = ((fin[c] & entra) != 0 ? fin[c] : 15 - fin[c]) - entra;
                    else if (t[c] == 'o') sale = entra == Hoyo ? fin[c] : Hoyo;
                    else sale = fin[c] - entra;
                    c = sale == Hoyo ? Pareja[c] : Vecina(c, sale);
                    entra = sale == Hoyo ? Hoyo : Enfrente(sale);
                    pasos++;
                    int k = Array.IndexOf(Paradas, c);
                    if (k < 0) continue;
                    if (k != parada) break;
                    parada++;
                }
                if (c != Meta || pasos != hay || parada != Paradas.Length) continue;
                for (int i = 0; i < Celdas; i++)
                    if (Redonda(t[i])) fin[i] = 0;
                yield return fin;
            }
        }

        /// <summary>Giros para pasar de unas máscaras a otras, o -1 si una agrietada no aguanta.</summary>
        int Giros(char[] t, int[] de, int[] a, IReadOnlyList<bool> gastada)
        {
            int total = 0;
            var enCadena = new HashSet<int>(Cadenas.SelectMany(x => x));
            for (int c = 0; c < Celdas; c++)
            {
                if ("mbrd".IndexOf(t[c]) < 0 || enCadena.Contains(c)) continue;
                int k = 0;
                for (int x = de[c]; !Igual(t[c], x, a[c]); x = Derecha(x)) k++;
                if (Terror && k == 3) k = 1;
                if (t[c] == 'r' && k > (gastada[c] ? 0 : 1)) return -1;
                total += k;
            }
            foreach (int[] cadena in Cadenas)
            {
                int k = GirosDeCadena(t, cadena, de, a);
                if (k < 0) return -1;
                total += k;
            }
            return total;
        }

        static bool Igual(char t, int a, int b) => a == b || t == 'b' && a == 15 - b;

        int GirosDeCadena(char[] t, int[] cadena, int[] de, int[] a)
        {
            int[] inicio = cadena.Select(c => de[c]).ToArray();
            var vistos = new Dictionary<string, int> { [string.Join(" ", inicio)] = 0 };
            var cola = new Queue<int[]>();
            cola.Enqueue(inicio);
            while (cola.Count > 0)
            {
                int[] s = cola.Dequeue();
                int van = vistos[string.Join(" ", s)];
                if (Enumerable.Range(0, s.Length).All(i => Igual(t[cadena[i]], s[i], a[cadena[i]]))) return van;
                for (int i = 0; i < s.Length; i++)
                    for (int giro = 1; giro <= (Terror ? 3 : 1); giro += 2)
                    {
                        int[] otra = (int[])s.Clone();
                        for (int j = Math.Max(0, i - 1); j <= Math.Min(s.Length - 1, i + 1); j++)
                            for (int k = 0; k < (j == i || !Terror ? giro : 4 - giro); k++) otra[j] = Derecha(otra[j]);
                        string clave = string.Join(" ", otra);
                        if (vistos.ContainsKey(clave)) continue;
                        vistos.Add(clave, van + 1);
                        cola.Enqueue(otra);
                    }
            }
            return -1;
        }

        /// <summary>
        /// Una manera de unir la salida con la meta dejando carretera sin pisar (con las sueltas donde empiezan), o null.
        /// El juego no puede darla por buena. <paramref name="seguro"/> es falso si se cansó de buscar.
        /// </summary>
        public int[] Atajo(int tope, out bool seguro)
        {
            int hay = Tipo.Sum(x => !Via(x) ? 0 : x == 'x' || x == 'b' ? 2 : 1), gasto = 0;
            var puesta = new int[Celdas]; // 0 = todavía sin decidir
            int[] hallado = null;
            bool Seguir(int c, int entra, int pasos, HashSet<int> pisadas)
            {
                if (++gasto > tope) return false;
                if (c == Meta)
                {
                    if (pasos >= hay) return false;
                    hallado = new int[Celdas];
                    for (int i = 0; i < Celdas; i++) hallado[i] = puesta[i] != 0 && "mrdb".IndexOf(Tipo[i]) >= 0 ? puesta[i] : Inicio[i];
                    return true;
                }
                foreach ((int sale, int queda) in Salidas(c, entra, puesta[c]))
                {
                    int v = sale == Hoyo ? Pareja[c] : Vecina(c, sale), llega = sale == Hoyo ? Hoyo : Enfrente(sale);
                    if (v < 0 || sale != Hoyo && !Recibe(v, llega, puesta[v])) continue;
                    int paso = v * 2 + (Tipo[v] == 'x' ? (llega == 2 || llega == 8 ? 1 : 0) : Tipo[v] == 'b' ? (puesta[v] != 0 && (puesta[v] & llega) == 0 ? 1 : 0) : 0);
                    if (!pisadas.Add(paso)) continue;
                    int antes = puesta[c];
                    puesta[c] = queda;
                    bool si = Seguir(v, llega, pasos + 1, pisadas);
                    pisadas.Remove(paso);
                    if (si) return true;
                    puesta[c] = antes;
                }
                return false;
            }
            Seguir(Salida, 0, 1, new HashSet<int> { Salida * 2 });
            seguro = gasto <= tope;
            return hallado;
        }

        IEnumerable<(int sale, int queda)> Salidas(int c, int entra, int puesta)
        {
            if (Tipo[c] == 'o')
            {
                yield return (entra == Hoyo ? Inicio[c] : Hoyo, Inicio[c]);
                yield break;
            }
            for (int s = 1; s < 16; s *= 2)
            {
                if (s == entra) continue;
                int b = s | entra;
                switch (Tipo[c])
                {
                    case 's': if (Inicio[c] == s) yield return (s, s); break;
                    case 'f': case 'p': if (Inicio[c] == b) yield return (s, b); break;
                    case 'x': if (Recta(b)) yield return (s, 15); break;
                    case 'g': case 'c': yield return (s, 15); break;
                    case 'b': if (Codos.Contains(b) && (puesta == 0 || puesta == b || puesta == 15 - b)) yield return (s, puesta == 0 ? b : puesta); break;
                    default: if (Recta(b) == Recta(Inicio[c])) yield return (s, b); break;
                }
            }
        }

        bool Recibe(int v, int llega, int puesta) => Tipo[v] == 's' || Tipo[v] == 'f' || Tipo[v] == 'p' || Tipo[v] == 'o' ? (Inicio[v] & llega) != 0 : Via(Tipo[v]);
    }
}
