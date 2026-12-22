using System.Collections.Generic;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Losas ya armadas (base, via y adornos en una sola malla), una por clase: se copian en vez de volver a unirlas.
    static class Moldes
    {
        static readonly Dictionary<string, GameObject> hechos = new(); static Transform raiz;

        /// via: Recta (norte-sur), Codo (norte-este) o Doble (norte-este y sur-oeste).
        public static GameObject Losa(string via, string losa, string encima, Paisaje paisaje, Transform padre)
        {
            string k = via + losa + encima + paisaje.Clave; if (!hechos.TryGetValue(k, out var m) || !m)
            {
                if (!raiz) { raiz = new GameObject("Moldes").transform; raiz.gameObject.SetActive(false); }
                var t = new GameObject("Molde").transform; CatalogoArte.Crear(CatalogoArte.Hay(losa) ? losa : "Losa_Movil", t, Vector3.zero); float y = Tablero.AlturaLosa;
                string codo = paisaje.Pieza("Via_Codo"); if (via == "Doble") { CatalogoArte.Crear(codo, t, new Vector3(0, y, 0)); CatalogoArte.Crear(codo, t, new Vector3(0, y + 0.0015f, 0), 180); } else CatalogoArte.Crear(paisaje.Pieza("Via_" + via), t, new Vector3(0, y, 0));
                if (encima.Length > 0 && CatalogoArte.Hay(encima)) CatalogoArte.Crear(encima, t, Vector3.zero);
                m = Juntar.Todo(t, false); if (!m) m = new GameObject("Vacia"); m.name = "Losa"; m.transform.SetParent(raiz, false); paisaje.Vestir(m); Object.Destroy(t.gameObject); hechos[k] = m;
            }
            var g = Object.Instantiate(m, padre, false); g.name = "Losa"; return g;
        }
    }
}
