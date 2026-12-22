using UnityEngine;

namespace Ruta13.Juego
{
    /// El bus sobre el tablero: ruedas que giran segun el avance, cabeceo, faros y humo.
    public sealed class BusVista : MonoBehaviour
    {
        public const float Escala = 0.88f; const float RadioRueda = 0.085f;
        Transform cuerpo; readonly Transform[] ruedas = new Transform[4]; Transform faro; static Material luz, humoMat; ParticleSystem humo;
        float angulo, cabeceo, vel; public float Batalla = 0.36f;
        bool encendido;

        public static string Modelo(string vehiculo) => CatalogoArte.Hay("Bus_" + vehiculo) ? "Bus_" + vehiculo : "Bus_Ruta13";

        public static BusVista Crear(Transform padre, string vehiculo)
        {
            var g = new GameObject("Bus"); g.transform.SetParent(padre, false); var b = g.AddComponent<BusVista>(); b.Armar(vehiculo); return b;
        }

        void Armar(string vehiculo)
        {
            cuerpo = CatalogoArte.Crear(Modelo(vehiculo), transform, Vector3.zero, 0, Escala).transform; int k = 0;
            foreach (var t in cuerpo.GetComponentsInChildren<Transform>(true)) if (t.name.StartsWith("Rueda_") && k < 4) ruedas[k++] = t;
            if (!luz) luz = Formas.Luz(Formas.Halo, Paleta.A(Paleta.H("#FFE3A3"), 0.8f), 1.2f);
            faro = new GameObject("Faros").transform; faro.SetParent(transform, false);
            Formas.Destello(faro, new Vector3(0, 0.03f, 0.62f), 1, luz, "Haz").localScale = new Vector3(0.62f, 1, 0.95f);
            var foco = cuerpo.name == "Bus_Ruta13" ? new Vector3(0.130f, 0.205f, 0.375f) : new Vector3(0.104f, 0.162f, 0.442f); var otro = new Vector3(-foco.x, foco.y, foco.z); float f = 0.15f; if (cuerpo.name == "Bus_Trasnocho") { foco = new Vector3(0.108f, 0.153f, 0.462f); otro = new Vector3(-0.118f, 0.149f, 0.483f); f = 0.105f; } /* sus faros son los ojos */ Formas.Destello(faro, foco, f, luz); Formas.Destello(faro, otro, f, luz); // medidos en laminas.md
            faro.localScale = Vector3.one; humo = Humo(); Motor(false); EfectosBus.Poner(cuerpo, cuerpo.name);
        }

        /// Lo que deja cada uno al andar y de donde sale (cero = el escape). Los demas, humo de bus.
        static readonly System.Collections.Generic.Dictionary<string, (Color color, Vector3 sitio)> Escapes = new()
        {
            ["Bus_Orbita"] = (new Color(0.35f, 0.9f, 1, 0.3f), Vector3.zero), ["Bus_Manigua"] = (new Color(0.80f, 0.90f, 0.70f, 0.20f), Vector3.zero), ["Bus_Trasnocho"] = (new Color(0.75f, 0.95f, 0.45f, 0.22f), Vector3.zero),
            ["Bus_Greca"] = (new Color(1, 0.95f, 0.86f, 0.30f), new Vector3(0, 0.505f, 0.269f)), ["Bus_Rugido"] = (new Color(1, 0.82f, 0.60f, 0.22f), new Vector3(0, 0.472f, 0.465f)), ["Bus_Batiscafo"] = (new Color(0.75f, 0.95f, 1, 0.35f), new Vector3(0, 0.283f, -0.458f)),
            ["Bus_Paletero"] = (new Color(0.85f, 0.97f, 1, 0.25f), Vector3.zero), ["Bus_Tuerca"] = (new Color(0.45f, 0.95f, 1, 0.35f), new Vector3(-0.121f, 0.614f, 0.290f)),
            ["Bus_Candela"] = (new Color(1, 0.62f, 0.30f, 0.14f), new Vector3(0, 0.62f, -0.242f)), ["Bus_Aguacero"] = (new Color(0.75f, 0.95f, 1, 0.28f), Vector3.zero), ["Bus_Centella"] = (new Color(0.70f, 0.62f, 1, 0.26f), Vector3.zero)
        };

