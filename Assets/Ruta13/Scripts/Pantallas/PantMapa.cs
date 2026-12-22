using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Arrastre vertical con inercia y toque corto.
    public sealed class ZonaMapa : MonoBehaviour, IPointerDownHandler, IPointerUpHandler, IDragHandler
    {
        public System.Action<float> Mueve; public System.Action<Vector2> Toca; Vector2 p0; bool movio, abajo; public float Inercia; public bool Tocada; float ultimo;
        public void OnPointerDown(PointerEventData e) { p0 = e.position; movio = false; abajo = Tocada = true; Inercia = 0; }
        public void OnDrag(PointerEventData e) { if (!movio && (e.position - p0).magnitude < Screen.width * 0.018f) return; movio = true; Mueve(e.delta.y); float v = e.delta.y / Mathf.Max(0.004f, Time.unscaledDeltaTime); Inercia = Mathf.Lerp(Inercia, v, 0.5f); ultimo = Time.unscaledTime; }
        public void OnPointerUp(PointerEventData e) { abajo = false; if (!movio) Toca(e.position); else if (Time.unscaledTime - ultimo > 0.08f) Inercia = 0; }
        void Update() { if (Mathf.Abs(Inercia) < 8) { Inercia = 0; return; } if (abajo) return; Mueve(Inercia * Time.unscaledDeltaTime); Inercia *= Mathf.Exp(-Time.unscaledDeltaTime * 3.4f); }
    }

    public sealed class PantMapa : Pantalla
    {
        public override bool Mundo3D => true; MapaMundo mapa; Viaje viaje; float z, meta; bool yendo; CamaraOblicua cam; string elegido; RectTransform ficha; ZonaMapa zona; TextMeshProUGUI titulo; int temporada = 1;
        public override void Armar(object dato)
        {
            string pedido = dato as string; viaje = dato is Viaje vv ? vv : pedido != null ? MapaMundo.ViajeDe(pedido) : Viaje.Historia; if (!Datos.P.Empezado(viaje)) viaje = Viaje.Historia; string ultimo = Viajes.Id(viaje, Viajes.Niveles(viaje));
            bool pago = MapaMundo.SubePeaje > 0; var A = Arranque.Uno; A.VerTablero(false); A.Mundo(true); cam = A.Camara; mapa = MapaMundo.Crear(viaje); A.Ambiente.Solo(viaje, 1); var Z = Kit.Caja(Raiz, "Arrastre").Llena(); Z.gameObject.AddComponent<Image>().color = Color.clear; zona = Z.gameObject.AddComponent<ZonaMapa>(); zona.Mueve = dy => { yendo = false; z -= dy * 2 * cam.MedioAlto / Screen.height; }; zona.Toca = Toca;
            Piezas.Velo(Raiz, 420, Paleta.A(Paleta.MarinoHondo, 0.75f)); Piezas.Velo(Raiz, 360, Paleta.A(Paleta.MarinoHondo, 0.7f), true); Piezas.Escudo(Segura, 24, -12, 130, new Vector2(0, 1)); titulo = Piezas.Titulo(Segura, T.De(viaje == Viaje.Historia ? "mapa.titulo" : Mundo.De(viaje).Nombre), -26, 440); Saldo.Crear(Segura, new Vector2(1, 1), -28, -30, () => Datos.P.Saldo, () => Nav.Ir<PantTienda>(PantTienda.DeMonedas, Paso.Derecha)); PildoraEnergia.Crear(Segura, new Vector2(1, 1), -28, -128);
            var po = Kit.Icono(Segura, "Postales", Piezas.S("Postal"), () => Nav.Abrir<VentPostales>(), 8); po.En(1, 0, 1, 0, -28, BarraNav.Alto + 50, 130, 130); Piezas.Burbuja(po.Cuerpo.transform, Datos.P.Postales.Count.ToString(), Paleta.H("#6A43C8"), -8, -8, 50, new Vector2(1, 1)); var aq = Kit.Icono(Segura, "Aqui", Piezas.S("Garaje"), () => Ir(Datos.P.Proximo(viaje) ?? ultimo), 6); aq.En(1, 0, 1, 0, -28, BarraNav.Alto + 200, 130, 130);
            float alto = BarraNav.Alto + 50; foreach (var v in Viajes.Todos) if (v != viaje && Datos.P.Empezado(v)) { var vv2 = v; var ot = Kit.Icono(Segura, "Viaje " + v, Mundo.De(v).Dibujo, () => Nav.Ir<PantMapa>(vv2, vv2 < viaje ? Paso.Izquierda : Paso.Derecha), 4); ot.En(0, 0, 0, 0, 28, alto, 150, 150); if (v != Viaje.Historia) ot.Cuerpo.Fondo(Mundo.De(v).Panel1, Mundo.De(v).Panel2).Filo(Mundo.De(v).Filo, 4); alto += 168; }
            BarraNav.Crear(Segura, 0, Datos.PorOir); string sel = pedido ?? Datos.P.Proximo(viaje) ?? Datos.P.Perfil.Seleccionado(viaje) ?? ultimo; Medir(); float guardada = (float)Datos.P.Perfil.PosicionMapa(viaje); z = meta = pedido == null && guardada > 0 ? guardada : MapaMundo.PosicionDe(sel).z + cam.MedioAlto * 0.12f; if (pago) { z = meta -= 3.6f; Nav.Despues(2.9f, () => { if (this && !zona.Tocada) Ir(sel); }); } Aplicar(); Suena.Terminal(viaje);
        }
        public override void Medir() => cam.MedioAlto = MapaMundo.MedioAncho / cam.Cam.aspect;
        void Ir(string id) { meta = MapaMundo.PosicionDe(id).z + cam.MedioAlto * 0.12f; yendo = true; zona.Inercia = 0; }
        void Aplicar() { z = Mathf.Clamp(z, cam.MedioAlto * 0.10f, MapaMundo.FinDe(viaje) + 2.4f - cam.MedioAlto * 0.35f); cam.Centro = new Vector2(0, z); cam.Aplicar(); mapa.Ver(z, cam.MedioAlto); int c = MapaMundo.CapituloEn(viaje, z + 2); Arranque.Uno.Ambiente.Hacia(viaje, c); if (viaje != Viaje.Historia) return; int te = Viajes.TemporadaDelCapitulo(MapaMundo.CapituloEn(viaje, z)).Numero; if (te != temporada) { temporada = te; titulo.text = T.De(te == 1 ? "mapa.titulo" : "temporada." + te + ".nombre"); } }
        void LateUpdate() { if (!cam || Nav.Actual != this) return; if (yendo) { z = Mathf.Lerp(z, meta, 1 - Mathf.Exp(-Time.unscaledDeltaTime * 6)); if (Mathf.Abs(z - meta) < 0.01f) yendo = false; } Aplicar(); }

        void Toca(Vector2 p) { string id = mapa.En(cam.Suelo(p)); if (id == null) { int pe = mapa.PeajeEn(cam.Suelo(p)); Cierra(); if (pe > 0) { Suena.Toque(); Nav.Abrir<VentPeaje>(pe); } return; } Suena.Toque(); Elegir(id); }
        void Cierra() { if (ficha) { Destroy(ficha.gameObject); ficha = null; } }

        /// Tarjeta del nivel elegido: marca, minimo y jugar.
        void Elegir(string id)
        {
            Cierra(); elegido = id; var P = Datos.P; var n = P.BuscarNivel(id); Ir(id); Datos.P.Seleccionar(id, z); var q = P.PorQueCerrado(id); if (!q.Abierto) { if (q.Motivo == MotivoCierre.Peaje) Nav.Abrir<VentPeaje>(q.Temporada); else Nav.Aviso(n.EsExtra ? T.De("mapa.extra_cerrada") : T.De("nivel.bloqueado", n.Numero - 1)); return; }
            ficha = Kit.Caja(Segura, "Ficha").Banda(0, 0, BarraNav.Alto + 40, 400, 28); var r = ficha; var c = Kit.PanelOro(ficha, "Fondo", 52).Llena(); c.raycastTarget = true; bool g = P.Ganado(id); var t = Kit.Texto(c.transform, Historia.Nombre(n), 62, Paleta.OroClaro, 900, TextAlignmentOptions.Left); t.Banda(1, 1, -28, 80, 50); t.Encoge(36);
            string l1 = g ? T.De("nivel.mejor_marca", P.MarcaDe(id).Giros) + "  ·  " + T.De("nivel.minimo", n.Minimo) : n.EsExtra ? T.De("mapa.extra_abierta") : Historia.Capitulo(n) + "  ·  " + Historia.Hora(n, false); var s = Kit.Texto(c.transform, l1, 36, Paleta.Blanco, 600, TextAlignmentOptions.Left); s.Banda(1, 1, -112, 54, 50); s.Encoge(24); if (P.Insignia(id)) { var i = Kit.Imagen(c.transform, "Insignia", Piezas.S("Insignia"), Color.white); i.En(1, 1, 1, 1, -130, -20, 100, 100); }
            var x = Kit.Icono(c.transform, "Cerrar", null, Cierra); x.En(1, 1, 1, 1, -22, -22, 88, 88); Piezas.Cruz(x.Cuerpo.transform, 30, 7, Paleta.OroClaro); var b = Kit.Principal(c.transform, P.HayIntento(id) ? T.De("nivel.retomar") : g ? T.De("nivel.repetir") : T.De("inicio.jugar"), () => PantInicio.Jugar(n), 58); b.Banda(0, 0, 40, 148, 60); if (!P.HayIntento(id)) PildoraEnergia.Costo(b, P.Economia.EnergiaPorJuego); r.localScale = Vector3.one * 0.9f; this.Ir(0.22f, k => { if (r) r.localScale = Vector3.one * Mathf.LerpUnclamped(0.9f, 1, Anim.Rebote(k)); });
        }
        // Hacia una pantalla plana el mapa se queda hasta que lo cubre (sin parpadeo); lo borra OnDestroy.
        public override void AlSalir() { Datos.P.Seleccionar(elegido ?? Datos.P.Proximo(viaje) ?? Viajes.Id(viaje, Viajes.Niveles(viaje)), z); if (mapa && Nav.Destino3D) { mapa.gameObject.SetActive(false); Destroy(mapa.gameObject); } } void OnDestroy() { if (mapa) Destroy(mapa.gameObject); }
        public override void Atras() { if (ficha) Cierra(); else Nav.Ir<PantInicio>(); }
    }
}
