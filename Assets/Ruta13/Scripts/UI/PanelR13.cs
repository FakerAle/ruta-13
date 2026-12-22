using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Rectangulo redondeado con degradado, filo, lustre y resplandor. Datos por vertice, un solo material.
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class PanelR13 : MaskableGraphic
    {
        static Material mat;
        Color arriba = Color.white, abajo = Color.white, filo = Color.clear, halo = Color.clear;
        float radio = 24, grosor = 0, resplandor = 0, lustre = 0;

        public override Material defaultMaterial
        {
            get { if (mat == null) mat = new Material(Shader.Find("Ruta13/UI/Panel")) { hideFlags = HideFlags.HideAndDontSave }; return mat; }
        }

        protected override void OnEnable()
        {
            base.OnEnable();
            if (canvas != null) canvas.additionalShaderChannels |= AdditionalCanvasShaderChannels.TexCoord1 | AdditionalCanvasShaderChannels.TexCoord2 | AdditionalCanvasShaderChannels.TexCoord3;
        }

        public PanelR13 Fondo(Color a, Color b) { arriba = a; abajo = b; SetVerticesDirty(); return this; }
        public PanelR13 Fondo(Color a) => Fondo(a, a);
        public PanelR13 Radio(float r) { radio = r; SetVerticesDirty(); return this; }
        public PanelR13 Filo(Color c, float g) { filo = c; grosor = g; SetVerticesDirty(); return this; }
        public PanelR13 Halo(Color c, float px) { halo = c; resplandor = px; SetVerticesDirty(); return this; }
        public PanelR13 Lustre(float l) { lustre = l; SetVerticesDirty(); return this; }
        public Color ColorFilo => filo;

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            var r = GetPixelAdjustedRect();
            if (r.width < 1 || r.height < 1) return;
            float m = resplandor + 2;
            var c = r.center; var h = r.size * 0.5f;
            float rad = Mathf.Min(radio, Mathf.Min(h.x, h.y));
            var tinte = color;
            // Columna de filas: el degradado vertical sale de los vertices.
            float[] ys = { -h.y - m, -h.y, h.y, h.y + m };
            for (int i = 0; i < 4; i++)
                for (int j = 0; j < 2; j++)
                {
                    var p = new Vector2(j == 0 ? -h.x - m : h.x + m, ys[i]);
                    var v = UIVertex.simpleVert;
                    v.position = c + p;
                    v.color = (i >= 2 ? arriba : abajo) * tinte;
                    v.uv0 = new Vector4(p.x, p.y, h.x, h.y);
                    v.uv1 = new Vector4(rad, grosor, resplandor, lustre);
                    var f = filo; f.a *= tinte.a; v.uv2 = f;
                    var g = halo; g.a *= tinte.a; v.uv3 = g;
                    vh.AddVert(v);
                }
            for (int i = 0; i < 3; i++) { int a = i * 2; vh.AddTriangle(a, a + 2, a + 3); vh.AddTriangle(a, a + 3, a + 1); }
        }
    }
}
