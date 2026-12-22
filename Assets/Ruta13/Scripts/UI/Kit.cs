using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Fabrica de interfaz. Lienzo de 1080 de ancho; posiciones por anclas.
    public static class Kit
    {
        static readonly Dictionary<int, TMP_FontAsset> fuentes = new();
        public static TMP_FontAsset Fuente(int peso)
        {
            if (!fuentes.TryGetValue(peso, out var f) || f == null) fuentes[peso] = f = Resources.Load<TMP_FontAsset>($"Fuentes/Nunito-{peso} SDF") ?? Resources.Load<TMP_FontAsset>("Fuentes/Nunito-800 SDF");
            return f;
        }

        public static RectTransform Caja(Transform padre, string nombre)
        {
            var r = new GameObject(nombre, typeof(RectTransform)).GetComponent<RectTransform>();
            r.SetParent(padre, false);
            return r;
        }

        /// Lienzo propio: lo que se mueve en cada cuadro no obliga a rehacer el resto de la interfaz.
        public static RectTransform Aparte(this RectTransform r)
        { var c = r.gameObject.AddComponent<Canvas>(); c.additionalShaderChannels = (AdditionalCanvasShaderChannels)~0; return r; }

        /// Estira al padre con margenes (izq, abajo, der, arriba).
        public static T Llena<T>(this T c, float i = 0, float b = 0, float d = 0, float a = 0) where T : Component
        {
            var r = (RectTransform)c.transform;
            r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = new Vector2(i, b); r.offsetMax = new Vector2(-d, -a);
            return c;
        }

        /// Ancla puntual: (ax, ay) en el padre, pivote (px, py), posicion y tamano.
        public static T En<T>(this T c, float ax, float ay, float px, float py, float x, float y, float w, float h) where T : Component
        {
            var r = (RectTransform)c.transform;
            r.anchorMin = r.anchorMax = new Vector2(ax, ay); r.pivot = new Vector2(px, py); r.anchoredPosition = new Vector2(x, y); r.sizeDelta = new Vector2(w, h);
            return c;
        }

        /// Banda horizontal estirada a lo ancho, pegada a una altura.
        public static T Banda<T>(this T c, float ay, float py, float y, float h, float margen = 0) where T : Component
        {
            var r = (RectTransform)c.transform;
            r.anchorMin = new Vector2(0, ay); r.anchorMax = new Vector2(1, ay); r.pivot = new Vector2(0.5f, py);
            r.anchoredPosition = new Vector2(0, y); r.sizeDelta = new Vector2(-margen * 2, h);
            return c;
        }

        public static PanelR13 Panel(Transform padre, string nombre, float radio = 36)
        {
            var p = Caja(padre, nombre).gameObject.AddComponent<PanelR13>();
            p.raycastTarget = false;
            return p.Fondo(Paleta.A(Paleta.MarinoClaro, 0.96f), Paleta.A(Paleta.Marino, 0.97f)).Filo(Paleta.A(Paleta.Filo, 0.75f), 3).Radio(radio).Lustre(0.35f);
        }

        public static PanelR13 PanelOro(Transform padre, string nombre, float radio = 36) =>
            Panel(padre, nombre, radio).Fondo(Paleta.A(Paleta.Marino, 0.97f), Paleta.A(Paleta.MarinoHondo, 0.98f)).Filo(Paleta.FiloOro, 4);

        public static TextMeshProUGUI Texto(Transform padre, string t, float tam, Color c, int peso = 800, TextAlignmentOptions al = TextAlignmentOptions.Center)
        {
            var x = Caja(padre, "Texto").gameObject.AddComponent<TextMeshProUGUI>();
            x.font = Fuente(peso); x.text = t; x.fontSize = tam; x.color = c; x.alignment = al;
            x.raycastTarget = false; x.textWrappingMode = TextWrappingModes.Normal; x.overflowMode = TextOverflowModes.Overflow;
            return x;
        }

        public static TextMeshProUGUI Encoge(this TextMeshProUGUI t, float min)
        { t.enableAutoSizing = true; t.fontSizeMax = t.fontSize; t.fontSizeMin = min; t.textWrappingMode = TextWrappingModes.NoWrap; return t; }

        public static Image Imagen(Transform padre, string nombre, Sprite s, Color c)
        {
            var i = Caja(padre, nombre).gameObject.AddComponent<Image>();
            i.sprite = s; i.color = c; i.raycastTarget = false; i.preserveAspect = true;
            if (s == null) i.enabled = false;
            return i;
        }

        public static RawImage Lamina(Transform padre, string nombre, Texture t)
        {
            var i = Caja(padre, nombre).gameObject.AddComponent<RawImage>();
            i.texture = t; i.raycastTarget = false; i.enabled = t != null;
            return i;
        }

        /// Boton amarillo grande (accion principal).
        public static Boton Principal(Transform padre, string texto, Action al, float tam = 54)
        {
            var b = Base(padre, texto, al, tam, Paleta.Tinta, 900);
            b.Cuerpo.Fondo(Paleta.H("#FFD257"), Paleta.H("#F7A01C")).Filo(Paleta.H("#FFE9A6"), 4).Radio(64).Lustre(0.9f).Halo(Paleta.A(Paleta.Oro, 0.30f), 34);
            return b;
        }

        /// Boton azul marino con filo (accion secundaria).
        public static Boton Segundo(Transform padre, string texto, Action al, float tam = 42)
        {
            var b = Base(padre, texto, al, tam, Paleta.Blanco, 800);
            b.Cuerpo.Fondo(Paleta.MarinoClaro, Paleta.Marino).Filo(Paleta.Filo, 3).Radio(52).Lustre(0.5f);
            return b;
        }

        static Boton Base(Transform padre, string texto, Action al, float tam, Color c, int peso)
        {
            var caja = Caja(padre, "Boton " + texto);
            var cuerpo = Caja(caja, "Cuerpo").gameObject.AddComponent<PanelR13>(); cuerpo.Llena(); cuerpo.raycastTarget = true;
            var b = caja.gameObject.AddComponent<Boton>();
            b.Cuerpo = cuerpo; b.Al = al;
            b.Rotulo = Texto(cuerpo.transform, texto, tam, c, peso); b.Rotulo.Llena(28, 6, 28, 8); b.Rotulo.Encoge(tam * 0.5f);
            return b;
        }

        /// Boton redondo o cuadrado con icono.
        public static Boton Icono(Transform padre, string nombre, Sprite s, Action al, float margen = 18)
        {
            var b = Base(padre, "", al, 30, Paleta.Blanco, 800); b.name = "Icono " + nombre;
            b.Cuerpo.Fondo(Paleta.A(Paleta.MarinoClaro, 0.92f), Paleta.A(Paleta.Marino, 0.95f)).Filo(Paleta.FiloOro, 3.5f).Radio(26).Lustre(0.45f);
            b.Dibujo = Imagen(b.Cuerpo.transform, "Dibujo", s, Color.white); b.Dibujo.Llena(margen, margen, margen, margen);
            return b;
        }

        public static void TocaFuera(RectTransform fondo, Action cerrar)
        {
            var i = fondo.gameObject.AddComponent<Image>(); i.color = new Color(0.01f, 0.03f, 0.08f, 0.72f);
            var b = fondo.gameObject.AddComponent<Boton>(); b.Al = cerrar; b.Mudo = true; b.SinEscala = true;
        }

        public static ScrollRect Lista(Transform padre, string nombre, out RectTransform contenido)
        {
            var r = Caja(padre, nombre); var s = r.gameObject.AddComponent<ScrollRect>();
            var v = Caja(r, "Ventana").Llena(); v.gameObject.AddComponent<RectMask2D>();
            var toque = v.gameObject.AddComponent<Image>(); toque.color = Color.clear;
            contenido = Caja(v, "Contenido"); contenido.anchorMin = new Vector2(0, 1); contenido.anchorMax = new Vector2(1, 1); contenido.pivot = new Vector2(0.5f, 1);
            contenido.sizeDelta = Vector2.zero;
            s.viewport = v; s.content = contenido; s.horizontal = false; s.vertical = true; s.scrollSensitivity = 40; s.decelerationRate = 0.12f;
            return s;
        }

        public static string Idioma = "es";
        public static string Num(int n) => n.ToString("#,0", System.Globalization.CultureInfo.InvariantCulture).Replace(",", Idioma == "en" ? "," : ".");
    }

    /// Boton con hundido suave, sonido y proteccion contra el doble toque.
    public sealed class Boton : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IPointerExitHandler, IPointerClickHandler
    {
        public PanelR13 Cuerpo; public TextMeshProUGUI Rotulo; public Image Dibujo;
        public Action Al; public bool Mudo, SinEscala; public float Reposo = 0.25f, Apagado = 0.42f;
        public static Action Sonido;
        /// Lado minimo de la zona de toque en unidades del lienzo: 44 puntos de este telefono (127 en uno de 375).
        public static float Minimo = 127;
        float ultimo = -10, meta = 1, escala = 1; bool activo = true;

        void Start()
        {
            if (!Cuerpo || SinEscala) return; var s = ((RectTransform)transform).rect.size; float x = Mathf.Max(0, (Minimo - s.x) * 0.5f), y = Mathf.Max(0, (Minimo - s.y) * 0.5f);
            if (x > 0 || y > 0) Cuerpo.raycastPadding = -new Vector4(x, y, x, y);
        }

        public bool Activo
        {
            get => activo;
            set { activo = value; var g = GetComponent<CanvasGroup>(); if (g == null) g = gameObject.AddComponent<CanvasGroup>(); g.alpha = value ? 1 : Apagado; }
        }

        public void OnPointerDown(PointerEventData e) { if (activo) meta = 0.94f; }
        public void OnPointerUp(PointerEventData e) => meta = 1;
        public void OnPointerExit(PointerEventData e) => meta = 1;
        public void OnPointerClick(PointerEventData e)
        {
            if (!activo || Al == null || Time.unscaledTime - ultimo < Reposo) return;
            ultimo = Time.unscaledTime;
            if (!Mudo) Sonido?.Invoke();
            Al();
        }

        void Update()
        {
            if (SinEscala || Mathf.Approximately(escala, meta)) return;
            escala = Mathf.MoveTowards(escala, meta, Time.unscaledDeltaTime * (meta < escala ? 2.4f : 1.2f));
            transform.localScale = new Vector3(escala, escala, 1);
        }
        void OnDisable() { meta = escala = 1; if (!SinEscala) transform.localScale = Vector3.one; }
    }

    /// Rectangulo del area segura (isla, barra de inicio).
    public sealed class AreaSegura : MonoBehaviour
    {
        Rect ultima;
        void OnEnable() => Aplicar();
        void Update() { if (Screen.safeArea != ultima) Aplicar(); }
        void Aplicar()
        {
            ultima = Screen.safeArea; var r = (RectTransform)transform;
            if (Screen.width < 1 || Screen.height < 1) return;
            r.anchorMin = new Vector2(ultima.xMin / Screen.width, ultima.yMin / Screen.height);
            r.anchorMax = new Vector2(ultima.xMax / Screen.width, ultima.yMax / Screen.height);
            r.offsetMin = r.offsetMax = Vector2.zero;
        }
    }
}
