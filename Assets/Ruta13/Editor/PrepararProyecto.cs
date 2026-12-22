using System.Collections.Generic;
using System.IO;
using TMPro;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.TextCore.LowLevel;

namespace Ruta13.Editor
{
    /// Ruta 13 > Preparar proyecto: canal de render, fuentes, ajustes moviles y escena. Se puede repetir.
    public static class PrepararProyecto
    {
        const string Raiz = "Assets/Ruta13";
        public const string Escena = Raiz + "/Scenes/Ruta13.unity";

        [MenuItem("Ruta 13/Preparar proyecto")]
        public static void Todo()
        {
            Canal();
            Fuentes();
            Jugador();
            MontarEscena();
            AssetDatabase.SaveAssets();
            Debug.Log("[Ruta 13] Proyecto preparado.");
        }

        [MenuItem("Ruta 13/Pasos/Canal de render")]
        public static void Canal()
        {
            Directory.CreateDirectory(Raiz + "/Settings");
            string rr = Raiz + "/Settings/Ruta13_Renderer.asset", ra = Raiz + "/Settings/Ruta13_URP.asset";
            var datos = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(rr);
            if (datos == null)
            {
                datos = ScriptableObject.CreateInstance<UniversalRendererData>();
                AssetDatabase.CreateAsset(datos, rr);
                var pp = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
                datos.postProcessData = pp;
                ResourceReloader.ReloadAllNullIn(datos, UniversalRenderPipelineAsset.packagePath);
            }
            datos.renderingMode = RenderingMode.Forward;
            EditorUtility.SetDirty(datos);
            var urp = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(ra);
            if (urp == null)
            {
                urp = UniversalRenderPipelineAsset.Create(datos);
                AssetDatabase.CreateAsset(urp, ra);
            }
            urp.msaaSampleCount = 4;
            urp.supportsHDR = true;
            urp.renderScale = 1f;
            urp.supportsCameraDepthTexture = false;
            urp.supportsCameraOpaqueTexture = false;
            urp.shadowDistance = 0;
            urp.useSRPBatcher = true;
            urp.colorGradingMode = ColorGradingMode.LowDynamicRange;
            var so = new SerializedObject(urp);
            void Pon(string n, int v) { var p = so.FindProperty(n); if (p == null) Debug.LogWarning("URP sin " + n); else if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = v != 0; else p.intValue = v; }
            Pon("m_MainLightRenderingMode", 1);
            Pon("m_MainLightShadowsSupported", 0);
            Pon("m_AdditionalLightsRenderingMode", 1);
            Pon("m_AdditionalLightsPerObjectLimit", 8);
            Pon("m_AdditionalLightShadowsSupported", 0);
            so.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(urp);
            GraphicsSettings.defaultRenderPipeline = urp;
            int actual = QualitySettings.GetQualityLevel();
            for (int i = 0; i < QualitySettings.names.Length; i++) { QualitySettings.SetQualityLevel(i, false); QualitySettings.renderPipeline = urp; QualitySettings.anisotropicFiltering = AnisotropicFiltering.Enable; }
            QualitySettings.SetQualityLevel(actual, false);
        }

        // Nunito (SIL OFL 1.1, licencia en Fonts/OFL.txt).
        const string Letras = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~¡¿ÁÉÍÓÚÜÑÂÊÔÃÕÀÇáéíóúüñâêôãõàç·×÷±–—−…«»“”‘’°‹›";

