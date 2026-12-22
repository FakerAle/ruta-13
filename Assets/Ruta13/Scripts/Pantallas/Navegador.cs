using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Una pantalla completa. Se crea al entrar y se destruye al salir: no guarda estado propio.
    public abstract class Pantalla : MonoBehaviour
    {
        public RectTransform Raiz { get; internal set; }
        public RectTransform Segura { get; internal set; }
        public CanvasGroup Grupo { get; internal set; }
        protected static Navegador Nav => Navegador.Uno;
        /// Si es falso, se apaga la camara del tablero.
        public virtual bool Mundo3D => false;
        /// Cuanto baja el aviso en esta pantalla para no tapar lo importante.
        public virtual float BajaAviso => 0; public virtual float BajaFrase => 0;
        public abstract void Armar(object dato);
        /// Ya termino la transicion.
        public virtual void Lista() { }
        public virtual void AlSalir() { }
        /// Cambio el tamano de la ventana (plegables): volver a medir lo que no cuelga de anclas.
        public virtual void Medir() { }
        /// Cambio algo que se compra o se gana mientras la pantalla esta puesta.
        public virtual void Repintar() { }
        /// Boton atras de Android.
        public virtual void Atras() { }
    }

    public enum Paso { Fundido, Bajar, Subir, Derecha, Izquierda, Corte }

    public sealed class Navegador : MonoBehaviour
    {
        public static Navegador Uno { get; private set; }
        public RectTransform Lienzo; RectTransform capaPantallas, capaModales, capaAvisos; public Action<bool> Mundo; /// La pantalla a la que se va usa el tablero o el mapa.
        public bool Destino3D { get; private set; }
        public Pantalla Actual { get; private set; } readonly List<Modal> modales = new(); public bool Moviendo { get; private set; }
        public bool HayModal => modales.Count > 0;
        public Modal ModalActual => modales.Count > 0 ? modales[^1] : null;

        public void Iniciar(RectTransform lienzo)
        {
            Uno = this; Lienzo = lienzo; capaPantallas = Kit.Caja(lienzo, "Pantallas").Llena(); capaModales = Kit.Caja(lienzo, "Ventanas").Llena(); capaAvisos = Kit.Caja(lienzo, "Avisos").Llena();
        }

        public T Ir<T>(object dato = null, Paso paso = Paso.Fundido, float dur = 0.34f) where T : Pantalla
        {
            CerrarModales(); CallarRadio(); var vieja = Actual; var r = Kit.Caja(capaPantallas, typeof(T).Name).Llena(); var g = r.gameObject.Grupo();
            var p = r.gameObject.AddComponent<T>(); p.Raiz = r; p.Grupo = g; p.Segura = Kit.Caja(r, "Area segura"); p.Segura.gameObject.AddComponent<AreaSegura>();
            Destino3D = p.Mundo3D; if (vieja) vieja.AlSalir(); Actual = p; if (p.Mundo3D) Mundo?.Invoke(true); // la vieja suelta el tablero antes de que lo tome la nueva
            // Si una pantalla falla al armarse, el jugador se queda donde estaba.
            try { p.Armar(dato); } catch (System.Exception e) { Debug.LogException(e); Destroy(r.gameObject); Actual = vieja; if (typeof(T) != typeof(PantInicio)) Ir<PantInicio>(null, Paso.Corte); return null; }
            p.Segura.SetAsLastSibling();
            void Fin() { if (vieja) Destroy(vieja.gameObject); if (Actual != p) return; g.alpha = 1; g.blocksRaycasts = true; r.anchoredPosition = Vector2.zero; Moviendo = false; if (!p.Mundo3D) Mundo?.Invoke(false); p.Lista(); }
            if (vieja == null && paso == Paso.Fundido) { }
            if (paso == Paso.Corte || (Opciones.MovimientoReducido && paso != Paso.Fundido)) { Fin(); return p; }
            Moviendo = true; g.blocksRaycasts = false; if (vieja) vieja.Grupo.blocksRaycasts = false; var t = capaPantallas.rect.size;
            Vector2 d = paso switch { Paso.Bajar => new(0, -t.y), Paso.Subir => new(0, t.y), Paso.Derecha => new(t.x, 0), Paso.Izquierda => new(-t.x, 0), _ => Vector2.zero };
            // Una pantalla con tablero 3D es transparente: la vieja va encima y se retira.
            if (p.Mundo3D && vieja) vieja.transform.SetAsLastSibling();
            this.Ir(dur, k =>
            {
                float s = Anim.Suave(k); if (!r) return;
                if (d == Vector2.zero) { if (p.Mundo3D) { if (vieja) vieja.Grupo.alpha = 1 - s; g.alpha = s; } else { g.alpha = s; if (vieja && vieja.Mundo3D) vieja.Grupo.alpha = 1 - s; } }
                else { r.anchoredPosition = d * (1 - s); if (vieja) vieja.Raiz.anchoredPosition = -d * s; }
            }, Fin);
            return p;
        }

        public T Abrir<T>(object dato = null) where T : Modal
        {
            foreach (var x in modales) if (x is T && !x.Cerrando) return (T)x;
            var r = Kit.Caja(capaModales, typeof(T).Name).Llena(); var m = r.gameObject.AddComponent<T>(); m.Raiz = r; modales.Add(m); m.Preparar(dato); return m;
        }

        internal void Quitar(Modal m) => modales.Remove(m);
        public void CerrarModales() { foreach (var m in modales.ToArray()) { modales.Remove(m); if (m) Destroy(m.gameObject); } }

        RectTransform aviso;
        public void Aviso(string texto, bool bueno = false)
        {
            if (aviso) Destroy(aviso.gameObject); var c = aviso = Kit.Caja(capaAvisos, "Aviso"); var p = Kit.Panel(c, "Fondo", 40).Llena(); p.Filo(bueno ? Paleta.A(Paleta.Menta, 0.9f) : Paleta.A(Paleta.Oro, 0.9f), 3);
            var t = Kit.Texto(p.transform, texto, 36, Paleta.Blanco, 700); t.Llena(36, 18, 36, 18); float w = Mathf.Min(900, t.GetPreferredValues(texto, 828, 0).x + 80), h = t.GetPreferredValues(texto, w - 72, 0).y + 44;
            c.En(0.5f, 1, 0.5f, 1, 0, 0, w, h); var g = c.gameObject.Grupo(); g.blocksRaycasts = false; float tope = -(Lienzo.rect.height * (1 - Screen.safeArea.yMax / Mathf.Max(1, Screen.height)) + 150);
            var anim = c.gameObject.AddComponent<Soplo>(); if (frase) tope -= 150; if (Actual) tope -= Actual.BajaAviso; anim.Ir(0.28f, k => { c.anchoredPosition = new Vector2(0, tope + (1 - Anim.Rebote(k)) * 70); g.alpha = k; });
            anim.Ir(0.3f, k => g.alpha = 1 - k, () => { if (c) Destroy(c.gameObject); }, 2.6f + texto.Length * 0.022f);
        }

        Transform frase;
        /// Frase suelta de la radio sobre el tablero: se lee sin parar de jugar.
        public void FraseDeRadio(Ruta13.Servicios.Mensaje m)
        {
            if (frase) Destroy(frase.gameObject); if (aviso) Destroy(aviso.gameObject); var c = frase = Kit.Caja(capaAvisos, "Radio"); var r = (RectTransform)c; var p = Kit.Panel(c, "Fondo", 40).Llena(); p.Filo(Paleta.A(Paleta.Menta, 0.75f), 3); p.Fondo(Paleta.A(Paleta.H("#10294F"), 0.95f), Paleta.A(Paleta.MarinoHondo, 0.97f));
            var o = Kit.Caja(p.transform, "Onda").gameObject.AddComponent<OndaVoz>(); o.Barras = 9; o.color = Paleta.Menta; o.En(0, 0.5f, 0.5f, 0.5f, 74, 0, 84, 46); o.Habla = true; var t = Kit.Texto(p.transform, "", 37, Paleta.Blanco, 700, TMPro.TextAlignmentOptions.Left); t.Llena(140, 14, 34, 16); t.enableAutoSizing = true; t.fontSizeMax = 37; t.fontSizeMin = 26;
            r.En(0.5f, 1, 0.5f, 1, 0, 0, 940, 132); var g = c.gameObject.Grupo(); g.blocksRaycasts = false; float tope = -(Lienzo.rect.height * (1 - Screen.safeArea.yMax / Mathf.Max(1, Screen.height)) + 150 + (Actual ? Actual.BajaFrase : 0)); Suena.Radio(); Suena.Voz(true); Ruta13.Servicios.Central.Actual.Radio.Oido(m);
            float espera = 0.3f; var anim = c.gameObject.AddComponent<Soplo>(); anim.Ir(0.28f, k => { r.anchoredPosition = new Vector2(0, tope + (1 - Anim.Rebote(k)) * 70); g.alpha = k; });
            foreach (var f in m.Frases) { var q = f; anim.Ir(0.2f, k => { t.text = q.Texto; t.color = Color.Lerp(PantLlamada.ColorDe(q.Quien), Color.white, q.Quien == Ruta13.Servicios.QuienHabla.Hermana ? 1 : 0.35f); t.fontStyle = q.Quien == Ruta13.Servicios.QuienHabla.Canal ? TMPro.FontStyles.Italic : TMPro.FontStyles.Normal; t.alpha = k; }, null, espera); espera += Mathf.Max(2.2f, f.Segundos) + 0.5f; }
            anim.Ir(0.3f, k => g.alpha = 1 - k, () => { Suena.Voz(false); if (c) Destroy(c.gameObject); }, espera);
        }
        public void CallarRadio() { if (frase) { Destroy(frase.gameObject); Suena.Voz(false); } }

        // El gesto de volver de Android baja y suelta la tecla en el mismo cuadro: wasPressedThisFrame no la ve, una accion si.
        InputAction atras; bool pedido;
        void OnEnable() { atras = new InputAction("Atras", InputActionType.Button, "<Keyboard>/escape"); atras.performed += _ => pedido = true; atras.Enable(); }
        void OnDisable() { if (atras == null) return; atras.Disable(); atras.Dispose(); atras = null; }
        void Update()
        {
            if (!pedido) return; pedido = false; if (Moviendo) return;
            if (modales.Count > 0) modales[^1].Atras(); else if (Actual) Actual.Atras();
        }
    }

    /// Solo sirve para correr animaciones en un objeto suelto.
    public sealed class Soplo : MonoBehaviour { }

    /// Ventana sobre la pantalla: velo, tarjeta y cierre tocando fuera.
    public abstract class Modal : MonoBehaviour
    {
        public RectTransform Raiz { get; internal set; }
        protected RectTransform Tarjeta; protected PanelR13 Cuerpo; CanvasGroup velo; /// Se llama una vez, cuando la ventana ya se cerro.
        public Action Luego; public bool Cerrando { get; private set; }
        protected static Navegador Nav => Navegador.Uno;
        protected virtual bool CierraFuera => true; protected virtual Vector2 Tamano => new(900, 900); protected virtual bool DesdeAbajo => false;
        protected abstract void Armar(object dato);
        public virtual void Atras() { if (CierraFuera) Cerrar(); }

        internal void Preparar(object dato)
        {
            velo = gameObject.Grupo(); var f = Kit.Caja(Raiz, "Velo").Llena(); Kit.TocaFuera(f, () => { if (CierraFuera) Cerrar(); });
            var s = Kit.Caja(Raiz, "Area segura"); s.gameObject.AddComponent<AreaSegura>(); Tarjeta = Kit.Caja(s, "Tarjeta"); var t = Tamano; float alto = Raiz.rect.height > 1 ? Raiz.rect.height : 1920; t.y = Mathf.Min(t.y, alto - 220);
            if (DesdeAbajo) Tarjeta.En(0.5f, 0, 0.5f, 0, 0, 28, t.x, t.y); else Tarjeta.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 0, t.x, t.y);
            Cuerpo = Kit.PanelOro(Tarjeta, "Cuerpo", 56).Llena(); Cuerpo.Fondo(Paleta.Marino, Paleta.MarinoHondo); Cuerpo.raycastTarget = true; Armar(dato);
            float y0 = Tarjeta.anchoredPosition.y; this.Ir(0.26f, k => { velo.alpha = Anim.Sale(k); if (DesdeAbajo) Tarjeta.anchoredPosition = new Vector2(0, y0 - (1 - Anim.Sale(k)) * 420); else Tarjeta.localScale = Vector3.one * Mathf.LerpUnclamped(0.9f, 1, Anim.Rebote(k)); });
        }

        public void Cerrar(Action luego = null)
        {
            if (Cerrando) return; Cerrando = true; Nav.Quitar(this); velo.blocksRaycasts = false; AlCerrar();
            this.Ir(0.16f, k => velo.alpha = 1 - k, () => { Destroy(gameObject); luego?.Invoke(); Luego?.Invoke(); });
        }
        protected virtual void AlCerrar() { }

        protected TextMeshProUGUI Titulo(string t, float y = -34, Color? c = null) { var x = Kit.Texto(Cuerpo.transform, t, 60, c ?? Paleta.Oro, 900); x.Banda(1, 1, y, 84, 110); return x.Encoge(34); }
        protected Boton Equis() { var b = Kit.Icono(Cuerpo.transform, "Cerrar", null, () => Cerrar()); b.En(1, 1, 1, 1, -24, -24, 88, 88); Piezas.Cruz(b.Cuerpo.transform, 30, 7, Paleta.OroClaro); return b; }
    }
}
