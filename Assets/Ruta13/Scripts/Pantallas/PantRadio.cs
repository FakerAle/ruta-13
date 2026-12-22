using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Todo lo que se ha oido, para volver a oirlo. Una pestana por historia: la radio, el cuaderno de La curva 32 y los registros de Ruta 3013.
    public sealed class PantRadio : Pantalla
    {
        /// La escena sube para que la radio quede entera por encima de la lista.
        const float Sube = 0.2f; static int temporada; Viaje viaje; RectTransform cuerpo; bool Normal => viaje == Viaje.Historia;
        public override void Armar(object dato)
        {
            viaje = dato is Viaje v && Datos.P.Empezado(v) ? v : Viaje.Historia; var P = Datos.P; var mu = Mundo.De(viaje); string q = P.Proximo(viaje) ?? Viajes.Id(viaje, Viajes.Niveles(viaje));
            Piezas.Cielo(Raiz, mu.Noche, mu.Noche); if (viaje == Viaje.Curva32) PantCurva.Fondo(Raiz, false); else if (viaje == Viaje.Futuro) PantFuturo.Fondo(Raiz, false); else { var es = EscenaRadio.Crear(Raiz, Historia.Hora(P.BuscarNivel(q), P.Proximo(viaje) == null), out _, out _); var er = (RectTransform)es.transform; er.anchorMin = new Vector2(0, Sube); er.anchorMax = new Vector2(1, 1 + Sube); }
            Piezas.Velo(Raiz, Normal ? 1250 : 1900, mu.Noche); Piezas.Velo(Raiz, Normal ? 380 : 620, Paleta.A(mu.Noche, Normal ? 0.6f : 0.95f), true);
            for (int j = 0; j < 3; j++)
            {
                var vj = (Viaje)j; var m = Mundo.De(vj); bool yo = vj == viaje, cerrada = !P.Empezado(vj); int nuevos = Mundo.PorOir(vj); var b = Kit.Segundo(Segura, T.De(j == 0 ? "radio.titulo" : m.Nombre), () => { if (yo) return; if (cerrada) Nav.Aviso(T.De(m.Cerrado, Viajes.SeAbreEn(vj))); else Nav.Ir<PantRadio>(vj, vj > viaje ? Paso.Derecha : Paso.Izquierda); }, 40);
                b.name = "Pestana " + vj; var r = (RectTransform)b.transform; r.anchorMin = new Vector2(j / 3f, 1); r.anchorMax = new Vector2((j + 1) / 3f, 1); r.pivot = new Vector2(0.5f, 1); r.offsetMin = new Vector2(j == 0 ? 28 : 10, -154); r.offsetMax = new Vector2(j == 2 ? -28 : -10, -26);
                b.Cuerpo.Fondo(yo ? m.Tab1 : Paleta.A(Paleta.MarinoClaro, 0.92f), yo ? m.Tab2 : Paleta.A(Paleta.Marino, 0.95f)).Filo(yo ? m.Filo : Paleta.Filo, yo ? 5 : 3).Radio(46); b.Rotulo.color = yo ? Paleta.OroClaro : Paleta.Blanco; b.Rotulo.Llena(104, 4, 16, 8); b.Rotulo.Encoge(22); var ic = Kit.Imagen(b.Cuerpo.transform, "Icono", cerrada ? Piezas.S("Candado") : Piezas.S(j == 0 ? "Radio" : m.Icono) ?? Piezas.S("Mapa"), Color.white); ic.En(0, 0.5f, 0.5f, 0.5f, 56, 4, cerrada ? 74 : 104, cerrada ? 74 : 104); if (nuevos > 0) Piezas.Burbuja(b.Cuerpo.transform, nuevos.ToString(), m.Chapa, -14, -8, 54, new Vector2(1, 1));
            }
            if (Normal && (temporada < 1 || !P.TieneTemporada(temporada))) temporada = Viajes.TemporadaDe(P.BuscarNivel(q).Numero).Numero; if (Normal && !P.TieneTemporada(temporada)) temporada = 1; BarraNav.Crear(Segura, 3, 0); Suena.Terminal(viaje); Pintar();
        }

        void Pintar()
        {
            if (cuerpo) Destroy(cuerpo.gameObject); perdidas = 0; var mu = Mundo.De(viaje); cuerpo = Kit.Caja(Segura, "Mensajes"); cuerpo.Llena(28, BarraNav.Alto + 40, 28, Normal ? 0 : 184); if (Normal) cuerpo.anchorMax = new Vector2(1, 0.535f); cuerpo.SetSiblingIndex(2); float tope = 0;
            if (Normal)
            {
                int hay = 0; foreach (var t in Viajes.Temporadas) if (Datos.P.TieneTemporada(t.Numero) && Datos.P.Abierto(Progreso.IdHistoria(t.Desde))) hay++; if (hay > 1) { tope = 96; for (int i = 0; i < hay; i++) { int n = i + 1; bool yo = n == temporada; var b = Kit.Segundo(cuerpo, T.De("temporada." + n + ".nombre"), () => { if (temporada == n) return; temporada = n; Pintar(); }, 32); var r = (RectTransform)b.transform; r.anchorMin = new Vector2(i / (float)hay, 1); r.anchorMax = new Vector2((i + 1f) / hay, 1); r.pivot = new Vector2(0.5f, 1); r.offsetMin = new Vector2(i == 0 ? 0 : 6, -80); r.offsetMax = new Vector2(i == hay - 1 ? 0 : -6, 0); b.Cuerpo.Radio(30).Filo(yo ? Paleta.Oro : Paleta.Filo, yo ? 4 : 2.5f); b.Rotulo.color = yo ? Paleta.OroClaro : Paleta.Blanco; } }
            }
            var s = Kit.Lista(cuerpo, "Lista", out var c); ((RectTransform)s.transform).Llena(0, 0, 0, tope); float y = 0, alNuevo = -1; var radio = Datos.C.Radio; int cerrados = 0; var te = Viajes.Temporadas[Mathf.Clamp(temporada, 1, 4) - 1]; var hojas = radio.Hojas(viaje);
            if (!Normal)
            {
                int mias = radio.HojasGanadas(viaje), todas = hojas.Count; string cuenta = viaje == Viaje.Futuro ? T.De("radio.registros_de", mias, todas) + "  ·  " + T.De("futuro.partes", PantFuturo.Partes) : T.De("radio.hojas_de", mias, todas) + "  ·  " + (mias >= Viajes.FinDeLosNombres ? T.De("terror.en_casa", radio.EnSuCasa) : T.De("terror.nombres", radio.NombresHallados)); var cu = Kit.Texto(c, cuenta, 36, mu.Letra, 800); cu.Banda(1, 1, 0, 60, 20); cu.Encoge(24); y = -72;
            }
            int hoja = 0; foreach (var m in radio.MensajesDe(viaje))
            {
                var n = Datos.P.BuscarNivel(m.Nivel); if (Normal && (n.Numero < te.Desde || n.Numero > te.Hasta)) continue; if (!Normal) while (hoja < hojas.Count && hojas[hoja].Numero < n.Numero) Hoja_(c, hojas[hoja++], ref y, ref alNuevo);
                var e = radio.Estado(m); bool abierto = e != EstadoMensaje.Bloqueado; if (m.Suelta && !abierto) continue; if (!abierto && ++cerrados > 2) continue; float h = m.Suelta ? 112 : 168; var mm = m;
                var b = Kit.Segundo(c, "", () => { if (abierto) Nav.Ir<PantLlamada>(new PantLlamada.D { mensaje = mm, repeticion = true }); else Nav.Aviso(T.De("radio.cerrado")); }, 30); b.Banda(1, 1, y, h); b.Cuerpo.Radio(34); if (!Normal) b.Cuerpo.Fondo(mu.Panel1, mu.Panel2); if (!abierto) b.Activo = false; bool nuevo = e == EstadoMensaje.Nuevo || e == EstadoMensaje.Omitido; if (nuevo) { b.Cuerpo.Filo(Paleta.Menta, 4); if (alNuevo < 0) alNuevo = -y; }
                var hora = Kit.Texto(b.Cuerpo.transform, Historia.Hora(n, m.Momento == Momento.AlLlegar), m.Suelta ? 34 : 46, Paleta.Farol, 900); hora.En(0, 0.5f, 0, 0.5f, 26, 0, 150, 60); string titulo = abierto ? (m.Suelta ? m.Frases[0].Texto : m.Titulo) : T.De("radio.cerrado"); var t = Kit.Texto(b.Cuerpo.transform, titulo, m.Suelta ? 34 : 46, m.Suelta ? Color.Lerp(PantLlamada.ColorDe(m.Frases[0].Quien), Color.white, 0.45f) : Paleta.Blanco, m.Suelta ? 600 : 800, TextAlignmentOptions.Left);
                if (m.Suelta) { t.Llena(196, 10, 30, 12); t.enableAutoSizing = true; t.fontSizeMax = 34; t.fontSizeMin = 24; t.overflowMode = TextOverflowModes.Truncate; }
                else { t.Llena(196, 74, 140, 18); t.Encoge(28); var sub = Kit.Texto(b.Cuerpo.transform, T.De("mapa.capitulo", m.Capitulo) + "  ·  " + Historia.Capitulo(viaje, m.Capitulo), 32, Paleta.Gris, 600, TextAlignmentOptions.Left); sub.Llena(196, 24, 140, 92); sub.Encoge(22); if (abierto) { var pl = Kit.Panel(b.Cuerpo.transform, "Oir", 44); pl.En(1, 0.5f, 1, 0.5f, -28, 0, 88, 88); pl.Fondo(Paleta.H("#FFD257"), Paleta.H("#F7A01C")).Filo(Paleta.OroClaro, 3); var tr = Kit.Caja(pl.transform, "Triangulo").gameObject.AddComponent<TrianguloUI>(); tr.color = Paleta.Tinta; tr.En(0.5f, 0.5f, 0.5f, 0.5f, 4, 0, 34, 40); } }
                if (nuevo && m.Suelta) { Punto(b, Paleta.Menta); radio.Oido(m); } // la frase entera se lee en la fila: verla es oirla
                else if (nuevo) Piezas.Etiqueta(b.Cuerpo.transform, T.De(e == EstadoMensaje.Nuevo ? "radio.nuevo" : "radio.sin_oir"), Paleta.MentaHonda, Paleta.Blanco, -20, 18, 210, 52, new Vector2(1, 1)); y -= h + 16;
            }
            if (!Normal) while (hoja < hojas.Count) Hoja_(c, hojas[hoja++], ref y, ref alNuevo); c.sizeDelta = new Vector2(0, -y + 20); if (alNuevo > 0) c.anchoredPosition = new Vector2(0, Mathf.Max(0, alNuevo - 120));
        }

        /// Punto de "nuevo" a la izquierda: una etiqueta aqui taparia el texto.
        static void Punto(Boton b, Color c) { var p = Kit.Panel(b.Cuerpo.transform, "Nuevo", 11); p.En(0, 1, 0.5f, 0.5f, 22, -22, 22, 22); p.Fondo(c).Filo(Paleta.Blanco, 2); }

        int perdidas;
        /// Una pagina del cuaderno (papel) o un registro de 3013 (vidrio); de los que faltan se ven solo los tres primeros.
        void Hoja_(RectTransform c, Hoja h, ref float y, ref float alNuevo)
        {
            var e = Datos.C.Radio.Estado(h); bool mia = e != EstadoMensaje.Bloqueado, reg = h.Viaje == Viaje.Futuro; if (!mia && ++perdidas > 3) return; string falta = T.De(reg ? "radio.registro_perdido" : "radio.hoja_perdida"); float alto = reg && mia ? 140 : 112; var mu = Mundo.De(h.Viaje); var b = Kit.Segundo(c, "", () => { if (mia) Nav.Abrir<VentHoja>(h); else Nav.Aviso(falta); }, 30); b.Banda(1, 1, y, alto); b.Cuerpo.Radio(reg ? 30 : 14).Lustre(0);
            if (!mia) { b.Cuerpo.Fondo(Color.Lerp(mu.Panel2, mu.Noche, 0.3f), mu.Panel2).Filo(Paleta.A(mu.Filo, 0.35f), 2.5f); b.Activo = false; } else if (reg) b.Cuerpo.Fondo(Paleta.H("#4A2A92"), Paleta.H("#241054")).Filo(Paleta.H("#8AF0FF"), 2.5f); else b.Cuerpo.Fondo(Paleta.H("#F3E6C4"), Paleta.H("#DCC796")).Filo(Paleta.H("#8D7347"), 2.5f);
            var n = Kit.Texto(b.Cuerpo.transform, h.Numero.ToString(), 46, !mia ? Paleta.Gris : reg ? Paleta.H("#8AF0FF") : Paleta.H("#8A3B2C"), 900); n.En(0, 0.5f, 0.5f, 0.5f, 92, 0, 130, 70); var t = Kit.Texto(b.Cuerpo.transform, mia ? h.Texto : falta, 33, !mia ? Paleta.Gris : reg ? Paleta.Blanco : Paleta.H("#22304F"), 700, TextAlignmentOptions.Left); t.Llena(176, 10, 30, reg && mia ? 48 : 12); t.enableAutoSizing = true; t.fontSizeMax = 33; t.fontSizeMin = 23; t.overflowMode = TextOverflowModes.Truncate; if (mia && !reg) t.fontStyle = FontStyles.Italic;
            if (reg && mia) { var f = Kit.Texto(b.Cuerpo.transform, h.Fecha, 28, Paleta.H("#8AF0FF"), 900, TextAlignmentOptions.Left); f.Banda(1, 1, -12, 36, 0); f.rectTransform.offsetMin = new Vector2(176, f.rectTransform.offsetMin.y); f.Encoge(20); }
            if (e == EstadoMensaje.Nuevo) { if (alNuevo < 0) alNuevo = -y; Punto(b, Paleta.Cereza); } y -= alto + 14;
        }
        public override void Repintar() => Pintar();
        public override void Atras() => Mundo.Portada(viaje);
    }

    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class TrianguloUI : MaskableGraphic
    {
        protected override void Awake() { base.Awake(); raycastTarget = false; }
        protected override void OnPopulateMesh(VertexHelper vh) { vh.Clear(); var r = rectTransform.rect; var v = UIVertex.simpleVert; v.color = color; v.position = new Vector3(r.xMin, r.yMin); vh.AddVert(v); v.position = new Vector3(r.xMin, r.yMax); vh.AddVert(v); v.position = new Vector3(r.xMax, r.center.y); vh.AddVert(v); vh.AddTriangle(0, 1, 2); }
    }
}
