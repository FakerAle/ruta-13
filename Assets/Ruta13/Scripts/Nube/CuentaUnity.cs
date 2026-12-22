using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Threading;
using System.Threading.Tasks;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using Unity.Services.Authentication;
using Unity.Services.Authentication.PlayerAccounts;
using Unity.Services.CloudSave;
using Unity.Services.CloudSave.Models;
using Unity.Services.Core;
using UnityEngine;

namespace Ruta13.Nube
{
    /// <summary>
    /// La cuenta de verdad: Google o Apple en la hoja del propio teléfono (<see cref="EntradaDirecta"/>) y Cloud Save para la
    /// copia de la partida. La página de Unity (Player Accounts), que era la entrada de la 1.0.0, solo queda para el editor. Quien juega como invitado no entra a ningún servicio: no se crea nada a su nombre.
    /// Todo contesta en el hilo principal.
    /// </summary>
    public sealed class CuentaUnity : ICuenta
    {
        /// <summary>Clave de la copia en Cloud Save (datos del jugador, solo él la lee y la escribe).</summary>
        const string Clave = "partida";

        readonly ArchivoAtomico archivo;
        string jugador; // el PlayerId con que se entró: si la sesión guardada abre otro, no es esta cuenta
        string vista, candado; // la última copia que se vio en la nube y su candado (write lock)
        Task<bool> iniciando, asegurando;
        TaskCompletionSource<string> esperando;
        bool volvio;
        int turnoDeFoco;

        /// <param name="ruta">Archivo donde se recuerda si hay cuenta (cuenta.json).</param>
        public CuentaUnity(string ruta)
        {
            archivo = new ArchivoAtomico(ruta, 1);
            Dictionary<string, object> o = archivo.Abrir(out _);
            if (o == null) return;
            Vinculada = Json.Booleano(o, "vinculada", false);
            Proveedor = Json.Texto(o, "proveedor", null) == "apple" ? Proveedor.Apple : Proveedor.Google;
            correo = Json.Texto(o, "correo", null);
            jugador = Json.Texto(o, "jugador", null);
            Huerfano = Json.Texto(o, "huerfano", null);
            directa = Json.Booleano(o, "directa", false); // la 1.0.0 no lo escribía: entraba por la página
        }

        string correo;
        bool directa;
        public bool FaltaDirecta => Vinculada && !directa && (EntradaDirecta.Disponible(Proveedor.Google) || EntradaDirecta.Disponible(Proveedor.Apple));

        /// <summary>La página de la 1.0.0 ya no se abre para ese proveedor: sin sumar la entrada directa no habría cómo volver.</summary>
        public bool SinRegreso => Vinculada && !directa && EntradaDirecta.Disponible(Proveedor);
        public string Huerfano { get; private set; }
        public string Jugador => Vinculada ? jugador : null;

        public bool Vinculada { get; private set; }
        public Proveedor Proveedor { get; private set; }
        public string Nombre => !Vinculada ? null : !string.IsNullOrEmpty(correo) ? correo : Proveedor == Proveedor.Apple ? "Apple" : "Google";
        /// <summary>Apple solo se ofrece en el iPhone, como hasta ahora (la página de Unity igual lo trae en todos lados).</summary>
        public bool ConApple = true;
        /// <summary>Con la cuenta ya puesta solo se puede sumar una entrada directa: la página abriría otro jugador.</summary>
        public bool Ofrece(Proveedor p) => (p != Proveedor.Apple || ConApple) && (!Vinculada || EntradaDirecta.Disponible(p));
        /// <summary>Lo que hay que hacer antes de borrar el jugador: el ranking vacía sus filas (Unity no las quita al borrarlo).</summary>
        internal Func<Task> AntesDeBorrar;
        /// <summary>Lo último que falló, para el registro de pruebas.</summary>
        public static string UltimoFallo { get; private set; }

        // Una operación a la vez contra los servicios. Sin esto, una subida que empezó con una cuenta podía terminar escribiendo en
        // la siguiente: entre bajar y subir hay varios segundos, y en medio cabe salir y entrar con otro correo.
        readonly SemaphoreSlim turno = new SemaphoreSlim(1, 1);

