#if UNITY_IOS
using System.Collections.Generic;
using System.IO;
using Ruta13.Nube;
using UnityEditor;
using UnityEditor.Callbacks;
using UnityEditor.iOS.Xcode;

namespace Ruta13.Editor
{
    /// iPhone, desde la 1.1.0: entrar con Google y con Apple, y los videos con premio.
    /// - El esquema de enlace de Google y la capacidad "Sign in with Apple".
    /// - La frase de la pregunta de Apple sobre anuncios (sin ella iOS cierra el juego), en los tres idiomas.
    /// - Los pods al iOS minimo del juego: Xcode 27 no acepta menos de 15.
    public static class EntradaIos
    {
        const string Permisos = "Unity-iPhone/Ruta13.entitlements", Marca = "# Ruta 13: pods al iOS minimo del juego";
        static readonly (string idioma, string texto)[] Rastreo =
        {
            ("es", "Así los videos con premio pueden mostrarte anuncios que te interesen. Si no lo permites, verás anuncios igual, pero genéricos."),
            ("en", "This lets the reward videos show you ads you may like. If you don't allow it, you'll still see ads, just generic ones."),
            ("pt", "Assim os vídeos com prêmio podem mostrar anúncios do seu interesse. Se não permitir, você verá anúncios genéricos."),
        };

        [PostProcessBuild(45)] // el resolutor escribe el Podfile en el 40 y corre «pod install» en el 50
        public static void Pods(BuildTarget t, string ruta)
        {
            string f = Path.Combine(ruta, "Podfile"); if (t != BuildTarget.iOS || !File.Exists(f)) return; string s = File.ReadAllText(f); if (s.Contains(Marca)) return; string min = PlayerSettings.iOS.targetOSVersionString;
            File.WriteAllText(f, s + "\n" + Marca + "\npost_install do |installer|\n  installer.pods_project.targets.each do |t|\n    t.build_configurations.each do |c|\n      c.build_settings['IPHONEOS_DEPLOYMENT_TARGET'] = '" + min + "' if c.build_settings['IPHONEOS_DEPLOYMENT_TARGET'].to_f < " + min + "\n    end\n  end\nend\n");
        }

        [PostProcessBuild(1000)]
        public static void Despues(BuildTarget t, string ruta)
        {
            if (t != BuildTarget.iOS) return; string f = Path.Combine(ruta, "Info.plist"); var p = new PlistDocument(); p.ReadFromFile(f); p.root.SetString("NSUserTrackingUsageDescription", Rastreo[0].texto);
            if (EntradaDirecta.ClienteIphone.Length > 0)
            {
                var tipos = p.root["CFBundleURLTypes"] as PlistElementArray ?? p.root.CreateArray("CFBundleURLTypes"); bool esta = false;
                foreach (var e in tipos.values) if (e is PlistElementDict d && d["CFBundleURLSchemes"] is PlistElementArray q) foreach (var x in q.values) esta |= x.AsString() == EntradaDirecta.EsquemaIphone;
                if (!esta) { var n = tipos.AddDict(); n.SetString("CFBundleURLName", "google"); n.CreateArray("CFBundleURLSchemes").AddString(EntradaDirecta.EsquemaIphone); }
            }
            p.WriteToFile(f);

            string pr = PBXProject.GetPBXProjectPath(ruta); var x2 = new PBXProject(); x2.ReadFromFile(pr); string app = x2.GetUnityMainTargetGuid();
            foreach (var (idioma, texto) in Rastreo)
            {
                string r = idioma + ".lproj/InfoPlist.strings"; Directory.CreateDirectory(Path.Combine(ruta, idioma + ".lproj")); File.WriteAllText(Path.Combine(ruta, r), "\"NSUserTrackingUsageDescription\" = \"" + texto + "\";\n"); x2.AddFileToBuild(app, x2.FindFileGuidByProjectPath(r) ?? x2.AddFile(r, r, PBXSourceTree.Source));
            }
            x2.AddFrameworkToProject(x2.GetUnityFrameworkTargetGuid(), "AppTrackingTransparency.framework", false); x2.AddFrameworkToProject(x2.GetUnityFrameworkTargetGuid(), "AuthenticationServices.framework", false); x2.WriteToFile(pr);
            var c = new ProjectCapabilityManager(pr, Permisos, null, app); c.AddSignInWithApple(); c.WriteToFile();
        }
    }
}
#endif
