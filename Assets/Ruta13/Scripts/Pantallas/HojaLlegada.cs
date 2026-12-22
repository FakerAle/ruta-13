using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Resultado de la llegada, como una hoja que sube desde abajo mientras se ve la terminal encendida.
    public sealed class HojaLlegada : MonoBehaviour
    {
        Llegada l; PantNivel p; Boton video; Saldo saldo; RectTransform cuerpo; TextMeshProUGUI premio; bool visto, yendo, abonado;
        /// Lleva un momento a la vista y ya enseno lo suyo: se puede abrir algo encima.
        public bool Quieta => visto && !yendo && Time.unscaledTime - desde > 1.4f; float desde;
        public static void Crear(PantNivel pant, Llegada l) { var r = Kit.Caja(pant.Segura, "Llegada").Llena(); var h = r.gameObject.AddComponent<HojaLlegada>(); h.p = pant; h.l = l; h.desde = Time.unscaledTime; h.Armar(r); }

        void Armar(RectTransform r)
        {
            var n = p.Partida.Nivel; bool elegible = Datos.C.Video.Ofrecer(l); visto = string.IsNullOrEmpty(l.VehiculoNuevo) && string.IsNullOrEmpty(l.PostalNueva); bool otro = n.Viaje != Viaje.Historia; var mu = Mundo.De(n); float alto = elegible ? 932 : 800; cuerpo = Kit.Caja(r, "Hoja").Banda(0, 0, 22, alto, 22); var c = Kit.PanelOro(cuerpo, "Fondo", 60).Llena(); c.raycastTarget = true; if (otro) c.Fondo(mu.Panel1, Color.Lerp(mu.Panel2, mu.Noche, 0.5f)).Filo(mu.Filo, 4.5f);
            int antes = Datos.P.Saldo - l.Premio; bool contado = l.Premio == 0; saldo = Saldo.Crear(r, new Vector2(0.5f, 1), 0, -150, () => contado ? Datos.P.Saldo : antes); var sg = saldo.gameObject.Grupo();
            Piezas.Etiqueta(c.transform, Historia.Hora(n, true), Paleta.MarinoHondo, Paleta.Farol, 0, 30, 190, 62, new Vector2(0.5f, 1));
            var t = Kit.Texto(c.transform, T.De(mu.Llegada), 76, otro ? mu.Letra : Paleta.Menta, 900); t.Banda(1, 1, -52, 96, 60); t.Encoge(40);
            string marca = T.De("llegada.giros", l.Giros) + "  ·  " + T.De("nivel.minimo", n.Minimo); var m = Kit.Texto(c.transform, marca, 38, Paleta.Gris, 700); m.Banda(1, 1, -148, 50, 60); m.Encoge(24);
            if (l.Energia > 0) { var en = Kit.Panel(c.transform, "Energia", 34); en.En(1, 1, 1, 1, -30, -30, 168, 66); en.Filo(PildoraEnergia.Color_, 3); var ei = Kit.Imagen(en.transform, "Rayo", Piezas.S("Energia"), Color.white); ei.En(0, 0.5f, 0.5f, 0.5f, 42, 0, 72, 72); var et = Kit.Texto(en.transform, "+" + l.Energia, 40, Paleta.Blanco, 900); et.Llena(78, 0, 14, 4); }
            // Fila central: premio e insignia.
            var fila = Kit.Caja(c.transform, "Premios").Banda(1, 1, -214, 180, 60);
            if (l.Premio > 0) { var pr = Kit.Panel(fila, "Premio", 40); pr.En(l.ConMinimo ? 0.27f : 0.5f, 0.5f, 0.5f, 0.5f, 0, 0, 400, 150); var mo = Kit.Imagen(pr.transform, "Moneda", Piezas.S("Monedas"), Color.white); mo.En(0, 0.5f, 0.5f, 0.5f, 92, 4, 150, 150); premio = Kit.Texto(pr.transform, "+" + l.Premio, 76, Paleta.OroClaro, 900); premio.Llena(160, 0, 20, 6); }
            if (l.ConMinimo) { var ins = Kit.Panel(fila, "Insignia", 40); ins.En(l.Premio > 0 ? 0.73f : 0.5f, 0.5f, 0.5f, 0.5f, 0, 0, 400, 150); ins.Filo(Paleta.Oro, 4); var im = Kit.Imagen(ins.transform, "Dibujo", Piezas.S("Insignia"), Color.white); im.En(0, 0.5f, 0.5f, 0.5f, 84, 2, 140, 140); var it = Kit.Texto(ins.transform, T.De("nivel.insignia"), 36, Paleta.OroClaro, 800, TextAlignmentOptions.Left); it.Llena(158, 6, 14, 8); it.enableAutoSizing = true; it.fontSizeMax = 36; it.fontSizeMin = 20; im.transform.localScale = Vector3.zero; this.Ir(0.45f, k => im.transform.localScale = Vector3.one * Anim.Rebote(k), () => Suena.Insignia(), 0.55f); }
            else if (l.Premio == 0) { var x = Kit.Texto(fila, T.De(l.MejoroMarca ? "llegada.mejor" : "llegada.repetido", l.MejorMarca), 40, Paleta.Blanco, 700); x.Llena(); }
            float y = 226; var sig = Kit.Principal(c.transform, T.De(Siguiente() == null ? "llegada.mapa" : "comun.siguiente"), Seguir, 60); sig.Banda(0, 0, y, 150, 70); y -= 168;
            if (elegible) { video = Kit.Segundo(c.transform, T.De(Datos.C.Video.Libres ? "llegada.libre" : "llegada.video", Datos.P.PremioDelVideo(n.Id)), Video, 40); video.Banda(0, 0, 396, 112, 110); var ic = Kit.Imagen(video.Cuerpo.transform, "Video", (Datos.C.Video.Libres ? Piezas.S("VideoLibre") : null) ?? Piezas.S("Video"), Color.white); ic.En(0, 0.5f, 0.5f, 0.5f, 66, 0, 84, 84); video.Rotulo.Llena(110, 4, 24, 8); }
            var mapa = Kit.Segundo(c.transform, T.De("barra.mapa"), AlMapa, 38); mapa.En(0.5f, 0, 1, 0, -14, 56, 380, 122); var rep = Kit.Segundo(c.transform, T.De("nivel.repetir"), () => { if (Datos.P.SePuedeEntrar(n.Id)) Salir(() => PantInicio.Jugar(n)); else VentEnergia.Abrir(() => Salir(() => PantInicio.Jugar(n))); }, 38); rep.En(0.5f, 0, 0, 0, 14, 56, 380, 122);
            this.Ir(0.5f, k => { cuerpo.anchoredPosition = new Vector2(0, 22 - (1 - Anim.Sale(k)) * (alto + 60)); sg.alpha = k; }, () => { if (l.Premio > 0) Volar(premio.transform.position, () => { contado = true; }); });
            if (otro && l.HojaNueva != null) Papel(r, alto); Anuncios(c.transform); if (!visto) this.Despues(string.IsNullOrEmpty(l.VehiculoNuevo) ? 1.2f : 1.7f, () => { if (!visto && !yendo) Ensenar(null); });
            if (elegible) Datos.C.Video.Abonado += Abonado;
        }
        void OnDestroy() { if (Datos.C != null) Datos.C.Video.Abonado -= Abonado; }

        /// Capitulo nuevo y desvio abierto: dos etiquetas sobre la hoja.
        void Anuncios(Transform c)
        {
            var que = new System.Collections.Generic.List<(string t, Color f)>(); if (l.CapituloAbierto > 0) que.Add((T.De("llegada.capitulo", l.CapituloAbierto), Paleta.MentaHonda)); if (!string.IsNullOrEmpty(l.ExtraAbierta)) que.Add((T.De("llegada.extra"), Paleta.H("#6A43C8"))); if (l.SeAbrioElTerror) { que.Clear(); que.Add((T.De("llegada.curva"), Mundo.De(Viaje.Curva32).Chapa)); } if (l.SeAbrioElFuturo) { que.Clear(); que.Add((T.De("llegada.futuro"), Mundo.De(Viaje.Futuro).Chapa)); }
            // En Ruta 3013 cada capitulo completo deja una parte de la maquina.
            var n = p.Partida.Nivel; if (n.Viaje == Viaje.Futuro && l.Primera && Viajes.CierraCapitulo(n.Id)) { que.Clear(); que.Add((T.De("futuro.parte_nueva", n.Capitulo) + "  ·  " + T.De("futuro.parte." + n.Capitulo), Mundo.De(n).Chapa)); }
            for (int i = 0; i < que.Count; i++) { var e = Piezas.Etiqueta(c, que[i].t, que[i].f, Paleta.Blanco, 0, 118 + i * 76, 620, 64, new Vector2(0.5f, 1)); var r = e.transform.parent; r.localScale = Vector3.zero; this.Ir(0.35f, k => r.localScale = Vector3.one * Anim.Rebote(k), null, 0.8f + i * 0.25f); }
        }

        /// La hoja del cuaderno que estaba en esta curva, o el registro de este salto.
        void Papel(RectTransform r, float alto)
        {
            var h = Datos.C.Radio.Hojas(Viajes.De(l.HojaNueva))[int.Parse(l.HojaNueva.Substring(1)) - 1]; var p = VentHoja.Papel(r, h, 940, 560); p.anchorMin = p.anchorMax = new Vector2(0.5f, 0); p.pivot = new Vector2(0.5f, 0); float y = alto + 70; Datos.C.Radio.Leida(h); this.Ir(0.5f, k => { if (!p) return; float s = Anim.Sale(k); p.anchoredPosition = new Vector2(0, y - 260 * (1 - s)); p.localRotation = Quaternion.Euler(0, 0, Mathf.Lerp(-14, -1.6f, s)); p.localScale = Vector3.one * Mathf.Lerp(0.5f, 1, s); p.gameObject.Grupo().alpha = k * 2; }, null, 0.35f); this.Despues(0.35f, Suena.Papel);
        }

        /// El bus o la postal de esta llegada: se ve una vez, aunque se toque Siguiente muy rapido.
        void Ensenar(System.Action luego) { visto = true; Modal m = !string.IsNullOrEmpty(l.VehiculoNuevo) ? Nav.Abrir<VentVehiculo>(l.VehiculoNuevo) : Nav.Abrir<VentPostal>(l.PostalNueva); m.Luego = luego; }
        void Salir(System.Action a) { if (yendo) return; if (!visto) { Ensenar(() => Salir(a)); return; } yendo = true; Datos.P.CerrarLlegada(); a(); }
        public void AlMapa() => Salir(() => Nav.Ir<PantMapa>(p.Partida.Nivel.Id));
        static Navegador Nav => Navegador.Uno;

        /// Monedas que vuelan de la hoja al saldo.
        void Volar(Vector3 desde, System.Action llegada)
        {
            if (Opciones.MovimientoReducido) { llegada(); Suena.Monedas(); return; }
            for (int i = 0; i < 8; i++)
            {
                var m = Kit.Imagen(transform, "Vuelo", Piezas.S("Moneda"), Color.white); m.rectTransform.sizeDelta = new Vector2(70, 70); m.transform.position = desde; var a = desde; var b = saldo.Moneda; float lado = Random.Range(-160f, 160f) * Nav.Lienzo.localScale.x; int k0 = i;
                this.Ir(0.5f, k => { if (!m) return; float s = Anim.Suave(k); m.transform.position = Vector3.Lerp(a, b, s) + new Vector3(lado * Mathf.Sin(s * Mathf.PI), 0, 0); m.transform.localScale = Vector3.one * Mathf.Lerp(1.1f, 0.75f, s); }, () => { if (m) Destroy(m.gameObject); if (k0 == 0) { llegada(); Suena.Monedas(); } }, i * 0.05f);
            }
        }

        /// El nivel que sigue en el mismo viaje, aunque este detras de un peaje.
        Nivel Siguiente()
        {
            var n = p.Partida.Nivel; if (n.EsExtra) { var q = Datos.P.ProximoPendiente; return q == null ? null : Datos.P.BuscarNivel(q); }
            return n.Numero >= Viajes.Niveles(n.Viaje) ? null : Datos.P.BuscarNivel(Viajes.Id(n.Viaje, n.Numero + 1));
        }

        void Seguir()
        {
            Salir(() =>
            {
                if (l.SeAbrioElTerror) { Nav.Ir<PantCurva>(true); return; } if (l.SeAbrioElFuturo) { Nav.Ir<PantFuturo>(true); return; } var s = Siguiente(); if (s == null) { Nav.Ir<PantMapa>(p.Partida.Nivel.Id); return; }
                if (!Datos.P.Abierto(s.Id)) { int t = Datos.P.PorQueCerrado(s.Id).Temporada; Nav.Ir<PantMapa>(p.Partida.Nivel.Id); if (t > 0) Nav.Despues(0.9f, () => Nav.Abrir<VentPeaje>(t)); return; } PantInicio.Jugar(s);
            });
        }

        /// El premio puede llegar al cerrar el video o mas tarde: la hoja lo cuenta igual.
        void Abonado(PremioDeVideo x)
        {
            int monedas = x.Cantidad; if (!this || abonado || x.Para != l.Nivel) return; abonado = true; video.Activo = false; video.Rotulo.text = T.De("llegada.video_abonado", monedas); Suena.Monedas(); Volar(video.transform.position, () => { });
        }

        void Video()
        {
            video.Activo = false; string id = p.Partida.Nivel.Id; Datos.VerVideo(id, r =>
            {
                if (!this || abonado) return; if (r != ResultadoVideo.Premiado) { video.Activo = true; Nav.Aviso(r == ResultadoVideo.SinPremio ? T.De("llegada.video_esperando") : T.De("error.sin_video")); }
            });
        }
    }
}
