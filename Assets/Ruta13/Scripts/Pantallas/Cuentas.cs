using System;
using System.Collections.Generic;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Entrar a una cuenta, y las dos preguntas que pueden salir: dejar el viaje de aqui por el de la cuenta (la cuenta ya tenia el
    /// suyo), o elegir entre los dos de la misma cuenta cuando jugaron dos telefonos. Las reglas estan en Servicios/Cuenta.cs.
    public sealed class VentCuenta : Modal
    {
        Action<bool> al; bool listo, cambio; readonly List<Boton> todos = new(); Vinculacion v;
        protected override Vector2 Tamano => new(1000, 1120); protected override bool CierraFuera => false;
        /// Verdadero si en la ultima vinculacion quedo aqui el viaje de la cuenta: hay que reiniciar.
        public static bool CambioDeViaje { get; private set; } static bool yaAcepto; // toco «Entrar y reiniciar»: no se le pregunta otra vez

        /// Otro telefono guardo en la cuenta algo que este no conocia.
        public static void Preguntar()
        {
            CambioDeViaje = false; Navegador.Uno.Abrir<VentCuenta>((Action<bool>)(_ => { if (CambioDeViaje) Arranque.Uno.Reiniciar(); }));
        }

        /// Desde dentro del juego (ajustes, ranking, recordatorio): al terminar bien siempre se reinicia, para que nada de lo que
        /// estaba abierto siga con el viaje de antes. Si no se entro, llama a <paramref name="siNo"/>.
        public static void VincularDentro(Proveedor p, Action siNo, Action destino = null)
        {
            Vincular(p, bien =>
            {
                if (!bien) { siNo?.Invoke(); return; } if (yaAcepto) { Arranque.Uno.Reiniciar(destino); return; }
                string quien = Datos.C.Cuenta.Cuenta.Nombre;
                Navegador.Uno.Abrir<VentReinicio>(new VentReinicio.D { titulo = T.De("cuenta.reinicio.titulo"), texto = T.De(CambioDeViaje ? "cuenta.reinicio.cambio" : "cuenta.reinicio.mismo", quien), destino = destino });
            }, false);
        }

        /// <param name="avisa">Falso cuando justo despues sale la ventana de reiniciar, que ya lo dice.</param>
        public static void Vincular(Proveedor p, Action<bool> al, bool avisa = true)
        {
            CambioDeViaje = yaAcepto = false;
            Datos.C.Cuenta.Vincular(p, paso =>
            {
                void No(string clave) { Nav.Aviso(T.De(clave)); al(false); }
                switch (paso)
                {
                    case PasoDeVinculo.Subida: if (avisa) Nav.Aviso(T.De("cuenta.subida"), true); al(true); break;
                    case PasoDeVinculo.EnEspera: Nav.Aviso(T.De("cuenta.en_espera"), true); al(true); break;
                    case PasoDeVinculo.Cambiada: CambioDeViaje = true; al(true); break;
                    case PasoDeVinculo.HayQueElegir: case PasoDeVinculo.HayQueCambiar: Nav.Abrir<VentCuenta>(al); break;
                    case PasoDeVinculo.Cancelada: No("cuenta.cancelada"); break;
                    case PasoDeVinculo.SinConexion: No("error.sin_conexion"); break;
                    case PasoDeVinculo.SinCuentas: No("cuenta.sin_google"); break;
                    case PasoDeVinculo.DeOtroJugador: No("cuenta.de_otro"); break;
                    case PasoDeVinculo.Ocupada: al(false); break; // segundo toque: la hoja de la primera sigue abierta
                    default: No("cuenta.error"); break;
                }
            });
        }

        protected override void Armar(object dato)
        {
            al = (Action<bool>)dato; v = Datos.C.Cuenta; cambio = !v.EsMia; bool nueva = cambio && v.Remota == null, ajeno = cambio && Datos.P.Dueno != null;
            Titulo(T.De(nueva ? "cuenta.nueva.titulo" : cambio ? "cuenta.cambiar.titulo" : "cuenta.elegir.titulo"), -44);
            var t = Kit.Texto(Cuerpo.transform, T.De(nueva ? "cuenta.nueva.texto" : ajeno ? "cuenta.cambiar.ajeno" : cambio ? "cuenta.cambiar.texto" : "cuenta.elegir"), 38, Paleta.Blanco, 700); t.Banda(1, 1, -132, 100, 50); t.enableAutoSizing = true; t.fontSizeMax = 38; t.fontSizeMin = 24;
            Copia(0, "cuenta.este_telefono", v.Local, true); Copia(1, "cuenta.en_la_cuenta", v.Remota, false);
            if (cambio)
            {
                var si = Kit.Principal(Cuerpo.transform, T.De("cuenta.cambiar.si"), Entrar, 46); si.Banda(0, 0, 172, 128, 60); todos.Add(si);
            }
            var n = Kit.Segundo(Cuerpo.transform, T.De(cambio ? "comun.cancelar" : "comun.ahora_no"), Dejar, 40); n.Banda(0, 0, 40, 112, cambio ? 60 : 200); todos.Add(n);
        }

        void Copia(int i, string k, ResumenDeCopia r, bool local)
        {
            float abajo = cambio ? 326 : 184; var p = Kit.Panel(Cuerpo.transform, k, 40); var q = p.rectTransform; q.anchorMin = new Vector2(i * 0.5f, 0); q.anchorMax = new Vector2(i * 0.5f + 0.5f, 1); q.offsetMin = new Vector2(i == 0 ? 44 : 14, abajo); q.offsetMax = new Vector2(i == 0 ? -14 : -44, -250); if (cambio && !local) p.Filo(Paleta.Menta, 5);
            var a = Kit.Texto(p.transform, T.De(k), 40, Paleta.OroClaro, 900); a.Banda(1, 1, -26, 56, 16); a.Encoge(24);
            string dice = r == null ? T.De("cuenta.copia.vacia") : (r.Nivel == null ? T.De("cuenta.copia.terminado") : T.De("cuenta.copia.nivel", int.Parse(r.Nivel.Substring(1)))) + "\n" + T.De("comun.monedas", r.Saldo) + "\n<size=80%><color=#A9B7D6>" + T.De("cuenta.copia.fecha", r.Fecha.ToLocalTime().ToString("dd/MM/yyyy HH:mm")) + "</color></size>";
            var b = Kit.Texto(p.transform, dice, 38, Paleta.Blanco, 700); b.Llena(20, cambio ? 24 : 170, 20, 100); b.enableAutoSizing = true; b.fontSizeMax = 38; b.fontSizeMin = 22; b.lineSpacing = 14; if (cambio && !local) { var c = Kit.Texto(p.transform, v.Cuenta.Nombre, 28, Paleta.Gris, 600); c.Banda(0, 0, 22, 44, 18); c.Encoge(16); } if (cambio) return;
            var e = Kit.Principal(p.transform, T.De("cuenta.copia.elegir"), () => Elegir(local), 36); e.Banda(0, 0, 26, 116, 24); todos.Add(e);
        }

        void Elegir(bool local)
        {
            var otra = local ? v.Remota : v.Local;
            Nav.Abrir<VentConfirmar>(new VentConfirmar.D
            {
                titulo = T.De("cuenta.copia.elegir"), texto = T.De("cuenta.copia.confirmar", otra.Nivel == null ? 1000 : int.Parse(otra.Nivel.Substring(1)), otra.Saldo), si = T.De("comun.si"),
                al = () => { Apagar(false); v.Elegir(local, bien => { if (!bien) Nav.Aviso(T.De("error.guardar")); else if (!local) CambioDeViaje = true; Fin(bien); }); }
            });
        }
        void Entrar()
        {
            Apagar(false); v.Cambiar(bien => { if (!bien) { Nav.Aviso(T.De("error.guardar")); Apagar(true); return; } CambioDeViaje = yaAcepto = true; Fin(true); });
        }
        void Dejar() { v.Dejar(); Fin(false); }
        public override void Atras() { foreach (var b in todos) if (!b.Activo) return; Dejar(); }
        void Apagar(bool si) { foreach (var x in todos) x.Activo = si; }
        void Fin(bool bien) { if (listo) return; listo = true; Cerrar(() => al(bien)); }
    }

    /// Cambio la cuenta o su viaje: lo unico que se puede hacer es reiniciar. Sin salida a proposito.
    public sealed class VentReinicio : Modal
    {
        public sealed class D { public string titulo, texto; public Action destino; }
        protected override Vector2 Tamano => new(920, 760); protected override bool CierraFuera => false; D d; bool tocado;
        protected override void Armar(object dato)
        {
            d = (D)dato; Titulo(d.titulo, -50);
            var t = Kit.Texto(Cuerpo.transform, d.texto, 44, Paleta.Blanco, 700); t.Llena(70, 240, 70, 160); t.enableAutoSizing = true; t.fontSizeMax = 44; t.fontSizeMin = 28;
            var b = Kit.Principal(Cuerpo.transform, T.De("cuenta.reiniciar"), Ya, 56); b.Banda(0, 0, 56, 148, 110); b.gameObject.AddComponent<Respira>();
        }
        void Ya() { if (tocado) return; tocado = true; Arranque.Uno.Reiniciar(d.destino); }
        public override void Atras() { }
    }

    /// Un momento: se esta guardando el viaje en la cuenta. No deja tocar nada mas.
    public sealed class VentEspera : Modal
    {
        protected override Vector2 Tamano => new(820, 360); protected override bool CierraFuera => false;
        protected override void Armar(object dato) { var t = Kit.Texto(Cuerpo.transform, (string)dato, 46, Paleta.Blanco, 800); t.Llena(60, 40, 60, 40); t.enableAutoSizing = true; t.fontSizeMax = 46; t.fontSizeMin = 28; }
        public override void Atras() { }
    }

    /// Cerrar la sesion, que tambien es como se cambia de cuenta: guarda, deja el telefono en cero y reinicia en la entrada.
    public static class Sesion
    {
        public static void Cerrar()
        {
            var nav = Navegador.Uno; string quien = Datos.C.Cuenta.Cuenta.Nombre;
            nav.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = T.De("cuenta.cerrar_sesion"), texto = T.De("cuenta.cerrar_sesion_texto", quien), si = T.De("cuenta.cerrar_si"), al = Ya });
        }
        static void Ya()
        {
            var nav = Navegador.Uno; var e = nav.Abrir<VentEspera>(T.De("cuenta.guardando"));
            Datos.C.Cuenta.CerrarSesion(paso =>
            {
                if (paso == PasoDeSalida.Lista) { Arranque.Uno.Reiniciar(nuevo: true); return; }
                if (e) e.Cerrar(paso == PasoDeSalida.HayQueElegir ? VentCuenta.Preguntar : null);
                if (paso == PasoDeSalida.SinConexion) nav.Aviso(T.De("cuenta.cerrar_sin_red")); else if (paso == PasoDeSalida.FaltaEntrada) nav.Aviso(T.De("cuenta.cerrar_falta"));
            });
        }
    }

    /// Recordatorio al invitado: su viaje solo vive en este telefono. Una vez al dia, desde que ya tiene algo que perder.
    /// Y a quien vinculo en la 1.0.0 (pagina de Unity): sin tocar Google o Apple una vez, en otro telefono no volveria a su viaje.
    public sealed class VentProteger : Modal
    {
        const string Dia = "r13.protege"; const int DesdeNivel = 5; protected override Vector2 Tamano => new(940, 1010); readonly List<Boton> todos = new();
        static bool Vieja => Datos.C.Cuenta.Cuenta.Vinculada && Datos.C.Cuenta.Cuenta.FaltaDirecta;
        public static bool Toca => (Vieja || !Datos.C.Cuenta.Cuenta.Vinculada && (Datos.C.Cuenta.SesionPerdida || Datos.P.Superados(Ruta13.Nucleo.Viaje.Historia) >= DesdeNivel)) && PlayerPrefs.GetInt(Dia, 0) != Hoy;
        static int Hoy => (int)(DateTime.Now.Date - new DateTime(2026, 1, 1)).TotalDays;
        protected override void Armar(object dato)
        {
            PlayerPrefs.SetInt(Dia, Hoy); PlayerPrefs.Save(); bool perdida = Datos.C.Cuenta.SesionPerdida; Titulo(T.De(perdida ? "cuenta.vencida.titulo" : "cuenta.proteger.titulo"), -50); Equis();
            var i = Kit.Imagen(Cuerpo.transform, "Bus", Piezas.S("Garaje") ?? Piezas.S("Insignia"), Color.white); i.En(0.5f, 1, 0.5f, 1, 0, -150, 210, 210); i.preserveAspect = true;
            var t = Kit.Texto(Cuerpo.transform, perdida ? T.De("cuenta.vencida") : Vieja ? T.De("cuenta.proteger.directa") : T.De("cuenta.proteger.texto", Datos.P.Superados(Ruta13.Nucleo.Viaje.Historia)), 42, Paleta.Blanco, 700); t.Llena(64, 460, 64, 370); t.enableAutoSizing = true; t.fontSizeMax = 42; t.fontSizeMin = 26;
            bool apple = Datos.C.Cuenta.Cuenta.Ofrece(Proveedor.Apple); Entrada("acceso.google", Proveedor.Google, apple ? 316 : 250); if (apple) Entrada("acceso.apple", Proveedor.Apple, 178);
            var n = Kit.Segundo(Cuerpo.transform, T.De("comun.ahora_no"), () => Cerrar(), 38); n.Banda(0, 0, 44, 108, 200); todos.Add(n);
        }
        void Entrada(string clave, Proveedor p, float y)
        {
            var b = Kit.Segundo(Cuerpo.transform, T.De(clave), () => { foreach (var x in todos) x.Activo = false; VentCuenta.VincularDentro(p, () => { if (this) foreach (var x in todos) x.Activo = true; }); }, 42); b.Banda(0, 0, y, 122, 70); todos.Add(b);
            if (p == Proveedor.Google) { b.Cuerpo.Fondo(Color.white, Paleta.H("#EDF0F7")).Filo(Paleta.H("#C9D2E6"), 3); b.Rotulo.color = Paleta.Tinta; } else b.Cuerpo.Fondo(Paleta.H("#16181F"), Color.black).Filo(Paleta.H("#5A6070"), 3);
        }
    }
}
