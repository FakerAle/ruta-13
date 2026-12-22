using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Quien va mas lejos en cada viaje. Primero se vincula una cuenta (para que el puesto no se pierda), luego el nombre, y ahi se ven las tablas.
    public sealed class PantRanking : Pantalla
    {
        Viaje viaje; RectTransform cuerpo, pie, fila; readonly Boton[] tabs = new Boton[3]; int pedido; static Ranking R => Datos.C.Ranking;
        static readonly string[] Claves = { "ranking.historia", "ranking.curva32", "ranking.futuro" };
        public override void Armar(object dato)
        {
            viaje = dato is Viaje v ? v : Viaje.Historia; EscenaInicio.Crear(Raiz, Datos.P.Equipado, false); var velo = Kit.Caja(Raiz, "Velo").gameObject.AddComponent<PanelR13>().Llena(-4, -4, -4, -4); velo.raycastTarget = false; velo.Radio(0).Fondo(Paleta.A(Paleta.H("#0B1C44"), 0.82f), Paleta.A(Paleta.MarinoHondo, 0.96f));
            Piezas.Atras(Segura, Atras); Piezas.Titulo(Segura, T.De("ranking.titulo"), -26, 440, 92, 46, Paleta.OroClaro); fila = Kit.Caja(Segura, "Pestanas").Banda(1, 1, -158, 118, 28);
            for (int j = 0; j < 3; j++) { int q = j; var b = tabs[j] = Kit.Segundo(fila, T.De(Claves[j]), () => { if ((int)viaje == q) return; viaje = (Viaje)q; Pintar(); }, 42); b.Rotulo.Encoge(24); var r = (RectTransform)b.transform; r.anchorMin = new Vector2(j / 3f, 0); r.anchorMax = new Vector2((j + 1) / 3f, 1); r.offsetMin = new Vector2(j == 0 ? 0 : 8, 0); r.offsetMax = new Vector2(j == 2 ? 0 : -8, 0); }
            Suena.Terminal(); Pintar();
        }
        public override void Lista() { if (R.ConCuenta && R.Nombre == null) Nav.Abrir<VentNombre>(); }
        public override void Repintar() => Pintar();

        void Pintar()
        {
            if (!this) return; int mio = ++pedido; if (cuerpo) Destroy(cuerpo.gameObject); fila.gameObject.SetActive(R.Listo); if (!R.Listo) { Entrada(); return; }
            for (int j = 0; j < 3; j++) { bool yo = j == (int)viaje; var m = Mundo.De((Viaje)j); tabs[j].Cuerpo.Fondo(yo ? m.Tab1 : Paleta.MarinoClaro, yo ? m.Tab2 : Paleta.Marino).Filo(yo ? m.Filo : Paleta.Filo, yo ? 4.5f : 3); tabs[j].Rotulo.color = yo ? Paleta.OroClaro : Paleta.Blanco; }
            cuerpo = Kit.Caja(Segura, "Tabla").Llena(28, 40, 28, 296); var esperando = Kit.Texto(cuerpo, T.De("comun.cargando"), 44, Paleta.Gris, 700); esperando.Llena(); R.Abrir(viaje, tabla => { if (!this || mio != pedido) return; if (esperando) Destroy(esperando.gameObject); Poner(tabla); });
        }

        /// Antes de la tabla: la cuenta y el nombre, en ese orden. Lo que ya esta hecho sale con su visto.
        void Entrada()
        {
            cuerpo = Kit.Caja(Segura, "Entrada").Llena(28, 40, 28, 170); var p = Kit.PanelOro(cuerpo, "Fondo", 56); p.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 20, 960, 1180); var d = Piezas.S("Ranking") ?? Piezas.S("Insignia"); HaloUI.Crear(p.transform, new Vector2(0, 420), 620, Paleta.A(Paleta.Farol, 0.4f), 0.06f); if (d) { var i = Kit.Imagen(p.transform, "Trofeo", d, Color.white); i.En(0.5f, 1, 0.5f, 0.5f, 0, -150, 330, 330); }
            var t = Kit.Texto(p.transform, T.De("ranking.entrar.titulo"), 66, Paleta.OroClaro, 900); t.Banda(1, 1, -316, 90, 50); t.Encoge(38); var x = Kit.Texto(p.transform, T.De("ranking.entrar.texto"), 38, Paleta.Blanco, 700); x.Banda(1, 1, -404, 110, 70); x.enableAutoSizing = true; x.fontSizeMax = 38; x.fontSizeMin = 26;
            for (int k = 0; k < 3; k++)
            {
                bool hecho = k == 0 && R.ConCuenta, toca = k == (R.ConCuenta ? 1 : 0); var f = Kit.Panel(p.transform, "Paso " + (k + 1), 34); f.Banda(1, 1, -536 - k * 104, 92, 70); f.Fondo(Paleta.A(Paleta.H(toca ? "#34478A" : "#16224C"), 0.95f), Paleta.A(Paleta.H(toca ? "#1C2A5E" : "#0E1738"), 0.95f)).Filo(hecho ? Paleta.Menta : toca ? Paleta.Oro : Paleta.Filo, toca ? 4 : 2.5f);
                var n = Kit.Panel(f.transform, "Numero", 30); n.En(0, 0.5f, 0.5f, 0.5f, 56, 0, 62, 62); if (hecho) n.Fondo(Paleta.Menta, Paleta.MentaHonda).Filo(Paleta.Blanco, 3); else n.Fondo(Paleta.H("#FFD257"), Paleta.H("#F7A01C")).Filo(Paleta.OroClaro, 3); if (hecho) { var vi = Kit.Lamina(n.transform, "Visto", Formas.Visto); vi.Llena(8, 8, 8, 8); vi.color = Paleta.Tinta; } else Kit.Texto(n.transform, (k + 1).ToString(), 38, Paleta.Tinta, 900).Llena(2, 2, 2, 6); var s = Kit.Texto(f.transform, T.De("ranking.entrar.paso" + (k + 1)), 40, toca ? Paleta.Blanco : Paleta.Gris, 800, TextAlignmentOptions.Left); s.Llena(110, 4, 24, 8); s.Encoge(26);
            }
            if (R.ConCuenta) { var b = Kit.Principal(p.transform, T.De("ranking.entrar.paso2"), () => Nav.Abrir<VentNombre>(), 54); b.Banda(0, 0, 120, 140, 80); b.Rotulo.Encoge(28); b.gameObject.AddComponent<Respira>(); return; }
            bool apple = Datos.C.Cuenta.Cuenta.Ofrece(Proveedor.Apple); Boton g = null, a = null; void Va(Proveedor q) { if (g) g.Activo = false; if (a) a.Activo = false; var ir = viaje; VentCuenta.VincularDentro(q, () => { if (!this) return; if (g) g.Activo = true; if (a) a.Activo = true; }, () => Navegador.Uno.Ir<PantRanking>(ir, Paso.Corte)); }
            g = Kit.Segundo(p.transform, T.De("acceso.google"), () => Va(Proveedor.Google), 44); g.Banda(0, 0, apple ? 184 : 120, 124, 80); g.Cuerpo.Fondo(Color.white, Paleta.H("#EDF0F7")).Filo(Paleta.H("#C9D2E6"), 3); g.Rotulo.color = Paleta.Tinta; if (apple) { a = Kit.Segundo(p.transform, T.De("acceso.apple"), () => Va(Proveedor.Apple), 44); a.Banda(0, 0, 48, 120, 80); a.Cuerpo.Fondo(Paleta.H("#16181F"), Color.black).Filo(Paleta.H("#5A6070"), 3); }
        }

        void Poner(TablaDeRanking tabla)
        {
            string aviso = tabla.SinRed ? T.De("ranking.sin_red") : tabla.DePrueba ? T.De("ranking.prueba") : null; float abajo = 190 + (aviso != null ? 92 : 0); var s = Kit.Lista(cuerpo, "Lista", out var c); ((RectTransform)s.transform).Llena(0, abajo, 0, 0); float y = 0; const float h = 116; RectTransform mia = null;
            foreach (var f in tabla.Filas) { var r = Fila(c, f, -y, h); if (f.SoyYo) mia = r; y += h + 12; } c.sizeDelta = new Vector2(0, y); if (mia && -mia.anchoredPosition.y > 900) c.anchoredPosition = new Vector2(0, Mathf.Min(-mia.anchoredPosition.y - 500, Mathf.Max(0, y - 900)));
            pie = Kit.Caja(cuerpo, "Pie").Banda(0, 0, 0, abajo - 16, 0); if (aviso != null) { var a = Kit.Texto(pie, aviso, 31, Paleta.Farol, 700); a.Banda(1, 1, -4, 84, 10); a.enableAutoSizing = true; a.fontSizeMax = 31; a.fontSizeMin = 22; }
            int cuesta = R.CosteDelNombre; var b = Kit.Segundo(pie, T.De("ranking.cambiar"), () => Nav.Abrir<VentNombre>(), 38); b.En(1, 0, 1, 0, 0, 14, 400, 124); b.Rotulo.Encoge(26); if (cuesta > 0) { b.Rotulo.Llena(20, 46, 20, 10); var pr = Kit.Caja(b.Cuerpo.transform, "Precio").En(0.5f, 0, 0.5f, 0.5f, 0, 32, 200, 46); var mo = Kit.Imagen(pr, "Moneda", Piezas.S("Moneda"), Color.white); mo.En(0, 0.5f, 0.5f, 0.5f, 44, 0, 44, 44); var nu = Kit.Texto(pr, Kit.Num(cuesta), 34, Paleta.OroClaro, 900, TextAlignmentOptions.Left); nu.Llena(74, 0, 0, 2); } else { b.Rotulo.Llena(20, 40, 20, 10); var gr = Kit.Texto(b.Cuerpo.transform, T.De("comun.gratis"), 30, Paleta.Menta, 800); gr.Banda(0, 0, 14, 36, 20); }
            var yo = Kit.Texto(pie, tabla.Yo != null ? T.De("ranking.tu_puesto", tabla.Yo.Puesto) : T.De(Mundo.De(viaje).Ultimo), 42, Paleta.Menta, 800, TextAlignmentOptions.Left); yo.Llena(12, 14, 424, aviso != null ? 92 : 0); yo.enableAutoSizing = true; yo.fontSizeMax = 42; yo.fontSizeMin = 26;
        }

        RectTransform Fila(RectTransform c, FilaDeRanking f, float y, float h)
        {
            var p = Kit.Panel(c, "Fila " + f.Puesto, 34); p.Banda(1, 1, y, h); if (f.SoyYo) p.Fondo(Paleta.H("#2E6E58"), Paleta.H("#123C30")).Filo(Paleta.Menta, 4.5f); else if (f.Puesto <= 3) p.Filo(Paleta.A(f.Puesto == 1 ? Paleta.Oro : f.Puesto == 2 ? Paleta.H("#CBD6EA") : Paleta.H("#E39B66"), 0.95f), 3.5f);
            var m = Kit.Panel(p.transform, "Puesto", 42); m.En(0, 0.5f, 0.5f, 0.5f, 62, 0, 84, 84); var (a, b) = f.Puesto switch { 1 => ("#FFE08A", "#F0A21C"), 2 => ("#F2F6FF", "#9FB0CE"), 3 => ("#F6BE92", "#B8683A"), _ => ("#2A3A6C", "#17234A") }; m.Fondo(Paleta.H(a), Paleta.H(b)).Filo(f.Puesto <= 3 ? Paleta.Blanco : Paleta.Filo, 3); var n = Kit.Texto(m.transform, f.Puesto.ToString(), 44, f.Puesto <= 3 ? Paleta.Tinta : Paleta.Blanco, 900); n.Llena(6, 4, 6, 8); n.Encoge(22);
            var bus = Kit.Imagen(p.transform, "Bus", Piezas.S("Bus_" + Datos.ModeloDe(string.IsNullOrEmpty(f.Vehiculo) ? Vehiculo.Ruta13 : f.Vehiculo)) ?? Piezas.S("Bus_Ruta13"), Color.white); bus.En(0, 0.5f, 0.5f, 0.5f, 184, 0, 150, 106); var t = Kit.Texto(p.transform, f.Nombre, 46, f.SoyYo ? Paleta.OroClaro : Paleta.Blanco, 800, TextAlignmentOptions.Left); t.Llena(272, 4, 320, 8); t.Encoge(26);
            var v = Kit.Texto(p.transform, f.Termino ? T.De("ranking.completo") : viaje == Viaje.Historia ? T.De("ranking.va_en", f.Nivel) : T.De(Mundo.De(viaje).Nivel, f.Nivel), 42, Mundo.De(viaje).Letra, 900, TextAlignmentOptions.Right); v.Llena(660, 4, 28, 8); v.Encoge(22); return p.rectTransform;
        }
        public override void Atras() => Nav.Ir<PantInicio>();
    }

    /// Como te ven los demas. El primer nombre y el primer cambio son gratis; despues se paga con monedas.
    public sealed class VentNombre : Modal
    {
        TMP_InputField campo; TextMeshProUGUI error; Boton guardar; static Ranking R => Datos.C.Ranking; protected override Vector2 Tamano => new(920, 780);
        protected override void Armar(object dato)
        {
            int cuesta = R.CosteDelNombre, despues = Datos.P.Economia.CambioDeNombre; bool primero = R.Nombre == null; Titulo(T.De("ranking.nombre_pide"), -60).Banda(1, 1, -60, 84, 126); Equis(); var t = Kit.Texto(Cuerpo.transform, T.De("ranking.nombre_texto"), 38, Paleta.Blanco, 600); t.Banda(1, 1, -158, 100, 70); t.enableAutoSizing = true; t.fontSizeMax = 38; t.fontSizeMin = 26;
            var f = Kit.Panel(Cuerpo.transform, "Campo", 36); f.Banda(1, 1, -280, 136, 70); f.raycastTarget = true; f.Fondo(Paleta.H("#FFF8E6"), Paleta.H("#EFE1BE")).Filo(Paleta.Oro, 5).Lustre(0); f.gameObject.SetActive(false); campo = f.gameObject.AddComponent<TMP_InputField>(); var zona = Kit.Caja(f.transform, "Zona").Llena(34, 10, 34, 14); zona.gameObject.AddComponent<RectMask2D>(); var x = Kit.Texto(zona, "", 58, Paleta.Tinta, 800, TextAlignmentOptions.Left); x.Llena(); x.enableAutoSizing = false; x.textWrappingMode = TextWrappingModes.NoWrap; x.richText = false; campo.textViewport = zona; campo.textComponent = x; campo.targetGraphic = f; campo.characterLimit = 14; campo.richText = false; campo.lineType = TMP_InputField.LineType.SingleLine; campo.contentType = TMP_InputField.ContentType.Standard; campo.customCaretColor = true; campo.caretColor = Paleta.Teja; campo.caretWidth = 4; campo.selectionColor = Paleta.A(Paleta.Farol, 0.5f); campo.transition = Selectable.Transition.None; campo.text = R.Nombre ?? ""; f.gameObject.SetActive(true); campo.onSubmit.AddListener(_ => Guardar()); campo.onValueChanged.AddListener(_ => error.text = "");
            error = Kit.Texto(Cuerpo.transform, "", 34, Paleta.H("#FFB08A"), 700); error.Banda(1, 1, -426, 50, 60); error.Encoge(22); var n = Kit.Texto(Cuerpo.transform, primero ? T.De("ranking.nombre_primero", despues) : cuesta == 0 ? T.De("ranking.nombre_gratis", despues) : T.De("ranking.nombre_cuesta", cuesta), 32, cuesta == 0 ? Paleta.Menta : Paleta.Farol, 700); n.Banda(0, 0, 214, 76, 70); n.enableAutoSizing = true; n.fontSizeMax = 32; n.fontSizeMin = 22;
            guardar = Kit.Principal(Cuerpo.transform, cuesta == 0 ? T.De("ranking.guardar_nombre") : T.De("ranking.cambiar_por", Kit.Num(cuesta)), Guardar, 52); guardar.Banda(0, 0, 60, 142, 90); guardar.Rotulo.Encoge(30);
        }
        void Guardar()
        {
            if (Cerrando || Nav.ModalActual != this) return; var r = Nombres.Revisar(campo.text, out string limpio); if (r != ResultadoDeNombre.Listo) { Mal(r); return; } if (limpio == R.Nombre) { Suena.Error(); error.text = T.De("ranking.igual"); return; }
            int cuesta = R.CosteDelNombre; if (cuesta == 0) { Poner(); return; } if (Datos.P.Saldo < cuesta) { Mal(ResultadoDeNombre.SinSaldo); return; } Nav.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = T.De("ranking.cambiar"), texto = T.De("ranking.cambiar_seguro", limpio, Kit.Num(cuesta)), si = T.De("ranking.cambiar_por", Kit.Num(cuesta)), al = Poner });
        }
        void Poner() { if (!this || Cerrando) return; var r = R.PonerNombre(campo.text); if (r != ResultadoDeNombre.Listo) { Mal(r); return; } Suena.Insignia(); Cerrar(); if (Nav.Actual) Nav.Actual.Repintar(); }
        void Mal(ResultadoDeNombre r) { Suena.Error(); error.text = r == ResultadoDeNombre.SinSaldo ? T.De("ranking.sin_saldo", Kit.Num(R.CosteDelNombre - Datos.P.Saldo)) : T.De(r switch { ResultadoDeNombre.Corto => "ranking.corto", ResultadoDeNombre.Largo => "ranking.largo", ResultadoDeNombre.SignoRaro => "ranking.signo", ResultadoDeNombre.NoPermitido => "ranking.no_permitido", _ => "error.guardar" }); }
    }
}
