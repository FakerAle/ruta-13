using System.Collections;
using System.Collections.Generic;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Ultimo plano de cada temporada (y de los otros viajes): el motor se apaga, medio segundo de aire, la radio y la postal.
    public sealed class PantFinal : Pantalla
    {
        /// Cada final: sus textos, su postal, por donde empieza y donde descansa la mirada, y de que lamina amanece (si amanece).
        sealed class Cierre { public string Textos, Postal, Antes; public float De, A; /* frase en la que amanece */ public int Frase; }
        static readonly Dictionary<string, Cierre> Cierres = new()
        {
            ["1"] = new() { Textos = "final", Postal = "Postal_Final", De = 0.5f, A = 0.5f }, ["2"] = new() { Textos = "final.2", Postal = "Postal_Mar", De = 0.12f, A = 0.66f }, ["3"] = new() { Textos = "final.3", Postal = "Postal_Saca", De = 0.06f, A = 0.62f }, ["4"] = new() { Textos = "final.4", Postal = "Postal_Nueva", De = 0.95f, A = 0.36f },
            [Progreso.PostalCurva] = new() { Textos = "final.curva", Postal = "Postal_Curva", Antes = "Terror_Fondo", De = 0.1f, A = 0.5f, Frase = 4 }, [Progreso.PostalVuelta] = new() { Textos = "final.vuelta", Postal = "Postal_Vuelta", De = 0.08f, A = 0.62f }, [Progreso.PostalFuturo] = new() { Textos = "final.futuro", Postal = "Postal_Futuro", Antes = "Futuro_Fondo", De = 0.92f, A = 0.46f }
        };
        TextMeshProUGUI sub; CanvasGroup post, botones; bool listo, salta; Boton omitir; Llegada l; int temporada, frase; RectTransform alba; Paseo paseo;
        public override void Armar(object dato)
        {
            l = dato as Llegada ?? Datos.P.LlegadaPendiente; string cual = l?.Final; temporada = cual != null ? 0 : l != null && l.FinDeTemporada > 0 ? l.FinDeTemporada : 1; var ci = Cierres[cual ?? temporada.ToString()]; string f = ci.Textos; frase = ci.Frase; var mu = Mundo.De(l == null ? Viaje.Historia : Viajes.De(l.Nivel)); bool otro = temporada == 0, amanece = ci.Antes != null;
            Piezas.Cielo(Raiz, Color.black, mu.Noche); var e = Kit.Caja(Raiz, "Postal").Llena(); string lam = ci.Postal; if (amanece) { Piezas.Capa(e, ci.Antes); e = alba = Kit.Caja(Raiz, "Alba").Llena(); } if (!CatalogoArte.Lamina(lam)) lam = ci.Antes ?? "Postal_Final";
            if (CatalogoArte.Lamina(lam)) { var sp = CatalogoArte.Lamina(lam); if (sp.width > sp.height) { e.gameObject.AddComponent<RectMask2D>(); e.anchorMin = new Vector2(0, 0.25f); var capa = Piezas.Capa(e, lam); paseo = e.gameObject.AddComponent<Paseo>(); paseo.Poner(capa.GetComponent<Cubre>(), ci.De, ci.A, otro ? 16 : 24); if (amanece) paseo.enabled = false; Piezas.Velo(e, 420, mu.Noche); } else Piezas.Capa(e, lam, 0.5f); } else EscenaInicio.Crear(e, Datos.P.Equipado, false);
            post = (amanece ? (RectTransform)Raiz.Find("Postal") : e).gameObject.Grupo(); post.alpha = 0; if (alba) alba.gameObject.Grupo().alpha = 0; Piezas.Velo(Raiz, 1100, Paleta.A(mu.Noche, 0.92f));
            sub = Kit.Texto(Segura, "", 54, Paleta.Blanco, 800); sub.Banda(0, 0, 470, 260, 80); sub.enableAutoSizing = true; sub.fontSizeMax = 54; sub.fontSizeMin = 30; PantInicio.Sombra(sub); var b = Kit.Caja(Segura, "Cierre").Llena(); botones = b.gameObject.Grupo(); botones.alpha = 0; botones.blocksRaycasts = false; Piezas.Escudo(b, 0, -60, 330, new Vector2(0.5f, 1)); var t = Kit.Texto(b, T.De(f + ".titulo"), 78, otro ? mu.Letra : Paleta.Oro, 900); t.Banda(0, 0, 570, 110, 50); t.Encoge(44); PantInicio.Sombra(t); var g = Kit.Texto(b, T.De(f + ".gracias"), 44, Paleta.Blanco, 700); g.Banda(0, 0, 450, 110, 70); g.enableAutoSizing = true; g.fontSizeMax = 44; g.fontSizeMin = 28; PantInicio.Sombra(g);
            if (temporada == 1) { int faltan = 0; for (int i = 1; i <= 10; i++) if (!Datos.P.Ganado(Progreso.IdExtra(i))) faltan++; if (faltan > 0) { var x = Kit.Texto(b, T.De("final.extras", faltan), 34, Paleta.Menta, 700); x.Banda(0, 0, 398, 50, 60); x.Encoge(24); } }
            bool aCasa = cual == Progreso.PostalCurva, sigue = aCasa || !otro && temporada < 4; var v = Kit.Principal(b, T.De(aCasa ? "final.seguir_curva" : sigue ? "final.seguir" : "llegada.mapa"), sigue ? Seguir : AlMapa, 58); v.Banda(0, 0, 220, 156, 110); if (sigue) { var m = Kit.Segundo(b, T.De("llegada.mapa"), AlMapa, 40); m.Banda(0, 0, 80, 116, 220); } omitir = Kit.Segundo(Segura, T.De("llamada.omitir"), () => salta = true, 36); omitir.En(1, 1, 1, 1, -28, -30, 230, 96); StartCoroutine(Correr());
        }
        string Nivel_ => l != null ? l.Nivel : "N130";
        void AlMapa() { string id = Nivel_; Datos.P.CerrarLlegada(); Nav.Ir<PantMapa>(id); }
        /// La historia sigue al otro lado del peaje; la de la curva, llevando a cada uno a su casa.
        void Seguir() { var n = Datos.P.BuscarNivel(temporada == 0 ? Progreso.IdTerror(Viajes.FinDeLosNombres + 1) : Progreso.IdHistoria(Viajes.Temporadas[temporada].Desde)); if (Datos.P.Abierto(n.Id)) { Datos.P.CerrarLlegada(); PantInicio.Jugar(n); } else Nav.Abrir<VentPeaje>(temporada + 1); }
        /// En la curva, al decir el ultimo nombre, amanece; en 3013, al otro lado del hoyo, es la noche de siempre.
        void Amanece() { if (!alba) return; var g = alba.gameObject.Grupo(); alba = null; if (paseo) paseo.enabled = true; this.Ir(3.2f, k => { if (g) g.alpha = Anim.Suave(k * 1.5f); if (post) post.alpha = Mathf.Min(post.alpha, 1 - Anim.Suave(k * 2 - 1)); }); }
        IEnumerator Correr()
        {
            Suena.Silencio(); yield return new WaitForSecondsRealtime(0.4f); /* medio segundo en total, pag. 9 */ Suena.Puerta(); var m = Datos.C.Radio.Para(Nivel_, Momento.AlLlegar) ?? (temporada == 1 ? Datos.C.Radio.Buscar("regreso") : null); this.Ir(2.2f, k => post.alpha = Anim.Suave(k)); if (m != null) { float antes = Suena.Mensaje(m.Senal); for (float w = 0; w < antes && !salta; w += Time.unscaledDeltaTime) yield return null; }
            if (m != null) foreach (var f in m.Frases) { if (salta) break; if (f == m.Frases[Mathf.Min(frase, m.Frases.Count - 1)]) Amanece(); sub.color = Color.Lerp(PantLlamada.ColorDe(f.Quien), Color.white, f.Quien == QuienHabla.Hermana ? 1 : 0.25f); sub.text = f.Texto; sub.alpha = 0; this.Ir(0.5f, k => sub.alpha = k); for (float w = 0; w < f.Segundos + 0.9f && !salta; w += Time.unscaledDeltaTime) yield return null; this.Ir(0.4f, k => sub.alpha = 1 - k); yield return new WaitForSecondsRealtime(0.5f); }
            if (m != null) Datos.C.Radio.Oido(m); Destroy(omitir.gameObject); sub.alpha = 0; Amanece(); Suena.Llegada(); this.Ir(0.8f, k => botones.alpha = k, () => { botones.blocksRaycasts = true; listo = true; });
        }
        public override void Atras() { if (!listo) salta = true; else AlMapa(); }
    }

    /// Recorre despacio una lamina apaisada en una pantalla alta.
    public sealed class Paseo : MonoBehaviour
    {
        Cubre c; float de, a, dura, t; public void Poner(Cubre cubre, float desde, float hasta, float segundos) { c = cubre; de = desde; a = hasta; dura = segundos; if (Opciones.MovimientoReducido) t = dura; }
        void Update() { if (!c) return; t += Time.unscaledDeltaTime; c.Foco = new Vector2(Mathf.Lerp(de, a, Anim.Suave(t / dura)), c.Foco.y); }
    }
}
