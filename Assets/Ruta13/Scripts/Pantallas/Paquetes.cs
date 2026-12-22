using System.Collections.Generic;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Como se ven los paquetes «x15» (un color que no usa nadie mas) y que trae cada uno.
    public static class Paquetes
    {
        /// Coral a magenta con filo dorado: solo para lo que vale quince veces lo que cuesta.
        public static PanelR13 Pintar(PanelR13 p, float radio = 52) => p.Radio(radio).Fondo(Paleta.H("#FF7A3C"), Paleta.H("#B0136F")).Filo(Paleta.H("#FFE27A"), 6).Lustre(0.7f).Halo(Paleta.A(Paleta.H("#FF4F7B"), 0.42f), 30);

        /// «VALE x15», en una chapa redonda que late.
        public static void Chapa(Transform padre, int veces, float d, float x, float y)
        {
            var c = Kit.Caja(padre, "Chapa"); c.En(1, 0.5f, 0.5f, 0.5f, x, y, d, d); c.localRotation = Quaternion.Euler(0, 0, -9); var p = Kit.Panel(c, "Cuerpo", d * 0.5f).Llena(); p.Fondo(Paleta.H("#FFF08A"), Paleta.H("#FFB01F")).Filo(Paleta.Blanco, d * 0.035f).Lustre(0.6f).Halo(Paleta.A(Paleta.Oro, 0.5f), 18);
            var partes = T.De("tienda.veces", veces).Split(' '); var a = Kit.Texto(p.transform, partes[0], d * 0.18f, Paleta.H("#8A1048"), 900); a.En(0.5f, 0.5f, 0.5f, 0.5f, 0, d * 0.21f, d * 0.8f, d * 0.24f); a.Encoge(d * 0.1f); var b = Kit.Texto(p.transform, partes[^1], d * 0.42f, Paleta.H("#8A1048"), 900); b.En(0.5f, 0.5f, 0.5f, 0.5f, 0, -d * 0.1f, d * 0.92f, d * 0.5f); b.Encoge(d * 0.2f); c.gameObject.AddComponent<Respira>();
        }

        public static string Icono(Producto p) => p.Paquete == Producto.Mejoras ? "Mejoras" : p.Paquete == Producto.VideosLibres ? "VideoLibre" : "Elementos";
        public static string Lema(Producto p) => T.De("paquete." + (p.Paquete ?? "elementos") + ".lema");

        /// Lo que trae, linea por linea, con los numeros de la economia.
        public static List<string> Lineas(Producto p)
        {
            var e = Datos.P.Economia; var l = new List<string>();
            if (p.Paquete == Producto.Mejoras)
            {
                l.Add(T.De("paquete.monedas", p.Monedas)); l.Add(T.De("paquete.pistas", e.PistasDeMejoras)); l.Add(T.De("paquete.repetir", e.RepetirDeMejoras)); l.Add(T.De("paquete.giro", e.GirosDe(p.Paquete))); l.Add(T.De("paquete.tanque", e.TopeConMejoras, e.TopeDeEnergia)); l.Add(T.De("paquete.deshacer", e.DeshacerPorNivel + e.DeshacerDeMejoras));
            }
            else if (p.Paquete == Producto.VideosLibres)
            {
                l.Add(T.De("paquete.v_energia", e.EnergiaPorVideo, e.VideosDeEnergia)); l.Add(T.De("paquete.v_monedas", e.MonedasPorVideo, e.VideosDeMonedas)); l.Add(T.De("paquete.v_doble")); l.Add(T.De("paquete.v_bus", e.VideosPorBus)); l.Add(T.De("paquete.giro", e.GirosDe(p.Paquete)));
            }
            return l;
        }

        /// Renglon con un visto delante.
        public static void Renglon(Transform padre, string texto, float x, float y, float ancho, float tam = 38)
        {
            var v = Kit.Panel(padre, "Visto", 20); v.En(0, 1, 0, 0.5f, x, y, 40, 40); v.Fondo(Paleta.H("#FFF08A"), Paleta.H("#FFC02E")).Filo(Paleta.Blanco, 2.5f).Lustre(0);
            for (int k = 0; k < 2; k++) { var p = Kit.Caja(v.transform, "Trazo").gameObject.AddComponent<PanelR13>(); p.raycastTarget = false; p.Fondo(Paleta.H("#8A1048")).Radio(4); p.En(0.5f, 0.5f, 0.5f, 0.5f, k == 0 ? -7 : 4, k == 0 ? -4 : 0, k == 0 ? 13 : 24, 6); p.transform.localRotation = Quaternion.Euler(0, 0, k == 0 ? -45 : 50); }
            var t = Kit.Texto(padre, texto, tam, Paleta.Blanco, 800, TextAlignmentOptions.Left); t.En(0, 1, 0, 0.5f, x + 56, y, ancho - 56, 56); t.Encoge(24);
        }
    }

    /// Precios que se entienden de un vistazo: amarillo con moneda = monedas del juego; verde = dinero de verdad.
    public static class Precios
    {
        static PanelR13 Base(Transform padre, Color a, Color b, Color filo) { var q = Kit.Panel(padre, "Precio", 40); q.En(1, 0, 1, 0, -26, 20, 400, 108); q.Fondo(a, b).Filo(filo, 3.5f).Lustre(0.7f); return q; }
        static void Letra(PanelR13 q, string texto, string pie, Color c, float izq)
        {
            var t = Kit.Texto(q.transform, texto, 48, c, 900); t.Llena(izq, pie == null ? 2 : 38, 20, 2); t.Encoge(22); if (pie == null) return; var p = Kit.Texto(q.transform, pie, 30, c, 800); p.En(0, 0, 0, 0, 0, 0, 10, 10); p.rectTransform.anchorMax = new Vector2(1, 0); p.rectTransform.offsetMin = new Vector2(izq, 8); p.rectTransform.offsetMax = new Vector2(-20, 42); p.Encoge(18);
        }
        public static PanelR13 Dinero(Transform padre, Producto p, string pie = null)
        {
            var caja = Datos.C.Caja; bool tramite = caja.Procesando(p.Id); string precio = caja.Precio(p.Id); var q = Base(padre, Verde1, Verde2, Paleta.H("#D6FFE6")); if (tramite || precio == null) Letra(q, T.De(tramite ? "tienda.procesando" : "tienda.sin_red"), null, Paleta.Tinta, 20); else Letra(q, precio, pie ?? T.De("tienda.dinero"), Paleta.Tinta, 20); return q;
        }
        public static readonly Color Verde1 = Paleta.H("#8BF7B4"), Verde2 = Paleta.H("#27B467");
        public static PanelR13 Monedas(Transform padre, int cuantas)
        {
            var q = Base(padre, Paleta.H("#FFD257"), Paleta.H("#F7A01C"), Paleta.OroClaro); Letra(q, Kit.Num(cuantas), T.De("tienda.del_juego"), Paleta.Tinta, 92); var m = Kit.Imagen(q.transform, "Moneda", Piezas.S("Moneda"), Color.white); m.En(0, 0.5f, 0.5f, 0.5f, 58, 0, 88, 88); return q;
        }
        /// Ya comprado, o que no cuesta nada.
        public static PanelR13 Letrero(Transform padre, string texto) { var q = Base(padre, Paleta.MarinoClaro, Paleta.Marino, Paleta.Menta); Letra(q, texto, null, Paleta.Menta, 20); return q; }
    }

    /// Brillo que cruza una tarjeta de vez en cuando.
    public sealed class Destello : MonoBehaviour
    {
        RectTransform raya; float ancho;
        public static void Crear(Transform padre)
        {
            var c = Kit.Caja(padre, "Destello").Llena(12, 12, 12, 12); c.gameObject.AddComponent<RectMask2D>(); var d = c.gameObject.AddComponent<Destello>(); var p = Kit.Caja(c, "Raya").gameObject.AddComponent<PanelR13>(); p.raycastTarget = false; p.Fondo(Paleta.A(Color.white, 0.26f), Paleta.A(Color.white, 0.10f)).Radio(0); p.En(0, 0.5f, 0.5f, 0.5f, -300, 0, 90, 1600); p.transform.localRotation = Quaternion.Euler(0, 0, -24); d.raya = p.rectTransform;
        }
        void Update() { if (Opciones.MovimientoReducido) { raya.gameObject.SetActive(false); return; } ancho = ((RectTransform)transform).rect.width; float k = Mathf.Repeat(Time.unscaledTime, 3.4f) / 1.1f; raya.anchoredPosition = new Vector2(Mathf.Lerp(-420, ancho + 420, Mathf.Clamp01(k)), 0); }
    }

    /// Paquete recien comprado: que quedo puesto.
    public sealed class VentPaquete : Modal
    {
        protected override Vector2 Tamano => new(P.Vehiculos.Count > 0 ? 1020 : 960, 700 + 62 * Paquetes.Lineas(P).Count + 150); static Producto P;
        public static void Abrir(Producto p) { P = p; Navegador.Uno.Abrir<VentPaquete>(); }
        protected override void Armar(object dato)
        {
            Paquetes.Pintar(Cuerpo, 56); Suena.Desbloqueo(); Titulo(P.Nombre, -54, Paleta.Blanco); HaloUI.Crear(Cuerpo.transform, Vector2.zero, 700, Paleta.A(Paleta.Farol, 0.5f), 0.08f).En(0.5f, 1, 0.5f, 0.5f, 0, -350, 700, 700); var dibujos = new List<Image>(); if (P.Vehiculos.Count == 0) { var i = Kit.Imagen(Cuerpo.transform, "Dibujo", Piezas.S(Paquetes.Icono(P)), Color.white); i.En(0.5f, 1, 0.5f, 0.5f, 0, -340, 360, 360); dibujos.Add(i); }
            for (int q = 0; q < P.Vehiculos.Count; q++) { float x = (q + 0.5f) / P.Vehiculos.Count; var i = Kit.Imagen(Cuerpo.transform, "Bus", Piezas.S("Bus_" + Datos.ModeloDe(P.Vehiculos[q])), Color.white); i.En(x, 1, 0.5f, 0.5f, 0, -330, 350, 260); dibujos.Add(i); var nb = Kit.Texto(Cuerpo.transform, Datos.P.Economia.BuscarVehiculo(P.Vehiculos[q]).Nombre, 40, Paleta.Blanco, 900); nb.En(x, 1, 0.5f, 0.5f, 0, -486, 310, 56); nb.Encoge(26); }
            for (int q = 0; q < dibujos.Count; q++) { var i = dibujos[q]; i.transform.localScale = Vector3.zero; this.Ir(0.45f, k => { if (i) i.transform.localScale = Vector3.one * Mathf.LerpUnclamped(0.3f, 1, Anim.Rebote(k)); }, null, 0.15f * q); }
            var t = Kit.Texto(Cuerpo.transform, T.De("tienda.entregada"), 46, Paleta.OroClaro, 900); t.Banda(1, 1, -540, 60, 60); float y = -650; foreach (string l in Paquetes.Lineas(P)) { Paquetes.Renglon(Cuerpo.transform, l, 90, y, 800, 40); y -= 62; } if (P.Monedas > 0) LluviaDeMonedas.Crear(Cuerpo.transform, new Vector2(0, 200), 18);
            var b = Kit.Principal(Cuerpo.transform, T.De(P.Vehiculos.Count > 0 ? "garaje.titulo" : "comun.continuar"), () => { string ver = P.Vehiculos.Count > 0 ? P.Vehiculos[0] : null; Cerrar(() => { if (ver != null) Nav.Ir<PantGaraje>(new PantGaraje.D { id = ver }); }); }, 54); b.Banda(0, 0, 44, 140, 130);
        }
    }
}
