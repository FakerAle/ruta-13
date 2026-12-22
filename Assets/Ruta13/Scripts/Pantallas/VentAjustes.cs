using System;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    public sealed class VentAjustes : Modal
    {
        /// Las paginas de la web de JAMS Technologies (soporte, privacidad, terminos y borrar cuenta).
        const string Web = "https://jams-technologies.com/ruta13/";
        protected override Vector2 Tamano => new(1000, 1700); RectTransform c; float y; Boton restaurar;
        protected override void Armar(object dato)
        {
            var a = Datos.C.Ajustes; Titulo(T.De("ajustes.titulo"), -44); Equis(); var s = Kit.Lista(Cuerpo.transform, "Lista", out c); s.GetComponent<RectTransform>().Llena(40, 30, 40, 146); y = 0;
            Seccion("ajustes.sonido"); Barra("ajustes.musica", a.Musica, v => a.Musica = v); Barra("ajustes.efectos", a.Efectos, v => a.Efectos = v, () => Suena.Giro()); Barra("ajustes.ambiente", a.Ambiente, v => a.Ambiente = v); Barra("ajustes.voz", a.Voz, v => a.Voz = v, () => Suena.Radio());
            y -= 14; var su = Si("ajustes.subtitulos", a.Subtitulos || !Opciones.HayVoz, v => { if (Opciones.HayVoz) a.Subtitulos = v; else Nav.Aviso(T.De("ajustes.voz_pendiente")); }); su.Fijo = !Opciones.HayVoz; Si("ajustes.movimiento", a.MovimientoReducido, v => a.MovimientoReducido = v); Si("ajustes.vibracion", a.Vibracion, v => { a.Vibracion = v; Vibra.Fuerte(); });
            if (Datos.AnunciosDeVerdad) { Interruptor am = null; am = Si("ajustes.anuncios", Nube.AnunciosAMedida.Permitidos, v => { if (v && Nube.AnunciosAMedida.LoNiegaElTelefono) Nav.Aviso(T.De("ajustes.anuncios_iphone")); else Nube.AnunciosAMedida.Elegir(v); }); am.Fijo = Nube.AnunciosAMedida.LoNiegaElTelefono; }
            Seccion("ajustes.idioma"); var fila = Kit.Caja(c, "Idiomas"); fila.Banda(1, 1, y, 116); for (int i = 0; i < 3; i++) { string id = Ajustes.Idiomas[i]; bool yo = a.Idioma == id; var b = Kit.Segundo(fila, T.De("ajustes.idioma." + id), () => { if (a.Idioma == id) return; a.Idioma = id; Arranque.Uno.CambiarIdioma(); }, 36); var r = (RectTransform)b.transform; r.anchorMin = new Vector2(i / 3f, 0); r.anchorMax = new Vector2((i + 1) / 3f, 1); r.offsetMin = new Vector2(i == 0 ? 0 : 8, 0); r.offsetMax = new Vector2(i == 2 ? 0 : -8, 0); if (yo) b.Cuerpo.Fondo(Paleta.H("#3A4A86"), Paleta.H("#1A2A5E")).Filo(Paleta.Oro, 4); } y -= 140;
            Seccion("ajustes.cuenta"); var cu = Datos.C.Cuenta.Cuenta; Nota(cu.Vinculada ? T.De("cuenta.vinculada", cu.Nombre) : Datos.C.Cuenta.SesionPerdida ? T.De("cuenta.vencida") : T.De("cuenta.invitado") + ". " + T.De("cuenta.invitado_aviso"));
            if (cu.Vinculada) Linea("cuenta.cerrar_o_cambiar", Sesion.Cerrar); if (cu.Vinculada && cu.FaltaDirecta) Nota(T.De("cuenta.sumar_directa")); if (!cu.Vinculada || cu.FaltaDirecta) { if (cu.Ofrece(Proveedor.Google)) Vinculo("acceso.google", Proveedor.Google); if (cu.Ofrece(Proveedor.Apple)) Vinculo("acceso.apple", Proveedor.Apple); }
            restaurar = Linea("tienda.restaurar", Restaurar); Linea("ajustes.privacidad", () => Application.OpenURL(Web + "privacidad.html")); Linea("ajustes.terminos", () => Application.OpenURL(Web + "terminos.html")); Linea("ajustes.soporte", () => Application.OpenURL(Web)); Linea("ajustes.calificar", Calificar.EnLaTienda);
            var bo = Linea(cu.Vinculada ? "cuenta.eliminar" : "cuenta.eliminar_invitado", Eliminar); bo.Rotulo.color = Paleta.H("#FF9C8E"); bo.Cuerpo.Filo(Paleta.H("#A44236"), 3); Nota(T.De("ajustes.version", Application.version) + (Datos.C.TiendaDePrueba != null ? "  ·  " + T.De("tienda.simulada") : "")); c.sizeDelta = new Vector2(0, -y + 10);
        }
        void Otra() { if (!this) return; float p = c.anchoredPosition.y; Cerrar(() => { var v = Nav.Abrir<VentAjustes>(); v.c.anchoredPosition = new Vector2(0, p); }); }
        void Vinculo(string k, Proveedor p) { Boton b = null; b = Linea(k, () => { b.Activo = false; VentCuenta.VincularDentro(p, () => { if (b) b.Activo = true; }); }); }
        protected override void AlCerrar() => Datos.C.Ajustes.Guardar();

        void Seccion(string k) { y -= 20; var t = Kit.Texto(c, T.De(k), 40, Paleta.OroClaro, 900, TextAlignmentOptions.Left); t.Banda(1, 1, y, 56, 8); y -= 66; }
        TextMeshProUGUI Nombre(RectTransform f, string k) { var t = Kit.Texto(f, T.De(k), 38, Paleta.Blanco, 700, TextAlignmentOptions.Left); t.Llena(8, 0, 8, 0); return t; }
        void Barra(string k, float v, Action<float> al, Action fin = null) { var f = Kit.Caja(c, k).Banda(1, 1, y, 132); Nombre(f, k); var d = Deslizador.Crear(f, v, al, _ => { Datos.C.Ajustes.Guardar(); fin?.Invoke(); }); var r = (RectTransform)d.transform; r.anchorMin = new Vector2(0.36f, 0); r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; y -= 134; }
        Interruptor Si(string k, bool v, Action<bool> al) { var f = Kit.Caja(c, k).Banda(1, 1, y, 120); Nombre(f, k); var i = Interruptor.Crear(f, v, al); i.En(1, 0.5f, 1, 0.5f, -10, 0, 132, 70); y -= 122; return i; }
        Boton Linea(string k, Action al) { var b = Kit.Segundo(c, T.De(k), al, 38); b.Banda(1, 1, y, 112); y -= 130; return b; }
        void Nota(string s) { var t = Kit.Texto(c, s, 31, Paleta.Gris, 600, TextAlignmentOptions.Left); t.Banda(1, 1, y, 90, 8); t.enableAutoSizing = true; t.fontSizeMax = 31; t.fontSizeMin = 22; y -= 104; }

        void Restaurar() { restaurar.Activo = false; void Fin(bool bien) { Datos.C.Caja.RestauracionTerminada -= Fin; if (this) restaurar.Activo = true; Nav.Aviso(T.De(bien ? "tienda.restauradas" : "tienda.no_restauradas"), bien); } Datos.C.Caja.RestauracionTerminada += Fin; Datos.C.Caja.Restaurar(); }
        void Eliminar() => Nav.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = T.De(Datos.C.Cuenta.Cuenta.Vinculada ? "cuenta.eliminar" : "cuenta.eliminar_invitado"), texto = T.De("cuenta.eliminar_texto") + "\n" + T.De("cuenta.eliminar_compras"), si = T.De("cuenta.eliminar_confirmar"), peligro = true, al = () => Datos.C.Cuenta.EliminarCuenta(bien => { if (!bien) { Nav.Aviso(T.De("error.sin_conexion")); return; } PlayerPrefs.DeleteAll(); Arranque.Uno.Reiniciar(nuevo: true); Nav.Aviso(T.De("cuenta.eliminada"), true); }) });
    }
}