        ParticleSystem Humo()
        {
            var g = new GameObject("Humo"); g.transform.SetParent(transform, false); g.transform.localPosition = new Vector3(0.06f, 0.05f, -0.34f);
            var p = g.AddComponent<ParticleSystem>(); var m = p.main; m.startLifetime = 0.9f; m.startSpeed = 0.12f; m.startSize = new ParticleSystem.MinMaxCurve(0.05f, 0.11f);
            m.startColor = new Color(0.7f, 0.75f, 0.85f, 0.22f); m.simulationSpace = ParticleSystemSimulationSpace.World; m.maxParticles = 40; m.playOnAwake = false; 
            if (Escapes.TryGetValue(cuerpo.name, out var es)) { m.startColor = es.color; if (es.sitio != Vector3.zero) g.transform.localPosition = es.sitio; }
            var e = p.emission; e.rateOverTime = 16; var s = p.shape; s.shapeType = ParticleSystemShapeType.Cone; s.angle = 18; s.radius = 0.01f;
            var z = p.sizeOverLifetime; z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.Linear(0, 0.6f, 1, 2.4f));
            var c = p.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(0, 1) }); c.color = gr;
            var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = humoMat ? humoMat : humoMat = Formas.Luz(Formas.Halo, Color.white); r.alignment = ParticleSystemRenderSpace.View;
            p.Stop(); return p;
        }

        public void Motor(bool si) { encendido = si; if (si) humo.Play(); else humo.Stop(); faro.gameObject.SetActive(true); }

        public void Poner(Recorrido r, float d, float dt)
        {
            var p = r.Bus(d, Batalla, out var f); transform.localPosition = p;
            if (f.sqrMagnitude > 1e-6f) transform.localRotation = Quaternion.LookRotation(f, Vector3.up);
            float q = r.Saltos.Count > 0 ? r.Fuera(d, 0.46f) : 1; if (q < 1) { float e = q * q * (3 - 2 * q); transform.localScale = Vector3.one * Mathf.Max(0.02f, e); transform.localRotation *= Quaternion.Euler(0, (1 - q) * (1 - q) * 420, 0); transform.localPosition = p + Vector3.down * (0.12f * (1 - e)); } else transform.localScale = Vector3.one; // da vueltas y se lo traga el hoyo
            if (dt > 0)
            {
                float v = (d - ultimo) / dt; float acel = (v - vel) / dt; vel = v; angulo += (d - ultimo) / (RadioRueda * Escala) * Mathf.Rad2Deg;
                cabeceo = Mathf.Lerp(cabeceo, Mathf.Clamp(-acel * 0.9f, -5, 5), dt * 6);
            }
            ultimo = d; foreach (var w in ruedas) if (w) w.localRotation = Quaternion.Euler(angulo, 0, 0);
        }
        float ultimo;
        public void Desde(float d) { ultimo = d; vel = 0; }

        float brinco;
        /// Alguien se subio: el bus se hunde un poquito y vuelve.
        public void Brinco() => brinco = 1;

        void Update()
        {
            float t = Time.time; if (brinco > 0) { brinco = Mathf.MoveTowards(brinco, 0, Time.deltaTime * 4.5f); float k = Mathf.Sin(brinco * Mathf.PI) * 0.07f; cuerpo.localScale = new Vector3(1 + k, 1 - k, 1 + k) * Escala; } float vib = encendido ? Mathf.Sin(t * 47) * 0.0022f + Mathf.Sin(t * 31) * 0.0016f : 0;
            cuerpo.localPosition = new Vector3(0, vib, 0); cuerpo.localRotation = Quaternion.Euler(cabeceo, 0, encendido ? Mathf.Sin(t * 9) * 0.7f : 0);
        }
    }
}
