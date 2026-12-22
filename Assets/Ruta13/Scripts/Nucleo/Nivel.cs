using System;
using System.Collections.Generic;
using System.Globalization;

namespace Ruta13.Nucleo
{
    /// <summary>Qué hay en una celda.</summary>
    public enum Clase
    {
        /// <summary>Monte: no hay vía y no la habrá.</summary>
        Terreno,
        /// <summary>Agua: solo se cruza por el puente.</summary>
        Rio,
        /// <summary>Carretera que no gira.</summary>
        Fija,
        /// <summary>Losa que gira.</summary>
        Movil,
        /// <summary>Losa con dos curvas: el viaje pasa dos veces, una por cada curva.</summary>
        Doble,
        /// <summary>Losa agrietada: aguanta un solo movimiento.</summary>
        Fragil,
        /// <summary>Losa suelta: gira y además se desliza a un hueco vecino.</summary>
        Suelta,
        /// <summary>Hueco a donde puede ir una losa suelta.</summary>
        Hueco,
        Puente,
        /// <summary>Se pasa dos veces, una en cada sentido.</summary>
        Cruce,
        /// <summary>Vía redonda: se entra por cualquier lado y se sale por cualquier otro.</summary>
        Glorieta,
        /// <summary>Glorieta con una casa en la mitad: ahí espera gente.</summary>
        Casita,
        /// <summary>Salida o meta.</summary>
        Punta,
        /// <summary>Hoyo negro: va en pareja. El bus se hunde en uno y sale por el otro.</summary>
        Agujero
    }

    /// <summary>Lo que se le puede pedir a una losa. En la historia solo existe <see cref="Derecha"/>.</summary>
    public enum Accion { Derecha, Izquierda, Norte, Este, Sur, Oeste }

    /// <summary>Un tablero tal como viene en tableros.txt. No cambia nunca: lo que se mueve vive en <see cref="Intento"/>.</summary>
    public sealed class Nivel
    {
        public string Id { get; }
        public Viaje Viaje { get; }
        public bool EsExtra { get; }
        /// <summary>1 a 1000 en la historia, 1 a 150 en La curva 32, 1 a 100 en Ruta 3013, 1 a 10 en las rutas extra.</summary>
        public int Numero { get; }
        public int Capitulo { get; }
        public int Ancho { get; }
        public int Alto { get; }
        public int Salida { get; }
        public int Meta { get; }
        /// <summary>Movimientos de la solución más corta desde el tablero inicial.</summary>
        public int Minimo { get; }
        /// <summary>Movimientos que se dan al empezar.</summary>
        public int Limite { get; }
        /// <summary>Medida del generador: cuánto hay que razonar.</summary>
        public int Dificultad { get; }
        public int Celdas => Ancho * Alto;
        public IReadOnlyList<Clase> Clases { get; }
        /// <summary>Orientación inicial de cada celda. La de una losa doble es la de una de sus curvas.</summary>
        public IReadOnlyList<int> Mascaras { get; }
        /// <summary>Celdas con una losa que se puede mover, como empiezan.</summary>
        public IReadOnlyList<int> Moviles { get; }
        /// <summary>Paradas (u hojas en el modo de terror) en el orden en que hay que pasar.</summary>
        public IReadOnlyList<int> Paradas { get; }
        /// <summary>Losas amarradas: al girar una giran también las que tiene al lado en la cadena.</summary>
        public IReadOnlyList<IReadOnlyList<int>> Cadenas { get; }
        /// <summary>De dónde a dónde va cada losa suelta en la solución.</summary>
        public IReadOnlyList<(int de, int a)> Sueltas { get; }
        /// <summary>Parejas de hoyos negros (solo en Ruta 3013).</summary>
        public IReadOnlyList<(int a, int b)> Agujeros { get; }
        /// <summary>Carretera que tiene que recorrer el bus: una por losa y dos por cruce o losa doble.</summary>
        public int Tramos { get; }
        /// <summary>Último nivel del capítulo.</summary>
        public bool CierraCapitulo { get; }
        /// <summary>En La curva 32 se elige hacia dónde va cada losa.</summary>
        public bool SeElige => Viaje == Viaje.Curva32;

        internal readonly Clase[] clases, clasesFin;
        internal readonly int[] mascaras, mascarasFin; // mascarasFin: la única solución
        readonly int[] parada, cadena, pareja;
        internal int[] orden; // losas de la solución en orden de marcha; lo llena el solucionador