        internal async Task<T> EnTurno<T>(Func<Task<T>> hacer)
        {
            await turno.WaitAsync();
            try { return await hacer(); }
            finally { turno.Release(); }
        }

        /// <summary>Entró, pero falta decidir qué viaje se queda: si el juego se cierra ahora, mañana no hay cuenta.</summary>
        bool porConfirmar;

        public void Confirmar()
        {
            porConfirmar = false;
            Huerfano = null;
            Guardar();
        }

        void Guardar() => archivo.Guardar(new Dictionary<string, object>
        {
            ["huerfano"] = Huerfano, ["vinculada"] = Vinculada && !porConfirmar, ["proveedor"] = Proveedor == Proveedor.Apple ? "apple" : "google", ["correo"] = correo, ["jugador"] = jugador, ["directa"] = directa
        }, false);

        // ---- Arranque de los servicios ----

        /// <summary>Una sola vez: los servicios de Unity y los avisos de la página de entrada.</summary>
        Task<bool> Iniciar()
        {
            if (iniciando == null || iniciando.IsCompleted && !iniciando.Result) iniciando = IniciarAhora();
            return iniciando;
        }

        async Task<bool> IniciarAhora()
        {
            try
            {
                await Task.Yield(); // Leaderboards se registra antes de la escena, sin orden fijo: que alcance
                if (UnityServices.State != ServicesInitializationState.Initialized) await UnityServices.InitializeAsync();
                var pas = PlayerAccountService.Instance;
                pas.SignedIn += () => esperando?.TrySetResult(pas.AccessToken);
                pas.SignInFailed += e => esperando?.TrySetException(e);
                Vigia.Crear(this);
                return true;
            }
            catch (Exception e)
            {
                Anotar("iniciar", e);
                return false;
            }
        }

        /// <summary>
        /// Deja la sesión abierta con la cuenta vinculada (la guardada en el teléfono, sin pedir nada). Falso sin red, o si la
        /// sesión ya no sirve: entonces se olvida la cuenta y el juego sigue como invitado, con la partida intacta.
        /// </summary>
        internal Task<bool> Asegurar()
        {
            if (asegurando == null || asegurando.IsCompleted) asegurando = AsegurarAhora();
            return asegurando;
        }

        async Task<bool> AsegurarAhora()
        {
            if (!Vinculada || !await Iniciar()) return false;
            var auth = AuthenticationService.Instance;
            if (auth.IsSignedIn && jugador == null) { jugador = auth.PlayerId; Guardar(); }
            if (auth.IsSignedIn) return auth.PlayerId == jugador || Perdida("otro jugador");
            if (!auth.SessionTokenExists) return Perdida("sin sesión");
            try
            {
                await auth.SignInAnonymouslyAsync(); // con la sesión guardada abre al mismo jugador, aunque entrara con Google o Apple
            }
            catch (AuthenticationException e) when (e.ErrorCode == AuthenticationErrorCodes.InvalidSessionToken || e.ErrorCode == AuthenticationErrorCodes.ClientNoActiveSession)
            {
                return Perdida("sesión vencida");
            }
            catch (Exception e)
            {
                Anotar("sesión", e);
                return false;
            }
            if (jugador != null && auth.PlayerId != jugador) return Perdida("otro jugador");
            if (jugador == null) { jugador = auth.PlayerId; Guardar(); }
            return true;
        }

        bool Perdida(string por)
        {
            UltimoFallo = "cuenta olvidada: " + por;
            if (SinRegreso) Huerfano = jugador; // era de la página de la 1.0.0: a ese jugador ya no se puede volver
            try { if (AuthenticationService.Instance.IsSignedIn) AuthenticationService.Instance.SignOut(true); } catch { }
            Vinculada = porConfirmar = false;
            jugador = null;
            vista = candado = null;
            Guardar();
            return false;
        }

        // ---- Entrar ----

