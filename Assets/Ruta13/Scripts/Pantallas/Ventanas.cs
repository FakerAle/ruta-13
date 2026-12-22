using System;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    public sealed class VentConfirmar : Modal
    {
        public sealed class D { public string titulo, texto, si, no; public Action al, alNo; public int moneda; public bool peligro; }
        D d; protected override Vector2 Tamano => new(920, 640); /// Hay que tocar uno de los dos botones.
        public bool ConRespuesta; protected override bool CierraFuera => !ConRespuesta;
        protected override void Armar(object dato)
        {
            d = (D)dato; Titulo(d.titulo, -50); var t = Kit.Texto(Cuerpo.transform, d.texto, 44, Paleta.Blanco, 700); t.Llena(70, 320, 70, 150); t.enableAutoSizing = true; t.fontSizeMax = 44; t.fontSizeMin = 28;
            var si = d.peligro ? Kit.Segundo(Cuerpo.transform, d.si, () => Cerrar(d.al), 48) : Kit.Principal(Cuerpo.transform, d.si, () => Cerrar(d.al), 50); si.Banda(0, 0, 182, 128, 70); if (d.peligro) si.Cuerpo.Fondo(Paleta.H("#D9483A"), Paleta.H("#9E2419")).Filo(Paleta.H("#FFB4A6"), 3);
            var no = Kit.Segundo(Cuerpo.transform, d.no ?? T.De("comun.cancelar"), () => Cerrar(d.alNo), 42); no.Banda(0, 0, 40, 122, 70);
        }
    }

    public sealed class VentPausa : Modal
    {
        PantNivel p; protected override Vector2 Tamano => new(860, 920);
        protected override void Armar(object dato)
        {
            p = (PantNivel)dato; Suena.Pausa(true); Titulo(T.De("pausa.titulo"), -44); var n = p.Partida.Nivel; var h = Kit.Texto(Cuerpo.transform, Historia.Nombre(n) + "  ·  " + Historia.Hora(n, false), 38, Paleta.Gris, 700); h.Banda(1, 1, -136, 52, 60);
            float y = -224; var c = Kit.Principal(Cuerpo.transform, T.De("comun.continuar"), () => Cerrar(), 54); c.Banda(1, 1, y, 146, 80); y -= 172;
            Boton B(string clave, Action al) { var b = Kit.Segundo(Cuerpo.transform, T.De(clave), al, 44); b.Banda(1, 1, y, 118, 80); y -= 138; return b; }
            int cuesta = p.CuestaReiniciar, gratis = Datos.P.RepetirGratis(n.Id); bool movio = p.Partida.Intento.GirosUsados > 0;
            var re = B("pausa.reiniciar", () => { if (p.Partida.Intento.ExtraUsado) Nav.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = T.De("pausa.reiniciar"), texto = T.De("pausa.reiniciar_extra"), si = T.De("pausa.reiniciar"), al = () => Cerrar(p.Reiniciar) }); else Cerrar(p.Reiniciar); }); if (movio) PildoraEnergia.Costo(re, cuesta);
            B("pausa.ajustes", () => Nav.Abrir<VentAjustes>()); B("pausa.mapa", () => { string id = n.Id; Nav.Ir<PantMapa>(id, Paso.Subir, 0.5f); });
            var nota = Kit.Texto(Cuerpo.transform, cuesta > 0 ? T.De("pausa.reiniciar_nota", cuesta) : movio && gratis > 0 ? T.De("pausa.reiniciar_gratis", gratis) : "", 30, Paleta.Gris, 600); nota.Banda(0, 0, 34, 48, 50); nota.Encoge(22);
        }
        protected override void AlCerrar() => Suena.Pausa(false); void OnDestroy() => Suena.Pausa(false);
    }

    public sealed class VentSinGiros : Modal
    {
        PantNivel p; protected override Vector2 Tamano => new(960, 800); protected override bool DesdeAbajo => true;
        protected override void Armar(object dato)
        {
            p = (PantNivel)dato; bool terror = p.Partida.Nivel.Viaje == Viaje.Curva32; var mu = Mundo.De(p.Partida.Nivel); if (p.Partida.Nivel.Viaje != Viaje.Historia) Cuerpo.Fondo(mu.Panel1, mu.Panel2).Filo(mu.Filo, 5); Titulo(T.De(terror ? "terror.perdiste." + (1 + p.Partida.Intento.Errores % 4) : "singiros.titulo"), -46); var t = Kit.Texto(Cuerpo.transform, terror ? T.De("singiros.titulo") : p.Partida.Intento.Trazo.LlegaMal ? T.De("nivel.mal", p.Partida.Intento.MalPuestas) : T.De("singiros.texto"), 42, Paleta.Blanco, 700); t.Banda(1, 1, -140, 60, 60); float y = -230; var r = Kit.Principal(Cuerpo.transform, T.De("singiros.reiniciar"), () => Cerrar(p.Reiniciar), 54); r.Banda(1, 1, y, 146, 80); PildoraEnergia.Costo(r, p.CuestaReiniciar); y -= 176;
            Ayudita("Deshacer", T.De("singiros.deshacer"), Ayuda.Deshacer, p.PuedeDeshacer, y, p.Deshacer); y -= 148; Ayudita("MasGiros", T.De("singiros.mas_giros"), Ayuda.Extra, true, y, p.Mas);
        }
        void Ayudita(string icono, string texto, Ayuda a, bool puede, float y, Action al)
        {
            var b = Kit.Segundo(Cuerpo.transform, texto, () => Cerrar(al), 40); b.Banda(1, 1, y, 126, 80); b.Cuerpo.Filo(Paleta.FiloOro, 3); var i = Kit.Imagen(b.Cuerpo.transform, "Icono", Piezas.S(icono), Color.white); i.En(0, 0.5f, 0.5f, 0.5f, 72, 2, 112, 112); b.Rotulo.Llena(136, 6, puede ? 196 : 30, 10); b.Rotulo.alignment = TextAlignmentOptions.Left; b.Activo = puede; if (!puede) return;
            int c = p.Partida.Precio(a); if (c == 0) Piezas.Etiqueta(b.Cuerpo.transform, T.De("comun.gratis"), Paleta.MentaHonda, Paleta.Blanco, -24, 0, 160, 56, new Vector2(1, 0.5f)); else { var m = Kit.Imagen(b.Cuerpo.transform, "Moneda", Piezas.S("Moneda"), Color.white); m.En(1, 0.5f, 0.5f, 0.5f, -150, 0, 60, 60); var t = Kit.Texto(b.Cuerpo.transform, c.ToString(), 44, Paleta.OroClaro, 900); t.En(1, 0.5f, 1, 0.5f, -26, -1, 96, 60); }
        }
    }

    /// Reproductor de mentira para los videos con premio mientras no haya red de anuncios.
    public sealed class VentVideo : Modal
    {
        protected override bool CierraFuera => false; protected override Vector2 Tamano => new(1000, 1500); float falta = 5; TextMeshProUGUI t; Boton b; bool listo;
        protected override void Armar(object dato)
        {
            Cuerpo.Fondo(Color.black).Filo(Paleta.Gris, 2); Suena.Anuncio(true); Titulo(T.De("video.prueba"), -80, Paleta.Blanco); t = Kit.Texto(Cuerpo.transform, "", 220, Paleta.Oro, 900); t.Llena(40, 300, 40, 300); var s = Kit.Segundo(Cuerpo.transform, T.De("video.cerrar_antes"), () => Fin(false), 36); s.Banda(0, 0, 60, 110, 120); b = s;
        }
        void Update() { if (listo) return; falta -= Time.unscaledDeltaTime; t.text = Mathf.CeilToInt(Mathf.Max(0, falta)).ToString(); if (falta <= 0) Fin(true); }
        void Fin(bool premio) { if (listo) return; listo = true; b.Activo = false; var a = Datos.C.AnunciosDePrueba; Cerrar(() => { Suena.Anuncio(false); var antes = a.Proximo; if (!premio) a.Proximo = AnunciosSimulados.Final.CierreSinPremio; a.Terminar(); a.Proximo = antes; }); }
        public override void Atras() => Fin(false);
    }

    /// Bus nuevo: sale al completar N013 o al comprarlo.
    public sealed class VentVehiculo : Modal
    {
        protected override Vector2 Tamano => new(940, 1080);
        protected override void Armar(object dato)
        {
            string id = (string)dato; var v = Datos.P.Economia.BuscarVehiculo(id); Suena.Desbloqueo(); Titulo(v.Nombre, -54); HaloUI.Crear(Cuerpo.transform, new Vector2(0, 120), 900, Paleta.A(Paleta.Farol, 0.5f), 0.06f); var i = Kit.Imagen(Cuerpo.transform, "Bus", Piezas.S("Bus_" + Datos.ModeloDe(id)), Color.white); i.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 130, 760, 560);
            var t = Kit.Texto(Cuerpo.transform, T.De("llegada.vehiculo", v.Nombre), 42, Paleta.Menta, 800); t.Banda(0, 0, 372, 60, 60); t.Encoge(26); var e = Kit.Texto(Cuerpo.transform, T.De("vehiculo." + id + ".descripcion"), 34, Paleta.Gris, 600); e.Banda(0, 0, 290, 84, 80);
            var b = Kit.Principal(Cuerpo.transform, T.De("garaje.equipar"), () => { Datos.P.Equipar(id); Suena.Bocina(); Cerrar(); if (Nav.Actual is PantGaraje g) g.Refrescar(); }, 52); b.Banda(0, 0, 150, 130, 90); var n = Kit.Segundo(Cuerpo.transform, T.De("comun.ahora_no"), () => Cerrar(), 38); n.Banda(0, 0, 32, 108, 200);
        }
    }

    /// Una postal: imagen por delante, mensaje por el reverso.
    public sealed class VentPostal : Modal
    {
        protected override Vector2 Tamano => new(1000, 1160); RectTransform carta; GameObject frente, reverso; bool vuelta; Boton voltea;
        protected override void Armar(object dato)
        {
            string id = (string)dato; Titulo(T.De("postal." + id + ".titulo"), -44); Equis(); carta = Kit.Caja(Cuerpo.transform, "Carta").En(0.5f, 0.5f, 0.5f, 0.5f, 0, 40, 880, 640); var borde = Kit.Panel(carta, "Papel", 18).Llena(); borde.Fondo(Paleta.H("#FFF8E6"), Paleta.H("#EBDDBd")).Filo(Paleta.H("#C9B68A"), 2).Lustre(0);
            frente = Kit.Caja(borde.transform, "Frente").Llena(24, 24, 24, 24).gameObject; frente.AddComponent<RectMask2D>(); var im = Kit.Lamina(frente.transform, "Imagen", CatalogoArte.Lamina("Postal_" + Mayuscula(id))); var cu = im.gameObject.AddComponent<Cubre>(); if (im.texture) cu.Proporcion = (float)im.texture.width / im.texture.height;
            reverso = Kit.Caja(borde.transform, "Reverso").Llena(40, 40, 40, 40).gameObject; var t = Kit.Texto(reverso.transform, T.De("postal." + id + ".texto"), 46, Paleta.H("#2B3A63"), 700, TextAlignmentOptions.Left); t.Llena(20, 110, 330, 40); t.enableAutoSizing = true; t.fontSizeMax = 48; t.fontSizeMin = 28; t.fontStyle = FontStyles.Italic; var f = Kit.Texto(reverso.transform, "— " + T.De("postal.firma"), 44, Paleta.H("#8A3B2C"), 800, TextAlignmentOptions.Left); f.Llena(20, 20, 330, 440);
            var sello = Kit.Imagen(reverso.transform, "Sello", Piezas.S("Escudo"), Color.white); sello.En(1, 1, 1, 1, 0, 0, 170, 190); var raya = Kit.Caja(reverso.transform, "Raya").gameObject.AddComponent<PanelR13>(); raya.raycastTarget = false; raya.Fondo(Paleta.H("#C9B68A")).Radio(2); raya.En(1, 0.5f, 0.5f, 0.5f, -290, 0, 4, 480); reverso.SetActive(false);
            voltea = Kit.Principal(Cuerpo.transform, T.De("postal.reverso"), Voltear, 46); voltea.Banda(0, 0, 44, 124, 150); var toque = borde.gameObject.AddComponent<Toque>(); borde.raycastTarget = true; toque.Al = _ => Voltear();
        }
        internal static string Mayuscula(string id) => id[0] == 'X' ? id : char.ToUpperInvariant(id[0]) + id.Substring(1);
        void Cara() { vuelta = !vuelta; frente.SetActive(!vuelta); reverso.SetActive(vuelta); voltea.Rotulo.text = T.De(vuelta ? "postal.frente" : "postal.reverso"); }
        void Voltear() { Suena.Papel(); if (Opciones.MovimientoReducido) { Cara(); return; } bool hecho = false; this.Ir(0.42f, k => { float a = k * 180; if (k > 0.5f && !hecho) { hecho = true; Cara(); } carta.localRotation = Quaternion.Euler(0, k < 0.5f ? a : a - 180, 0); }, () => carta.localRotation = Quaternion.identity); }
    }

    /// Album: las de las rutas extra y la de cada final.
    public sealed class VentPostales : Modal
    {
        protected override Vector2 Tamano => new(1020, 1560);
        protected override void Armar(object dato)
        {
            Titulo(T.De("postal.titulo"), -44); Equis(); var s = Kit.Lista(Cuerpo.transform, "Lista", out var c); s.transform.GetComponent<RectTransform>().Llena(36, 36, 36, 150); var ids = Progreso.TodasLasPostales; int total = ids.Count; float w = 456, h = 400;
            for (int i = 0; i < total; i++)
            {
                string id = ids[i]; bool mia = false; foreach (var x in Datos.P.Postales) if (x == id) mia = true; var b = Kit.Segundo(c, "", () => { if (mia) Nav.Abrir<VentPostal>(id); else Nav.Aviso(id[0] == 'X' ? T.De("postal.cerrada", id) : Donde(id)); }, 30); bool sola = i == total - 1 && total % 2 == 1; float lado = sola ? 0.5f : i % 2; b.En(lado, 1, lado, 1, 0, -(i / 2) * (h + 22), w, h); b.Cuerpo.Radio(24);
                var m = Kit.Caja(b.Cuerpo.transform, "Marco").Llena(16, 78, 16, 16); m.gameObject.AddComponent<RectMask2D>(); var im = Kit.Lamina(m, "Imagen", CatalogoArte.Lamina("Postal_" + VentPostal.Mayuscula(id))); var cu = im.gameObject.AddComponent<Cubre>(); if (im.texture) cu.Proporcion = (float)im.texture.width / im.texture.height; if (!mia) { im.color = new Color(0.12f, 0.17f, 0.30f, 1); var cand = Kit.Imagen(m, "Candado", Piezas.S("Candado"), Color.white); cand.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 0, 120, 120); }
                var t = Kit.Texto(b.Cuerpo.transform, mia ? T.De("postal." + id + ".titulo") : id[0] == 'X' ? id : Donde(id), 34, mia ? Paleta.Blanco : Paleta.Gris, 800); t.Banda(0, 0, 14, 56, 16); t.Encoge(22);
            }
            c.sizeDelta = new Vector2(0, (total + 1) / 2 * (h + 22));
        }
        /// En que nivel se gana cada postal que cierra una temporada.
        static string Donde(string id) => id switch { "curva" => T.De("curva32.nivel", Viajes.FinDeLosNombres), "vuelta" => T.De("curva32.nivel", Viajes.NivelesTerror), "futuro" => T.De("futuro.nivel", Viajes.NivelesFuturo), _ => T.De("nivel.titulo", Viajes.Temporadas[id switch { "final" => 0, "mar" => 1, "saca" => 2, _ => 3 }].Hasta) };
    }
}
