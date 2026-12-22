using UnityEngine;

namespace Ruta13.Sonido
{
    /// <summary>Pasa la mezcla final por el limitador. Va junto al AudioListener.</summary>
    [RequireComponent(typeof(AudioListener))]
    sealed class TechoDeSalida : MonoBehaviour
    {
        internal readonly Limitador limitador = new Limitador();
        volatile int frecuencia = 48000;

        void OnEnable()
        {
            frecuencia = AudioSettings.outputSampleRate;
            AudioSettings.OnAudioConfigurationChanged += Cambio;
        }

        void OnDisable() => AudioSettings.OnAudioConfigurationChanged -= Cambio;
        void Cambio(bool _) => frecuencia = AudioSettings.outputSampleRate;

        // Corre en el hilo del audio.
        void OnAudioFilterRead(float[] data, int channels) => limitador.Procesar(data, channels, frecuencia);
    }
}