        public async void Entrar(Proveedor p, Action<ResultadoEntrada> listo)
        {
            ResultadoEntrada r;
            try
            {
                r = await EnTurno(() => EntrarAhora(p));
            }
            catch (Exception e)
            {
                Anotar("entrar", e);
                r = EsRed(e) ? ResultadoEntrada.SinConexion : ResultadoEntrada.Error;
            }
            listo(r);
        }

        async Task<ResultadoEntrada> EntrarAhora(Proveedor p)
        {
            if (Application.internetReachability == NetworkReachability.NotReachable) return ResultadoEntrada.SinConexion;
            if (!await Iniciar()) return ResultadoEntrada.SinConexion;
#if UNITY_EDITOR
            if (PerfilDePrueba != null) return await EntrarDePrueba(p);
#endif
            if (EntradaDirecta.Disponible(p)) return await EntrarDirecto(p);
            if (Vinculada) return ResultadoEntrada.Error; // la página abriría otro jugador por debajo del viaje de este
            string token = await PedirToken();
            if (string.IsNullOrEmpty(token)) return ResultadoEntrada.Cancelada;
            Soltar();
            await AuthenticationService.Instance.SignInWithUnityAsync(token); // si esa cuenta ya jugó Ruta 13 vuelve a su jugador; si no, se crea
            string de = PlayerAccountService.Instance.IdTokenClaims?.Email;
            if (PlayerAccountService.Instance.IdTokenClaims?.IsPrivateEmail == true) de = null; // el correo de reenvío de Apple no le dice nada a nadie
            Entro(p, de, false);
            return ResultadoEntrada.Listo;
        }

        /// <summary>Un invitado no tiene nada en los servicios: si quedó una sesión a medias, se olvida.</summary>
        static void Soltar()
        {
            var auth = AuthenticationService.Instance;
            if (auth.IsSignedIn) auth.SignOut(true);
            else if (auth.SessionTokenExists) auth.ClearSessionToken();
        }

        /// <summary>Hay sesión. No se guarda: eso lo hace <see cref="Confirmar"/> cuando ya se sabe qué viaje se queda.</summary>
        void Entro(Proveedor p, string de, bool conDirecta)
        {
            Proveedor = p;
            correo = de;
            jugador = AuthenticationService.Instance.PlayerId;
            vista = candado = null;
            directa = conDirecta;
            Vinculada = porConfirmar = true;
        }

        async Task<ResultadoEntrada> EntrarDirecto(Proveedor p)
        {
            bool suma = Vinculada;
            if (suma && !await Asegurar() && Vinculada) return ResultadoEntrada.SinConexion;
            suma = Vinculada; // si la sesión se perdió, ya no hay a quién sumarle
            EntradaDirecta.Respuesta r = await EntradaDirecta.Pedir(p);
            if (r.Cancelada) return ResultadoEntrada.Cancelada;
            if (r.SinCuentas) return ResultadoEntrada.SinCuentas;
            if (!r.Bien) { UltimoFallo = "entrada directa: " + r.Error; return ResultadoEntrada.Error; }
            var auth = AuthenticationService.Instance;
            string de = r.Correo != null && r.Correo.EndsWith("@privaterelay.appleid.com", StringComparison.OrdinalIgnoreCase) ? null : r.Correo; // el de reenvío no le dice nada a nadie
            if (suma)
            {
                // Venía de la página de la 1.0.0: la entrada nueva se le suma al mismo jugador y no se mueve nada. Nunca se cambia de
                // jugador por debajo: para usar otra cuenta se cierra antes la sesión de esta.
                try
                {
                    if (p == Proveedor.Google) await auth.LinkWithGoogleAsync(r.Token);
                    else await auth.LinkWithAppleAsync(r.Token);
                }
                catch (AuthenticationException e) when (e.ErrorCode == AuthenticationErrorCodes.AccountAlreadyLinked)
                {
                    EntradaDirecta.Salir();
                    return ResultadoEntrada.DeOtroJugador;
                }
                catch (AuthenticationException e) when (e.ErrorCode == AuthenticationErrorCodes.AccountLinkLimitExceeded)
                {
                    directa = true; // ya tenía una entrada directa de ese proveedor, con otro correo: por esa puede volver
                    Guardar();
                    EntradaDirecta.Salir();
                    return ResultadoEntrada.DeOtroJugador;
                }
                Proveedor = p;
                correo = de;
                directa = true;
                Guardar();
                return ResultadoEntrada.Listo;
            }
            Soltar();
            if (p == Proveedor.Google) await auth.SignInWithGoogleAsync(r.Token);
            else await auth.SignInWithAppleAsync(r.Token);
            Entro(p, de, true);
            return ResultadoEntrada.Listo;
        }

#if UNITY_EDITOR
        /// <summary>
        /// Solo en el editor, para probar las cuentas contra los servicios de verdad sin la hoja de Google: cada nombre es un
        /// jugador distinto (un perfil de Unity Authentication) y volver a usarlo entra al mismo, como un correo.
        /// </summary>
        public static string PerfilDePrueba;

