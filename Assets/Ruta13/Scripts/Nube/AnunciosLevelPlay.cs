using System;
using System.Collections;
using Ruta13.Servicios;
using Unity.Services.LevelPlay;
using UnityEngine;
#if UNITY_IOS && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace Ruta13.Nube
{
    /// <summary>
    /// ¿Anuncios a la medida de la persona, o genéricos? En el iPhone lo pregunta Apple una vez, al abrir el juego; en Android
    /// lo pregunta el juego antes del primer video. Se cambia en Ajustes. Sin respuesta, genéricos.
    /// </summary>
    public static class AnunciosAMedida
    {
        const string Clave = "r13.anuncios"; // -1 sin contestar, 0 no, 1 sí

        /// <summary>Android: todavía no se ha preguntado.</summary>
        public static bool FaltaPreguntar
        {
            get
            {
#if UNITY_ANDROID && !UNITY_EDITOR
                return PlayerPrefs.GetInt(Clave, -1) < 0;
#else
                return false;
#endif
            }
        }

        public static bool Permitidos
        {
            get
            {
#if UNITY_IOS && !UNITY_EDITOR
                return _R13RastreoEstado() == 3 && PlayerPrefs.GetInt(Clave, -1) != 0;
#else
                return PlayerPrefs.GetInt(Clave, -1) == 1;
#endif
            }
        }

        /// <summary>El iPhone dijo que no: solo se cambia en los ajustes del teléfono.</summary>
        public static bool LoNiegaElTelefono
        {
            get
            {
#if UNITY_IOS && !UNITY_EDITOR
                int e = _R13RastreoEstado();
                return e == 1 || e == 2;
#else
                return false;
#endif
            }
        }

        public static void Elegir(bool si)
        {
            PlayerPrefs.SetInt(Clave, si ? 1 : 0);
            PlayerPrefs.Save();
            Avisar();
        }

        /// <summary>Se lo dice a la red: antes de arrancarla y cada vez que cambia.</summary>
        internal static void Avisar()
        {
            bool si = Permitidos;
            LevelPlayPrivacySettings.SetGDPRConsent(si);
            LevelPlayPrivacySettings.SetCCPA(!si); // verdadero = «no vendan mis datos»
            LevelPlayPrivacySettings.SetCOPPA(false); // público de 13 años en adelante
        }

#if UNITY_IOS && !UNITY_EDITOR
        delegate void Respuesta(int estado);
        [DllImport("__Internal")] static extern int _R13RastreoEstado();
        [DllImport("__Internal")] static extern int _R13RastreoDelante();
        [DllImport("__Internal")] static extern void _R13RastreoPedir(Respuesta listo);
        static bool contesto;
        [AOT.MonoPInvokeCallback(typeof(Respuesta))] static void AlContestar(int estado) => contesto = true;

        /// <summary>La ventanita de Apple. Sale al abrir el juego, nunca escondida detrás de un botón (por eso rechazaron Pixel Blox 1.3.5).</summary>
        internal static IEnumerator Preguntar()
        {
            // Con la app todavía detrás, iOS contesta «sin preguntar» y no enseña nada: se repite hasta tener una respuesta de verdad.
            while (_R13RastreoEstado() == 0)
            {
                while (_R13RastreoDelante() == 0) yield return null;
                contesto = false;
                _R13RastreoPedir(AlContestar);
                for (float t = 0; !contesto && t < 120; t += Time.unscaledDeltaTime) yield return null;
                if (_R13RastreoEstado() == 0) yield return new WaitForSecondsRealtime(1);
            }
        }
#else
        internal static IEnumerator Preguntar() { yield break; }
#endif
    }

    /// <summary>
    /// Videos con premio de verdad: LevelPlay (la mediación de Unity). El premio se da cuando la red confirma que se vio, o si se
    /// cerró después de <see cref="Bastan"/> segundos en pantalla; nunca si falla o se cierra antes. Carga y reintenta sola.
    /// </summary>
    public sealed class AnunciosLevelPlay : IAnuncios
    {
        // LevelPlay (cuenta del dueño, 22 dic 2026): clave de la app y anuncio con premio. No son secretos: van dentro de la app.
#if UNITY_ANDROID
        const string App = "2ad8f591d", Video = "adwclsrzcmaffaha";
#else
        const string App = "2ad8e72fd", Video = "9s00jcmsuv02he1h";
#endif
        /// <summary>Hay claves puestas para esta plataforma.</summary>
        public static bool Configurados => App.Length > 0 && Video.Length > 0;
        /// <summary>Segundos de video que bastan aunque la red no confirme el final.</summary>
        const float Bastan = 30;

        readonly Func<bool> sinAnuncios;
        readonly Ayudante ayudante;
        LevelPlayRewardedAd ad;
        bool arrancando, listo, cargando, enPantalla, seVio, pagado = true;
        string actual;
        float desde;
        int fallos;

        /// <param name="sinAnuncios">Verdadero con el paquete de videos: entonces no se arranca la red ni se pide nada.</param>
        public AnunciosLevelPlay(Func<bool> sinAnuncios)
        {
            this.sinAnuncios = sinAnuncios;
            var g = new GameObject("Anuncios") { hideFlags = HideFlags.HideInHierarchy };
            UnityEngine.Object.DontDestroyOnLoad(g);
            ayudante = g.AddComponent<Ayudante>();
            ayudante.StartCoroutine(Empezar());
        }

        public bool Cargado => ad != null && listo && !enPantalla;
        public event Action<string> Premio;
        public event Action<string> Cerrado;
        public event Action CambioCarga;

        IEnumerator Empezar()
        {
            yield return new WaitForSecondsRealtime(1.2f); // con la primera pantalla ya puesta: antes, iOS no enseña la pregunta
            while (!Application.isFocused) yield return null;
            yield return AnunciosAMedida.Preguntar();
            Arrancar();
        }

        void Arrancar()
        {
            if (arrancando || ad != null || sinAnuncios()) return;
            arrancando = true;
            AnunciosAMedida.Avisar();
            LevelPlay.OnInitSuccess += AlArrancar;
            LevelPlay.OnInitFailed += AlFallarArranque;
            LevelPlay.Init(App);
        }

        void AlArrancar(LevelPlayConfiguration c)
        {
            if (ad != null) return;
            fallos = 0;
            ad = new LevelPlayRewardedAd(Video);
            ad.OnAdLoaded += _ => { cargando = false; listo = true; fallos = 0; CambioCarga?.Invoke(); };
            ad.OnAdLoadFailed += e => { cargando = false; listo = false; Debug.Log("[Anuncios] sin video: " + e.ErrorMessage); CambioCarga?.Invoke(); OtraVez(Cargar); };
            ad.OnAdDisplayed += _ => seVio = true;
            ad.OnAdDisplayFailed += (_, e) => { Debug.Log("[Anuncios] no se pudo mostrar: " + e.ErrorMessage); Terminar(); };
            ad.OnAdRewarded += (_, __) => Pagar();
            ad.OnAdClosed += _ => { if (seVio && Time.realtimeSinceStartup - desde >= Bastan) Pagar(); Terminar(); };
            Cargar();
        }

        void AlFallarArranque(LevelPlayInitError e)
        {
            Debug.Log("[Anuncios] no arranca: " + e.ErrorMessage);
            LevelPlay.OnInitSuccess -= AlArrancar;
            LevelPlay.OnInitFailed -= AlFallarArranque;
            arrancando = false;
            OtraVez(Arrancar);
        }

        // 10, 20, 40, 80 y 120 segundos entre intentos.
        void OtraVez(Action que) => ayudante.StartCoroutine(Esperar(Mathf.Min(120, 10 * (1 << Mathf.Min(fallos++, 4))), que));
        static IEnumerator Esperar(float s, Action que) { yield return new WaitForSecondsRealtime(s); que(); }

        public void Cargar()
        {
            if (sinAnuncios()) return;
            if (ad == null) { Arrancar(); return; }
            if (listo || cargando || enPantalla) return;
            cargando = true;
            ad.LoadAd();
        }

        public bool Mostrar(string idAnuncio)
        {
            if (!Cargado) return false;
            if (!ad.IsAdReady()) { listo = false; Cargar(); CambioCarga?.Invoke(); return false; } // caducó: se pide otro
            actual = idAnuncio;
            enPantalla = true;
            pagado = seVio = listo = false;
            desde = Time.realtimeSinceStartup;
            AudioListener.pause = true;
            ad.ShowAd();
            return true;
        }

        // La confirmación puede llegar antes o después del cierre: se paga con la primera y una sola vez.
        void Pagar()
        {
            if (pagado) return;
            pagado = true;
            Premio?.Invoke(actual);
        }

        void Terminar()
        {
            if (!enPantalla) return;
            enPantalla = false;
            AudioListener.pause = false;
            Cerrado?.Invoke(actual);
            Cargar();
            CambioCarga?.Invoke();
        }

        sealed class Ayudante : MonoBehaviour { }
    }
}
