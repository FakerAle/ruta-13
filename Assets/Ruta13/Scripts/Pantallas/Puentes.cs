using System;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using UnityEngine;
#if UNITY_IOS && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace Ruta13.Juego
{
    /// Texto por clave.
    public static class T { public static string De(string clave, params object[] d) => Textos.De(clave, d); }

    public enum ResultadoVideo { Premiado, SinPremio, NoHay }

    /// Puerta unica de las pantallas hacia los servicios.
    public static class Datos
    {
        public static Central C => Central.Actual; public static Progreso P => Central.Actual.Progreso;
        /// Lo que falta por oir o leer, para el numero de la barra.
        public static int PorOir => Mundo.PorOir(Viaje.Historia) + Mundo.PorOir(Viaje.Curva32) + Mundo.PorOir(Viaje.Futuro);
        
        /// Los videos son los de la red de anuncios (no el reproductor de prueba, ni apagados).
        public static bool AnunciosDeVerdad;
        /// Muestra el video con premio (o lo entrega ya, con el paquete de videos). Con el proveedor simulado dibuja un reproductor de prueba.
        /// Sirve para un nivel, para la energia y para las monedas del dia.
        public static void VerVideo(string nivel, Action<ResultadoVideo> al)
        {
            if (AnunciosDeVerdad && !C.Video.Libres && Nube.AnunciosAMedida.FaltaPreguntar)
            {
                void Dice(bool si) { Nube.AnunciosAMedida.Elegir(si); VerVideo(nivel, al); }
                Navegador.Uno.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = T.De("ajustes.anuncios"), texto = T.De("video.a_medida"), si = T.De("video.a_medida_si"), no = T.De("video.a_medida_no"), al = () => Dice(true), alNo = () => Dice(false) }).ConRespuesta = true; return;
            }
            var v = C.Video; bool premio = false; Action<PremioDeVideo> ab = null; Action<string, bool> ce = null; bool libre = v.Libres;
            void Soltar() { v.Abonado -= ab; v.Cerrado -= ce; }
            ab = x => { if (x.Para == nivel) premio = true; }; ce = (n, dado) => { Soltar(); al(premio || dado ? ResultadoVideo.Premiado : ResultadoVideo.SinPremio); }; v.Abonado += ab; v.Cerrado += ce;
            if (C.AnunciosDePrueba != null) C.AnunciosDePrueba.TerminaSolo = false; if (!v.Ver(nivel)) { Soltar(); al(ResultadoVideo.NoHay); return; }
            if (C.AnunciosDePrueba != null && !libre) Navegador.Uno.Abrir<VentVideo>();
        }

        public static string ModeloDe(string vehiculo) => vehiculo == Vehiculo.Ruta13 ? "Ruta13" : char.ToUpperInvariant(vehiculo[0]) + vehiculo.Substring(1);
    }

    public static class Opciones
    {
        /// Aun no hay voz grabada: la radio solo se lee, asi que los subtitulos no se pueden apagar.
        public static readonly bool HayVoz = false;
        public static bool MovimientoReducido => Central.Actual != null && Central.Actual.Ajustes.MovimientoReducido;
        /// Boton atras de Android en la primera pantalla: el juego queda en segundo plano.
        public static void AlFondo()
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            try { using var u = new AndroidJavaClass("com.unity3d.player.UnityPlayer"); u.GetStatic<AndroidJavaObject>("currentActivity").Call<bool>("moveTaskToBack", true); } catch (Exception) { }
#endif
        }
        /// Las guias que salen una sola vez. Al cerrar la sesion vuelven a salir: el que sigue puede ser otra persona.
        public static readonly string[] Guias = "todas parada casita puente paradas cruce glorieta doble cadena cadena3 lado hoja agrietada suelta espejo agujero pieza".Split(' ');
        public static void OlvidarGuias() { foreach (var g in Guias) PlayerPrefs.DeleteKey("r13.visto." + g); }
        /// Verdadero la primera vez que se pregunta por algo (guias que salen una sola vez).
        public static bool Visto(string que) => PlayerPrefs.GetInt("r13.visto." + que, 0) == 1;
        public static bool Primera(string que) { string k = "r13.visto." + que; if (PlayerPrefs.GetInt(k, 0) == 1) return false; PlayerPrefs.SetInt(k, 1); return true; }
    }

    /// Lo que cuenta el viaje en cada nivel.
    public static class Historia
    {
        public static string Hora(Nivel n, bool alLlegar) => HoraDelViaje.De(n, alLlegar);
        /// Conversacion de radio que suena antes de un nivel, si no ha sonado.
        public static Mensaje AntesDe(Nivel n) { var m = Datos.C.Radio.Para(n.Id, Momento.AlEntrar); return m != null && !m.Suelta ? m : null; }
        public static string Capitulo(Viaje v, int c) => T.De(Mundo.De(v).Capitulos + c + ".nombre");
        public static string Capitulo(Nivel n) => Capitulo(n.Viaje, n.Capitulo);
        public static string Nombre(Nivel n) => n.EsExtra ? T.De("nivel.extra", n.Numero) : T.De(Mundo.De(n).Nivel, n.Numero);
    }

    public static class Vibra
    {
#if UNITY_IOS && !UNITY_EDITOR
        [DllImport("__Internal")] static extern void R13_Vibra(int fuerza);
        static void Va(int f) => R13_Vibra(f);
#elif UNITY_ANDROID && !UNITY_EDITOR
        static AndroidJavaObject v; static void Va(int f)
        {
            try { v ??= new AndroidJavaClass("com.unity3d.player.UnityPlayer").GetStatic<AndroidJavaObject>("currentActivity").Call<AndroidJavaObject>("getSystemService", "vibrator"); using var e = new AndroidJavaClass("android.os.VibrationEffect"); v.Call("vibrate", e.CallStatic<AndroidJavaObject>("createOneShot", (long)(f == 0 ? 10 : f == 1 ? 18 : 34), f == 0 ? 60 : f == 1 ? 110 : 200)); } catch (Exception) { }
        }
#else
        static void Va(int f) { }
#endif
        static bool Si => Central.Actual != null && Central.Actual.Ajustes.Vibracion;
        public static void Toque() { if (Si) Va(0); } public static void Suave() { if (Si) Va(1); } public static void Fuerte() { if (Si) Va(2); }
    }
}