        [MenuItem("Ruta 13/Pasos/Fuentes")]
        public static void Fuentes()
        {
            TMP_FontAsset principal = null;
            foreach (var peso in new[] { "600", "700", "800", "900" })
            {
                string ruta = $"{Raiz}/Fonts/Nunito-{peso}.ttf", salida = $"{Raiz}/Resources/Fuentes/Nunito-{peso} SDF.asset";
                Directory.CreateDirectory(Raiz + "/Resources/Fuentes");
                var fa = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(salida);
                if (fa == null)
                {
                    var f = AssetDatabase.LoadAssetAtPath<Font>(ruta);
                    fa = TMP_FontAsset.CreateFontAsset(f, 80, 9, GlyphRenderMode.SDFAA, 1024, 1024, AtlasPopulationMode.Dynamic, false);
                    AssetDatabase.CreateAsset(fa, salida);
                    fa.TryAddCharacters(Letras, out string faltan);
                    if (!string.IsNullOrEmpty(faltan)) Debug.Log("[Ruta 13] Nunito no trae: " + faltan);
                    fa.atlasTexture.name = "Atlas"; AssetDatabase.AddObjectToAsset(fa.atlasTexture, fa);
                    fa.material.name = "Material"; AssetDatabase.AddObjectToAsset(fa.material, fa);
                    EditorUtility.SetDirty(fa);
                }
                if (peso == "800") principal = fa;
            }
            if (TMP_Settings.instance != null && principal != null)
            {
                var so = new SerializedObject(TMP_Settings.instance);
                so.FindProperty("m_defaultFontAsset").objectReferenceValue = principal;
                so.ApplyModifiedPropertiesWithoutUndo();
            }
            AssetDatabase.SaveAssets();
        }

        [MenuItem("Ruta 13/Pasos/Ajustes moviles")]
        public static void Jugador()
        {
            PlayerSettings.companyName = "JAMS Technologies";
            PlayerSettings.productName = "Ruta 13";
            foreach (var t in new[] { NamedBuildTarget.iOS, NamedBuildTarget.Android, NamedBuildTarget.Standalone })
                PlayerSettings.SetApplicationIdentifier(t, "com.jamstechnologies.ruta13");
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.Portrait;
            PlayerSettings.colorSpace = ColorSpace.Linear;
            PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP);
            PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64;
            PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel26;
            PlayerSettings.Android.targetSdkVersion = (AndroidSdkVersions)36;
            PlayerSettings.iOS.targetDevice = iOSTargetDevice.iPhoneOnly;
            PlayerSettings.iOS.targetOSVersionString = "15.0";
            PlayerSettings.SplashScreen.show = false;
            // Nada sale del telefono sin avisar: fuera la estadistica de hardware de Unity.
            var todo = new SerializedObject(Unsupported.GetSerializedAssetInterfaceSingleton("PlayerSettings")); var manda = todo.FindProperty("submitAnalytics"); if (manda != null) { manda.boolValue = false; todo.ApplyModifiedPropertiesWithoutUndo(); }
            // Mientras carga: el escudo sobre la noche, no un gris vacio.
            var noche = new Color32(10, 20, 48, 255); PlayerSettings.SplashScreen.backgroundColor = noche; var marca = AssetDatabase.LoadAssetAtPath<Texture2D>(Raiz + "/Art/Marca/Arranque.png");
            PlayerSettings.Android.splashScreenScale = AndroidSplashScreenScale.Center; PlayerSettings.iOS.SetiPhoneLaunchScreenType(iOSLaunchScreenType.ImageAndBackgroundRelative); PlayerSettings.iOS.SetLaunchScreenImage(marca, iOSLaunchScreenImageType.iPhonePortraitImage); PlayerSettings.iOS.SetLaunchScreenImage(marca, iOSLaunchScreenImageType.iPhoneLandscapeImage); // iOS exige las dos
            var ps = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]); ps.FindProperty("androidSplashScreen").objectReferenceValue = marca; ps.FindProperty("iOSLaunchScreenBackgroundColor").colorValue = noche; ps.FindProperty("iOSLaunchScreenFillPct").floatValue = 44; ps.ApplyModifiedPropertiesWithoutUndo();
            PlayerSettings.statusBarHidden = true;
            PlayerSettings.iOS.hideHomeButton = false;
            PlayerSettings.accelerometerFrequency = 0;
        }

        [MenuItem("Ruta 13/Pasos/Montar escena")]
        public static void MontarEscena()
        {
            Directory.CreateDirectory(Raiz + "/Scenes");
            var e = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            new GameObject("Juego").AddComponent<Ruta13.Juego.Arranque>();
            EditorSceneManager.SaveScene(e, Escena);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(Escena, true) };
        }
    }
}
