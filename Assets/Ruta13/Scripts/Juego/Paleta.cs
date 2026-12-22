using UnityEngine;

namespace Ruta13.Juego
{
    /// Colores del juego en un solo sitio. Noche azul, faroles ambar, verde menta para «conectado».
    public static class Paleta
    {
        public static Color H(string hex) { ColorUtility.TryParseHtmlString(hex, out var c); return c; }
        public static Color A(Color c, float a) { c.a = a; return c; }

        public static readonly Color Noche = H("#071B2B");
        public static readonly Color Marino = H("#0B1838");
        public static readonly Color MarinoClaro = H("#172A57");
        public static readonly Color MarinoHondo = H("#060D22");
        public static readonly Color Filo = H("#6F8BD8");
        public static readonly Color Oro = H("#FFC43D");
        public static readonly Color OroClaro = H("#FFE08A");
        public static readonly Color OroHondo = H("#E58A12");
        public static readonly Color FiloOro = H("#C9973F");
        public static readonly Color Menta = H("#74F2AE");
        public static readonly Color MentaHonda = H("#1C8F63");
        public static readonly Color Blanco = H("#FFFDF5");
        public static readonly Color Gris = H("#A9B7D6");
        public static readonly Color Tinta = H("#0A1430");
        public static readonly Color Teja = H("#E2553A");
        public static readonly Color Cereza = H("#E5283B");
        public static readonly Color Luna = H("#8FB4FF");
        public static readonly Color Farol = H("#FFB347");
    }
}
