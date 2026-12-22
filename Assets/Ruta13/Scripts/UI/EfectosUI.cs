using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Imagen que cubre a su padre sin deformarse (recorta lo que sobra) con un punto de interes.
    [RequireComponent(typeof(RectTransform))]
    public sealed class Cubre : MonoBehaviour
    {
        public float Proporcion = 1290f / 2796f; public Vector2 Foco = new(0.5f, 0.5f); public float Zoom = 1; public Vector2 Desliza;
        void OnEnable() => Aplicar(); void LateUpdate() => Aplicar();
        public void Aplicar()
        {
            var r = (RectTransform)transform; if (r.parent is not RectTransform p) return; var s = p.rect.size; if (s.x < 1 || s.y < 1) return;
            float w = Mathf.Max(s.x, s.y * Proporcion) * Zoom, h = w / Proporcion; r.anchorMin = r.anchorMax = r.pivot = new Vector2(0.5f, 0.5f);
            r.sizeDelta = new Vector2(w, h); r.anchoredPosition = new Vector2((0.5f - Foco.x) * (w - s.x), (0.5f - Foco.y) * (h - s.y)) + Desliza;
        }
        /// Punto de la lamina (0..1 desde abajo a la izquierda) en coordenadas locales de la capa.
        public static Vector2 Punto(RectTransform capa, float x, float y) => new((x - 0.5f) * capa.rect.width, (y - 0.5f) * capa.rect.height);
    }

    /// Dibujo de muchos cuadritos en una sola malla, actualizado cada cuadro.
    [RequireComponent(typeof(CanvasRenderer))]
    public abstract class Cuadritos : MaskableGraphic
    {
        public Texture Dibujo; public override Texture mainTexture => Dibujo ? Dibujo : Texture2D.whiteTexture;
        static Material sumar; public static Material Sumar => sumar ? sumar : sumar = new Material(Shader.Find("Ruta13/UI/Sumar")) { hideFlags = HideFlags.HideAndDontSave };
        protected override void Awake() { base.Awake(); raycastTarget = false; }
        protected void Cuadro(VertexHelper vh, Vector2 c, Vector2 ejeX, Vector2 ejeY, Color32 k)
        {
            int i = vh.currentVertCount; var v = UIVertex.simpleVert; v.color = k;
            v.position = c - ejeX - ejeY; v.uv0 = new Vector2(0, 0); vh.AddVert(v); v.position = c - ejeX + ejeY; v.uv0 = new Vector2(0, 1); vh.AddVert(v);
            v.position = c + ejeX + ejeY; v.uv0 = new Vector2(1, 1); vh.AddVert(v); v.position = c + ejeX - ejeY; v.uv0 = new Vector2(1, 0); vh.AddVert(v);
            vh.AddTriangle(i, i + 1, i + 2); vh.AddTriangle(i, i + 2, i + 3);
        }
        protected virtual void Update() { if (!Opciones.MovimientoReducido) SetVerticesDirty(); }
    }

    /// Lluvia que cae en la escena (trazos finos inclinados).
    public sealed class LluviaUI : Cuadritos
    {
        public int Cantidad = 90; public float Velocidad = 2300, Largo = 90, Inclina = 0.10f; float t;
        protected override void Awake() { base.Awake(); Dibujo = Formas.Lluvia; material = Sumar; }
        protected override void Update() { if (Opciones.MovimientoReducido) return; t += Time.unscaledDeltaTime; base.Update(); }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = rectTransform.rect; float alto = r.height + Largo * 2;
            for (int i = 0; i < Cantidad; i++)
            {
                float a = Frac(i * 0.7548777f), b = Frac(i * 0.5698403f), prof = 0.45f + 0.55f * Frac(i * 0.3183f); float y = r.yMax + Largo - Mathf.Repeat(b * alto + t * Velocidad * prof, alto), x = r.xMin + a * (r.width + 200) - 100 - (r.yMax - y) * Inclina;
                var e = new Vector2(Inclina, 1).normalized * (Largo * prof * 0.5f); Cuadro(vh, new Vector2(x, y), new Vector2(1.5f * prof + 0.6f, 0), e, Paleta.A(color, color.a * prof * 0.8f));
            }
        }
        static float Frac(float v) => v - Mathf.Floor(v);
    }

    /// Luciernagas o chispas que flotan.
    public sealed class LuciernagasUI : Cuadritos
    {
        public int Cantidad = 16; public float Tam = 26, Sube = 6; float t;
        protected override void Awake() { base.Awake(); Dibujo = Formas.Halo; material = Sumar; t = Random.value * 50; }
        protected override void Update() { if (Opciones.MovimientoReducido) return; t += Time.unscaledDeltaTime; base.Update(); }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = rectTransform.rect;
            for (int i = 0; i < Cantidad; i++)
            {
                float a = i * 12.9898f, x = r.xMin + r.width * Mathf.Repeat(Mathf.Sin(a) * 437.58f + 0.03f * Mathf.Sin(t * 0.31f + a), 1), y = r.yMin + r.height * Mathf.Repeat(Mathf.Sin(a * 1.7f) * 917.3f + t * Sube / r.height, 1);
                x += Mathf.Sin(t * 0.7f + a) * 34; y += Mathf.Cos(t * 0.5f + a * 2) * 26; float luz = Mathf.Pow(0.5f + 0.5f * Mathf.Sin(t * (0.8f + 0.4f * Mathf.Sin(a)) + a * 3), 2); float s = Tam * (0.6f + 0.6f * Mathf.Repeat(a, 1));
                Cuadro(vh, new Vector2(x, y), new Vector2(s, 0), new Vector2(0, s), Paleta.A(color, color.a * luz)); Cuadro(vh, new Vector2(x, y), new Vector2(s * 0.28f, 0), new Vector2(0, s * 0.28f), Paleta.A(Color.white, luz));
            }
        }
    }

    /// Resplandor que respira (faroles, faros, letrero).
    public sealed class HaloUI : Cuadritos
    {
        public float Titilar = 0.12f, Fase;
        protected override void Awake() { base.Awake(); Dibujo = Formas.Halo; material = Sumar; Fase = Random.value * 30; }
        protected override void Update() { if (Titilar > 0 && !Opciones.MovimientoReducido) SetVerticesDirty(); }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = rectTransform.rect; float t = Opciones.MovimientoReducido ? 0 : Time.unscaledTime + Fase; float k = 1 - Titilar * (0.5f + 0.5f * Mathf.Sin(t * 2.1f) * Mathf.Sin(t * 5.3f + 1)) - Titilar * 0.7f * Mathf.Max(0, Mathf.Sin(t * 17) - 0.93f) * 10;
            Cuadro(vh, r.center, new Vector2(r.width * 0.5f, 0), new Vector2(0, r.height * 0.5f), Paleta.A(color, color.a * k));
        }
        public static HaloUI Crear(Transform padre, Vector2 p, float tam, Color c, float titilar = 0.12f)
        { var h = Kit.Caja(padre, "Halo").gameObject.AddComponent<HaloUI>(); h.En(0.5f, 0.5f, 0.5f, 0.5f, p.x, p.y, tam, tam); h.color = c; h.Titilar = titilar; return h; }
    }

    /// Onda de voz de la radio: barras verdes que siguen el habla.
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class OndaVoz : MaskableGraphic
    {
        public bool Habla; public int Barras = 21; float nivel;
        protected override void Awake() { base.Awake(); raycastTarget = false; }
        void Update() { nivel = Mathf.MoveTowards(nivel, Habla ? 1 : 0.06f, Time.unscaledDeltaTime * 5); SetVerticesDirty(); }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = rectTransform.rect; float paso = r.width / Barras, t = Time.unscaledTime; var v = UIVertex.simpleVert; v.color = color;
            for (int i = 0; i < Barras; i++)
            {
                float sobre = Mathf.Sin((i + 0.5f) / Barras * Mathf.PI); float h = Mathf.Abs(Mathf.Sin(t * 9 + i * 1.7f) * 0.6f + Mathf.Sin(t * 14.3f + i * 0.9f) * 0.4f); h = r.height * Mathf.Max(0.06f, (0.15f + 0.85f * h) * sobre * nivel); float x = r.xMin + (i + 0.5f) * paso, w = paso * 0.27f, y = r.center.y;
                // Capsula: rectangulo con dos puntas.
                int k = vh.currentVertCount; void P(float a, float b) { v.position = new Vector3(x + a, y + b); vh.AddVert(v); }
                P(-w, -h / 2); P(-w, h / 2); P(0, h / 2 + w); P(w, h / 2); P(w, -h / 2); P(0, -h / 2 - w); vh.AddTriangle(k, k + 1, k + 2); vh.AddTriangle(k, k + 2, k + 3); vh.AddTriangle(k, k + 3, k + 4); vh.AddTriangle(k, k + 4, k + 5);
            }
        }
    }

    /// Cinta curva (carretera del mapa) con bordes suaves.
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class CintaUI : MaskableGraphic
    {
        readonly List<Vector2> puntos = new(); public float Ancho = 60; public float Discontinua = 0, Hueco = 0;
        protected override void Awake() { base.Awake(); raycastTarget = false; }
        public CintaUI Puntos(List<Vector2> p) { puntos.Clear(); puntos.AddRange(p); SetVerticesDirty(); return this; }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); if (puntos.Count < 2) return; float d = 0; var borde = Paleta.A(color, 0); float h = Ancho * 0.5f, s = 1.6f;
            for (int i = 0; i < puntos.Count - 1; i++)
            {
                Vector2 a = puntos[i], b = puntos[i + 1]; float l = (b - a).magnitude; if (l < 0.01f) continue;
                if (Discontinua > 0 && Mathf.Repeat(d, Discontinua + Hueco) > Discontinua) { d += l; continue; }
                d += l; Vector2 na = Normal(i), nb = Normal(i + 1); int k = vh.currentVertCount; var v = UIVertex.simpleVert;
                void P(Vector2 q, Color c) { v.position = q; v.color = c; vh.AddVert(v); }
                P(a - na * (h + s), borde); P(a - na * h, color); P(a + na * h, color); P(a + na * (h + s), borde); P(b - nb * (h + s), borde); P(b - nb * h, color); P(b + nb * h, color); P(b + nb * (h + s), borde);
                for (int j = 0; j < 3; j++) { vh.AddTriangle(k + j, k + j + 1, k + j + 5); vh.AddTriangle(k + j, k + j + 5, k + j + 4); }
            }
        }
        Vector2 Normal(int i) { var t = (puntos[Mathf.Min(i + 1, puntos.Count - 1)] - puntos[Mathf.Max(i - 1, 0)]).normalized; return new Vector2(-t.y, t.x); }
    }
}
