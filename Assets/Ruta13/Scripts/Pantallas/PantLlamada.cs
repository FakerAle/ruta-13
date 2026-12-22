using System.Collections;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// La radio de la terminal: ventana con lluvia, hora, y la voz con subtitulos.
    public sealed class PantLlamada : Pantalla
    {
        public sealed class D { public Mensaje mensaje; public Nivel luego; public bool repeticion; }
        D d; TextMeshProUGUI quien, texto, hora; OndaVoz onda; Boton seguir, saltar; int i = -1; bool escribiendo, acabado; HaloUI led; CubreGrupo escena; Coroutine linea; float habla;

        public override void Armar(object dato)
        {
            d = (D)dato; bool terror = d.mensaje.Viaje == Viaje.Curva32, futuro = d.mensaje.Viaje == Viaje.Futuro; escena = EscenaRadio.Crear(Raiz, d.luego != null ? Historia.Hora(d.luego, false) : HoraDe(d.mensaje), out hora, out led); if (terror) EscenaRadio.Apagar(Raiz); else if (futuro) EscenaRadio.Lejos(Raiz); Piezas.Velo(Raiz, 900, Paleta.A(Paleta.MarinoHondo, 0.82f));
            Piezas.Escudo(Segura, 28, -14, 210, new Vector2(0, 1)); var c = Kit.Panel(Segura, "Dialogo", 52); c.Banda(0, 0, 256, 350, 28); c.Fondo(Paleta.A(Paleta.H("#14224E"), 0.97f), Paleta.A(Paleta.H("#0A1230"), 0.98f)).Filo(Paleta.Filo, 3.5f);
            onda = Kit.Caja(c.transform, "Onda").Aparte().gameObject.AddComponent<OndaVoz>(); onda.color = Paleta.Menta; onda.En(0, 1, 0, 1, 70, -34, 210, 70); quien = Kit.Texto(c.transform, "", 40, Paleta.Menta, 800, TextAlignmentOptions.Left); quien.En(0, 1, 0, 1, 306, -38, 600, 62); quien.characterSpacing = 4;
            texto = Kit.Texto(c.transform, "", 56, Paleta.Blanco, 800, TextAlignmentOptions.TopLeft); texto.Llena(70, 26, 56, 124); texto.enableAutoSizing = true; texto.fontSizeMax = 56; texto.fontSizeMin = 34; texto.lineSpacing = -6;
            var toque = c.gameObject.AddComponent<Toque>(); c.raycastTarget = true; toque.Al = _ => Adelanta();
            seguir = Kit.Principal(Segura, T.De(d.repeticion ? "comun.cerrar" : d.luego != null && d.luego.Id == "N001" ? "llamada.ver_mapa" : "comun.continuar"), Fin, 62); seguir.En(0.5f, 0, 0.5f, 0, 0, 66, 700, 156); seguir.gameObject.SetActive(false);
            saltar = Kit.Segundo(Segura, T.De("llamada.omitir"), Omitir, 36); saltar.En(1, 1, 1, 1, -28, -30, 230, 96); habla = Time.unscaledTime + Suena.Mensaje(d.mensaje.Senal);
        }
        static string HoraDe(Mensaje m) { var n = Datos.P.BuscarNivel(m.Nivel); return n == null ? "23:57" : Historia.Hora(n, m.Momento == Momento.AlLlegar); }

        public override void Lista() => this.Despues(Mathf.Clamp(habla - Time.unscaledTime, 0.55f, 2.5f), () => { if (i < 0) Proxima(); });

        void Proxima()
        {
            if (!this) return; i++; if (i >= d.mensaje.Frases.Count) { Acaba(); return; } if (linea != null) StopCoroutine(linea); linea = StartCoroutine(Decir(d.mensaje.Frases[i]));
        }

        IEnumerator Decir(Frase f)
        {
            bool canal = f.Quien == QuienHabla.Canal; quien.text = T.De(f.ClaveVoz).ToUpperInvariant(); quien.color = onda.color = ColorDe(f.Quien); texto.fontStyle = canal ? FontStyles.Italic : FontStyles.Normal; texto.color = canal ? Paleta.Gris : Paleta.Blanco;
            string t = f.Texto; texto.text = t; texto.ForceMeshUpdate(); int n = texto.textInfo.characterCount; float v = 34, x = 0; escribiendo = true; onda.Habla = !canal; Suena.Voz(true); if (i > 0) Suena.Perilla();
            while (x < n && escribiendo) { x += Time.unscaledDeltaTime * v; texto.maxVisibleCharacters = (int)x; yield return null; }
            texto.maxVisibleCharacters = 9999; escribiendo = false; onda.Habla = false; Suena.Voz(false); bool ultima = i == d.mensaje.Frases.Count - 1; if (ultima) { Acaba(); yield break; }
            yield return new WaitForSecondsRealtime(Mathf.Max(0.9f, f.Segundos - n / v)); Proxima();
        }

        /// Cada quien en la radio tiene su color.
        public static Color ColorDe(QuienHabla q) => q switch { QuienHabla.Tu => Paleta.OroClaro, QuienHabla.Canal => Paleta.Gris, QuienHabla.Hermana => Paleta.Menta, QuienHabla.Papa => Paleta.H("#FFC58A"), QuienHabla.Efrain => Paleta.H("#9CC8FF"), QuienHabla.Voz => Paleta.H("#BFE8E4"), QuienHabla.Alma => Paleta.H("#FF9FB0"), QuienHabla.Tuerca => Paleta.H("#8AF0FF"), _ => Paleta.H("#D9C4FF") };
        void Adelanta() { if (acabado) return; if (escribiendo) escribiendo = false; else { if (linea != null) StopCoroutine(linea); Proxima(); } }
        void Acaba() { if (acabado) return; acabado = true; Datos.C.Radio.Oido(d.mensaje); if (saltar) Destroy(saltar.gameObject); seguir.gameObject.SetActive(true); this.Ir(0.35f, k => seguir.Cuerpo.transform.localScale = Vector3.one * Mathf.LerpUnclamped(0.7f, 1, Anim.Rebote(k))); }
        void Omitir() { if (!d.repeticion) Datos.C.Radio.Omitido(d.mensaje); Fin(); }
        void Fin() { Suena.Voz(false); if (d.repeticion) { Nav.Ir<PantRadio>(d.mensaje.Viaje); return; } if (d.luego != null) Nav.Ir<PantNivel>(d.luego, Paso.Bajar, 0.75f); else Nav.Ir<PantMapa>(); }
        public override void Atras() { if (acabado) Fin(); else Omitir(); }
        void Update() { if (led) led.color = Paleta.A(Paleta.H("#FFB02E"), onda.Habla ? 0.65f + 0.35f * Mathf.Sin(Time.unscaledTime * 16) : 0.55f); }
    }

    /// Marca las capas de una escena para moverlas juntas.
    public sealed class CubreGrupo : MonoBehaviour { public RectTransform Fondo, Medio, Frente; }

    /// Escena de la radio por capas. Puntos clave medidos sobre la lamina (ArtSource/Renders/laminas.md).
    public static class EscenaRadio
    {
        public static Vector2 Pantalla = new(0.695f, 0.4615f), Led = new(0.895f, 0.4623f); public static float AltoHora = 0.034f; public const float Foco = 0.45f; static Material vidrio;
        /// De noche y con otra luz: asi se ve la mesa cuando llama la curva.
        public static void Apagar(RectTransform raiz) { var v = Kit.Caja(raiz, "Penumbra").gameObject.AddComponent<PanelR13>().Llena(-4, -4, -4, -4); v.raycastTarget = false; v.Radio(0).Fondo(Paleta.A(Paleta.H("#031A20"), 0.72f), Paleta.A(Paleta.H("#02080C"), 0.80f)); HaloUI.Crear(raiz, new Vector2(0, 260), 1300, Paleta.A(Paleta.H("#5FD0C8"), 0.16f), 0.5f); }
        /// La misma mesa, con la luz que llega de 3013.
        public static void Lejos(RectTransform raiz) { var v = Kit.Caja(raiz, "Lejos").gameObject.AddComponent<PanelR13>().Llena(-4, -4, -4, -4); v.raycastTarget = false; v.Radio(0).Fondo(Paleta.A(Paleta.H("#3A1C8C"), 0.42f), Paleta.A(Paleta.H("#12063A"), 0.5f)); HaloUI.Crear(raiz, new Vector2(0, 320), 1300, Paleta.A(Paleta.H("#FF6FD8"), 0.16f), 0.5f); HaloUI.Crear(raiz, new Vector2(-260, 120), 900, Paleta.A(Paleta.H("#4FE6FF"), 0.16f), 0.35f); }
        public static CubreGrupo Crear(RectTransform padre, string h, out TextMeshProUGUI hora, out HaloUI led)
        {
            var g = Kit.Caja(padre, "Escena").Llena().Aparte(); var cg = g.gameObject.AddComponent<CubreGrupo>(); Piezas.Cielo(g, Paleta.H("#0C2349"), Paleta.MarinoHondo); var f = Piezas.Capa(g, "Radio_Fondo", Foco); f.GetComponent<Cubre>().Proporcion = 1290f / 2796f; /* guardada en 1024x2048 */ cg.Fondo = f.rectTransform; if (f.texture) f.material = vidrio ? vidrio : vidrio = new Material(Shader.Find("Ruta13/UI/VidrioLluvia")) { hideFlags = HideFlags.HideAndDontSave };
            var rel = g.gameObject.AddComponent<Relampago>(); rel.Vidrio = f; cg.Medio = Piezas.Capa(g, "Radio_Ventana", Foco).rectTransform; cg.Frente = Piezas.Capa(g, "Radio_Mesa", Foco).rectTransform; var m = cg.Frente; m.GetComponent<Cubre>().Aplicar();
            hora = Kit.Texto(m, h, 10, Paleta.H("#FFA21F"), 900); hora.gameObject.AddComponent<PegadoA>().Poner(Pantalla, new Vector2(0.17f, AltoHora)); hora.enableAutoSizing = true; hora.fontSizeMin = 10; hora.fontSizeMax = 140; hora.characterSpacing = 6; hora.textWrappingMode = TextWrappingModes.NoWrap;
            var hh = HaloUI.Crear(m, Vector2.zero, 300, Paleta.A(Paleta.H("#FF9A1F"), 0.35f), 0.05f); hh.gameObject.AddComponent<PegadoA>().Poner(Pantalla, new Vector2(0.34f, 0.10f)); led = HaloUI.Crear(m, Vector2.zero, 120, Paleta.A(Paleta.H("#FFB02E"), 0.8f), 0); led.gameObject.AddComponent<PegadoA>().Poner(Led, new Vector2(0.11f, 0.051f)); return cg;
        }
    }

    /// Mantiene un elemento pegado a un punto (0..1) de su padre, con tamano relativo.
    public sealed class PegadoA : MonoBehaviour
    {
        Vector2 p, s; public PegadoA Poner(Vector2 punto, Vector2 tam) { p = punto; s = tam; Aplicar(); return this; }
        void LateUpdate() => Aplicar();
        void Aplicar() { var r = (RectTransform)transform; r.anchorMin = p - s * 0.5f; r.anchorMax = p + s * 0.5f; r.offsetMin = r.offsetMax = Vector2.zero; }
    }

    /// Relampagos lejanos de vez en cuando (apagados con movimiento reducido).
    public sealed class Relampago : MonoBehaviour
    {
        public RawImage Vidrio; float sig = 6, k; static readonly int R = Shader.PropertyToID("_Relampago");
        void Update() { if (!Vidrio || !Vidrio.texture || Opciones.MovimientoReducido) return; sig -= Time.unscaledDeltaTime; if (sig < 0) { sig = Random.Range(9f, 19f); k = 1; } k = Mathf.Max(0, k - Time.unscaledDeltaTime * 1.6f); float v = k * (0.6f + 0.4f * Mathf.Sin(k * 40)); Vidrio.materialForRendering.SetFloat(R, v * 0.55f); }
    }
}
