using System;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using Ruta13.Servicios;
using UnityEngine;
using UnityEngine.Scripting;
#if UNITY_IOS && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace Ruta13.Nube
{
    /// <summary>
    /// Entrar directo con Google o con Apple, en la hoja del propio teléfono y sin pasar por ninguna página: pide el idToken y
    /// <see cref="CuentaUnity"/> se lo da a Unity Authentication. Es lo mismo que funciona en Pixel Blox desde diciembre de 2026.
    /// <para>Google en Android: Credential Manager, llamado desde C# (librerías en <c>Editor/EntradaDirectaDependencies.xml</c>).
    /// Google en iPhone: el SDK GoogleSignIn (pod, mismo archivo) en <c>Plugins/iOS/R13_Entrada.mm</c>. Apple: AuthenticationServices.</para>
    /// </summary>
    public static class EntradaDirecta
    {
        /// <summary>
        /// Clientes OAuth del proyecto de Google Cloud de Ruta 13. El token se pide para el cliente web, que es el que comprueba
        /// Unity Authentication; el de iPhone solo abre la hoja, y los de Android se reconocen por paquete y huella SHA-1.
        /// Proyecto <c>ruta-13</c> (22 dic 2026). Son datos públicos: el secreto del cliente web no se usa ni se guarda en ningún sitio.
        /// Si se dejan vacíos, el botón de Google abre la página de Unity, como en la 1.0.0.
        /// </summary>
        public const string ClienteWeb = "285320181246-lda8268ovvpsmug0ddrm47nq322bpld5.apps.googleusercontent.com",
            ClienteIphone = "285320181246-798sb4o6o0sv7k4b7tr597k836ukt7n1.apps.googleusercontent.com";
        /// <summary>El cliente de iPhone al revés: el esquema de enlace con el que vuelve Google.</summary>
        public static string EsquemaIphone
        {
            get
            {
                string[] p = ClienteIphone.Split('.');
                Array.Reverse(p);
                return string.Join(".", p);
            }
        }

        public struct Respuesta
        {
            public bool Bien, Cancelada;
            /// <summary>Android: el teléfono no tiene ninguna cuenta de Google.</summary>
            public bool SinCuentas;
            public string Token, Correo, Error;
        }

        /// <summary>En el editor no hay hoja: ahí se sigue usando la página de Unity.</summary>
        public static bool Disponible(Proveedor p)
        {
#if UNITY_IOS && !UNITY_EDITOR
            return p == Proveedor.Apple || ClienteWeb.Length > 0 && ClienteIphone.Length > 0;
#elif UNITY_ANDROID && !UNITY_EDITOR
            return p == Proveedor.Google && ClienteWeb.Length > 0;
#else
            return false;
#endif
        }

        static TaskCompletionSource<Respuesta> esperando;
        static SynchronizationContext principal;
        const int SeRinde = 5 * 60 * 1000; // si el sistema mata la hoja y nunca contesta, el botón no queda apagado para siempre

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Limpiar() { esperando = null; principal = null; }

        public static Task<Respuesta> Pedir(Proveedor p)
        {
            if (esperando != null) return esperando.Task; // un segundo toque espera a la misma hoja
            principal = SynchronizationContext.Current;
            var mia = esperando = new TaskCompletionSource<Respuesta>();
            Rendirse(mia);
            try
            {
                if (!Disponible(p)) Acabar(Fallo("no disponible"));
                else if (p == Proveedor.Google) PedirGoogle();
                else PedirApple();
            }
            catch (Exception e) { Acabar(Fallo(e.Message)); }
            return mia.Task;
        }

        static async void Rendirse(TaskCompletionSource<Respuesta> mia)
        {
            await Task.Delay(SeRinde);
            if (esperando == mia) Acabar(new Respuesta { Cancelada = true });
        }

        /// <summary>Al cerrar la sesión: que la próxima vez vuelva a preguntar qué cuenta.</summary>
        public static void Salir()
        {
#if UNITY_IOS && !UNITY_EDITOR
            try { _R13GoogleSalir(); } catch (Exception e) { Debug.Log("[Entrada] " + e.Message); }
#endif
        }

        static Respuesta Fallo(string e) => new Respuesta { Error = e };

        // Android contesta desde otro hilo: se termina siempre en el de Unity.
        static void Acabar(Respuesta r)
        {
            void Ya(object _)
            {
                var t = esperando;
                esperando = null;
                if (r.Bien && string.IsNullOrEmpty(r.Correo)) r.Correo = Dato(r.Token, "email");
                if (r.Error != null) Debug.Log("[Entrada] " + r.Error);
                t?.TrySetResult(r);
            }
            if (principal != null && SynchronizationContext.Current != principal) principal.Post(Ya, null);
            else Ya(null);
        }

        /// <summary>Un dato de texto de dentro del token (cabecera.datos.firma).</summary>
        internal static string Dato(string token, string cual)
        {
            try
            {
                string b = token.Split('.')[1].Replace('-', '+').Replace('_', '/');
                string json = Encoding.UTF8.GetString(Convert.FromBase64String(b.PadRight(b.Length + (4 - b.Length % 4) % 4, '=')));
                string clave = "\"" + cual + "\":";
                int i = json.IndexOf(clave, StringComparison.Ordinal);
                if (i < 0) return null;
                i = json.IndexOf('"', i + clave.Length);
                int j = json.IndexOf('"', i + 1);
                return i < 0 || j < 0 ? null : json.Substring(i + 1, j - i - 1);
            }
            catch { return null; }
        }

        // ---- iPhone ----

#if UNITY_IOS && !UNITY_EDITOR
        [DllImport("__Internal")] static extern void _R13GoogleEntrar(string iphone, string web);
        [DllImport("__Internal")] static extern void _R13GoogleSalir();
        [DllImport("__Internal")] static extern void _R13AppleEntrar();
        static void PedirGoogle() { Buzon.Crear(); _R13GoogleEntrar(ClienteIphone, ClienteWeb); }
        static void PedirApple() { Buzon.Crear(); _R13AppleEntrar(); }
#endif

        /// <summary>El .mm contesta con UnitySendMessage("R13Entrada", "Llego", "estado|token|correo|error").</summary>
        public sealed class Buzon : MonoBehaviour
        {
            static Buzon uno;
            public static void Crear()
            {
                if (uno) return;
                var g = new GameObject("R13Entrada") { hideFlags = HideFlags.HideInHierarchy };
                DontDestroyOnLoad(g);
                uno = g.AddComponent<Buzon>();
            }

            [Preserve]
            public void Llego(string todo)
            {
                string[] p = (todo ?? "").Split(new[] { '|' }, 4);
                string En(int i) => p.Length > i && p[i].Length > 0 ? p[i] : null;
                if (p[0] == "bien" && En(1) != null) Acabar(new Respuesta { Bien = true, Token = En(1), Correo = En(2) });
                else if (p[0] == "cancelada") Acabar(new Respuesta { Cancelada = true });
                else Acabar(Fallo(En(3) ?? "error"));
            }
        }

        // ---- Android ----

#if UNITY_ANDROID && !UNITY_EDITOR
        const string TipoGoogle = "com.google.android.libraries.identity.googleid.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL";

        static void PedirGoogle()
        {
            using var unity = new AndroidJavaClass("com.unity3d.player.UnityPlayer");
            var actividad = unity.GetStatic<AndroidJavaObject>("currentActivity");
            using var b = new AndroidJavaObject("com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption$Builder", ClienteWeb);
            var opcion = b.Call<AndroidJavaObject>("build");
            using var pb = new AndroidJavaObject("androidx.credentials.GetCredentialRequest$Builder");
            pb.Call<AndroidJavaObject>("addCredentialOption", opcion);
            var pedido = pb.Call<AndroidJavaObject>("build");
            using var clase = new AndroidJavaClass("androidx.credentials.CredentialManager");
            var manager = clase.CallStatic<AndroidJavaObject>("create", actividad);
            manager.Call("getCredentialAsync", actividad, pedido, new AndroidJavaObject("android.os.CancellationSignal"), new Directo(), new Respuestas());
        }
        static void PedirApple() => Acabar(Fallo("Apple solo está en el iPhone"));

        sealed class Directo : AndroidJavaProxy
        {
            public Directo() : base("java.util.concurrent.Executor") { }
            [Preserve] public void execute(AndroidJavaObject que) => que?.Call("run");
        }

        sealed class Respuestas : AndroidJavaProxy
        {
            public Respuestas() : base("androidx.credentials.CredentialManagerCallback") { }

            [Preserve]
            public void onResult(AndroidJavaObject r)
            {
                try
                {
                    var c = r.Call<AndroidJavaObject>("getCredential");
                    string tipo = c.Call<string>("getType");
                    if (tipo != TipoGoogle) { Acabar(Fallo("credencial inesperada: " + tipo)); return; }
                    using var clase = new AndroidJavaClass("com.google.android.libraries.identity.googleid.GoogleIdTokenCredential");
                    var g = clase.CallStatic<AndroidJavaObject>("createFrom", c.Call<AndroidJavaObject>("getData"));
                    Acabar(new Respuesta { Bien = true, Token = g.Call<string>("getIdToken"), Correo = g.Call<string>("getId") });
                }
                catch (Exception e) { Acabar(Fallo(e.Message)); }
            }

            [Preserve]
            public void onError(AndroidJavaObject e)
            {
                string tipo = "", texto = "";
                try { tipo = e.Call<string>("getType") ?? ""; } catch { }
                try { texto = e.Call<string>("getMessage") ?? ""; } catch { }
                if (tipo.Contains("CANCELED") || tipo.Contains("CANCELLED") || tipo.Contains("INTERRUPTED")) Acabar(new Respuesta { Cancelada = true });
                else if (tipo.Contains("NO_CREDENTIAL")) Acabar(new Respuesta { SinCuentas = true, Error = texto });
                else Acabar(Fallo(tipo + " " + texto));
            }
        }
#endif

#if !(UNITY_IOS || UNITY_ANDROID) || UNITY_EDITOR
        static void PedirGoogle() => Acabar(Fallo("no disponible"));
        static void PedirApple() => Acabar(Fallo("no disponible"));
#endif
    }
}
