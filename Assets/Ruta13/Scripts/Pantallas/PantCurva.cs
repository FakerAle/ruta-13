using System.Collections.Generic;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Portada de una historia que no es la principal: titulo, que se busca, cuanto va y por donde seguir.
    public abstract class PantPortada : Pantalla
    {
        protected abstract Viaje Viaje { get; }
        protected Progreso P => Datos.P; protected Mundo M => Mundo.De(Viaje);
        protected abstract void Escena();
        protected abstract string Titulo { get; } protected abstract string Lema { get; } protected abstract string Objetivo { get; } protected abstract string Seguir(Nivel n); protected abstract string Papeles { get; }
        protected abstract (string texto, float k)[] Barras();

        public override void Armar(object dato)
        {
            bool recien = dato is true; var m = M; Escena(); Piezas.Velo(Raiz, 1000, Paleta.A(m.Noche, 0.94f)); Piezas.Velo(Raiz, 760, Paleta.A(m.Noche, 0.95f), true); Piezas.Atras(Segura, Atras); Saldo.Crear(Segura, new Vector2(1, 1), -28, -30, () => P.Saldo, () => Nav.Ir<PantTienda>(PantTienda.DeMonedas, Paso.Derecha)); PildoraEnergia.Crear(Segura, new Vector2(1, 1), -28, -128);
            var t = Kit.Texto(Segura, T.De(Titulo), 132, m.Letra, 900); t.Banda(1, 1, -170, 170, 50); t.Encoge(70); if (Viaje == Viaje.Curva32) t.gameObject.AddComponent<Titila>(); var l = Kit.Texto(Segura, T.De(Lema), 44, Color.Lerp(m.Letra, Paleta.Blanco, 0.35f), 700); l.Banda(1, 1, -336, 64, 70); l.Encoge(28); PantInicio.Sombra(l);
            string q = P.Proximo(Viaje); var n = P.BuscarNivel(q ?? Viajes.Id(Viaje, Viajes.Niveles(Viaje))); float y = 60;
            var b = Kit.Principal(Segura, q == null ? T.De("llegada.mapa") : Seguir(n), () => { if (q == null) Nav.Ir<PantMapa>(Viaje); else PantInicio.Jugar(n); }, 62); b.En(0.5f, 0, 0.5f, 0, 0, y + 196, 860, 168); b.Rotulo.Encoge(36); b.Cuerpo.Fondo(Color.Lerp(m.Letra, Paleta.Blanco, 0.25f), m.Num2).Filo(m.NumFilo, 5).Halo(Paleta.A(m.Luz, 0.4f), 40); b.gameObject.AddComponent<Respira>();
            void B(string texto, string icono, float x, System.Action al, int num) { var s = Kit.Segundo(Segura, texto, al, 44); s.En(0.5f, 0, 0.5f, 0, x, y, 420, 150); s.Cuerpo.Fondo(m.Panel1, m.Panel2).Filo(Paleta.A(m.Filo, 0.7f), 3.5f); var sp = Piezas.S(icono); if (sp) { var i = Kit.Imagen(s.Cuerpo.transform, "Icono", sp, Color.white); i.En(0, 0.5f, 0.5f, 0.5f, 74, 4, 124, 124); s.Rotulo.Llena(140, 4, 20, 8); } if (num > 0) Piezas.Burbuja(s.Cuerpo.transform, num.ToString(), m.Chapa, -14, -12, 54, new Vector2(1, 1)); }
            B(T.De("barra.mapa"), "Mapa", -220, () => Nav.Ir<PantMapa>(Viaje), 0); B(T.De(Papeles), m.Papel, 220, () => Nav.Ir<PantRadio>(Viaje), Mundo.PorOir(Viaje));
            // Que se busca y cuanto va.
            var p = Kit.Panel(Segura, "Cuenta", 44); p.En(0.5f, 0, 0.5f, 0, 0, y + 400, 860, 250); p.Fondo(Paleta.A(Color.Lerp(m.Panel1, m.Noche, 0.35f), 0.94f), Paleta.A(Color.Lerp(m.Panel2, m.Noche, 0.5f), 0.96f)).Filo(Paleta.A(m.Filo, 0.5f), 3); var o = Kit.Texto(p.transform, T.De(Objetivo), 36, Paleta.Blanco, 700); o.Banda(1, 1, -18, 92, 40); o.enableAutoSizing = true; o.fontSizeMax = 36; o.fontSizeMin = 24;
            var barras = Barras(); for (int i = 0; i < barras.Length; i++)
            {
                var f = Kit.Panel(p.transform, "Barra", 19); f.Banda(0, 0, 78 - 58 * i, 48, 34); f.Fondo(Color.Lerp(m.Noche, Color.black, 0.3f)).Filo(Paleta.A(m.Filo, 0.4f), 2).Lustre(0); var r = Kit.Panel(f.transform, "Va", 17); r.rectTransform.anchorMin = Vector2.zero; r.rectTransform.anchorMax = new Vector2(Mathf.Clamp(barras[i].k, 0.06f, 1), 1); r.rectTransform.offsetMin = new Vector2(4, 4); r.rectTransform.offsetMax = new Vector2(-4, -4); r.Fondo(m.Num1, m.Num2).Filo(Color.clear, 0); if (barras[i].k <= 0) r.gameObject.SetActive(false); var x = Kit.Texto(f.transform, barras[i].texto, 30, Paleta.Blanco, 800); x.Llena(16, 0, 16, 3); x.Encoge(20);
            }
            Suena.Terminal(Viaje); if (recien) { var g = Segura.gameObject.Grupo(); g.alpha = 0; this.Ir(1.1f, k => { if (g) g.alpha = Anim.Suave(k); }, null, 0.5f); }
        }

        /// Dos laminas con paralaje, niebla que pasa entre ellas y puntos de luz.
        protected static void Fondo(RectTransform raiz, bool vivo, string nombre, Color arriba, Color abajo, Color niebla, Color puntos)
        {
            var g = Kit.Caja(raiz, "Escena").Llena().Aparte(); Piezas.Cielo(g, arriba, abajo); var par = g.gameObject.AddComponent<Paralaje>(); void C(string n, float k) { if (!CatalogoArte.Lamina(n)) return; var l = Piezas.Capa(g, n, 0.46f, 1.04f); par.Capas.Add((l.GetComponent<Cubre>(), k)); }
            C(nombre + "_Fondo", 7); if (vivo) for (int i = 0; i < 5; i++) { var h = HaloUI.Crear(g, new Vector2(0, -520 + i * 150), 1100, Paleta.A(niebla, 0.10f), 0.1f); h.rectTransform.sizeDelta = new Vector2(1500, 420); h.gameObject.AddComponent<NieblaUI>().Poner(i); } C(nombre + "_Frente", 26);
            if (vivo) { var lu = Kit.Caja(g, "Luces").gameObject.AddComponent<LuciernagasUI>(); lu.Llena(0, 400, 0, 500); lu.color = Paleta.A(puntos, 0.55f); lu.Cantidad = 9; }
        }
        public override void Atras() => Nav.Ir<PantInicio>();
    }

    /// La curva 32: la otra carretera, la que no deberia estar ahi.
    public sealed class PantCurva : PantPortada
    {
        protected override Viaje Viaje => Viaje.Curva32; int Hojas => P.Superados(Viaje.Curva32);
        /// Ya se dijeron los trece nombres: ahora hay que llevarlos a su casa.
        bool DeVuelta => Hojas >= Viajes.FinDeLosNombres;
        protected override string Titulo => "terror.titulo"; protected override string Lema => "terror.lema"; protected override string Objetivo => DeVuelta ? "terror.objetivo.vuelta" : "terror.objetivo"; protected override string Papeles => "radio.pestana.curva32";
        protected override string Seguir(Nivel n) => Hojas == 0 ? T.De("terror.entrar") : T.De(P.HayIntento(n.Id) ? "nivel.retomar" : "terror.seguir", n.Numero);
        protected override (string, float)[] Barras() { int nom = DeVuelta ? Datos.C.Radio.EnSuCasa : Datos.C.Radio.NombresHallados, t = Viajes.Niveles(Viaje); return new[] { (T.De("radio.hojas_de", Hojas, t), Hojas / (float)t), (T.De(DeVuelta ? "terror.en_casa" : "terror.nombres", nom), nom / 13f) }; }
        protected override void Escena() => Fondo(Raiz, true);
        public static void Fondo(RectTransform raiz, bool vivo) => Fondo(raiz, vivo, "Terror", Paleta.H("#0A2A33"), Paleta.H("#02090C"), Paleta.H("#A9D6D4"), Paleta.H("#8FE6DC"));
    }

    /// Ruta 3013: el bus cayo en un hueco y salio mil anos despues.
    public sealed class PantFuturo : PantPortada
    {
        protected override Viaje Viaje => Viaje.Futuro; int Registros => P.Superados(Viaje.Futuro);
        protected override string Titulo => "futuro.titulo"; protected override string Lema => "futuro.lema"; protected override string Objetivo => "futuro.objetivo"; protected override string Papeles => "radio.pestana.futuro";
        protected override string Seguir(Nivel n) => Registros == 0 && !P.HayIntento(n.Id) ? T.De("futuro.gratis") + "  ·  " + T.De("futuro.empezar") : T.De(P.HayIntento(n.Id) ? "nivel.retomar" : "futuro.seguir", n.Numero);
        /// Cada capitulo completo deja una parte de la maquina.
        public static int Partes { get { int n = 0; for (int c = 1; c <= Viajes.Capitulos(Viaje.Futuro); c++) if (Datos.P.Ganado(Viajes.Id(Viaje.Futuro, c * Viajes.PorDiez))) n++; return n; } }
        protected override (string, float)[] Barras() { int t = Viajes.Niveles(Viaje), m = Partes; return new[] { (T.De("radio.registros_de", Registros, t), Registros / (float)t), (T.De("futuro.partes", m), m / 10f) }; }
        protected override void Escena() => Fondo(Raiz, true);
        public static void Fondo(RectTransform raiz, bool vivo) => Fondo(raiz, vivo, "Futuro", Paleta.H("#2A1468"), Paleta.H("#0B0524"), Paleta.H("#C9A2FF"), Paleta.H("#7FF0FF"));
    }

    /// Niebla que cruza despacio.
    public sealed class NieblaUI : MonoBehaviour
    {
        int i; float x0; public void Poner(int k) { i = k; x0 = k * 431 % 1700 - 850; }
        void Update() { float v = Opciones.MovimientoReducido ? 0 : Time.unscaledTime * (16 + 7 * i) * (i % 2 == 0 ? 1 : -1); var r = (RectTransform)transform; r.anchoredPosition = new Vector2(Mathf.Repeat(x0 + v + 1300, 2600) - 1300, r.anchoredPosition.y); }
    }

    /// Letrero con mal contacto: casi siempre quieto, a ratos falla.
    public sealed class Titila : MonoBehaviour
    {
        TextMeshProUGUI t; float sig = 2, falla; void Start() => t = GetComponent<TextMeshProUGUI>();
        void Update() { if (!t || Opciones.MovimientoReducido) return; sig -= Time.unscaledDeltaTime; if (sig < 0) { sig = Random.Range(2.5f, 6.5f); falla = Random.Range(0.25f, 0.6f); } falla -= Time.unscaledDeltaTime; t.alpha = falla > 0 ? 0.35f + 0.65f * Mathf.PerlinNoise(Time.unscaledTime * 22, 0.3f) : 0.97f; }
    }

    /// Una pagina del cuaderno, para leerla con calma y pasar a la siguiente.
    public sealed class VentHoja : Modal
    {
        protected override Vector2 Tamano => new(1020, 1240); Hoja hoja; RectTransform papel; Boton menos, mas;
        protected override void Armar(object dato)
        {
            hoja = (Hoja)dato; Cuerpo.Fondo(Color.clear).Filo(Color.clear, 0).Lustre(0); Equis(); menos = Kit.Icono(Cuerpo.transform, "Anterior", null, () => Pasar(-1)); menos.En(0, 0, 0, 0, 70, 40, 140, 140); Piezas.Punta(menos.Cuerpo.transform, 60, 13, Paleta.OroClaro, true); mas = Kit.Icono(Cuerpo.transform, "Siguiente", null, () => Pasar(1)); mas.En(1, 0, 1, 0, -70, 40, 140, 140); Piezas.Punta(mas.Cuerpo.transform, 60, 13, Paleta.OroClaro); Pintar(0);
        }
        Hoja Otra(int d) { var l = Datos.C.Radio.Hojas(hoja.Viaje); for (int i = hoja.Numero - 1 + d; i >= 0 && i < l.Count; i += d) if (Datos.C.Radio.Estado(l[i]) != EstadoMensaje.Bloqueado) return l[i]; return null; }
        void Pasar(int d) { var h = Otra(d); if (h == null) return; hoja = h; Suena.Papel(); Pintar(d); }
        void Pintar(int d)
        {
            if (papel) Destroy(papel.gameObject); Datos.C.Radio.Leida(hoja); papel = Papel(Cuerpo.transform, hoja, 940, 900); papel.En(0.5f, 1, 0.5f, 1, 0, -90, 940, 900); papel.SetSiblingIndex(0); var p = papel; float lado = d == 0 ? 0 : d * 500; this.Ir(0.3f, k => { if (!p) return; float s = Anim.Sale(k); p.anchoredPosition = new Vector2(lado * (1 - s), -90); p.localRotation = Quaternion.Euler(0, 0, Mathf.Lerp(d * 6 + 3, (hoja.Numero % 5 - 2) * 0.6f, s)); p.gameObject.Grupo().alpha = k * 1.6f; }); menos.Activo = Otra(-1) != null; mas.Activo = Otra(1) != null;
        }

        /// El papel: renglones, borde arrancado y la letra de quien la escribio.
        public static RectTransform Papel(Transform padre, Hoja h, float w, float alto)
        {
            if (h.Viaje == Viaje.Futuro) return Registro(padre, h, w, alto);
            var r = Kit.Caja(padre, "Papel"); r.sizeDelta = new Vector2(w, alto); var p = Kit.Panel(r, "Hoja", 10).Llena(); p.raycastTarget = true; p.Fondo(Paleta.H("#F3E6C4"), Paleta.H("#D9C08C")).Filo(Paleta.H("#8D7347"), 2).Lustre(0); for (float y = 150; y < alto - 50; y += 62) { var l = Kit.Panel(p.transform, "Renglon", 1); l.Banda(1, 1, -y, 2, 46); l.Fondo(Paleta.A(Paleta.H("#5F7FA6"), 0.28f)).Filo(Color.clear, 0).Lustre(0); } var m = Kit.Panel(p.transform, "Margen", 1); m.rectTransform.anchorMin = new Vector2(0, 0); m.rectTransform.anchorMax = new Vector2(0, 1); m.rectTransform.offsetMin = new Vector2(112, 0); m.rectTransform.offsetMax = new Vector2(115, 0); m.Fondo(Paleta.A(Paleta.H("#C2503A"), 0.4f)).Filo(Color.clear, 0).Lustre(0);
            for (int i = 0; i < 3; i++) { var a = Kit.Panel(p.transform, "Hueco", 18); a.En(0, 1 - (i + 0.5f) / 3f, 0.5f, 0.5f, 54, 0, 34, 34); a.Fondo(Paleta.H("#0A1B22")).Filo(Paleta.H("#B49B66"), 3).Lustre(0); }
            var n = Kit.Texto(p.transform, T.De("radio.hoja", h.Numero), 46, Paleta.H("#8A3B2C"), 900, TextAlignmentOptions.Left); n.Banda(1, 1, -40, 70, 0); n.rectTransform.offsetMin = new Vector2(146, n.rectTransform.offsetMin.y); var t = Kit.Texto(p.transform, h.Texto, 54, Paleta.H("#22304F"), 700, TextAlignmentOptions.TopLeft); t.Llena(146, 50, 50, 128); t.enableAutoSizing = true; t.fontSizeMax = 54; t.fontSizeMin = 30; t.fontStyle = FontStyles.Italic; t.lineSpacing = 4; return r;
        }

        /// Un registro del libro de turnos: ficha de vidrio con la noche en la que se escribio.
        static RectTransform Registro(Transform padre, Hoja h, float w, float alto)
        {
            var m = Mundo.De(Viaje.Futuro); var r = Kit.Caja(padre, "Papel"); r.sizeDelta = new Vector2(w, alto); var p = Kit.Panel(r, "Registro", 44).Llena(); p.raycastTarget = true; p.Fondo(Paleta.A(Paleta.H("#4A2A92"), 0.98f), Paleta.A(Paleta.H("#180B3E"), 0.99f)).Filo(Paleta.H("#8AF0FF"), 4).Halo(Paleta.A(m.Luz, 0.35f), 36);
            for (float y = 168; y < alto - 40; y += 14) { var l = Kit.Panel(p.transform, "Linea", 1); l.Banda(1, 1, -y, 1.5f, 34); l.Fondo(Paleta.A(Paleta.H("#8AF0FF"), 0.07f)).Filo(Color.clear, 0).Lustre(0); }
            var ic = Piezas.S("Registro"); if (ic) { var i = Kit.Imagen(p.transform, "Icono", ic, Color.white); i.En(0, 1, 0.5f, 0.5f, 96, -88, 132, 132); } var n = Kit.Texto(p.transform, h.Fecha, 50, Paleta.H("#8AF0FF"), 900, TextAlignmentOptions.Left); n.Banda(1, 1, -46, 84, 0); n.rectTransform.offsetMin = new Vector2(176, n.rectTransform.offsetMin.y); n.rectTransform.offsetMax = new Vector2(-40, n.rectTransform.offsetMax.y); n.Encoge(30); var ra = Kit.Panel(p.transform, "Raya", 2); ra.Banda(1, 1, -150, 4, 40); ra.Fondo(Paleta.A(Paleta.H("#8AF0FF"), 0.5f)).Filo(Color.clear, 0).Lustre(0);
            var t = Kit.Texto(p.transform, h.Texto, 54, Paleta.Blanco, 700, TextAlignmentOptions.TopLeft); t.Llena(56, 46, 50, 184); t.enableAutoSizing = true; t.fontSizeMax = 54; t.fontSizeMin = 30; t.lineSpacing = 4; return r;
        }
    }

    /// Entre una temporada y la siguiente: que hay despues y cuanto cuesta pasar.
    public sealed class VentPeaje : Modal
    {
        protected override Vector2 Tamano => new(960, 1180); int temporada;
        protected override void Armar(object dato)
        {
            temporada = (int)dato; var pr = Datos.P.Economia.Peaje(temporada); var te = Viajes.Temporadas[temporada - 1]; Titulo(T.De("temporada." + temporada + ".nombre"), -48); Equis(); string post = new[] { null, null, "Postal_Mar", "Postal_Saca", "Postal_Nueva" }[temporada];
            var marco = Kit.Panel(Cuerpo.transform, "Vista", 30); marco.Banda(1, 1, -160, 400, 60); marco.Filo(Paleta.Oro, 5); var dentro = Kit.Caja(marco.transform, "Dentro").Llena(8, 8, 8, 8); dentro.gameObject.AddComponent<RectMask2D>(); var lam = CatalogoArte.Lamina(post) ?? CatalogoArte.Lamina("Inicio_Cielo"); var im = Kit.Lamina(dentro, "Imagen", lam); var cu = im.gameObject.AddComponent<Cubre>(); if (lam) cu.Proporcion = (float)lam.width / lam.height; var ic = (Datos.P.Economia.EsGratis(temporada) ? Piezas.S("Gratis") : null) ?? Piezas.S("Peaje"); if (ic) { var i = Kit.Imagen(marco.transform, "Icono", ic, Color.white); i.En(1, 0, 0.5f, 0.5f, -110, 40, 230, 230); } Piezas.Etiqueta(marco.transform, T.De("nivel.titulo", te.Desde + "–" + te.Hasta), Paleta.MarinoHondo, Paleta.Farol, 0, 26, 420, 60, new Vector2(0.5f, 1));
            var t = Kit.Texto(Cuerpo.transform, T.De("peaje." + temporada + ".texto"), 40, Paleta.Blanco, 700); t.Banda(1, 1, -590, 210, 70); t.enableAutoSizing = true; t.fontSizeMax = 40; t.fontSizeMin = 26; if (Datos.P.Economia.EsGratis(temporada)) { Gratis(); return; } bool falta = temporada > 2 && !Datos.P.TieneTemporada(temporada - 1), tramite = Datos.C.Caja.Procesando(pr.Id); string precio = Datos.C.Caja.Precio(pr.Id);
            var b = Kit.Principal(Cuerpo.transform, falta ? T.De("peaje.falta_otro") : tramite ? T.De("tienda.procesando") : precio == null ? T.De("tienda.sin_red") : T.De("peaje.pagar", precio), () => { var id = pr.Id; Cerrar(() => Compras.Comprar(id)); }, 54); b.Banda(0, 0, 176, 156, 70); b.Activo = !falta && !tramite && precio != null; var n = Kit.Texto(Cuerpo.transform, T.De("peaje.una_vez"), 32, Paleta.Menta, 700); n.Banda(0, 0, 108, 50, 60); n.Encoge(22);
            var a = Kit.Segundo(Cuerpo.transform, T.De("comun.ahora_no"), () => Cerrar(), 36); a.En(0.5f, 0, 0.5f, 0, 0, 18, 360, 84);
        }

        /// Este va por la casa: se toca y sube la talanquera.
        void Gratis()
        {
            Piezas.Etiqueta(Cuerpo.transform, T.De("peaje.gratis"), Paleta.MentaHonda, Paleta.Blanco, 70, -186, 250, 70, new Vector2(0, 1)); bool ya = false; Boton b = null;
            b = Kit.Principal(Cuerpo.transform, T.De("peaje.abrir_gratis"), () => { if (ya) return; ya = true; b.Activo = false; if (!Datos.P.AbrirGratis(temporada)) { ya = false; b.Activo = true; Nav.Aviso(T.De("error.guardar")); return; } Cerrar(() => Compras.Abierta(temporada)); }, 50); b.Banda(0, 0, 176, 156, 70); b.Rotulo.Encoge(30); b.Cuerpo.Fondo(Paleta.H("#8CF5C2"), Paleta.MentaHonda).Filo(Paleta.Blanco, 4).Halo(Paleta.A(Paleta.Menta, 0.35f), 34); b.gameObject.AddComponent<Respira>();
            var n = Kit.Texto(Cuerpo.transform, T.De("peaje.gratis_nota"), 32, Paleta.Menta, 700); n.Banda(0, 0, 108, 50, 60); n.Encoge(22); var a = Kit.Segundo(Cuerpo.transform, T.De("comun.ahora_no"), () => Cerrar(), 36); a.En(0.5f, 0, 0.5f, 0, 0, 18, 360, 84);
        }
    }
}
