#if UNITY_IOS
using System.IO;
using UnityEditor;
using UnityEditor.Callbacks;
using UnityEditor.iOS.Xcode;

namespace Ruta13.Editor
{
    /// iPhone: lo que la App Store pregunta en cada subida y los idiomas que muestra la ficha.
    public static class PlistIos
    {
        [PostProcessBuild(50)]
        public static void Despues(BuildTarget t, string ruta)
        {
            if (t != BuildTarget.iOS) return;
            string f = Path.Combine(ruta, "Info.plist"); var p = new PlistDocument(); p.ReadFromFile(f);
            p.root.SetBoolean("ITSAppUsesNonExemptEncryption", false); // solo HTTPS: no hay cifrado propio que declarar
            var idiomas = p.root.CreateArray("CFBundleLocalizations"); foreach (var i in new[] { "es", "en", "pt" }) idiomas.AddString(i);
            p.WriteToFile(f);
        }
    }
}
#endif
