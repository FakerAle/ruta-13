using System.Collections.Generic;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Tienda: primero las ofertas (con los niveles y lo que es gratis), despues los buses y al final las monedas.
    /// Lo que cuesta dinero va siempre en verde y lo dice; lo que cuesta monedas del juego, en amarillo y con la moneda.
    public sealed class PantTienda : Pantalla
    {
        /// Las pestanas, para abrir la tienda en una: Nav.Ir&lt;PantTienda&gt;(PantTienda.DeMonedas).
        public const int Ofertas = 0, Buses = 1, DeMonedas = 2;
        int hoja; RectTransform cuerpo; readonly Boton[] tabs = new Boton[3];

        public override void Armar(object dato)
        {
            hoja = dato is int i ? i : Ofertas; EscenaInicio.Crear(Raiz, Datos.P.Equipado, false); var v = Kit.Caja(Raiz, "Velo").gameObject.AddComponent<PanelR13>().Llena(-4, -4, -4, -4); v.raycastTarget = false; v.Radio(0).Fondo(Paleta.A(Paleta.H("#0B1C44"), 0.80f), Paleta.A(Paleta.MarinoHondo, 0.95f));
            Piezas.Escudo(Segura, 24, -12, 130, new Vector2(0, 1)); Piezas.Titulo(Segura, T.De("tienda.titulo"), -26, 380, 92, 46, Paleta.Menta); Saldo.Crear(Segura, new Vector2(1, 1), -28, -30, () => Datos.P.Saldo); var fila = Kit.Caja(Segura, "Pestanas").Banda(1, 1, -162, 112, 28); string[] k = { "tienda.ofertas", "tienda.vehiculos", "tienda.monedas" };
            for (int j = 0; j < 3; j++) { int q = j; var b = tabs[j] = Kit.Segundo(fila, T.De(k[j]), () => { if (hoja == q) return; hoja = q; Pintar(false); }, 40); var r = (RectTransform)b.transform; r.anchorMin = new Vector2(j / 3f, 0); r.anchorMax = new Vector2((j + 1) / 3f, 1); r.offsetMin = new Vector2(j == 0 ? 0 : 8, 0); r.offsetMax = new Vector2(j == 2 ? 0 : -8, 0); }
            BarraNav.Crear(Segura, 4, Datos.PorOir); Datos.C.Caja.CambioPrecios += Repintar; Datos.C.Video.CambioDisponible += Repintar; Pintar(false); Suena.Garaje();
        }
        public override void AlSalir() => Soltar(); void OnDestroy() => Soltar();
        void Soltar() { if (Datos.C == null) return; Datos.C.Caja.CambioPrecios -= Repintar; Datos.C.Video.CambioDisponible -= Repintar; }

        /// Al repintar (una compra, un precio que llega) la hoja se queda donde estaba.
        public override void Repintar() => Pintar(true);
        void Pintar(bool quieta)
        {
            if (!this) return; for (int j = 0; j < 3; j++) { bool yo = j == hoja; tabs[j].Cuerpo.Fondo(yo ? Paleta.H("#3A4A86") : Paleta.MarinoClaro, yo ? Paleta.H("#1A2A5E") : Paleta.Marino).Filo(yo ? Paleta.Oro : Paleta.Filo, yo ? 4.5f : 3); tabs[j].Rotulo.color = yo ? Paleta.OroClaro : Paleta.Blanco; }
            float donde = 0; if (cuerpo) { if (quieta) donde = cuerpo.GetComponent<ScrollRect>().content.anchoredPosition.y; cuerpo.gameObject.SetActive(false); Destroy(cuerpo.gameObject); }
            var s = Kit.Lista(Segura, "Hoja", out var c); cuerpo = s.GetComponent<RectTransform>(); cuerpo.Llena(28, BarraNav.Alto + 40, 28, 296); cuerpo.SetSiblingIndex(3); float y = hoja == Ofertas ? HojaOfertas(c) : hoja == Buses ? HojaBuses(c) : HojaMonedas(c); c.sizeDelta = new Vector2(0, y); if (donde > 0) c.anchoredPosition = new Vector2(0, donde);
        }

        // ---------------------------------------------------------------- ofertas

        float HojaOfertas(RectTransform c)
        {
            var e = Datos.P.Economia; float y = 14; // el filo de la primera tarjeta sobresale
            var orden = new List<Producto> { e.Mejoras, e.VideosLibres }; orden.Sort((a, b) => Datos.P.TienePaquete(a.Paquete).CompareTo(Datos.P.TienePaquete(b.Paquete))); // lo ya comprado, detras
            foreach (var p in orden) if (!Datos.P.TienePaquete(p.Paquete)) y = Paquete(c, y, p);
            y = Rotulo(c, y, "tienda.niveles"); y = Peajes(c, y); y = Elementos(c, y); y = Rotulo(c, y, "tienda.gratis"); y = GratisHoy(c, y); y = Duo(c, y);
            foreach (var p in orden) if (Datos.P.TienePaquete(p.Paquete)) y = Paquete(c, y, p);
            Boton r = null; r = Kit.Segundo(c, T.De("tienda.restaurar"), () => { r.Activo = false; void F(bool ok) { Datos.C.Caja.RestauracionTerminada -= F; Nav.Aviso(T.De(ok ? "tienda.restauradas" : "tienda.no_restauradas"), ok); Pintar(true); } Datos.C.Caja.RestauracionTerminada += F; Datos.C.Caja.Restaurar(); }, 38); r.Banda(1, 1, -y, 104, 180); return y + 130;
        }
        static float Rotulo(RectTransform c, float y, string clave) { var t = Kit.Texto(c, T.De(clave), 44, Paleta.OroClaro, 900, TextAlignmentOptions.Left); t.Banda(1, 1, -y, 60, 16); return y + 68; }

        /// Los dos paquetes «x15»: un color que no usa nada mas, lo que traen linea por linea y el precio en dinero.
        float Paquete(RectTransform c, float y, Producto p)
        {
            var lineas = Paquetes.Lineas(p); bool mio = Datos.P.TienePaquete(p.Paquete); float h = 398 + lineas.Count * 60; var b = Kit.Segundo(c, "", () => { if (!mio) Compras.Comprar(p.Id); }, 30); b.name = "Paquete " + p.Paquete; b.Banda(1, 1, -y, h, 8); Paquetes.Pintar(b.Cuerpo);
            HaloUI.Crear(b.Cuerpo.transform, Vector2.zero, 420, Paleta.A(Paleta.H("#FFE27A"), 0.55f), 0.05f).En(0, 1, 0.5f, 0.5f, 142, -124, 420, 420); var im = Kit.Imagen(b.Cuerpo.transform, "Dibujo", Piezas.S(Paquetes.Icono(p)), Color.white); im.En(0, 1, 0.5f, 0.5f, 142, -124, 236, 236);
            var t = Kit.Texto(b.Cuerpo.transform, p.Nombre, 62, Paleta.Blanco, 900, TextAlignmentOptions.Left); t.En(0, 1, 0, 1, 272, -36, 474, 84); t.Encoge(36); PantInicio.Sombra(t); var l = Kit.Texto(b.Cuerpo.transform, Paquetes.Lema(p), 36, Paleta.H("#FFF0A8"), 800, TextAlignmentOptions.TopLeft); l.En(0, 1, 0, 1, 272, -124, 520, 92); l.enableAutoSizing = true; l.fontSizeMax = 36; l.fontSizeMin = 24;
            float ly = -262; foreach (string s in lineas) { Paquetes.Renglon(b.Cuerpo.transform, s, 44, ly, 900); ly -= 60; }
            if (mio) Precios.Letrero(b.Cuerpo.transform, T.De("paquete.activo")).En(0.5f, 0, 0.5f, 0, 0, 26, 560, 92); else { Precios.Dinero(b.Cuerpo.transform, p).En(0.5f, 0, 0.5f, 0, 0, 26, 620, 116); Destello.Crear(b.Cuerpo.transform); Paquetes.Chapa(b.transform, p.Veces, 210, -118, h * 0.5f - 112); }
            return y + h + 30;
        }

        /// Los niveles que siguen despues del 130: primero los que van por la casa.
        float Peajes(RectTransform c, float y)
        {
            foreach (var te in Viajes.Temporadas)
            {
                if (te.Numero == 1) continue; var p = Datos.P.Economia.Peaje(te.Numero); bool gratis = p == null, mio = Datos.P.TieneTemporada(te.Numero); int n = te.Numero, desde = te.Desde; const float h = 236; var b = Kit.Segundo(c, "", () => { if (mio) Nav.Ir<PantMapa>(Progreso.IdHistoria(desde)); else Nav.Abrir<VentPeaje>(n); }, 30); b.Banda(1, 1, -y, h); b.Cuerpo.Radio(44).Filo(mio || gratis ? Paleta.Menta : Paleta.Oro, 4);
                var m = Kit.Caja(b.Cuerpo.transform, "Marco").En(0, 0.5f, 0, 0.5f, 22, 0, 300, 192); m.gameObject.AddComponent<RectMask2D>(); var lam = CatalogoArte.Lamina(new[] { "Postal_Mar", "Postal_Saca", "Postal_Nueva" }[n - 2]) ?? CatalogoArte.Lamina("Inicio_Cielo"); var im = Kit.Lamina(m, "Imagen", lam); var cu = im.gameObject.AddComponent<Cubre>(); if (lam) cu.Proporcion = (float)lam.width / lam.height;
                var t = Kit.Texto(b.Cuerpo.transform, T.De("temporada." + n + ".nombre"), 52, Paleta.OroClaro, 900, TextAlignmentOptions.Left); t.Llena(350, 158, 26, 14); t.Encoge(32); var d = Kit.Texto(b.Cuerpo.transform, T.De("nivel.titulo", te.Desde + "–" + te.Hasta), 34, Paleta.Blanco, 700, TextAlignmentOptions.Left); d.Llena(350, 122, 26, 76);
                if (mio) Precios.Letrero(b.Cuerpo.transform, T.De("garaje.tuyo")).En(1, 0, 1, 0, -26, 20, 400, 92); else if (gratis) Precios.Letrero(b.Cuerpo.transform, T.De("comun.gratis")).En(1, 0, 1, 0, -26, 20, 400, 92); else Precios.Dinero(b.Cuerpo.transform, p).En(1, 0, 1, 0, -26, 18, 400, 100); y += h + 20;
            }
            return y;
        }

        /// Fuego, agua y rayo: los tres buses con efectos, juntos.
        float Elementos(RectTransform c, float y)
        {
            var p = Datos.P.Economia.Elementos; if (Datos.C.Caja.EsMio(p)) return y; y += 14; const float h = 830; var b = Kit.Segundo(c, "", () => Compras.Comprar(p.Id), 30); b.name = "Elementos"; b.Banda(1, 1, -y, h, 8); b.Cuerpo.Radio(52).Filo(Paleta.H("#9FE8FF"), 5).Fondo(Paleta.H("#3B1F6B"), Paleta.H("#0E1236")).Halo(Paleta.A(Paleta.H("#7C6BFF"), 0.35f), 28);
            var t = Kit.Texto(b.Cuerpo.transform, p.Nombre, 70, Paleta.OroClaro, 900); t.Banda(1, 1, -58, 92, 40); t.Encoge(40); var d = Kit.Texto(b.Cuerpo.transform, Paquetes.Lema(p), 38, Paleta.Blanco, 700); d.Banda(1, 1, -146, 56, 40); d.Encoge(24);
            Color[] luces = { Paleta.H("#FF7A2E"), Paleta.H("#37C8FF"), Paleta.H("#B98BFF") };
            for (int k = 0; k < p.Vehiculos.Count; k++)
            {
                string id = p.Vehiculos[k]; float x = (k + 0.5f) / 3; var z = Kit.Caja(b.Cuerpo.transform, "Bus " + id); z.En(x, 1, 0.5f, 0.5f, 0, k == 1 ? -350 : -400, 380, 330); HaloUI.Crear(z, new Vector2(0, 6), 480, Paleta.A(luces[k], 0.62f), 0.12f + 0.1f * k); var im = Kit.Imagen(z, "Bus", Piezas.S("Bus_" + Datos.ModeloDe(id)), Color.white); im.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 0, 392, 290); im.gameObject.AddComponent<Flota>().Fase = k * 1.7f;
                var n = Kit.Texto(b.Cuerpo.transform, Datos.P.Economia.BuscarVehiculo(id).Nombre, 42, Color.Lerp(luces[k], Color.white, 0.55f), 900); n.En(x, 1, 0.5f, 0.5f, 0, -596, 320, 60); n.Encoge(26);
            }
            Piezas.Etiqueta(b.Cuerpo.transform, T.De("tienda.nuevo"), Paleta.Cereza, Paleta.Blanco, 0, 18, 260, 62, new Vector2(0.5f, 1)); Precios.Dinero(b.Cuerpo.transform, p).En(0.5f, 0, 0.5f, 0, 0, 34, 620, 126); return y + h + 34;
        }

        /// Los videos del dia: monedas, energia y la cuenta para el bus gratis.
        float GratisHoy(RectTransform c, float y)
        {
            var P = Datos.P; var e = P.Economia; bool libre = Datos.C.Video.Libres; y = Premio(c, y, Videos.Monedas, "Monedas_1", "+" + T.De("comun.monedas", e.MonedasPorVideo), e.VideosDeMonedas); y = Premio(c, y, Videos.Energia, "Energia", T.De("energia.sumaste", e.EnergiaPorVideo), e.VideosDeEnergia);
            string bus = P.BusDeRegalo; const float h = 176; var f = Kit.Panel(c, "Bus gratis", 44); f.Banda(1, 1, -y, h); f.Filo(Paleta.Menta, 3.5f); var im = Kit.Imagen(f.transform, "Bus", bus == null ? Piezas.S("Monedas_2") : Piezas.S("Bus_" + Datos.ModeloDe(bus)), Color.white); im.En(0, 0.5f, 0.5f, 0.5f, 148, 4, 270, 190);
            var t = Kit.Texto(f.transform, bus == null ? T.De("paquete.monedas", e.MonedasSinBus) : T.De("videos.bus", P.VideosParaElBus, e.VideosPorBus), 42, Paleta.OroClaro, 900, TextAlignmentOptions.Left); t.Llena(300, 88, 30, 20); t.Encoge(26); var pista = Kit.Panel(f.transform, "Pista", 20); pista.En(0, 0, 0, 0, 300, 40, 660, 40); pista.Fondo(Paleta.MarinoHondo).Filo(Paleta.A(Paleta.Menta, 0.7f), 2.5f).Lustre(0); float k = P.VideosParaElBus / (float)e.VideosPorBus; if (k > 0) { var l = Kit.Panel(pista.transform, "Lleno", 16); l.En(0, 0.5f, 0, 0.5f, 4, 0, Mathf.Max(32, 652 * k), 32); l.Fondo(Paleta.Menta, Paleta.MentaHonda).Filo(Color.clear, 0); }
            return y + h + 30;
        }
        float Premio(RectTransform c, float y, string que, string icono, string texto, int alDia)
        {
            int quedan = Datos.P.VideosQueQuedan(que); bool libre = Datos.C.Video.Libres, se = Datos.C.Video.SePuede(que); const float h = 176; Boton b = null; b = Kit.Segundo(c, "", () => { b.Activo = false; Datos.VerVideo(que, r => { if (r == ResultadoVideo.NoHay) Nav.Aviso(T.De("error.sin_video_ahora")); else if (r == ResultadoVideo.SinPremio) Nav.Aviso(T.De("llegada.video_esperando")); Pintar(true); }); }, 30); b.name = "Premio " + que; b.Banda(1, 1, -y, h); b.Cuerpo.Radio(44).Filo(Paleta.Menta, 3.5f); b.Activo = se;
            var im = Kit.Imagen(b.Cuerpo.transform, "Dibujo", Piezas.S(icono) ?? Piezas.S("Monedas"), Color.white); im.En(0, 0.5f, 0.5f, 0.5f, 116, 2, 178, 160); var t = Kit.Texto(b.Cuerpo.transform, texto, 46, Paleta.OroClaro, 900, TextAlignmentOptions.Left); t.Llena(226, 82, 330, 26); t.Encoge(28); var q = Kit.Texto(b.Cuerpo.transform, quedan == 0 ? T.De("energia.manana") : T.De("energia.quedan", quedan, alDia), 32, Paleta.Gris, 700, TextAlignmentOptions.Left); q.Llena(226, 32, 330, 96); q.Encoge(22);
            var p = Precios.Letrero(b.Cuerpo.transform, T.De("comun.gratis")); p.En(1, 0.5f, 1, 0.5f, -26, 0, 290, 100); if (!libre) { p.GetComponentInChildren<TextMeshProUGUI>().Llena(104, 2, 14, 4); var v = Kit.Imagen(p.transform, "Video", Piezas.S("Video"), Color.white); v.En(0, 0.5f, 0.5f, 0.5f, 60, 0, 84, 84); } return y + h + 18;
        }

        float Duo(RectTransform c, float y)
        {
            var duo = Datos.P.Economia.Duo; if (!Datos.C.Caja.DuoVisible) return y;
            y += 24; var b = Kit.Segundo(c, "", () => Compras.Comprar(duo.Id), 30); b.name = "Duo"; b.Banda(1, 1, -y, 760); b.Cuerpo.Radio(52).Filo(Paleta.Oro, 5).Fondo(Paleta.H("#3A2E6E"), Paleta.H("#121737")).Halo(Paleta.A(Paleta.Oro, 0.22f), 26); var t = Kit.Texto(b.Cuerpo.transform, T.De("tienda.duo"), 72, Paleta.Oro, 900); t.Banda(1, 1, -58, 96, 40); t.Encoge(40);
            HaloUI.Crear(b.Cuerpo.transform, new Vector2(-230, 60), 560, Paleta.A(Paleta.Farol, 0.4f), 0.05f); HaloUI.Crear(b.Cuerpo.transform, new Vector2(230, 60), 560, Paleta.A(Paleta.H("#7C6BFF"), 0.45f), 0.05f); for (int k = 0; k < 2; k++) { var im = Kit.Imagen(b.Cuerpo.transform, "Bus", Piezas.S("Bus_" + Datos.ModeloDe(duo.Vehiculos[k])), Color.white); im.En(k == 0 ? 0.26f : 0.74f, 0.5f, 0.5f, 0.5f, 0, 60, 500, 360); }
            var d = Kit.Texto(b.Cuerpo.transform, T.De("tienda.duo_texto"), 40, Paleta.Blanco, 700); d.Banda(0, 0, 190, 60, 40); d.Encoge(26); Piezas.Etiqueta(b.Cuerpo.transform, T.De("tienda.duo_ahorro"), Paleta.Cereza, Paleta.Blanco, 0, 18, 600, 58, new Vector2(0.5f, 1)); Precios.Dinero(b.Cuerpo.transform, duo).En(0.5f, 0, 0.5f, 0, 0, 36, 620, 126); return y + 794;
        }

        // ---------------------------------------------------------------- buses y monedas

        float HojaBuses(RectTransform c)
        {
            float y = 0, h = 344; var e = Datos.P.Economia; var orden = new List<Vehiculo>(); foreach (var v in e.Vehiculos) if (v.Forma == FormaDeObtener.Monedas) orden.Add(v); foreach (var v in e.Vehiculos) if (v.Forma == FormaDeObtener.Compra) orden.Add(v); FormaDeObtener? grupo = null;
            foreach (var v in orden)
            {
                var vv = v; bool pago = v.Forma == FormaDeObtener.Compra, mio = Datos.P.Tiene(v.Id); if (grupo != v.Forma) { grupo = v.Forma; y = Rotulo(c, y, pago ? "tienda.con_dinero" : "tienda.con_monedas"); } var b = Kit.Segundo(c, "", () => Nav.Ir<PantGaraje>(new PantGaraje.D { id = vv.Id, deTienda = true }, Paso.Derecha), 30); b.name = "Bus " + v.Id; b.Banda(1, 1, -y, h); b.Cuerpo.Radio(44).Filo(pago ? Precios.Verde1 : Paleta.Filo, pago ? 4.5f : 3); if (pago) b.Cuerpo.Fondo(Paleta.H("#2C2A5E"), Paleta.H("#121737"));
                HaloUI.Crear(b.Cuerpo.transform, new Vector2(-268, 0), 330, Paleta.A(pago ? Paleta.Farol : Paleta.Luna, 0.35f), 0.05f); var im = Kit.Imagen(b.Cuerpo.transform, "Bus", Piezas.S("Bus_" + Datos.ModeloDe(v.Id)), Color.white); im.En(0, 0.5f, 0.5f, 0.5f, 238, 0, 480, 316);
                var t = Kit.Texto(b.Cuerpo.transform, v.Nombre, 56, Paleta.OroClaro, 900, TextAlignmentOptions.Left); t.Llena(500, 246, 26, 20); t.Encoge(34); var d = Kit.Texto(b.Cuerpo.transform, T.De("vehiculo." + v.Id + ".descripcion"), 31, Paleta.Blanco, 600, TextAlignmentOptions.TopLeft); d.Llena(500, 134, 22, 100); d.enableAutoSizing = true; d.fontSizeMax = 31; d.fontSizeMin = 21;
                var pr = pago ? e.BuscarProducto(v.Producto) : null; if (mio) Precios.Letrero(b.Cuerpo.transform, T.De("garaje.tuyo")); else if (pago) Precios.Dinero(b.Cuerpo.transform, pr, pr.Vehiculos.Count > 2 ? T.De("tienda.los_tres") : null); else Precios.Monedas(b.Cuerpo.transform, v.Monedas); y += h + 20;
            }
            var n = Kit.Texto(c, T.De("garaje.apariencia") + ". " + T.De("tienda.permanente"), 30, Paleta.Gris, 600); n.Banda(1, 1, -y, 84, 30); return y + 94;
        }

        float HojaMonedas(RectTransform c)
        {
            float y = 0, h = 290; int i = 0; foreach (var p in Datos.P.Economia.Paquetes)
            {
                var q = p; var b = Kit.Segundo(c, "", () => Compras.Comprar(q.Id), 30); b.name = "Oro " + p.Monedas; b.Banda(1, 1, -y, h); b.Cuerpo.Radio(44).Filo(i == 2 ? Paleta.Oro : Paleta.Filo, i == 2 ? 5 : 3); HaloUI.Crear(b.Cuerpo.transform, new Vector2(-328, 0), 300, Paleta.A(Paleta.Oro, 0.45f), 0.05f); var im = Kit.Imagen(b.Cuerpo.transform, "Monedas", Piezas.S("Monedas_" + (i + 1)) ?? Piezas.S("Monedas"), Color.white); im.En(0, 0.5f, 0.5f, 0.5f, 180, 0, 340, 262);
                var t = Kit.Texto(b.Cuerpo.transform, T.De("comun.monedas", p.Monedas), 64, Paleta.OroClaro, 900, TextAlignmentOptions.Left); t.Llena(380, 184, 24, 22); t.Encoge(34); var e = Kit.Texto(b.Cuerpo.transform, T.De("tienda.equivale", p.Monedas / Datos.P.Economia.Coste(Ayuda.Pista)), 34, Paleta.Gris, 600, TextAlignmentOptions.Left); e.Llena(380, 138, 24, 102); Precios.Dinero(b.Cuerpo.transform, p); y += h + 20; i++;
            }
            y = Rotulo(c, y + 10, "energia.titulo"); y = ConOro(c, y); y = Rotulo(c, y + 10, "tienda.gratis"); y = Premio(c, y, Videos.Monedas, "Monedas_1", "+" + T.De("comun.monedas", Datos.P.Economia.MonedasPorVideo), Datos.P.Economia.VideosDeMonedas); var n = Kit.Texto(c, T.De("tienda.monedas_nota"), 34, Paleta.Menta, 700); n.Banda(1, 1, -y, 90, 30); return y + 100;
        }
        /// Energia por monedas del juego.
        float ConOro(RectTransform c, float y)
        {
            var e = Datos.P.Economia; const float h = 176; var b = Kit.Segundo(c, "", () => PildoraEnergia.Comprar(() => Pintar(true)), 30); b.name = "Energia con monedas"; b.Banda(1, 1, -y, h); b.Cuerpo.Radio(44).Filo(PildoraEnergia.Color_, 3.5f); var im = Kit.Imagen(b.Cuerpo.transform, "Dibujo", Piezas.S("Energia"), Color.white); im.En(0, 0.5f, 0.5f, 0.5f, 116, 2, 170, 170);
            var t = Kit.Texto(b.Cuerpo.transform, T.De("energia.sumaste", e.EnergiaPorMonedas), 46, Paleta.OroClaro, 900, TextAlignmentOptions.Left); t.Llena(226, 82, 440, 26); t.Encoge(28); var q = Kit.Texto(b.Cuerpo.transform, T.De("energia.tienes", Datos.P.Energia, Datos.P.TopeDeEnergia), 32, Paleta.Gris, 700, TextAlignmentOptions.Left); q.Llena(226, 32, 440, 96); q.Encoge(22); Precios.Monedas(b.Cuerpo.transform, e.CosteDeEnergia).En(1, 0.5f, 1, 0.5f, -26, 0, 390, 108); return y + h + 18;
        }
        public override void Atras() => Nav.Ir<PantInicio>();
    }

    /// Sube y baja despacio.
    public sealed class Flota : MonoBehaviour { public float Fase; Vector2 p; void Start() => p = ((RectTransform)transform).anchoredPosition; void Update() { if (!Opciones.MovimientoReducido) ((RectTransform)transform).anchoredPosition = p + new Vector2(0, 7 * Mathf.Sin(Time.unscaledTime * 2.1f + Fase)); } }
}
