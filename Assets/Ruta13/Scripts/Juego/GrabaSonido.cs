#if R13_PRUEBA || UNITY_EDITOR
using System;
using System.IO;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Solo en compilaciones de prueba: guarda en un WAV lo que suena (para el video del recorrido) y, si se pide, calla el altavoz.
    /// Se enciende dejando en la carpeta de datos los archivos «graba.txt» y «calla.txt» (los argumentos no llegan en iOS).
    [RequireComponent(typeof(AudioListener))]
    public sealed class GrabaSonido : MonoBehaviour
    {
        FileStream f; BinaryWriter w; int canales, hz; long muestras; bool calla; readonly object cerrojo = new();

        public static void SiSePide(GameObject oyente)
        {
            bool Marca(string n) => File.Exists(Path.Combine(Application.persistentDataPath, n)); bool graba = Marca("graba.txt"), calla = Marca("calla.txt"); if (graba || calla) oyente.AddComponent<GrabaSonido>().Empezar(graba, calla);
        }
        public void Empezar(bool graba, bool silencio)
        {
            calla = silencio; hz = AudioSettings.outputSampleRate; if (!graba) return; string r = Path.Combine(Application.persistentDataPath, "sonido_" + DateTimeOffset.UtcNow.ToUnixTimeMilliseconds() + ".wav"); f = new FileStream(r, FileMode.Create); w = new BinaryWriter(f); w.Write(new byte[44]);
        }
        void OnAudioFilterRead(float[] d, int c)
        {
            lock (cerrojo) { if (w != null) { canales = c; foreach (float x in d) w.Write((short)(Mathf.Clamp(x, -1, 1) * 32767)); muestras += d.Length; } } if (calla) Array.Clear(d, 0, d.Length);
        }
        void OnApplicationPause(bool p) { if (p) Cabecera(); } void OnDestroy() { lock (cerrojo) { if (w == null) return; Cabecera(); w.Dispose(); w = null; } }
        /// La cabecera se reescribe al pausar: el archivo queda valido aunque se cierre la app de golpe.
        void Cabecera()
        {
            lock (cerrojo)
            {
                if (w == null) return; int n = (int)(muestras * 2), c = Mathf.Max(1, canales); long p = f.Position; f.Position = 0; void T(string s) { foreach (char x in s) w.Write((byte)x); }
                T("RIFF"); w.Write(36 + n); T("WAVEfmt "); w.Write(16); w.Write((short)1); w.Write((short)c); w.Write(hz); w.Write(hz * c * 2); w.Write((short)(c * 2)); w.Write((short)16); T("data"); w.Write(n); f.Position = p; w.Flush();
            }
        }
    }
}
#endif