        public Nivel(string linea)
        {
            string[] p = (linea ?? "").Split('|');
            if (p.Length < 12) throw new FormatException("Tablero cortado: " + (linea == null ? "" : linea.Substring(0, Math.Min(20, linea.Length))));
            Id = p[0];
            (char tipo, int numero) = Viajes.Partir(Id);
            Numero = numero;
            EsExtra = tipo == 'X';
            Viaje = Viajes.De(Id);
            Capitulo = Viajes.CapituloDe(Id);
            CierraCapitulo = Viajes.CierraCapitulo(Id);
            Ancho = Entero(p[1]);
            Alto = Entero(p[2]);
            Salida = Entero(p[3]);
            Meta = Entero(p[4]);
            Minimo = Entero(p[5]);
            Limite = Entero(p[6]);
            Dificultad = Entero(p[11]);
            string t = p[7];
            if (Ancho < 1 || Alto < 1 || t.Length != Celdas * 3) throw Mal("el tamaño no cuadra con las celdas");

            clases = new Clase[Celdas];
            mascaras = new int[Celdas];
            mascarasFin = new int[Celdas];
            var moviles = new List<int>();
            for (int c = 0; c < Celdas; c++)
            {
                clases[c] = ClaseDe(t[c * 3]);
                mascaras[c] = Hex(t[c * 3 + 1]);
                mascarasFin[c] = Hex(t[c * 3 + 2]);
                if (!CuadraMascara(clases[c], mascaras[c]) || !CuadraMascara(clases[c], mascarasFin[c])) throw Mal("máscara de la celda " + c);
                if (SeMueve(clases[c])) moviles.Add(c);
                else if (mascaras[c] != mascarasFin[c]) throw Mal("se movió una fija: " + c);
                if (Mascara.ToquesEntre(mascaras[c], mascarasFin[c]) < 0) throw Mal("cambia de pieza: " + c);
                Tramos += Veces(clases[c]);
            }
            Clases = Array.AsReadOnly(clases);
            Mascaras = Array.AsReadOnly(mascaras);
            Moviles = moviles.AsReadOnly();
            if (!Dentro(Salida) || !Dentro(Meta) || Salida == Meta || clases[Salida] != Clase.Punta || clases[Meta] != Clase.Punta) throw Mal("salida o meta");

            parada = new int[Celdas];
            cadena = new int[Celdas];
            for (int c = 0; c < Celdas; c++) parada[c] = cadena[c] = -1;
            int[] paradas = Enteros(p[8], ',');
            for (int i = 0; i < paradas.Length; i++)
            {
                if (!Dentro(paradas[i]) || parada[paradas[i]] >= 0 || Veces(clases[paradas[i]]) != 1) throw Mal("parada " + i);
                parada[paradas[i]] = i;
            }
            Paradas = Array.AsReadOnly(paradas);

            var cadenas = new List<IReadOnlyList<int>>();
            if (p[9].Length > 0)
                foreach (string s in p[9].Split(','))
                {
                    int[] l = Enteros(s, '-');
                    if (l.Length < 2) throw Mal("cadena de una losa");
                    foreach (int c in l)
                    {
                        if (!Dentro(c) || cadena[c] >= 0 || (clases[c] != Clase.Movil && clases[c] != Clase.Doble)) throw Mal("cadena en " + c);
                        cadena[c] = cadenas.Count;
                    }
                    cadenas.Add(Array.AsReadOnly(l));
                }
            Cadenas = cadenas.AsReadOnly();

            var sueltas = new List<(int, int)>();
            clasesFin = (Clase[])clases.Clone();
            if (p[10].Length > 0)
                foreach (string s in p[10].Split(','))
                {
                    int[] l = Enteros(s, '>');
                    if (l.Length != 2 || !Dentro(l[0]) || !Dentro(l[1]) || clases[l[0]] != Clase.Suelta || clases[l[1]] != Clase.Hueco) throw Mal("losa suelta " + s);
                    sueltas.Add((l[0], l[1]));
                    clasesFin[l[0]] = Clase.Hueco;
                    clasesFin[l[1]] = Clase.Suelta;
                    mascarasFin[l[1]] = mascarasFin[l[0]];
                    mascarasFin[l[0]] = 0;
                }
            Sueltas = sueltas.AsReadOnly();

            pareja = new int[Celdas];
            for (int c = 0; c < Celdas; c++) pareja[c] = -1;
            var agujeros = new List<(int, int)>();
            if (p.Length > 12 && p[12].Length > 0)
                foreach (string s in p[12].Split(','))
                {
                    int[] l = Enteros(s, '-');
                    if (l.Length != 2 || l[0] == l[1]) throw Mal("hoyos " + s);
                    foreach (int c in l)
                        if (!Dentro(c) || clases[c] != Clase.Agujero || pareja[c] >= 0) throw Mal("hoyo en " + c);
                    pareja[l[0]] = l[1];
                    pareja[l[1]] = l[0];
                    agujeros.Add((l[0], l[1]));
                }
            for (int c = 0; c < Celdas; c++)
                if (clases[c] == Clase.Agujero && pareja[c] < 0) throw Mal("hoyo sin pareja: " + c);
            Agujeros = agujeros.AsReadOnly();
        }

        public bool Dentro(int celda) => celda >= 0 && celda < Celdas;
        /// <summary>Empieza con una losa que se puede mover.</summary>
        public bool EsMovil(int celda) => Dentro(celda) && SeMueve(clases[celda]);
        public bool EsPuente(int celda) => Dentro(celda) && clases[celda] == Clase.Puente;
        /// <summary>0 para la parada 1, 1 para la 2… o -1 si no hay parada.</summary>
        public int IndiceParada(int celda) => Dentro(celda) ? parada[celda] : -1;
        /// <summary>Cadena a la que está amarrada la losa, o -1.</summary>
        public int CadenaDe(int celda) => Dentro(celda) ? cadena[celda] : -1;
        /// <summary>Hoyo por el que se sale al entrar en ese, o -1 si ahí no hay hoyo.</summary>
        public int ParejaDe(int celda) => Dentro(celda) ? pareja[celda] : -1;
        public int Fila(int celda) => celda / Ancho;
        public int Columna(int celda) => celda % Ancho;

