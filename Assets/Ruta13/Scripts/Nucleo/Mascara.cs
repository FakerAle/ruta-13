namespace Ruta13.Nucleo
{
    /// <summary>
    /// Conexiones de una celda: norte 1, este 2, sur 4, oeste 8, sumadas (pág. 19). Una dirección es un
    /// número de 0 a 3 (N, E, S, O) y su bit es <c>1 &lt;&lt; dir</c>.
    /// </summary>
    public static class Mascara
    {
        public const int Norte = 1, Este = 2, Sur = 4, Oeste = 8;
        public const int Vertical = Norte | Sur, Horizontal = Este | Oeste, Cruce = 15;

        /// <summary>Gira 90° a la derecha tantas veces como se pida (N → E → S → O → N).</summary>
        public static int Girar(int m, int veces = 1)
        {
            veces &= 3;
            return ((m << veces) | (m >> (4 - veces))) & 15;
        }

        /// <summary>Celda vecina hacia <paramref name="dir"/> o -1 si se sale. Nunca pasa de una fila a la siguiente.</summary>
        public static int Vecina(Nivel n, int celda, int dir) => Vecina(n.Ancho, n.Alto, celda, dir);

        public static int Vecina(int ancho, int alto, int celda, int dir)
        {
            if (celda < 0 || celda >= ancho * alto) return -1;
            int fila = celda / ancho, columna = celda % ancho;
            switch (dir)
            {
                case 0: return fila > 0 ? celda - ancho : -1;
                case 1: return columna < ancho - 1 ? celda + 1 : -1;
                case 2: return fila < alto - 1 ? celda + ancho : -1;
                case 3: return columna > 0 ? celda - 1 : -1;
                default: return -1;
            }
        }

        public static int Opuesta(int dir) => (dir + 2) & 3;

        public static int Bit(int dir) => 1 << dir;

        public static bool Tiene(int m, int dir) => (m & (1 << dir)) != 0;

        /// <summary>Cuántas salidas tiene la pieza.</summary>
        public static int Salidas(int m) => (m & 1) + ((m >> 1) & 1) + ((m >> 2) & 1) + ((m >> 3) & 1);

        public static bool EsRecta(int m) => m == Vertical || m == Horizontal;

        public static bool EsCodo(int m) => m == 3 || m == 6 || m == 12 || m == 9;

        /// <summary>Toques para pasar de una orientación a otra (0 a 3), o -1 si no es la misma pieza.</summary>
        public static int ToquesEntre(int desde, int hasta)
        {
            for (int t = 0; t < 4; t++)
                if (Girar(desde, t) == hasta) return t;
            return -1;
        }
    }
}
