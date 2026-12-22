using System;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Texturas y mallas pequenas generadas por codigo: halo, anillo de marco, flecha de giro, punto.
    public static class Formas
    {
        static Texture2D halo, anillo, flecha, punto, gota, lluvia;

        static Texture2D Hacer(int n, Func<float, float, float> f, bool mips = true)
        {
            var t = new Texture2D(n, n, TextureFormat.RGBA32, mips, true) { wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave, anisoLevel = 2 };
            var px = new Color32[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                    px[y * n + x] = new Color32(255, 255, 255, (byte)(Mathf.Clamp01(f((x + 0.5f) / n * 2 - 1, (y + 0.5f) / n * 2 - 1)) * 255));
            t.SetPixels32(px); t.Apply(mips, true);
            return t;
        }

        static float Caja(float x, float y, float b, float r) { float qx = Mathf.Abs(x) - b + r, qy = Mathf.Abs(y) - b + r; return Mathf.Min(Mathf.Max(qx, qy), 0) + new Vector2(Mathf.Max(qx, 0), Mathf.Max(qy, 0)).magnitude - r; }

        public static Texture2D Halo => halo ? halo : halo = Hacer(128, (x, y) => { float d = 1 - Mathf.Sqrt(x * x + y * y); return d <= 0 ? 0 : d * d * (3 - 2 * d) * 0.55f + Mathf.Pow(d, 5) * 0.45f; });
        /// Resplandor de un marco cuadrado redondeado; el cuadrado ocupa 1/1.4 de la textura.
        public static Texture2D Anillo => anillo ? anillo : anillo = Hacer(256, (x, y) => { float d = Caja(x, y, 0.70f, 0.13f); return Mathf.Exp(-Mathf.Abs(d) * (d > 0 ? 11f : 17f)) * Mathf.Clamp01(3 - Mathf.Max(Mathf.Abs(x), Mathf.Abs(y)) * 3); });
        public static Texture2D Punto => punto ? punto : punto = Hacer(64, (x, y) => { float d = Mathf.Sqrt(x * x + y * y); return Mathf.Clamp01((0.52f - d) * 14) + Mathf.Pow(Mathf.Clamp01(1 - d), 2) * 0.5f; });
        public static Texture2D Gota => gota ? gota : gota = Hacer(64, (x, y) => { float d = Mathf.Sqrt(x * x + y * y); return Mathf.Exp(-Mathf.Pow((d - 0.72f) * 11, 2)); });
        public static Texture2D Lluvia => lluvia ? lluvia : lluvia = Hacer(32, (x, y) => Mathf.Clamp01(1 - Mathf.Abs(x) * 5) * Mathf.Clamp01(1 - y * y));

        public static Texture2D Flecha => flecha ? flecha : flecha = Hacer(128, (x, y) =>
        {
            float r = Mathf.Sqrt(x * x + y * y), a = Mathf.Atan2(y, x) * Mathf.Rad2Deg; if (a < 0) a += 360;
            float arco = Mathf.Abs(r - 0.55f) - 0.105f; float v = a > 52 && a < 338 ? Mathf.Clamp01(-arco * 40 + 0.5f) : 0;
            // Punta de flecha en el extremo de los 52 grados, mirando en sentido horario.
            float ang = 50 * Mathf.Deg2Rad; float cx = Mathf.Cos(ang) * 0.55f, cy = Mathf.Sin(ang) * 0.55f;
            float tx = Mathf.Sin(ang), ty = -Mathf.Cos(ang); float nx = Mathf.Cos(ang), ny = Mathf.Sin(ang);
            float u = (x - cx) * tx + (y - cy) * ty, w = (x - cx) * nx + (y - cy) * ny;
            float tri = Mathf.Min(u + 0.06f, (0.40f - u) * 0.66f - Mathf.Abs(w)); v = Mathf.Max(v, Mathf.Clamp01(tri * 34 + 0.5f));
            return v;
        });

        static Texture2D orilla;
        /// Luz pegada al borde de una pantalla alta (2,1 veces mas alta que ancha): fuerte en la orilla, nada en el centro.
        public static Texture2D Orilla => orilla ? orilla : orilla = Hacer(128, (x, y) => { static float L(float d) { d = Mathf.Clamp01(1 - d / 0.3f); return d * d; } return 1 - (1 - L(1 - Mathf.Abs(x))) * (1 - L((1 - Mathf.Abs(y)) * 2.1f)); }, false);

        static Texture2D visto;
        /// Marca de visto, para reconocer la pieza ya unida sin depender del color.
        public static Texture2D Visto => visto ? visto : visto = Hacer(128, (x, y) =>
        {
            static float Seg(float px, float py, float ax, float ay, float bx, float by) { float dx = bx - ax, dy = by - ay, t = Mathf.Clamp01(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)); return new Vector2(px - ax - dx * t, py - ay - dy * t).magnitude; }
            float d = Mathf.Min(Seg(x, y, -0.5f, 0.02f, -0.14f, -0.36f), Seg(x, y, -0.14f, -0.36f, 0.54f, 0.42f)); return Mathf.Clamp01((0.135f - d) * 40 + 0.5f);
        });

        static Texture2D candado, glifoRecta, glifoCodo, glifoDoble;
        /// Losa que ya no se mueve.
        public static Texture2D Candado => candado ? candado : candado = Hacer(128, (x, y) =>
        {
            float cuerpo = Caja(x, y + 0.28f, 0.46f, 0.14f), ay = y - 0.12f, r = Mathf.Sqrt(x * x + Mathf.Max(ay, 0) * Mathf.Max(ay, 0)), arco = Mathf.Abs(r - 0.3f) - 0.085f; if (y < 0) arco = 1; float ojo = new Vector2(x, y + 0.2f).magnitude - 0.11f; return Mathf.Clamp01(-Mathf.Min(Mathf.Max(cuerpo, -ojo), arco) * 40 + 0.5f);
        });
        static float Arco(float x, float y, float cx, float cy) => Mathf.Abs(new Vector2(x - cx, y - cy).magnitude - 1) - 0.27f;
        /// Dibujo de la carretera de una losa, para decir como quedaria: recta norte-sur, codo norte-este o las dos curvas.
        public static Texture2D GlifoRecta => glifoRecta ? glifoRecta : glifoRecta = Hacer(128, (x, y) => Mathf.Clamp01((0.27f - Mathf.Abs(x)) * 40 + 0.5f));
        public static Texture2D GlifoCodo => glifoCodo ? glifoCodo : glifoCodo = Hacer(128, (x, y) => Mathf.Clamp01(-Arco(x, y, 1, 1) * 40 + 0.5f));
        public static Texture2D GlifoDoble => glifoDoble ? glifoDoble : glifoDoble = Hacer(128, (x, y) => Mathf.Clamp01(-Mathf.Min(Arco(x, y, 1, 1) + 0.05f, Arco(x, y, -1, -1) + 0.05f) * 40 + 0.5f));

        static Mesh plano;
        /// Cuadrado de 1x1 acostado en el suelo.
        public static Mesh Plano
        {
            get
            {
                if (plano) return plano;
                plano = new Mesh { name = "Plano", hideFlags = HideFlags.HideAndDontSave };
                plano.vertices = new[] { new Vector3(-.5f, 0, -.5f), new Vector3(-.5f, 0, .5f), new Vector3(.5f, 0, .5f), new Vector3(.5f, 0, -.5f) };
                plano.uv = new[] { Vector2.zero, Vector2.up, Vector2.one, Vector2.right };
                plano.colors32 = new[] { Blanco, Blanco, Blanco, Blanco };
                plano.normals = new[] { Vector3.up, Vector3.up, Vector3.up, Vector3.up };
                plano.triangles = new[] { 0, 1, 2, 0, 2, 3 };
                return plano;
            }
        }
        static readonly Color32 Blanco = new(255, 255, 255, 255);

        static Shader luz;
        public static Material Luz(Texture2D t, Color c, float fuerza = 1, float titilar = 0, bool encima = false)
        {
            if (!luz) luz = Shader.Find("Ruta13/Luz");
            var m = new Material(luz) { hideFlags = HideFlags.HideAndDontSave, enableInstancing = true };
            m.SetTexture("_BaseMap", t); var k = c * fuerza; k.a = c.a; m.SetColor("_BaseColor", k);
            m.SetFloat("_Titilar", titilar); m.SetFloat("_Fase", UnityEngine.Random.value * 20); if (encima) m.SetFloat("_ZT", 8);
            return m;
        }

        public static Transform Destello(Transform padre, Vector3 pos, float tam, Material m, string nombre = "Halo")
        {
            var g = new GameObject(nombre); g.transform.SetParent(padre, false); g.transform.localPosition = pos; g.transform.localScale = new Vector3(tam, 1, tam);
            g.AddComponent<MeshFilter>().sharedMesh = Plano; g.AddComponent<MeshRenderer>().sharedMaterial = m;
            return g.transform;
        }
    }
}