        async Task<ResultadoEntrada> EntrarDePrueba(Proveedor p)
        {
            var auth = AuthenticationService.Instance;
            if (auth.IsSignedIn) auth.SignOut(false);
            auth.SwitchProfile(PerfilDePrueba);
            await auth.SignInAnonymouslyAsync();
            Entro(p, PerfilDePrueba, true);
            return ResultadoEntrada.Listo;
        }
#endif

        /// <summary>Abre la página segura de Unity y espera a que vuelva. Null si la persona la cerró sin entrar.</summary>
        async Task<string> PedirToken()
        {
            var pas = PlayerAccountService.Instance;
            if (pas.IsSignedIn && !string.IsNullOrEmpty(pas.AccessToken))
            {
                try { await pas.RefreshTokenAsync(); return pas.AccessToken; }
                catch { pas.SignOut(); }
            }
            esperando = new TaskCompletionSource<string>();
            volvio = false;
            if (!PaginaAndroid.Abrir()) await pas.StartSignInAsync(); // la tarea acaba cuando se abre la página, no cuando se entra
            VigilarAbandono(esperando);
            try { return await esperando.Task; }
            finally { esperando = null; }
        }

        // Cerrar la página sin entrar no avisa de nada. En el iPhone el paquete vuelve solo a «SignedOut»; en Android, al volver al
        // juego se espera un momento por si la página trae la respuesta, y si no, se da por cancelada.
        async void VigilarAbandono(TaskCompletionSource<string> mia)
        {
            while (!mia.Task.IsCompleted)
            {
                await Task.Delay(500);
                if (!mia.Task.IsCompleted && Estado() == "SignedOut") mia.TrySetResult(null);
            }
        }

        internal void AlFoco(bool foco)
        {
            if (!foco || esperando == null || Application.platform != RuntimePlatform.Android) return;
            EsperarRespuesta(++turnoDeFoco, esperando);
        }

        internal void AlEnlace(string url)
        {
            if (esperando != null && url != null && url.StartsWith("unitydl:", StringComparison.OrdinalIgnoreCase)) volvio = true;
        }

        async void EsperarRespuesta(int turno, TaskCompletionSource<string> mia)
        {
            await Task.Delay(4000);
            if (volvio) await Task.Delay(26000); // la respuesta llegó y se está canjeando: darle tiempo
            if (turno == turnoDeFoco) mia.TrySetResult(null);
        }

        static string Estado()
        {
            try
            {
                object s = PlayerAccountService.Instance;
                return s.GetType().GetProperty("SignInState", BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)?.GetValue(s)?.ToString();
            }
            catch { return null; }
        }

        // ---- La copia en la nube ----

        public async void Bajar(Action<bool, string> listo)
        {
            (bool bien, string copia) = await EnTurno(async () =>
            {
                if (!await Asegurar()) return (false, null);
                try
                {
                    (string hay, string suCandado) = await Leer();
                    candado = suCandado;
                    vista = hay;
                    return (true, hay);
                }
                catch (Exception e)
                {
                    Anotar("bajar", e);
                    return (false, (string)null);
                }
            });
            listo(bien, copia);
        }

        async Task<(string copia, string candado)> Leer()
        {
            Dictionary<string, Item> d = await CloudSaveService.Instance.Data.Player.LoadAsync(new HashSet<string> { Clave });
            return d.TryGetValue(Clave, out Item it) && it?.Value != null ? (it.Value.GetAs<string>(), it.WriteLock) : (null, null);
        }

