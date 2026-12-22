using System.Collections.Generic;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Todo el arte importado, por nombre. Lo llena «Ruta 13 > Actualizar arte».
    public sealed class CatalogoArte : ScriptableObject
    {
        public List<GameObject> modelos = new();
        public List<Texture2D> laminas = new();
        public List<Sprite> iconos = new();
        public List<Material> materiales = new();
        public Ruta13.Sonido.BancoDeSonido sonidos;

        static CatalogoArte uno;
        public static CatalogoArte Uno => uno ? uno : uno = Resources.Load<CatalogoArte>("CatalogoArte");

        Dictionary<string, Object> indice;
        T Busca<T>(string n) where T : Object
        {
            if (indice == null)
            {
                indice = new Dictionary<string, Object>();
                foreach (var m in modelos) if (m) indice["m:" + m.name] = m;
                foreach (var l in laminas) if (l) indice["l:" + l.name] = l;
                foreach (var s in iconos) if (s) indice["i:" + s.name] = s;
                foreach (var m in materiales) if (m) indice["t:" + m.name] = m;
            }
            string k = (typeof(T) == typeof(GameObject) ? "m:" : typeof(T) == typeof(Texture2D) ? "l:" : typeof(T) == typeof(Sprite) ? "i:" : "t:") + n;
            return indice.TryGetValue(k, out var o) ? o as T : null;
        }

        public static bool Hay(string modelo) => Uno != null && Uno.Busca<GameObject>(modelo) != null;
        public static Texture2D Lamina(string n) => Uno ? Uno.Busca<Texture2D>(n) : null;
        public static Sprite Icono(string n) => Uno ? Uno.Busca<Sprite>(n) : null;
        public static Ruta13.Sonido.BancoDeSonido Sonidos => Uno ? Uno.sonidos : null;
        public static Material Material(string n) => Uno ? Uno.Busca<Material>(n) : null;

        static readonly HashSet<string> avisados = new();
        public static GameObject Crear(string modelo, Transform padre, Vector3 pos, float giro = 0, float escala = 1)
        {
            var m = Uno ? Uno.Busca<GameObject>(modelo) : null;
            GameObject g;
            if (m == null)
            {
                if (avisados.Add(modelo)) Debug.LogWarning("[Ruta 13] Falta el modelo " + modelo);
                g = new GameObject(modelo + " (falta)");
                g.transform.SetParent(padre, false);
            }
            else { g = Instantiate(m, padre, false); g.name = modelo; foreach (var t in g.GetComponentsInChildren<Transform>(true)) if (t.name.StartsWith("Contacto")) t.gameObject.SetActive(false); } // sin sombras pintadas
            g.transform.localPosition = pos;
            g.transform.localRotation = Quaternion.Euler(0, giro, 0);
            g.transform.localScale = Vector3.one * escala;
            return g;
        }

        void OnEnable() => indice = null;
    }
}
