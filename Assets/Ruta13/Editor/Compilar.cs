using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ruta13.Editor
{
    /// Compilaciones. Ninguna publica nada: solo dejan la app fuera del proyecto. Las de prueba llevan R13_PRUEBA;
    /// las de tienda (IosTienda, AabTienda) no, y el AAB va firmado con la llave de subida que da Herramientas/2_Compilar_AAB_GooglePlay.command.
    public static class Compilar
    {
        static string Salida(string n) => Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.UserProfile), "UnityBuilds", n);

        /// Los sombreadores que se buscan por nombre tienen que viajar en la app.
        public static void Sombreadores()
        {
            var o = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset")[0]); var l = o.FindProperty("m_AlwaysIncludedShaders");
            foreach (var g in AssetDatabase.FindAssets("t:Shader", new[] { "Assets/Ruta13/Shaders" }))
            {
                var s = AssetDatabase.LoadAssetAtPath<Shader>(AssetDatabase.GUIDToAssetPath(g)); bool esta = false; for (int i = 0; i < l.arraySize; i++) if (l.GetArrayElementAtIndex(i).objectReferenceValue == s) esta = true;
                if (!esta) { l.InsertArrayElementAtIndex(l.arraySize); l.GetArrayElementAtIndex(l.arraySize - 1).objectReferenceValue = s; }
            }
            o.ApplyModifiedProperties(); AssetDatabase.SaveAssets();
        }

        /// El telefono crea la pantalla con las muestras del nivel de calidad. Si no coinciden con las de URP, el primer cuadro da un error.
        static void Muestras()
        {
            var o = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset")[0]); var l = o.FindProperty("m_QualitySettings"); for (int i = 0; i < l.arraySize; i++) l.GetArrayElementAtIndex(i).FindPropertyRelative("antiAliasing").intValue = 4; o.ApplyModifiedProperties();
        }

        static void Comunes()
        {
            PrepararProyecto.Jugador(); Sombreadores(); Muestras(); PlayerSettings.bundleVersion = "1.1.0"; PlayerSettings.iOS.buildNumber = "7"; PlayerSettings.Android.bundleVersionCode = 7; PlayerSettings.SetArchitecture(NamedBuildTarget.iOS, 1); PlayerSettings.stripEngineCode = true; PlayerSettings.SetManagedStrippingLevel(NamedBuildTarget.iOS, ManagedStrippingLevel.Low); PlayerSettings.iOS.requiresFullScreen = true; PlayerSettings.iOS.appleEnableAutomaticSigning = false;
            var icono = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Ruta13/Art/Marca/Icono_App_1024.png"); if (icono) PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { icono }, IconKind.Any);
#if UNITY_ANDROID
            // Icono por capas: sin el, Android mete el cuadrado pequeno dentro de un circulo blanco. Todo va en el fondo; el frente es transparente.
            Texture2D M(string n) => AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Ruta13/Art/Marca/" + n + ".png"); var capas = new[] { M("Icono_Android_Fondo"), M("Icono_Android_Frente") };
            foreach (var tipo in new[] { UnityEditor.Android.AndroidPlatformIconKind.Adaptive, UnityEditor.Android.AndroidPlatformIconKind.Round, UnityEditor.Android.AndroidPlatformIconKind.Legacy })
            { var l = PlayerSettings.GetPlatformIcons(NamedBuildTarget.Android, tipo); foreach (var x in l) if (tipo == UnityEditor.Android.AndroidPlatformIconKind.Adaptive) x.SetTextures(capas); else x.SetTexture(icono); PlayerSettings.SetPlatformIcons(NamedBuildTarget.Android, tipo, l); }
#endif
        }

        [MenuItem("Ruta 13/Compilar/iOS para el simulador")]
        public static string Simulador()
        {
            Comunes(); PlayerSettings.iOS.sdkVersion = iOSSdkVersion.SimulatorSDK; PlayerSettings.iOS.simulatorSdkArchitecture = AppleMobileArchitectureSimulator.ARM64;
            try { return Hacer(BuildTarget.iOS, BuildTargetGroup.iOS, Salida("ruta13-sim"), BuildOptions.None); } finally { PlayerSettings.iOS.sdkVersion = iOSSdkVersion.DeviceSDK; AssetDatabase.SaveAssets(); }
        }

        [MenuItem("Ruta 13/Compilar/Android de prueba (APK)")]
        public static string Apk()
        {
            Comunes(); EditorUserBuildSettings.buildAppBundle = false; PlayerSettings.Android.useCustomKeystore = false; return Hacer(BuildTarget.Android, BuildTargetGroup.Android, Salida("ruta13.apk"), BuildOptions.None);
        }

        [MenuItem("Ruta 13/Compilar/iOS para la App Store (Xcode)")]
        public static string IosTienda()
        {
            Comunes(); PlayerSettings.iOS.sdkVersion = iOSSdkVersion.DeviceSDK; var r = Hacer(BuildTarget.iOS, BuildTargetGroup.iOS, Salida("ruta13-ios-tienda"), BuildOptions.None, false); AssetDatabase.SaveAssets(); return r;
        }

        /// AAB firmado para Google Play. La llave y su contraseña llegan por el entorno (R13_KEYSTORE, R13_KEY_ALIAS, R13_KEYSTORE_PASS,
        /// R13_KEY_PASS) y no se guardan: se borran del proceso al leerlas y de ProjectSettings al terminar. Sin contraseña no compila.
        public static string AabTienda()
        {
            string ks = System.Environment.GetEnvironmentVariable("R13_KEYSTORE_PASS"), kp = System.Environment.GetEnvironmentVariable("R13_KEY_PASS");
            System.Environment.SetEnvironmentVariable("R13_KEYSTORE_PASS", null); System.Environment.SetEnvironmentVariable("R13_KEY_PASS", null); // si Gradle falla, Unity vuelca el entorno al registro
            string llave = System.Environment.GetEnvironmentVariable("R13_KEYSTORE"), alias = System.Environment.GetEnvironmentVariable("R13_KEY_ALIAS");
            if (string.IsNullOrEmpty(ks) || string.IsNullOrEmpty(llave) || string.IsNullOrEmpty(alias)) { Debug.LogError("[Ruta 13] Failed: el AAB necesita la llave de subida y su contrasena"); return "Failed: sin llave"; }
            Comunes(); EditorUserBuildSettings.buildAppBundle = true; PlayerSettings.Android.splitApplicationBinary = true; // el arte va en un paquete aparte que se instala con el juego: el tope de 200 MB de Google es para la parte principal
            PlayerSettings.Android.useCustomKeystore = true; PlayerSettings.Android.keystoreName = llave; PlayerSettings.Android.keyaliasName = alias; PlayerSettings.Android.keystorePass = ks; PlayerSettings.Android.keyaliasPass = string.IsNullOrEmpty(kp) ? ks : kp;
            try { return Hacer(BuildTarget.Android, BuildTargetGroup.Android, Salida("ruta13.aab"), BuildOptions.None, false); }
            finally { PlayerSettings.Android.splitApplicationBinary = false; PlayerSettings.Android.useCustomKeystore = false; PlayerSettings.Android.keystoreName = ""; PlayerSettings.Android.keyaliasName = ""; PlayerSettings.Android.keystorePass = ""; PlayerSettings.Android.keyaliasPass = ""; EditorUserBuildSettings.buildAppBundle = false; AssetDatabase.SaveAssets(); }
        }

        // Para la copia sin pantalla (-batchmode -executeMethod): termina con error si algo falla.
        public static void SimuladorLote() => Lote(Simulador()); public static void ApkLote() => Lote(Apk());
        public static void IosTiendaLote() => Lote(IosTienda()); public static void AabTiendaLote() => Lote(AabTienda());
        static void Lote(string r) { if (!r.StartsWith("Succeeded")) EditorApplication.Exit(1); }

        static string Hacer(BuildTarget t, BuildTargetGroup g, string donde, BuildOptions o, bool prueba = true)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(donde)); var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { PrepararProyecto.Escena }, locationPathName = donde, target = t, targetGroup = g, options = o, extraScriptingDefines = prueba ? new[] { "R13_PRUEBA" } : new string[0] }); var s = r.summary;
            string fin = $"{s.result}: {s.totalErrors} errores, {s.totalWarnings} avisos, {s.totalTime:mm\\:ss}, {donde}"; Debug.Log("[Ruta 13] " + fin); return fin;
        }
    }
}
