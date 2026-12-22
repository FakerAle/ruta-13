using System;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// La energia en la barra de arriba: cuanta hay, cuanto cabe y cuanto falta para el proximo punto. Al tocarla se explica todo.
    public sealed class PildoraEnergia : MonoBehaviour
    {
        TextMeshProUGUI cuanta, reloj; Image rayo; int vista = -1, vistoTope; float mira;

        public static PildoraEnergia Crear(Transform padre, Vector2 ancla, float x, float y)
        {
            var b = Kit.Segundo(padre, "", () => Navegador.Uno.Abrir<VentEnergia>(), 38); b.name = "Energia"; b.En(ancla.x, ancla.y, ancla.x, ancla.y, x, y, 236, 84);
            b.Cuerpo.Fondo(Paleta.A(Paleta.MarinoClaro, 0.94f), Paleta.A(Paleta.Marino, 0.96f)).Filo(Color_, 3.5f).Radio(42);
            var p = b.gameObject.AddComponent<PildoraEnergia>(); p.cuanta = b.Rotulo; p.cuanta.Llena(78, 4, 20, 8);
            p.rayo = Kit.Imagen(b.Cuerpo.transform, "Rayo", Piezas.S("Energia"), Color.white); p.rayo.En(0, 0.5f, 0.5f, 0.5f, 42, 1, 84, 84);
            p.reloj = Kit.Texto(b.transform, "", 25, Paleta.Blanco, 800); p.reloj.Banda(0, 1, -3, 34, 0); PantInicio.Sombra(p.reloj); p.Mirar(); return p;
        }
        /// El color de la energia: el azul electrico que no usa nada mas.
        public static readonly Color Color_ = Paleta.H("#5FE3FF"), Honda = Paleta.H("#0F6F9A");

        void Mirar()
        {
            var P = Datos.P; int e = P.Energia, t = P.TopeDeEnergia;
            if (e != vista || t != vistoTope) { if (vista >= 0 && e > vista) rayo.transform.localScale = Vector3.one * 1.3f; vista = e; vistoTope = t; cuanta.text = e + "/" + t; cuanta.color = e < P.Economia.EnergiaPorJuego ? Paleta.H("#FFB08A") : Paleta.Blanco; }
            reloj.text = e >= t ? "" : T.De("energia.proximo", Reloj(P.ProximoPunto));
        }
        void Update()
        {
            rayo.transform.localScale = Vector3.MoveTowards(rayo.transform.localScale, Vector3.one, Time.unscaledDeltaTime * 0.9f);
            if (Time.unscaledTime < mira) return; mira = Time.unscaledTime + 0.25f; Mirar();
        }
        /// Cambiar monedas por energia: aqui y en la tienda.
        public static void Comprar(Action al)
        {
            if (Time.unscaledTime < hasta) return; hasta = Time.unscaledTime + 0.4f; // un toque doble no compra dos veces
            var P = Datos.P; var E = P.Economia; var r = P.ComprarEnergia(); if (r == ResultadoCompraMonedas.Comprado) { Suena.Compra(); Vibra.Suave(); Navegador.Uno.Aviso(T.De("energia.sumaste", E.EnergiaPorMonedas), true); al?.Invoke(); return; }
            Suena.Error(); if (r == ResultadoCompraMonedas.NoGuardado) { Navegador.Uno.Aviso(T.De("error.guardar")); return; }
            Navegador.Uno.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = T.De("ayuda.sin_saldo.titulo"), texto = T.De("energia.cuesta", Kit.Num(E.CosteDeEnergia), Kit.Num(P.Saldo)), si = T.De("ayuda.ver_monedas"), al = () => Navegador.Uno.Ir<PantTienda>(PantTienda.DeMonedas), no = T.De("comun.ahora_no") });
        }
        static float hasta;
        /// Lo que cuesta en monedas, dentro del mismo boton.
        public static void EnMonedas(Boton b, int cuantas)
        {
            var p = Kit.Panel(b.Cuerpo.transform, "Costo", 36); p.En(1, 0.5f, 1, 0.5f, -24, 0, 220, 76); p.Fondo(Paleta.Marino, Paleta.MarinoHondo).Filo(Paleta.Oro, 3).Lustre(0.2f); var i = Kit.Imagen(p.transform, "Moneda", Piezas.S("Moneda"), Color.white); i.En(0, 0.5f, 0.5f, 0.5f, 50, 0, 72, 72); var t = Kit.Texto(p.transform, Kit.Num(cuantas), 46, Paleta.OroClaro, 900); t.Llena(92, 0, 18, 4); t.Encoge(26); b.Rotulo.Llena(150, 6, 250, 8);
        }
        public static string Reloj(TimeSpan t) { int s = Mathf.Max(0, Mathf.CeilToInt((float)t.TotalSeconds)); return s / 60 + ":" + (s % 60).ToString("00"); }

        /// Lo que cuesta tocar ese boton, dentro del mismo boton. Con 0 dice «Gratis» (o nada, si callado).
        public static void Costo(Boton b, int cuanto, bool callado = false)
        {
            var viejo = b.Cuerpo.transform.Find("Costo"); if (viejo) UnityEngine.Object.Destroy(viejo.gameObject); if (cuanto == 0 && callado) return;
            var p = Kit.Panel(b.Cuerpo.transform, "Costo", 36); p.En(1, 0.5f, 1, 0.5f, -24, 0, 158, 72); p.Fondo(Paleta.Marino, Paleta.MarinoHondo).Filo(cuanto == 0 ? Paleta.Menta : Color_, 3).Lustre(0.2f);
            if (cuanto == 0) { var g = Kit.Texto(p.transform, T.De("comun.gratis"), 34, Paleta.Menta, 900); g.Llena(12, 0, 12, 3); g.Encoge(20); }
            else { var i = Kit.Imagen(p.transform, "Rayo", Piezas.S("Energia"), Color.white); i.En(0, 0.5f, 0.5f, 0.5f, 46, 0, 78, 78); var t = Kit.Texto(p.transform, cuanto.ToString(), 44, Paleta.Blanco, 900); t.Llena(84, 0, 18, 4); }
            b.Rotulo.Llena(70, 6, 200, 8); // corrido a la izquierda: centrado del todo, «Volver a intentar» se pegaba a la pastilla
        }
    }

    /// Cuanta energia hay, cuando vuelve y las formas de tener mas ya: un video, monedas o el paquete de mejoras.
    public sealed class VentEnergia : Modal
    {
        public sealed class D { /// Lo que se queria hacer y no alcanzo: cuando ya se puede, sale el boton para seguir.
            public Action seguir; }
        protected override Vector2 Tamano => new(960, (falta ? 1480 : 1330) - (Datos.P.TienePaquete(Producto.Mejoras) ? 210 : 0));
        bool falta; Action seguir; TextMeshProUGUI titulo, cuanta, reloj, hoy; RectTransform lleno; Boton video, sigue; float mira;

        protected override void Armar(object dato)
        {
            var P = Datos.P; var E = P.Economia; bool mejoras = P.TienePaquete(Producto.Mejoras); Cuerpo.Filo(PildoraEnergia.Color_, 5); titulo = Titulo(T.De(falta ? "energia.sin" : "energia.titulo"), -48, PildoraEnergia.Color_); Equis();
            HaloUI.Crear(Cuerpo.transform, Vector2.zero, 620, Paleta.A(PildoraEnergia.Color_, 0.34f), 0.05f).En(0.5f, 1, 0.5f, 0.5f, 0, -300, 620, 620); var i = Kit.Imagen(Cuerpo.transform, "Rayo", Piezas.S("Energia"), Color.white); i.En(0.5f, 1, 0.5f, 0.5f, 0, -290, 290, 290);
            var barra = Kit.Panel(Cuerpo.transform, "Barra", 40); barra.Banda(1, 1, -452, 84, 110); barra.Fondo(Paleta.MarinoHondo, Paleta.Marino).Filo(PildoraEnergia.Color_, 3.5f).Lustre(0); var l = Kit.Panel(barra.transform, "Lleno", 34); l.Fondo(Paleta.H("#8DF0FF"), Paleta.H("#1C9ED6")).Filo(Color.clear, 0); lleno = l.rectTransform; cuanta = Kit.Texto(barra.transform, "", 46, Paleta.Blanco, 900); cuanta.Llena(20, 0, 20, 4); PantInicio.Sombra(cuanta);
            reloj = Kit.Texto(Cuerpo.transform, "", 36, Paleta.OroClaro, 800); reloj.Banda(1, 1, -548, 48, 60); var t = Kit.Texto(Cuerpo.transform, T.De("energia.texto", E.EnergiaPorJuego), 36, Paleta.Blanco, 700); t.Banda(1, 1, -606, 104, 80); t.enableAutoSizing = true; t.fontSizeMax = 36; t.fontSizeMin = 24;
            float y = -730; if (falta) { sigue = Kit.Principal(Cuerpo.transform, T.De("inicio.jugar"), () => { var s = seguir; Cerrar(s); }, 54); sigue.Banda(1, 1, y, 130, 80); PildoraEnergia.Costo(sigue, E.EnergiaPorJuego); y -= 150; }
            video = Kit.Principal(Cuerpo.transform, T.De(Datos.C.Video.Libres ? "energia.libre" : "energia.video", E.EnergiaPorVideo), Video, 48); video.Banda(1, 1, y, 130, 80); video.Cuerpo.Fondo(Paleta.H("#8DF0FF"), Paleta.H("#2AA9DE")).Filo(Paleta.Blanco, 4).Halo(Paleta.A(PildoraEnergia.Color_, 0.3f), 30); var ic = Kit.Imagen(video.Cuerpo.transform, "Video", Piezas.S(Datos.C.Video.Libres ? "VideoLibre" : "Video") ?? Piezas.S("Video"), Color.white); ic.En(0, 0.5f, 0.5f, 0.5f, 84, 2, 104, 104); video.Rotulo.Llena(150, 6, 40, 8); hoy = Kit.Texto(Cuerpo.transform, "", 30, Paleta.Gris, 700); hoy.Banda(1, 1, y - 134, 42, 60); y -= 190;
            var oro = Kit.Principal(Cuerpo.transform, T.De("energia.comprar", E.EnergiaPorMonedas), () => PildoraEnergia.Comprar(Mirar), 48); oro.name = "Con monedas"; oro.Banda(1, 1, y, 130, 80); PildoraEnergia.EnMonedas(oro, E.CosteDeEnergia); var ir = Kit.Imagen(oro.Cuerpo.transform, "Rayo", Piezas.S("Energia"), Color.white); ir.En(0, 0.5f, 0.5f, 0.5f, 84, 2, 108, 108); y -= 150;
            if (!mejoras)
            {
                var m = Kit.Segundo(Cuerpo.transform, "", () => Nav.Ir<PantTienda>(PantTienda.Ofertas, Paso.Derecha), 30); m.Banda(1, 1, y, 200, 60); Paquetes.Pintar(m.Cuerpo, 40); var im = Kit.Imagen(m.Cuerpo.transform, "Mejoras", Piezas.S("Mejoras"), Color.white); im.En(0, 0.5f, 0.5f, 0.5f, 104, 0, 190, 190); var n = Kit.Texto(m.Cuerpo.transform, E.Mejoras.Nombre, 46, Paleta.Blanco, 900, TextAlignmentOptions.Left); n.Llena(206, 104, 170, 22); n.Encoge(28); var x = Kit.Texto(m.Cuerpo.transform, T.De("energia.mejoras", E.TopeConMejoras, E.RepetirDeMejoras), 32, Paleta.Blanco, 700, TextAlignmentOptions.TopLeft); x.Llena(206, 18, 170, 98); x.enableAutoSizing = true; x.fontSizeMax = 32; x.fontSizeMin = 22; Paquetes.Chapa(m.transform, E.Mejoras.Veces, 150, -76, 0);
            }
            Datos.C.Video.CambioDisponible += Mirar; Mirar();
        }
        /// Se sabe antes de medir la tarjeta.
        public static void Abrir(Action seguir) { pendiente = seguir; var v = Navegador.Uno.Abrir<VentEnergia>(); pendiente = null; if (!v) return; }
        static Action pendiente; void Awake() { seguir = pendiente; falta = seguir != null; }
        void OnDestroy() { if (Datos.C != null) Datos.C.Video.CambioDisponible -= Mirar; }

        void Mirar()
        {
            if (!this || !cuanta) return; var P = Datos.P; int e = P.Energia, t = P.TopeDeEnergia; cuanta.text = e + " / " + t; float k = Mathf.Clamp01(e / (float)t); lleno.gameObject.SetActive(k > 0); lleno.anchorMin = Vector2.zero; lleno.anchorMax = new Vector2(Mathf.Max(0.09f, k), 1); lleno.offsetMin = new Vector2(6, 6); lleno.offsetMax = new Vector2(-6, -6);
            reloj.text = e >= t ? T.De("energia.llena") : T.De("energia.proximo", PildoraEnergia.Reloj(P.ProximoPunto)); int q = P.VideosQueQuedan(Videos.Energia); hoy.text = q == 0 ? T.De("energia.manana") : T.De("energia.quedan", q, P.Economia.VideosDeEnergia); if (!pidiendo) video.Activo = Datos.C.Video.SePuede(Videos.Energia); if (sigue) { sigue.Activo = P.AlcanzaLaEnergia; if (sigue.Activo) titulo.text = T.De("energia.titulo"); }
        }
        void Update() { if (Time.unscaledTime < mira) return; mira = Time.unscaledTime + 0.25f; Mirar(); }
        bool pidiendo;
        void Video()
        {
            pidiendo = true; video.Activo = false; Datos.VerVideo(Videos.Energia, r => { pidiendo = false; if (r == ResultadoVideo.NoHay) Nav.Aviso(T.De("error.sin_video_ahora")); else if (r == ResultadoVideo.SinPremio) Nav.Aviso(T.De("llegada.video_esperando")); if (this) Mirar(); });
        }
    }

    /// El regalo por llevar un rato en la carretera: caja, moneda y «¡Ganaste 1.000 monedas!».
    public sealed class VentRegalo : Modal
    {
        protected override Vector2 Tamano => new(920, 1080); protected override bool CierraFuera => false; Image caja; TextMeshProUGUI titulo, texto; Boton b; bool dado;
        protected override void Armar(object dato)
        {
            Cuerpo.Filo(Paleta.Oro, 6); Suena.Desbloqueo(); titulo = Titulo(T.De("regalo.titulo"), -54); HaloUI.Crear(Cuerpo.transform, new Vector2(0, 90), 900, Paleta.A(Paleta.Farol, 0.55f), 0.08f); caja = Kit.Imagen(Cuerpo.transform, "Regalo", Piezas.S("Regalo") ?? Piezas.S("Monedas"), Color.white); caja.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 90, 480, 480);
            texto = Kit.Texto(Cuerpo.transform, T.De("regalo.texto", Datos.P.Economia.MonedasDeRegalo), 42, Paleta.Blanco, 700); texto.Banda(0, 0, 220, 130, 80); texto.enableAutoSizing = true; texto.fontSizeMax = 60; texto.fontSizeMin = 28; b = Kit.Principal(Cuerpo.transform, T.De("regalo.recibir"), Recibir, 58); b.Banda(0, 0, 52, 150, 120); b.gameObject.AddComponent<Respira>();
        }
        void Update() { if (!caja || Opciones.MovimientoReducido) return; float t = Time.unscaledTime; if (!dado) { caja.transform.localRotation = Quaternion.Euler(0, 0, 5 * Mathf.Sin(t * 9) * Mathf.Max(0, Mathf.Sin(t * 1.7f))); caja.transform.localScale = Vector3.one * (1 + 0.03f * Mathf.Sin(t * 3)); } }
        void Recibir()
        {
            if (dado) { Cerrar(); return; } int m = Datos.P.CobrarRegalo(); if (m == 0) { if (Datos.P.RegaloPendiente) Nav.Aviso(T.De("error.guardar")); Cerrar(); return; }
            dado = true; Suena.Monedas(); Suena.Compra(); Vibra.Fuerte(); caja.sprite = Piezas.S("Monedas_3") ?? Piezas.S("Monedas"); caja.transform.localRotation = Quaternion.identity; this.Ir(0.45f, k => { if (caja) caja.transform.localScale = Vector3.one * Mathf.LerpUnclamped(0.4f, 1, Anim.Rebote(k)); }); titulo.text = T.De("regalo.listo", m); texto.text = ""; b.Rotulo.text = T.De("comun.continuar"); LluviaDeMonedas.Crear(Cuerpo.transform, new Vector2(0, 90), 18);
        }
        public override void Atras() => Recibir();
    }

    /// Monedas que saltan desde un punto y caen.
    public sealed class LluviaDeMonedas : MonoBehaviour
    {
        struct M { public RectTransform r; public Vector2 v; public float giro; } M[] todas; float t;
        public static void Crear(Transform padre, Vector2 desde, int cuantas)
        {
            if (Opciones.MovimientoReducido) return; var c = Kit.Caja(padre, "Monedas que saltan"); c.En(0.5f, 0.5f, 0.5f, 0.5f, desde.x, desde.y, 0, 0); var l = c.gameObject.AddComponent<LluviaDeMonedas>(); l.todas = new M[cuantas];
            for (int i = 0; i < cuantas; i++) { var im = Kit.Imagen(c, "Moneda", Piezas.S("Moneda"), Color.white); float d = UnityEngine.Random.Range(56f, 96f); im.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 0, d, d); l.todas[i] = new M { r = im.rectTransform, v = new Vector2(UnityEngine.Random.Range(-620f, 620f), UnityEngine.Random.Range(700f, 1500f)), giro = UnityEngine.Random.Range(-240f, 240f) }; }
        }
        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.04f); t += dt; if (t > 1.7f) { Destroy(gameObject); return; }
            for (int i = 0; i < todas.Length; i++) { todas[i].v.y -= 2600 * dt; todas[i].r.anchoredPosition += todas[i].v * dt; todas[i].r.localRotation = Quaternion.Euler(0, 0, todas[i].giro * t); todas[i].r.GetComponent<Image>().color = new Color(1, 1, 1, Mathf.Clamp01((1.7f - t) * 3)); }
        }
    }
}
