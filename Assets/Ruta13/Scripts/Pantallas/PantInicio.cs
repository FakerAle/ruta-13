using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// La terminal de noche, por capas: cielo, montanas, terminal, bus y cafetos.
    public static class EscenaInicio
    {
        /// Faroles y faros en la lamina (0..1 desde abajo): se ajustan con laminas.md.
        public static Vector2[] Faroles = { new(0.04f, 0.508f), new(0.297f, 0.556f) }; public static Vector2[] Faros = { new(0.374f, 0.396f), new(0.571f, 0.392f) }; public static Vector2 LuzPuente = new(0.865f, 0.70f); public const float Foco = 0.46f;
        public static RectTransform Crear(RectTransform padre, string vehiculo, bool lluvia = true)
        {
            var g = Kit.Caja(padre, "Escena").Llena().Aparte(); Piezas.Cielo(g, Paleta.H("#0A1C44"), Paleta.H("#0D2233")); var par = g.gameObject.AddComponent<Paralaje>(); string bus = "Inicio_Bus_" + Datos.ModeloDe(vehiculo); if (!CatalogoArte.Lamina(bus)) bus = "Inicio_Bus";
            void C(string n, float k) { var l = Piezas.Capa(g, n, Foco, 1.03f); if (l.texture) par.Capas.Add((l.GetComponent<Cubre>(), k)); }
            C("Inicio_Cielo", 4); C("Inicio_Montanas", 8); if (lluvia) { var ll = Kit.Caja(g, "Lluvia lejos").gameObject.AddComponent<LluviaUI>(); ll.Llena(); ll.color = new Color(0.65f, 0.8f, 1, 0.16f); ll.Cantidad = 70; ll.Largo = 60; ll.Velocidad = 1500; }
            C("Inicio_Terminal", 14); C(bus, 18); var suelo = g.GetChild(g.childCount - 1) as RectTransform; EfectosBus.EnInicio(suelo, bus);
            foreach (var p in Faroles) Halo(suelo, p, 0.42f, Paleta.A(Paleta.Farol, 0.38f), 0.16f); foreach (var p in Faros) Halo(suelo, p, bus.EndsWith("Orbita") || bus.EndsWith("Trasnocho") ? 0.24f : 0.34f, Paleta.A(Paleta.H("#FFE9B8"), 0.55f), 0.03f); Halo(suelo, LuzPuente, 0.12f, Paleta.A(Paleta.Cereza, 0.9f), 0.8f);
            if (lluvia) { var l2 = Kit.Caja(g, "Lluvia cerca").gameObject.AddComponent<LluviaUI>(); l2.Llena(); l2.color = new Color(0.8f, 0.9f, 1, 0.24f); l2.Cantidad = 46; }
            var lu = Kit.Caja(g, "Luciernagas").gameObject.AddComponent<LuciernagasUI>(); lu.Llena(0, 500, 0, 500); lu.color = Paleta.A(Paleta.H("#FFD76A"), 0.7f); lu.Cantidad = 14; C("Inicio_Frente", 30); return g;
        }
        static void Halo(RectTransform capa, Vector2 p, float t, Color c, float tit) { var h = HaloUI.Crear(capa, Vector2.zero, 10, c, tit); h.gameObject.AddComponent<PegadoA>().Poner(p, new Vector2(t, t * 0.4614f)); }
    }

    /// Desliza las capas muy poco, como si la camara respirara.
    public sealed class Paralaje : MonoBehaviour
    {
        public readonly System.Collections.Generic.List<(Cubre c, float k)> Capas = new(); float t;
        void Update() { if (Opciones.MovimientoReducido) return; t += Time.unscaledDeltaTime; var d = new Vector2(Mathf.Sin(t * 0.21f), Mathf.Sin(t * 0.16f + 1) * 0.5f); foreach (var (c, k) in Capas) if (c) c.Desliza = d * k * 0.55f; }
    }

    /// Primera pantalla: invitado, Google o Apple.
    public sealed class PantAcceso : Pantalla
    {
        Boton[] botones;
        public override void Armar(object dato)
        {
            EscenaInicio.Crear(Raiz, Vehiculo.Ruta13); Piezas.Velo(Raiz, 1100, Paleta.A(Paleta.MarinoHondo, 0.92f)); var e = Piezas.Escudo(Segura, 0, -70, 470, new Vector2(0.5f, 1)); var s = Kit.Texto(Segura, T.De("juego.subtitulo"), 62, Paleta.Blanco, 800); s.En(0.5f, 1, 0.5f, 1, 0, -548, 900, 80);
            var inv = Kit.Principal(Segura, T.De("acceso.invitado"), Invitado, 56); inv.En(0.5f, 0, 0.5f, 0, 0, 500, 860, 156); var g = Kit.Segundo(Segura, T.De("acceso.google"), () => Cuenta(Proveedor.Google), 44); g.En(0.5f, 0, 0.5f, 0, 0, 350, 860, 122); g.Cuerpo.Fondo(Color.white, Paleta.H("#EDF0F7")).Filo(Paleta.H("#C9D2E6"), 3); g.Rotulo.color = Paleta.Tinta;
            var a = Kit.Segundo(Segura, T.De("acceso.apple"), () => Cuenta(Proveedor.Apple), 44); a.En(0.5f, 0, 0.5f, 0, 0, 212, 860, 122); a.Cuerpo.Fondo(Paleta.H("#16181F"), Color.black).Filo(Paleta.H("#5A6070"), 3); a.gameObject.SetActive(Datos.C.Cuenta.Cuenta.Ofrece(Proveedor.Apple));
            var n = Kit.Texto(Segura, T.De("acceso.aviso"), 30, Paleta.Gris, 600); n.En(0.5f, 0, 0.5f, 0, 0, 92, 900, 96); botones = new[] { inv, g, a }; Sello(); Suena.Terminal();
        }
        /// Quien lo hace, arriba a la derecha (cielo limpio en todos los tamanos), y que version es, al pie. Ninguno recibe toques.
        void Sello()
        {
            Kit.Imagen(Segura, "Jams", Piezas.S("Jams"), Color.white).En(1, 1, 1, 1, -36, -40, 168, 168);
            var v = Kit.Texto(Segura, T.De("ajustes.version", Application.version), 28, Paleta.Gris, 700); v.name = "Version"; v.En(0.5f, 0, 0.5f, 0, 0, 34, 600, 42);
        }
        public override void Atras() => Opciones.AlFondo();
        void Invitado() => Sigue(); void Sigue() { PlayerPrefs.SetInt("r13.entro", 1); PlayerPrefs.Save(); Entrar(); }
        public static void Entrar()
        {
            var q = Datos.P.ProximoPendiente; var n = q == null ? null : Datos.P.BuscarNivel(q); var m = n != null && n.Id == "N001" ? Historia.AntesDe(n) : null;
            if (m != null) Navegador.Uno.Ir<PantLlamada>(new PantLlamada.D { mensaje = m, luego = n }, Paso.Fundido, 0.6f); else Navegador.Uno.Ir<PantInicio>();
        }
        void Cuenta(Proveedor p) { foreach (var b in botones) b.Activo = false; VentCuenta.Vincular(p, bien => { if (!this) return; foreach (var b in botones) b.Activo = true; if (!bien) return; if (VentCuenta.CambioDeViaje) Arranque.Uno.Reiniciar(); else Sigue(); }); }
    }

    /// Inicio: jugar con el proximo nivel, monedas, ajustes y barra.
    public sealed class PantInicio : Pantalla
    {
        public override float BajaAviso => 372; // debajo del escudo
        public override void Armar(object dato)
        {
            EscenaInicio.Crear(Raiz, Datos.P.Equipado); Piezas.Velo(Raiz, 820, Paleta.A(Paleta.MarinoHondo, 0.86f)); Piezas.Velo(Raiz, 420, Paleta.A(Paleta.MarinoHondo, 0.55f), true);
            Saldo.Crear(Segura, new Vector2(0, 1), 28, -28, () => Datos.P.Saldo, () => Nav.Ir<PantTienda>(PantTienda.DeMonedas, Paso.Derecha)); var aj = Kit.Icono(Segura, "Ajustes", Piezas.S("Ajustes"), () => Nav.Abrir<VentAjustes>(), 12); aj.En(1, 1, 1, 1, -28, -24, 96, 96); PildoraEnergia.Crear(Segura, new Vector2(1, 1), -140, -28);
            var e = Piezas.Escudo(Segura, 0, -96, 400, new Vector2(0.5f, 1)); var P = Datos.P; string q = P.ProximoPendiente; string sel = q != null && P.Abierto(q) ? q : q == null ? "N1000" : Progreso.IdHistoria(P.BuscarNivel(q).Numero - 1); var n = P.BuscarNivel(sel); int peaje = q != null && !P.Abierto(q) ? P.PorQueCerrado(q).Temporada : 0; float y = BarraNav.Alto + 60; Lados();
            bool gratis = peaje > 0 && P.Economia.EsGratis(peaje); var b = Kit.Principal(Segura, gratis ? T.De("inicio.gratis_seguir") : peaje > 0 ? T.De("temporada." + peaje + ".nombre") : n.EsExtra ? T.De("inicio.jugar") + "  ·  " + T.De("nivel.extra", n.Numero) : T.De(P.HayIntento(sel) ? "inicio.retomar_nivel" : "inicio.jugar_nivel", n.Numero), () => { if (peaje > 0) Nav.Abrir<VentPeaje>(peaje); else Jugar(n); }, 62); b.En(0.5f, 0, 0.5f, 0, 0, y, 800, 162); b.gameObject.AddComponent<Respira>(); if (peaje == 0 && !P.HayIntento(sel)) { PildoraEnergia.Costo(b, P.Economia.EnergiaPorJuego); b.Rotulo.Llena(48, 6, 206, 8); b.Rotulo.Encoge(36); }
            var cap = Kit.Texto(Segura, gratis ? T.De("temporada." + peaje + ".nombre") : peaje > 0 ? T.De("peaje.titulo") : Historia.Capitulo(n), 68, Paleta.Blanco, 800); cap.En(0.5f, 0, 0.5f, 0, 0, y + 184, 980, 96); cap.Encoge(40); Sombra(cap); BarraNav.Crear(Segura, 2, Datos.PorOir); Suena.Terminal();
        }
        /// A la izquierda del escudo, el ranking; a la derecha, las otras dos carreteras: la que no deberia estar ahi y la de dentro de mil anos.
        void Lados()
        {
            Lado("Ranking", T.De("inicio.ranking"), true, 0, Piezas.S("Ranking") ?? Piezas.S("Insignia"), () => Nav.Ir<PantRanking>(), Paleta.OroClaro); Viaje_(Viaje.Curva32, 0); Viaje_(Viaje.Futuro, 1);
        }
        void Viaje_(Viaje v, int puesto)
        {
            var m = Mundo.De(v); bool abierta = Datos.P.Empezado(v); var b = Lado(m.Icono, T.De(m.Nombre), false, puesto, m.Dibujo, () => { if (abierta) Mundo.Portada(v); else Nav.Aviso(T.De(m.Cerrado, Viajes.SeAbreEn(v))); }, m.Letra); b.Cuerpo.Fondo(Color.Lerp(m.Panel1, m.Noche, 0.15f), Color.Lerp(m.Panel2, m.Noche, 0.4f)).Filo(m.Filo, 4.5f);
            if (!abierta) { b.Dibujo.color = new Color(0.42f, 0.5f, 0.6f, 1); var ca = Kit.Imagen(b.Cuerpo.transform, "Candado", Piezas.S("Candado"), Color.white); ca.En(0.5f, 0.5f, 0.5f, 0.5f, 52, -46, 84, 84); return; }
            var h = HaloUI.Crear(b.transform, Vector2.zero, 330, Paleta.A(m.Luz, 0.34f), 0.55f); h.transform.SetAsFirstSibling(); int sin = Mundo.PorOir(v); if (sin > 0) Piezas.Burbuja(b.Cuerpo.transform, sin.ToString(), m.Chapa, -14, -14, 54, new Vector2(1, 1)); else if (v == Viaje.Futuro && Datos.P.Superados(v) == 0) Piezas.Etiqueta(b.Cuerpo.transform, T.De("futuro.gratis"), Paleta.MentaHonda, Paleta.Blanco, 12, 18, 170, 54, new Vector2(1, 1));
        }
        Boton Lado(string nombre, string rotulo, bool izquierda, int puesto, Sprite s, System.Action al, Color letra)
        {
            float x = izquierda ? 34 : -34, a = izquierda ? 0 : 1, y = -200 - 296 * puesto; var b = Kit.Icono(Segura, nombre, s, al, 2); b.En(a, 1, a, 1, x, y, 212, 212); b.Cuerpo.Radio(60); var t = Kit.Texto(Segura, rotulo, 38, letra, 900); t.En(a, 1, a, 1, izquierda ? 20 : -20, y - 218, 240, 56); t.Encoge(24); Sombra(t); return b;
        }
        static readonly System.Collections.Generic.Dictionary<TMP_FontAsset, Material> oscuras = new();
        /// Resplandor oscuro detras del nombre del capitulo, para leerlo sobre la lamina.
        internal static void Sombra(TextMeshProUGUI t)
        {
            if (!oscuras.TryGetValue(t.font, out var letraOscura) || !letraOscura) { oscuras[t.font] = letraOscura = new Material(t.fontSharedMaterial) { hideFlags = HideFlags.HideAndDontSave }; letraOscura.EnableKeyword("UNDERLAY_ON"); letraOscura.SetColor("_UnderlayColor", new Color(0.02f, 0.05f, 0.12f, 0.85f)); letraOscura.SetFloat("_UnderlaySoftness", 0.6f); letraOscura.SetFloat("_UnderlayDilate", 0.5f); }
            t.fontSharedMaterial = letraOscura;
        }
        /// La unica puerta de los niveles: sin energia se explica como conseguirla y, en cuanto hay, se sigue.
        public static void Jugar(Nivel n)
        {
            if (!Datos.P.SePuedeEntrar(n.Id)) { Suena.Error(); VentEnergia.Abrir(() => Jugar(n)); return; } var m = Historia.AntesDe(n); if (m != null) Nav.Ir<PantLlamada>(new PantLlamada.D { mensaje = m, luego = n }); else Nav.Ir<PantNivel>(n);
        }
        public override void Atras() => Opciones.AlFondo();
        public override void Lista()
        {
            var l = Datos.P.LlegadaPendiente; if (l == null) return; if (l.FinDeTemporada > 0 || l.Final != null) { Nav.Ir<PantFinal>(l); return; } Datos.P.CerrarLlegada(); var n = Datos.P.BuscarNivel(l.Nivel); Nav.Aviso(T.De("llegada.recuperada"), true);
            if (!string.IsNullOrEmpty(l.VehiculoNuevo)) Nav.Abrir<VentVehiculo>(l.VehiculoNuevo); else if (!string.IsNullOrEmpty(l.PostalNueva)) Nav.Abrir<VentPostal>(l.PostalNueva);
        }
    }

    /// Latido suave del boton principal.
    public sealed class Respira : MonoBehaviour { Transform c; void Start() => c = transform.Find("Cuerpo"); void Update() { if (c && !Opciones.MovimientoReducido) c.localScale = Vector3.one * (1 + 0.013f * Mathf.Sin(Time.unscaledTime * 2.6f)); } }
}