        public static bool SeMueve(Clase c) => c == Clase.Movil || c == Clase.Doble || c == Clase.Fragil || c == Clase.Suelta;
        public static bool TieneVia(Clase c) => c != Clase.Terreno && c != Clase.Rio && c != Clase.Hueco;
        /// <summary>Redonda: se entra y se sale por cualquier lado.</summary>
        public static bool EsRedonda(Clase c) => c == Clase.Glorieta || c == Clase.Casita;
        /// <summary>Cuántas veces pasa el bus por ahí.</summary>
        public static int Veces(Clase c) => !TieneVia(c) ? 0 : c == Clase.Cruce || c == Clase.Doble ? 2 : 1;

        public override string ToString() => Id;

        static bool CuadraMascara(Clase c, int m)
        {
            switch (c)
            {
                case Clase.Terreno: case Clase.Rio: case Clase.Hueco: case Clase.Glorieta: case Clase.Casita: return m == 0;
                case Clase.Cruce: return m == Mascara.Cruce;
                case Clase.Punta: case Clase.Agujero: return Mascara.Salidas(m) == 1;
                case Clase.Puente: return Mascara.EsRecta(m);
                case Clase.Doble: return Mascara.EsCodo(m);
                default: return Mascara.EsRecta(m) || Mascara.EsCodo(m);
            }
        }

        Clase ClaseDe(char c)
        {
            switch (c)
            {
                case '.': return Clase.Terreno;
                case '~': return Clase.Rio;
                case 'f': return Clase.Fija;
                case 'm': return Clase.Movil;
                case 'b': return Clase.Doble;
                case 'r': return Clase.Fragil;
                case 'd': return Clase.Suelta;
                case 'h': return Clase.Hueco;
                case 'p': return Clase.Puente;
                case 'x': return Clase.Cruce;
                case 'g': return Clase.Glorieta;
                case 'c': return Clase.Casita;
                case 's': return Clase.Punta;
                case 'o': return Clase.Agujero;
                default: throw Mal("celda desconocida «" + c + "»");
            }
        }

        int Hex(char c) => c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : throw Mal("máscara «" + c + "»");
        int Entero(string s) => int.TryParse(s, NumberStyles.None, CultureInfo.InvariantCulture, out int n) ? n : throw Mal("número «" + s + "»");

        int[] Enteros(string s, char por)
        {
            if (s.Length == 0) return Array.Empty<int>();
            string[] p = s.Split(por);
            var r = new int[p.Length];
            for (int i = 0; i < r.Length; i++) r[i] = Entero(p[i]);
            return r;
        }

        FormatException Mal(string que) => new FormatException(Id + ": " + que);
    }

    /// <summary>Todos los tableros. Al abrir solo apunta dónde está cada uno; los arma cuando se piden.</summary>
    public sealed class Catalogo
    {
        readonly string texto;
        readonly Dictionary<string, (int desde, int largo)> donde = new Dictionary<string, (int, int)>();
        readonly Dictionary<string, Nivel> armados = new Dictionary<string, Nivel>();
        public IReadOnlyList<string> Ids { get; }

        Catalogo(string texto)
        {
            this.texto = texto ?? throw new ArgumentNullException(nameof(texto));
            var ids = new List<string>();
            for (int i = 0; i < texto.Length;)
            {
                int fin = texto.IndexOf('\n', i);
                if (fin < 0) fin = texto.Length;
                int hasta = fin > i && texto[fin - 1] == '\r' ? fin - 1 : fin;
                if (hasta > i)
                {
                    int barra = texto.IndexOf('|', i, hasta - i);
                    if (barra < 0) throw new FormatException("tableros.txt: una línea sin nivel");
                    string id = texto.Substring(i, barra - i);
                    Viajes.Partir(id);
                    if (donde.ContainsKey(id)) throw new FormatException("tableros.txt: " + id + " está dos veces");
                    donde.Add(id, (i, hasta - i));
                    ids.Add(id);
                }
                i = fin + 1;
            }
            Ids = ids.AsReadOnly();
        }

        public static Catalogo Leer(string texto) => new Catalogo(texto);

        public bool Existe(string id) => id != null && donde.ContainsKey(id);

        /// <summary>El tablero, o null si no existe.</summary>
        public Nivel Buscar(string id)
        {
            if (id == null) return null;
            if (armados.TryGetValue(id, out Nivel n)) return n;
            if (!donde.TryGetValue(id, out (int desde, int largo) d)) return null;
            n = new Nivel(texto.Substring(d.desde, d.largo));
            if (armados.Count > 60) armados.Clear(); // nadie necesita cientos a la vez
            armados[id] = n;
            return n;
        }
    }
}
