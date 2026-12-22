using System;
using System.Collections;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Curvas y animaciones cortas. Todo usa tiempo sin escala: la pausa no congela la interfaz.
    public static class Anim
    {
        public static float Sale(float t) { t = 1 - Mathf.Clamp01(t); return 1 - t * t * t; }
        public static float Entra(float t) { t = Mathf.Clamp01(t); return t * t * t; }
        public static float Suave(float t) { t = Mathf.Clamp01(t); return t * t * (3 - 2 * t); }
        public static float Rebote(float t) { t = Mathf.Clamp01(t) - 1; const float s = 1.70158f; return t * t * ((s + 1) * t + s) + 1; }
        public static float Encaje(float t) { t = Mathf.Clamp01(t); return t < 0.78f ? Suave(t / 0.78f) * 1.045f : Mathf.Lerp(1.045f, 1f, (t - 0.78f) / 0.22f); }

        public static Coroutine Ir(this MonoBehaviour m, float dur, Action<float> paso, Action fin = null, float espera = 0)
        {
            if (m == null || !m.isActiveAndEnabled) { paso?.Invoke(1); fin?.Invoke(); return null; }
            return m.StartCoroutine(Correr(dur, paso, fin, espera));
        }

        static IEnumerator Correr(float dur, Action<float> paso, Action fin, float espera)
        {
            if (espera > 0) yield return new WaitForSecondsRealtime(espera);
            float t = 0;
            while (t < dur)
            {
                paso?.Invoke(t / dur);
                yield return null;
                t += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
            }
            paso?.Invoke(1);
            fin?.Invoke();
        }

        /// El CanvasGroup del objeto, o uno nuevo si no tiene (Unity no deja poner dos).
        public static CanvasGroup Grupo(this GameObject g) => g.TryGetComponent<CanvasGroup>(out var c) ? c : g.AddComponent<CanvasGroup>();

        public static void Despues(this MonoBehaviour m, float seg, Action f) => m.Ir(0, null, f, Mathf.Max(0.0001f, seg));
    }
}
