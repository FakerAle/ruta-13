using Ruta13.Servicios;
using UnityEngine;

namespace Ruta13.Juego
{
    /// <summary>
    /// El regalo por llevar diez minutos en la carretera y, aparte, la hoja de estrellas del propio telefono.
    /// Son dos cosas separadas a proposito: App Store y Google Play prohiben dar premios por calificar y no le dicen al juego
    /// quien califico. El regalo es para todos, una vez por viaje; las estrellas se piden otro dia de juego, una vez.
    /// </summary>
    public static class Calificar
    {
        const string Jugado = "r13.jugado", Pidio = "r13.pidio"; const string AppStore = "6850026668", Play = "com.jamstechnologies.ruta13";
        /// Cuantos niveles ganados hacen falta para pedir las estrellas: ya sabe si le gusta.
        const int NivelesParaPedir = 12;
        static float llevo = -1, porGuardar; static bool regaloHoy;
        /// Segundos jugados en este telefono. Las pruebas lo adelantan.
        public static float Segundos { get { if (llevo < 0) llevo = PlayerPrefs.GetFloat(Jugado, 0); return llevo; } set { llevo = value; Guardar(); } }
        public static void Guardar() { if (llevo < 0) return; PlayerPrefs.SetFloat(Jugado, llevo); porGuardar = 0; }

        public static void Mirar(Arranque a)
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.5f); llevo = Segundos + dt; porGuardar += dt; if (porGuardar > 20) Guardar(); if (Datos.C == null || !a.Nav.Actual) return; var P = Datos.P;
            if (P.RegaloPendiente && llevo >= P.Economia.TiempoDelRegalo.TotalSeconds && a.Tranquilo()) { regaloHoy = true; a.Nav.Abrir<VentRegalo>(); return; }
            if (a.Nav.Actual is PantInicio && VentProteger.Toca && a.Tranquilo()) { a.Nav.Abrir<VentProteger>(); return; } if (P.RegaloPendiente) return;
            if (regaloHoy || PlayerPrefs.GetInt(Pidio, 0) != 0 || P.Superados(Ruta13.Nucleo.Viaje.Historia) < NivelesParaPedir) return; if (a.Nav.Actual is not PantInicio || !a.Tranquilo()) return; PlayerPrefs.SetInt(Pidio, 1); PlayerPrefs.Save(); Pedir();
        }

        /// La hoja de estrellas del telefono, sin salir del juego. El telefono decide si la ensena.
        static void Pedir()
        {
#if UNITY_IOS && !UNITY_EDITOR
            UnityEngine.iOS.Device.RequestStoreReview();
#elif UNITY_ANDROID && !UNITY_EDITOR
            ResenaAndroid.Pedir();
#endif
        }

        /// Desde Ajustes: la pagina del juego en la tienda, para escribir una resena cuando quiera.
        public static void EnLaTienda() => Application.OpenURL(Application.platform == RuntimePlatform.Android ? "market://details?id=" + Play : "https://apps.apple.com/app/id" + AppStore + "?action=write-review");
    }

#if UNITY_ANDROID && !UNITY_EDITOR
    /// Google Play In-App Review (com.google.android.play:review) llamado directamente: dos tareas, una detras de otra.
    static class ResenaAndroid
    {
        sealed class Listo : AndroidJavaProxy
        {
            readonly System.Action<AndroidJavaObject> al; public Listo(System.Action<AndroidJavaObject> al) : base("com.google.android.gms.tasks.OnCompleteListener") => this.al = al;
            [UnityEngine.Scripting.Preserve] public void onComplete(AndroidJavaObject tarea) => al(tarea);
        }
        public static void Pedir()
        {
            try
            {
                var act = new AndroidJavaClass("com.unity3d.player.UnityPlayer").GetStatic<AndroidJavaObject>("currentActivity"); var m = new AndroidJavaClass("com.google.android.play.core.review.ReviewManagerFactory").CallStatic<AndroidJavaObject>("create", act);
                m.Call<AndroidJavaObject>("requestReviewFlow").Call<AndroidJavaObject>("addOnCompleteListener", new Listo(t => { if (!t.Call<bool>("isSuccessful")) return; var hoja = t.Call<AndroidJavaObject>("getResult"); act.Call("runOnUiThread", new AndroidJavaRunnable(() => m.Call<AndroidJavaObject>("launchReviewFlow", act, hoja))); }));
            }
            catch (System.Exception e) { Debug.LogWarning("Resena: " + e.Message); }
        }
    }
#endif
}