        public async void Subir(string copia, string vistaEsperada, Action<ResultadoDeSubida> listo)
        {
            string para = Jugador; // de quién es la copia: si al llegarle el turno ya hay otra cuenta, no se escribe
            ResultadoDeSubida r = await EnTurno(async () =>
            {
                if (para == null || !await Asegurar() || Jugador != para) return ResultadoDeSubida.SinConexion;
                try
                {
                    return await SubirAhora(copia, vistaEsperada);
                }
                catch (CloudSaveConflictException) { return ResultadoDeSubida.Cambio; } // otro teléfono escribió entre medio
                catch (CloudSaveException e) when (e.Reason == CloudSaveExceptionReason.Conflict) { return ResultadoDeSubida.Cambio; }
                catch (Exception e)
                {
                    Anotar("subir", e);
                    return ResultadoDeSubida.SinConexion;
                }
            });
            listo(r);
        }

        async Task<ResultadoDeSubida> SubirAhora(string copia, string vistaEsperada)
        {
            string conCandado;
            if (vistaEsperada != null && vistaEsperada == vista && candado != null) conCandado = candado;
            else
            {
                // Sin candado conocido se vuelve a mirar justo antes: solo se escribe si sigue siendo lo que se vio
                (string ahora, string suCandado) = await Leer();
                if ((ahora ?? "") != (vistaEsperada ?? "")) return ResultadoDeSubida.Cambio;
                conCandado = suCandado;
            }
            Dictionary<string, string> r = await CloudSaveService.Instance.Data.Player.SaveAsync(new Dictionary<string, SaveItem> { [Clave] = new SaveItem(copia, conCandado) });
            vista = copia;
            candado = r != null && r.TryGetValue(Clave, out string nuevo) ? nuevo : null;
            return ResultadoDeSubida.Subida;
        }

        // ---- Salir y borrar ----

        public void Salir()
        {
            try
            {
                if (UnityServices.State == ServicesInitializationState.Initialized)
                {
                    PlayerAccountService.Instance.SignOut();
                    EntradaDirecta.Salir();
#if UNITY_EDITOR
                    if (PerfilDePrueba != null) AuthenticationService.Instance.SignOut(false); // al volver a elegirlo tiene que ser el mismo jugador
                    else
#endif
                    Soltar();
                }
            }
            catch (Exception e) { Anotar("salir", e); }
            Vinculada = porConfirmar = false;
            jugador = correo = null;
            vista = candado = null;
            directa = false;
            Guardar();
        }

        /// <summary>Vacía sus filas del ranking, borra la copia de la nube y el jugador entero en Unity. Sin red no borra nada.</summary>
        public async void Eliminar(Action<bool> listo)
        {
            bool bien = await EnTurno(async () =>
            {
                if (!await Asegurar()) return false;
                try
                {
                    if (AntesDeBorrar != null) await AntesDeBorrar();
                    await CloudSaveService.Instance.Data.Player.DeleteAllAsync();
                    await AuthenticationService.Instance.DeleteAccountAsync();
                    return true;
                }
                catch (Exception e)
                {
                    Anotar("eliminar", e);
                    return false;
                }
            });
            if (bien) Salir();
            listo(bien);
        }

        // ---- Ayudas ----

        internal static bool EsRed(Exception e) =>
            e is RequestFailedException r && (r.ErrorCode == CommonErrorCodes.TransportError || r.ErrorCode == CommonErrorCodes.Timeout || r.ErrorCode == CommonErrorCodes.ServiceUnavailable)
            || Application.internetReachability == NetworkReachability.NotReachable;

        internal static void Anotar(string donde, Exception e)
        {
            UltimoFallo = donde + ": " + (e is RequestFailedException r ? r.ErrorCode + " " : "") + e.Message;
            Debug.Log("[Nube] " + UltimoFallo); // Log y no LogWarning: sin red es lo normal, no un fallo del juego
        }

