using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Piezas que se repiten: monedas, titulo con ramitas, barra de navegacion, laminas, deslizadores.
    public static class Piezas
    {
        public static Sprite S(string n) => CatalogoArte.Icono(n);

        /// Capa de lamina a pantalla completa.
        public static RawImage Capa(Transform padre, string lamina, float foco = 0.5f, float zoom = 1)
        {
            var t = CatalogoArte.Lamina(lamina); var i = Kit.Lamina(padre, lamina, t); var c = i.gameObject.AddComponent<Cubre>(); c.Foco = new Vector2(0.5f, foco); c.Zoom = zoom;
            if (t) c.Proporcion = (float)t.width / t.height; c.Aplicar(); return i;
        }

        public static void Cielo(Transform padre, Color arriba, Color abajo) { var p = Kit.Caja(padre, "Cielo").gameObject.AddComponent<PanelR13>(); p.Llena(-4, -4, -4, -4); p.raycastTarget = false; p.Fondo(arriba, abajo).Radio(0); }

        /// Degradado que oscurece el pie para que se lean los botones.
        public static void Velo(Transform padre, float alto, Color c, bool arriba = false)
        {
            var p = Kit.Caja(padre, "Velo").gameObject.AddComponent<PanelR13>(); p.raycastTarget = false; p.Banda(arriba ? 1 : 0, arriba ? 1 : 0, 0, alto, -4); p.Radio(0); if (arriba) p.Fondo(c, Paleta.A(c, 0)); else p.Fondo(Paleta.A(c, 0), c);
        }

        public static Image Escudo(Transform padre, float x, float y, float alto, Vector2 ancla)
        { var i = Kit.Imagen(padre, "Escudo", S("Escudo"), Color.white); i.En(ancla.x, ancla.y, ancla.x, ancla.y, x, y, alto * 0.92f, alto); return i; }

        public static void Cruz(Transform padre, float largo, float grueso, Color c)
        { for (int k = 0; k < 2; k++) { var p = Kit.Caja(padre, "Trazo").gameObject.AddComponent<PanelR13>(); p.raycastTarget = false; p.Fondo(c).Radio(grueso); p.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 0, largo * 1.4f, grueso); p.transform.localRotation = Quaternion.Euler(0, 0, k == 0 ? 45 : -45); } }

        /// Flecha «>» o «<» de dos trazos.
        public static RectTransform Punta(Transform padre, float tam, float grueso, Color c, bool izquierda = false)
        {
            var r = Kit.Caja(padre, "Punta").En(0.5f, 0.5f, 0.5f, 0.5f, 0, 0, tam, tam); float s = izquierda ? -1 : 1;
            for (int k = -1; k <= 1; k += 2) { var p = Kit.Caja(r, "Trazo").gameObject.AddComponent<PanelR13>(); p.raycastTarget = false; p.Fondo(c).Radio(grueso); p.En(0.5f, 0.5f, 0.5f, 0.5f, 0, k * tam * 0.2f, tam * 0.66f, grueso); p.transform.localRotation = Quaternion.Euler(0, 0, -45 * k * s); }
            return r;
        }

        public static void Pausa(Transform padre, Color c) { for (int k = -1; k <= 1; k += 2) { var p = Kit.Caja(padre, "Barra").gameObject.AddComponent<PanelR13>(); p.raycastTarget = false; p.Fondo(c).Radio(5); p.En(0.5f, 0.5f, 0.5f, 0.5f, k * 12, 0, 13, 42); } }

        /// Titulo en pildora con ramitas de cafe a los lados.
        public static TextMeshProUGUI Titulo(Transform padre, string texto, float y, float ancho, float alto = 92, float tam = 46, Color? c = null)
        {
            var p = Kit.PanelOro(padre, "Titulo", alto * 0.5f); p.En(0.5f, 1, 0.5f, 1, 0, y, ancho, alto); p.Filo(Paleta.FiloOro, 4).Lustre(0.35f);
            for (int k = -1; k <= 1; k += 2) { var r = Kit.Imagen(p.transform, "Ramita", S("Ramita"), Color.white); r.En(k < 0 ? 0 : 1, 0.5f, 0.5f, 0.5f, k * 4, -2, 86, 86); r.transform.localScale = new Vector3(-k, 1, 1); }
            var t = Kit.Texto(p.transform, texto, tam, c ?? Paleta.Blanco, 800); t.Llena(52, 4, 52, 8); return t.Encoge(26);
        }

        public static Boton Atras(Transform padre, Action al) { var b = Kit.Icono(padre, "Atras", null, al); b.En(0, 1, 0, 1, 28, -24, 96, 96); Punta(b.Cuerpo.transform, 52, 11, Paleta.OroClaro, true); return b; }

        /// Boton que se desliza al elegir un panel con listas largas.
        public static TextMeshProUGUI Etiqueta(Transform padre, string t, Color fondo, Color tinta, float x, float y, float w, float h, Vector2 ancla)
        { var p = Kit.Caja(padre, "Etiqueta").gameObject.AddComponent<PanelR13>(); p.raycastTarget = false; p.Fondo(fondo).Radio(h * 0.5f).Lustre(0.3f); p.En(ancla.x, ancla.y, ancla.x, ancla.y, x, y, w, h); var l = Kit.Texto(p.transform, t, h * 0.56f, tinta, 900); l.Llena(12, 0, 12, 2); return l.Encoge(14); }

        /// Circulo con numero (contadores).
        public static TextMeshProUGUI Burbuja(Transform padre, string t, Color fondo, float x, float y, float d, Vector2 ancla)
        { var p = Kit.Caja(padre, "Burbuja").gameObject.AddComponent<PanelR13>(); p.raycastTarget = false; p.Fondo(fondo).Radio(d).Filo(Paleta.Blanco, 3); p.En(ancla.x, ancla.y, 0.5f, 0.5f, x, y, d, d); bool muchos = int.TryParse(t, out int n) && n > 99; var l = Kit.Texto(p.transform, muchos ? "99+" : t, d * (muchos ? 0.44f : 0.56f), Paleta.Blanco, 900); l.Llena(2, 0, 2, 2); l.textWrappingMode = TextWrappingModes.NoWrap; l.Encoge(d * 0.3f); return l; }
    }

    /// Saldo de monedas; cuenta hasta el valor nuevo.
    public sealed class Saldo : MonoBehaviour
    {
        TextMeshProUGUI t; float visto; Image moneda; int meta; public Func<int> Leer;
        public static Saldo Crear(Transform padre, Vector2 ancla, float x, float y, Func<int> leer, Action al = null)
        {
            var b = Kit.Segundo(padre, "", al, 40); b.name = "Saldo"; b.En(ancla.x, ancla.y, ancla.x, ancla.y, x, y, 250, 84); b.Cuerpo.Fondo(Paleta.A(Paleta.MarinoClaro, 0.94f), Paleta.A(Paleta.Marino, 0.96f)).Filo(Paleta.FiloOro, 3.5f).Radio(42);
            var s = b.gameObject.AddComponent<Saldo>(); s.Leer = leer; s.t = b.Rotulo; s.t.Llena(82, 4, 22, 8); s.t.alignment = TextAlignmentOptions.Center; s.moneda = Kit.Imagen(b.Cuerpo.transform, "Moneda", Piezas.S("Moneda"), Color.white); s.moneda.En(0, 0.5f, 0.5f, 0.5f, 44, 1, 86, 86); s.visto = s.meta = leer(); s.Pintar(); b.Activo = true; return s;
        }
        public Vector3 Moneda => moneda.transform.position;
        void Pintar() => t.text = Kit.Num(Mathf.RoundToInt(visto));
        void Update() { int v = Leer(); if (v != meta) { meta = v; moneda.transform.localScale = Vector3.one * 1.25f; } moneda.transform.localScale = Vector3.MoveTowards(moneda.transform.localScale, Vector3.one, Time.unscaledDeltaTime * 0.9f); if (!Mathf.Approximately(visto, meta)) { visto = Mathf.MoveTowards(visto, meta, Mathf.Max(60, Mathf.Abs(meta - visto) * 4) * Time.unscaledDeltaTime * 1.6f); Pintar(); } }
    }

    /// Barra de abajo: Mapa, Garaje, Inicio, Radio, Tienda.
    public static class BarraNav
    {
        public const float Alto = 206;
        public static void Crear(Transform padre, int elegida, int radioNuevos)
        {
            var p = Kit.PanelOro(padre, "Barra", 44); p.Banda(0, 0, 18, Alto, 20); p.raycastTarget = true; string[] iconos = { "Mapa", "Garaje", "Inicio", "Radio", "Tienda" }; string[] claves = { "barra.mapa", "barra.garaje", "barra.inicio", "barra.radio", "barra.tienda" };
            for (int i = 0; i < 5; i++)
            {
                int k = i; bool yo = i == elegida; var b = Kit.Segundo(p.transform, "", () => { if (!yo) Ir(k, elegida); }, 30); var r = (RectTransform)b.transform; r.anchorMin = new Vector2(i / 5f, 0); r.anchorMax = new Vector2((i + 1) / 5f, 1); r.offsetMin = new Vector2(8, 10); r.offsetMax = new Vector2(-8, -10);
                if (yo) b.Cuerpo.Fondo(Paleta.H("#3A4A86"), Paleta.H("#1A2A5E")).Filo(Paleta.Oro, 4).Radio(34).Halo(Paleta.A(Paleta.Oro, 0.35f), 22); else b.Cuerpo.Fondo(Color.clear).Filo(Color.clear, 0).Lustre(0);
                var ic = Kit.Imagen(b.Cuerpo.transform, "Icono", Piezas.S(iconos[i]), Color.white); ic.En(0.5f, 1, 0.5f, 1, 0, yo ? 14 : -4, yo ? 146 : 124, yo ? 146 : 124); b.Rotulo.text = T.De(claves[i]); b.Rotulo.fontSizeMax = 34; b.Rotulo.color = yo ? Paleta.OroClaro : Paleta.Blanco; var tr = b.Rotulo.rectTransform; tr.anchorMin = Vector2.zero; tr.anchorMax = new Vector2(1, 0); tr.pivot = new Vector2(0.5f, 0); tr.offsetMin = new Vector2(4, 8); tr.offsetMax = new Vector2(-4, 52); b.Rotulo.transform.SetAsLastSibling();
                if (i == 3 && radioNuevos > 0) Piezas.Burbuja(b.Cuerpo.transform, radioNuevos.ToString(), Paleta.Cereza, -34, -30, 46, new Vector2(1, 1));
            }
        }
        public static void Ir(int k, int desde)
        {
            var n = Navegador.Uno; var paso = k > desde ? Paso.Derecha : Paso.Izquierda;
            switch (k) { case 0: n.Ir<PantMapa>(null, paso); break; case 1: n.Ir<PantGaraje>(null, paso); break; case 2: n.Ir<PantInicio>(null, paso); break; case 3: n.Ir<PantRadio>(null, paso); break; case 4: n.Ir<PantTienda>(null, paso); break; }
        }
    }

    /// Deslizador de 0 a 1.
    public sealed class Deslizador : MonoBehaviour, IDragHandler, IPointerDownHandler, IPointerUpHandler
    {
        PanelR13 pista, lleno, perilla; float v; Action<float> al, fin;
        public static Deslizador Crear(Transform padre, float valor, Action<float> al, Action<float> fin = null)
        {
            var r = Kit.Caja(padre, "Deslizador"); var d = r.gameObject.AddComponent<Deslizador>(); var toque = r.gameObject.AddComponent<Image>(); toque.color = Color.clear; d.al = al; d.fin = fin;
            d.pista = Kit.Caja(r, "Pista").gameObject.AddComponent<PanelR13>(); d.pista.raycastTarget = false; d.pista.Fondo(Paleta.MarinoHondo, Paleta.Marino).Radio(16).Filo(Paleta.A(Paleta.Filo, 0.5f), 2); d.pista.Banda(0.5f, 0.5f, 0, 26, 34);
            d.lleno = Kit.Caja(d.pista.transform, "Lleno").gameObject.AddComponent<PanelR13>(); d.lleno.raycastTarget = false; d.lleno.Fondo(Paleta.Oro, Paleta.OroHondo).Radio(14);
            d.perilla = Kit.Caja(d.pista.transform, "Perilla").gameObject.AddComponent<PanelR13>(); d.perilla.raycastTarget = false; d.perilla.Fondo(Paleta.Blanco, Paleta.H("#E8D9B0")).Radio(30).Filo(Paleta.OroHondo, 4); d.v = valor; d.Pintar(); return d;
        }
        void Pintar() { lleno.rectTransform.anchorMin = Vector2.zero; lleno.rectTransform.anchorMax = new Vector2(Mathf.Max(0.02f, v), 1); lleno.rectTransform.offsetMin = new Vector2(3, 3); lleno.rectTransform.offsetMax = new Vector2(0, -3); perilla.En(v, 0.5f, 0.5f, 0.5f, 0, 0, 56, 56); }
        void Mover(PointerEventData e) { RectTransformUtility.ScreenPointToLocalPointInRectangle(pista.rectTransform, e.position, e.pressEventCamera, out var p); var r = pista.rectTransform.rect; v = Mathf.Clamp01((p.x - r.xMin) / r.width); Pintar(); al?.Invoke(v); }
        public void OnPointerDown(PointerEventData e) => Mover(e); public void OnDrag(PointerEventData e) => Mover(e); public void OnPointerUp(PointerEventData e) => fin?.Invoke(v);
    }

    /// Interruptor si / no.
    public sealed class Interruptor : MonoBehaviour, IPointerClickHandler
    {
        /// Encendido y sin poder cambiarse: al tocarlo solo se explica por que.
        public bool Fijo; PanelR13 fondo, bola; bool si; Action<bool> al; float x;
        public static Interruptor Crear(Transform padre, bool valor, Action<bool> al)
        {
            var r = Kit.Caja(padre, "Interruptor"); var d = r.gameObject.AddComponent<Interruptor>(); d.al = al; d.si = valor; d.x = valor ? 1 : 0; d.fondo = r.gameObject.AddComponent<PanelR13>(); d.fondo.raycastTarget = true; d.fondo.raycastPadding = new Vector4(-24, -28, -24, -28); d.fondo.Radio(40).Filo(Paleta.A(Paleta.Filo, 0.7f), 3);
            d.bola = Kit.Caja(r, "Bola").gameObject.AddComponent<PanelR13>(); d.bola.raycastTarget = false; d.bola.Fondo(Paleta.Blanco, Paleta.H("#E8D9B0")).Radio(30); d.Pintar(); return d;
        }
        void Pintar() { fondo.Fondo(Color.Lerp(Paleta.MarinoHondo, Paleta.MentaHonda, x), Color.Lerp(Paleta.Marino, Paleta.H("#136B49"), x)); bola.En(x, 0.5f, x, 0.5f, Mathf.Lerp(8, -8, x), 0, 50, 50); }
        public void OnPointerClick(PointerEventData e) { if (!Fijo) si = !si; Boton.Sonido?.Invoke(); al(si); }
        void Update() { float m = si ? 1 : 0; if (Mathf.Approximately(x, m)) return; x = Mathf.MoveTowards(x, m, Time.unscaledDeltaTime * 7); Pintar(); }
    }
}
