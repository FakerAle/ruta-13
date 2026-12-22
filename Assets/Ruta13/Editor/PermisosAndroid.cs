using System.IO;
using UnityEditor.Android;

namespace Ruta13.Editor
{
    /// Android: permiso para la vibracion suave de los giros (sin el, el telefono la ignora) y el del identificador de
    /// publicidad, que piden los videos con premio desde Android 13.
    public sealed class PermisosAndroid : IPostGenerateGradleAndroidProject
    {
        public int callbackOrder => 10;
        public void OnPostGenerateGradleAndroidProject(string ruta)
        {
            string f = Path.Combine(ruta, "src/main/AndroidManifest.xml"); if (!File.Exists(f)) return; string s = File.ReadAllText(f);
            foreach (var P in new[] { "android.permission.VIBRATE", "com.google.android.gms.permission.AD_ID" }) { if (s.Contains(P)) continue; int i = s.IndexOf("<application", System.StringComparison.Ordinal); if (i < 0) return; s = s.Insert(i, "<uses-permission android:name=\"" + P + "\" />\n  "); }
            File.WriteAllText(f, s);
        }
    }
}