        /// <summary>Escucha cuándo vuelve el juego al frente y los enlaces de vuelta de la página.</summary>
        sealed class Vigia : MonoBehaviour
        {
            CuentaUnity cuenta;

            internal static void Crear(CuentaUnity c)
            {
                var g = new GameObject("Nube") { hideFlags = HideFlags.HideInHierarchy };
                DontDestroyOnLoad(g);
                g.AddComponent<Vigia>().cuenta = c;
                Application.deepLinkActivated += c.AlEnlace;
            }

            void OnApplicationFocus(bool foco) => cuenta?.AlFoco(foco);
        }
    }

    /// <summary>
    /// Solo Android. Player Accounts abre su página con Application.OpenURL (una pestaña completa de Chrome), y cuando Google ya
    /// recuerda la cuenta, el salto automático de vuelta al juego (unitydl://) lo bloquea Chrome y la persona se queda en «ya
    /// puedes cerrar esta ventana». En una Custom Tab sí pasa (probado en Pixel Blox con Chrome 157). El paquete no tiene esa
    /// opción: se repiten por reflexión sus pasos (intento nuevo, «SigningIn», enlace con PKCE) y se abre el enlace aquí. Si
    /// el paquete cambió y falta algo, devuelve falso y se usa su método de siempre.
    /// </summary>
    static class PaginaAndroid
    {
        public static bool Abrir()
        {
#if UNITY_ANDROID && !UNITY_EDITOR
            try
            {
                object svc = PlayerAccountService.Instance;
                Type t = svc.GetType();
                const BindingFlags f = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                FieldInfo intento = t.GetField("m_SignInAttempt", f);
                PropertyInfo estado = t.GetProperty("SignInState", f);
                MethodInfo enlace = t.GetMethod("BuildAuthorizationRequestUrl", f, null, new[] { typeof(bool) }, null);
                if (intento == null || intento.FieldType != typeof(int) || estado == null || !estado.PropertyType.IsEnum || !estado.CanWrite
                    || enlace == null || enlace.ReturnType != typeof(string)) return false;
                intento.SetValue(svc, (int)intento.GetValue(svc) + 1);
                estado.SetValue(svc, Enum.Parse(estado.PropertyType, "SigningIn"));
                string url = enlace.Invoke(svc, new object[] { false }) as string;
                if (string.IsNullOrEmpty(url)) return false;
                Pestana(url);
                return true;
            }
            catch (Exception e)
            {
                Debug.Log("[Nube] sin Custom Tab: " + e.Message);
                return false;
            }
#else
            return false;
#endif
        }

#if UNITY_ANDROID && !UNITY_EDITOR
        static void Pestana(string url)
        {
            using var jugador = new AndroidJavaClass("com.unity3d.player.UnityPlayer");
            using var actividad = jugador.GetStatic<AndroidJavaObject>("currentActivity");
            using var uris = new AndroidJavaClass("android.net.Uri");
            using var uri = uris.CallStatic<AndroidJavaObject>("parse", url);
            using var intent = new AndroidJavaObject("android.content.Intent", "android.intent.action.VIEW", uri);
            using var extras = new AndroidJavaObject("android.os.Bundle");
            // La clave EXTRA_SESSION con un binder nulo (lo que manda androidx sin sesión) es lo que la abre como Custom Tab
            IntPtr cls = AndroidJNI.FindClass("android/os/Bundle");
            IntPtr clave = AndroidJNI.NewStringUTF("android.support.customtabs.extra.SESSION");
            try
            {
                IntPtr m = AndroidJNI.GetMethodID(cls, "putBinder", "(Ljava/lang/String;Landroid/os/IBinder;)V");
                var a = new jvalue[2];
                a[0].l = clave;
                a[1].l = IntPtr.Zero;
                AndroidJNI.CallVoidMethod(extras.GetRawObject(), m, a);
            }
            finally
            {
                AndroidJNI.DeleteLocalRef(clave);
                AndroidJNI.DeleteLocalRef(cls);
            }
            using var mismo = intent.Call<AndroidJavaObject>("putExtras", extras);
            actividad.Call("startActivity", intent);
        }
#endif
    }
}
