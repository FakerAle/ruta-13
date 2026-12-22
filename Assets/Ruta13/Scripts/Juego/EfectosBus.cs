using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Lo vivo de los tres Elementos: el fuego de Candela, el agua de Aguacero y los rayos de Centella.
    /// EfectosBus.Poner(bus, "Bus_Candela", grande) en el tablero y el Garaje; EfectosBus.EnInicio(capa, "Inicio_Bus_Candela") sobre la lamina.
    /// A los demas buses no les hace nada. Los puntos salen de los guiones de Blender (laminas.md) en medidas del modelo: x, alto, largo.
    public sealed class EfectosBus : MonoBehaviour
    {
        struct Lengua { public Vector3 P; public float Ancho, Alto; public bool Andando; public Lengua(float x, float y, float z, float w, float h, bool andando = false) { P = new Vector3(x, y, z); Ancho = w; Alto = h; Andando = andando; } }
        sealed class Ficha { public Color Fuera, Dentro, Nucleo, Suelo; public float Tapa, Tipo; public Lengua[] Lenguas; }

        static readonly Dictionary<string, Ficha> Fichas = new()
        {
            ["Candela"] = new Ficha { Fuera = C("#FF2A04", 1.5f), Dentro = C("#FF8A10", 1.7f), Nucleo = C("#FFE88A", 1.7f), Suelo = Paleta.A(Paleta.H("#FF7A22"), 0.34f), Tapa = 0.72f, Tipo = 0, Lenguas = new Lengua[] {
                new(-0.094f, 0.63f, -0.275f, 0.13f, 0.24f), new(0.094f, 0.63f, -0.275f, 0.13f, 0.24f), new(0, 0.70f, 0.02f, 0.17f, 0.26f), new(-0.10f, 0.58f, 0.05f, 0.09f, 0.15f), new(0.10f, 0.58f, 0.05f, 0.09f, 0.15f), new(0, 0.58f, -0.045f, 0.12f, 0.17f),
                new(-0.185f, 0.03f, 0.22f, 0.15f, 0.20f, true), new(0.185f, 0.03f, 0.22f, 0.15f, 0.20f, true), new(-0.185f, 0.03f, -0.36f, 0.19f, 0.26f, true), new(0.185f, 0.03f, -0.36f, 0.19f, 0.26f, true) } },
            ["Aguacero"] = new Ficha { Fuera = C("#1E8CFF", 1.0f), Dentro = C("#6EE6FF", 1.15f), Nucleo = C("#F4FFFF", 1.25f), Suelo = Paleta.A(Paleta.H("#3CC8FF"), 0.26f), Tapa = 0.42f, Tipo = 1, Lenguas = new Lengua[] {
                new(0, 0.655f, -0.215f, 0.15f, 0.13f), new(-0.10f, 0.64f, -0.23f, 0.12f, 0.11f), new(0.10f, 0.64f, -0.23f, 0.12f, 0.11f),
                new(-0.195f, 0.02f, 0.21f, 0.15f, 0.15f, true), new(0.195f, 0.02f, 0.21f, 0.15f, 0.15f, true), new(-0.195f, 0.02f, -0.37f, 0.18f, 0.19f, true), new(0.195f, 0.02f, -0.37f, 0.18f, 0.19f, true) } },
            ["Centella"] = new Ficha { Fuera = C("#6A3CFF", 1.25f), Dentro = C("#4AD8FF", 1.5f), Nucleo = C("#FFFFFF", 1.8f), Suelo = Paleta.A(Paleta.H("#8A6CFF"), 0.30f), Tapa = 0.25f, Tipo = 2, Lenguas = System.Array.Empty<Lengua>() },
        };
        static Color C(string h, float k) { var c = Paleta.H(h) * k; c.a = 1; return c; }

        public static bool Tiene(string modelo) => modelo != null && Fichas.ContainsKey(Corto(modelo));
        static string Corto(string m) { if (m.EndsWith("_Alta")) m = m[..^5]; return m.StartsWith("Inicio_Bus_") ? m[11..] : m.StartsWith("Bus_") ? m[4..] : m; }

        /// Le prende sus efectos al bus (la raiz del modelo). «grande»: de cerca, en el Garaje.
        public static EfectosBus Poner(Transform bus, string modelo, bool grande = false, Camera vista = null)
        {
            if (!bus || modelo == null || !Fichas.TryGetValue(Corto(modelo), out var f)) return null; var e = bus.gameObject.AddComponent<EfectosBus>(); e.vista = vista; e.Armar(f, grande); return e;
        }

        Ficha f; bool grande; float fase, marcha; Vector3 antes, vel; Material mLlama, mSuelo, mChispa, mHilo, mBrillo; readonly List<Material> propios = new(); readonly List<TrailRenderer> estelas = new(); Transform suelo, pez; Vector3 pez0; ParticleSystem chispas;
        LineRenderer[] hilos; float[] cambio; Transform[] brillos; float golpe; static readonly int Viento = Shader.PropertyToID("_Viento"), Marcha = Shader.PropertyToID("_Marcha"), Vel = Shader.PropertyToID("_Vel"), Base = Shader.PropertyToID("_BaseColor");
        static readonly Vector3[] Bobinas = { new(0, 0.705f, -0.33f), new(-0.108f, 0.642f, -0.15f), new(0.108f, 0.642f, -0.15f), new(0, 0.62f, 0.09f) };
        static bool Quieto => Opciones.MovimientoReducido;

        Material Suyo(Material m) { propios.Add(m); return m; }
        static Material Pinta(string sombreador, Ficha f, float tapa) { var m = new Material(Shader.Find(sombreador)) { hideFlags = HideFlags.HideAndDontSave }; m.SetTexture("_Ruido", Ruido); m.SetColor("_Fuera", f.Fuera); m.SetColor("_Dentro", f.Dentro); m.SetColor("_Nucleo", f.Nucleo); m.SetFloat("_Cuerpo", tapa); m.SetFloat("_Agua", f.Tipo == 1 ? 1 : 0); return m; }

        void Armar(Ficha ficha, bool cerca)
        {
            f = ficha; grande = cerca; fase = Random.value * 10; antes = transform.position; float k = grande ? 1 : 1.30f; // en el tablero mide un dedo: todo un poco mas grande para que se lea
            suelo = Formas.Destello(transform, new Vector3(0, grande ? 0.012f : 0.022f, 0), 1, mSuelo = Suyo(Formas.Luz(Formas.Halo, f.Suelo, 1, f.Tipo == 0 && !Quieto ? 0.35f : 0)), "Luz del suelo"); suelo.localScale = grande ? new Vector3(1.15f, 1, 1.75f) : new Vector3(0.95f, 1, 1.55f); if (!grande) mSuelo.renderQueue = 2980;
            if (f.Lenguas.Length > 0) { var g = new GameObject(f.Tipo == 0 ? "Llamas" : "Chorros"); g.transform.SetParent(transform, false); g.AddComponent<MeshFilter>().sharedMesh = Malla(f.Lenguas, k); g.AddComponent<MeshRenderer>().sharedMaterial = mLlama = Suyo(Pinta("Ruta13/Llama", f, f.Tapa)); if (grande) { mLlama.SetFloat(Marcha, 0); } }
            if (!grande) Estelas(); Chispas(k); if (f.Tipo == 2) Rayos(k); if (f.Tipo == 1) foreach (Transform t in transform) if (t.name == "Pez") { pez = t; pez0 = t.localPosition; }
        }

        // ------------------------------------------------------------------ mallas y texturas hechas por codigo
        static Texture2D ruido, hilo;
        /// Ruido que se repite sin costura (en el alfa), para que el fuego suba y el agua corra.
        public static Texture2D Ruido
        {
            get
            {
                if (ruido) return ruido; const int n = 64; var r = new System.Random(13); var v = new float[2][]; int[] cel = { 6, 13 }; for (int o = 0; o < 2; o++) { v[o] = new float[cel[o] * cel[o]]; for (int i = 0; i < v[o].Length; i++) v[o][i] = (float)r.NextDouble(); }
                float L(int o, float x, float y) { int c = cel[o]; x *= c; y *= c; int a = (int)x, b = (int)y; float p = x - a, q = y - b; p = p * p * (3 - 2 * p); q = q * q * (3 - 2 * q); float G(int i, int j) => v[o][j % c * c + i % c]; return Mathf.Lerp(Mathf.Lerp(G(a, b), G(a + 1, b), p), Mathf.Lerp(G(a, b + 1), G(a + 1, b + 1), p), q); }
                ruido = new Texture2D(n, n, TextureFormat.RGBA32, true, true) { wrapMode = TextureWrapMode.Repeat, hideFlags = HideFlags.HideAndDontSave, name = "Ruido" }; var px = new Color32[n * n];
                for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float s = L(0, (x + 0.5f) / n, (y + 0.5f) / n) * 0.68f + L(1, (x + 0.5f) / n, (y + 0.5f) / n) * 0.32f; px[y * n + x] = new Color32(255, 255, 255, (byte)(Mathf.Clamp01((s - 0.5f) * 1.5f + 0.5f) * 255)); }
                ruido.SetPixels32(px); ruido.Apply(true, true); return ruido;
            }
        }
        /// Corte de un rayo: nucleo delgado y resplandor a los lados (alfa segun v).
        public static Texture2D Hilo
        {
            get
            {
                if (hilo) return hilo; const int n = 64; hilo = new Texture2D(4, n, TextureFormat.RGBA32, false, true) { wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave, name = "Hilo" }; var px = new Color32[4 * n];
                for (int y = 0; y < n; y++) { float d = Mathf.Abs((y + 0.5f) / n * 2 - 1), a = Mathf.Clamp01((0.20f - d) * 9) * 0.75f + Mathf.Pow(1 - d, 2.4f) * 0.42f; for (int x = 0; x < 4; x++) px[y * 4 + x] = new Color32(255, 255, 255, (byte)(Mathf.Clamp01(a) * 255)); }
                hilo.SetPixels32(px); hilo.Apply(false, true); return hilo;
            }
        }
        static Mesh Malla(Lengua[] L, float k)
        {
            var m = new Mesh { name = "Lenguas", hideFlags = HideFlags.HideAndDontSave }; var v = new List<Vector3>(); var q = new List<Vector2>(); var d = new List<Vector4>(); var t = new List<int>();
            for (int i = 0; i < L.Length; i++) { int a = v.Count; var e = new Vector4(L[i].Ancho * k, L[i].Alto * k, i * 0.37f + 0.11f, L[i].Andando ? 1 : 0); for (int j = 0; j < 4; j++) { v.Add(L[i].P); q.Add(new Vector2(j is 0 or 1 ? -1 : 1, j is 1 or 2 ? 1 : 0)); d.Add(e); } t.AddRange(new[] { a, a + 1, a + 2, a, a + 2, a + 3 }); }
            m.SetVertices(v); m.SetUVs(0, q); m.SetUVs(1, d); m.SetTriangles(t, 0); m.bounds = new Bounds(new Vector3(0, 0.5f, 0), new Vector3(1.4f, 1.6f, 1.9f)); return m;
        }

        // ------------------------------------------------------------------ estela en la carretera (solo andando)
        void Estelas()
        {
            var m = Suyo(Pinta("Ruta13/Estela", f, f.Tipo == 0 ? 0.55f : f.Tipo == 1 ? 0.45f : 0.10f)); m.SetFloat("_Tipo", f.Tipo);
            void Una(float x, float ancho, float dura)
            {
                var g = new GameObject("Estela"); g.transform.SetParent(transform, false); g.transform.localPosition = new Vector3(x, 0.024f, -0.40f); g.transform.localRotation = Quaternion.Euler(-90, 0, 0); var e = g.AddComponent<TrailRenderer>(); e.sharedMaterial = m; e.alignment = LineAlignment.TransformZ; e.textureMode = LineTextureMode.Stretch; e.time = dura; e.minVertexDistance = 0.06f; e.numCornerVertices = 0; e.numCapVertices = 0; e.widthMultiplier = ancho; e.widthCurve = f.Tipo == 1 ? AnimationCurve.Linear(0, 0.75f, 1, 1.25f) : AnimationCurve.Linear(0, 1, 1, 0.8f);
                var c = new Gradient(); c.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(0.9f, 0.45f), new GradientAlphaKey(0, 1) }); e.colorGradient = c; e.emitting = false; e.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; estelas.Add(e);
            }
            float q = Quieto ? 0.55f : 1; if (f.Tipo == 0) { Una(-0.125f, 0.17f, 0.42f * q); Una(0.125f, 0.17f, 0.42f * q); } else if (f.Tipo == 1) Una(0, 0.40f, 0.50f * q); else Una(0, 0.34f, 0.40f * q);
        }

        // ------------------------------------------------------------------ chispas, gotas
        void Chispas(float k)
        {
            var g = new GameObject(f.Tipo == 1 ? "Gotas" : "Chispas"); g.SetActive(false); g.transform.SetParent(transform, false); var p = chispas = g.AddComponent<ParticleSystem>(); var m = p.main; m.simulationSpace = ParticleSystemSimulationSpace.World; m.scalingMode = ParticleSystemScalingMode.Hierarchy; m.maxParticles = grande ? 60 : 32; var s = p.shape; s.shapeType = ParticleSystemShapeType.Box; var e = p.emission; var vv = p.velocityOverLifetime; vv.enabled = true; vv.space = ParticleSystemSimulationSpace.World; var co = p.colorOverLifetime; co.enabled = true; var gr = new Gradient(); float q = Quieto ? 0.4f : 1;
            ParticleSystem.MinMaxCurve R(float a, float b) => new(a, b);
            if (f.Tipo == 0)
            {
                g.transform.localPosition = new Vector3(0, 0.66f, -0.10f); s.scale = new Vector3(0.22f, 0.04f, 0.42f); m.startLifetime = R(0.6f, 1.25f); m.startSpeed = 0; m.startSize = R(0.020f * k, 0.042f * k); e.rateOverTime = (grande ? 26 : 15) * q; vv.x = R(-0.12f, 0.12f); vv.y = R(0.30f, 0.62f); vv.z = R(-0.12f, 0.08f);
                gr.SetKeys(new[] { new GradientColorKey(new Color(1, 0.95f, 0.6f), 0), new GradientColorKey(new Color(1, 0.55f, 0.1f), 0.4f), new GradientColorKey(new Color(1, 0.15f, 0.02f), 1) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(1, 0.55f), new GradientAlphaKey(0, 1) }); mChispa = Suyo(Formas.Luz(Formas.Punto, Color.white, 1.9f));
            }
            else if (f.Tipo == 1)
            {
                g.transform.localPosition = new Vector3(0, 0.66f, -0.22f); s.scale = new Vector3(0.34f, 0.02f, 0.06f); m.startLifetime = R(0.45f, 0.8f); m.startSpeed = 0; m.startSize = R(0.018f * k, 0.038f * k); m.gravityModifier = 0.16f; e.rateOverTime = (grande ? 26 : 14) * q; vv.x = R(-0.26f, 0.26f); vv.y = R(0.25f, 0.62f); vv.z = R(-0.20f, 0.34f);
                gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(new Color(0.45f, 0.88f, 1), 1) }, new[] { new GradientAlphaKey(0.95f, 0), new GradientAlphaKey(0.85f, 0.7f), new GradientAlphaKey(0, 1) }); mChispa = Suyo(Formas.Luz(Formas.Punto, Color.white, 1.15f));
            }
            else
            {
                g.transform.localPosition = new Vector3(0, 0.67f, -0.21f); s.scale = new Vector3(0.24f, 0.04f, 0.20f); m.startLifetime = R(0.25f, 0.55f); m.startSpeed = 0; m.startSize = R(0.014f * k, 0.030f * k); m.gravityModifier = 0.14f; e.rateOverTime = (grande ? 20 : 11) * q; vv.x = R(-0.5f, 0.5f); vv.y = R(0.05f, 0.65f); vv.z = R(-0.5f, 0.5f);
                gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(new Color(1, 0.90f, 0.30f), 0.4f), new GradientColorKey(new Color(0.45f, 0.75f, 1), 1) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(1, 0.6f), new GradientAlphaKey(0, 1) }); mChispa = Suyo(Formas.Luz(Formas.Punto, Color.white, 1.9f));
            }
            co.color = gr; var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = mChispa; r.alignment = ParticleSystemRenderSpace.View; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; g.SetActive(true); p.Play();
        }

        // ------------------------------------------------------------------ rayos entre las bobinas
        void Rayos(float k)
        {
            mHilo = Suyo(Formas.Luz(Hilo, Color.white, 1.7f)); mBrillo = Suyo(Formas.Luz(Formas.Halo, Paleta.A(Paleta.H("#7AE0FF"), 0.9f), 1.2f)); int n = grande ? 5 : 4; hilos = new LineRenderer[n]; cambio = new float[n]; brillos = new Transform[3];
            for (int i = 0; i < n; i++)
            {
                var g = new GameObject("Rayo"); g.transform.SetParent(transform, false); var l = hilos[i] = g.AddComponent<LineRenderer>(); l.useWorldSpace = false; l.sharedMaterial = mHilo; l.positionCount = 8; l.widthMultiplier = (grande ? 0.055f : 0.085f) * (i == 3 ? 0.8f : 1); l.numCornerVertices = 0; l.textureMode = LineTextureMode.Stretch; l.alignment = LineAlignment.View; l.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                l.startColor = l.endColor = i % 2 == 0 ? new Color(0.62f, 0.94f, 1, 1) : new Color(0.80f, 0.70f, 1, 1); cambio[i] = i * 0.03f;
            }
            for (int i = 0; i < 3; i++) { var b = new GameObject("Brillo").transform; b.SetParent(transform, false); b.localPosition = Bobinas[i]; b.gameObject.AddComponent<MeshFilter>().sharedMesh = Formas.Plano; b.gameObject.AddComponent<MeshRenderer>().sharedMaterial = mBrillo; brillos[i] = b; }
        }
        static readonly Vector3[] puntos = new Vector3[8];
        void Raya(int i)
        {
            var l = hilos[i]; Vector3 a, b; float tuerce = 0.045f; bool sale = true;
            if (i < 3) { a = Bobinas[i == 2 ? 1 : 0]; b = Bobinas[i == 0 ? 1 : 2]; sale = Random.value < 0.86f; }
            else if (i == 3) { a = Bobinas[Random.Range(1, 3)]; b = Bobinas[3] + new Vector3(Random.Range(-0.05f, 0.05f), 0.02f, 0); sale = Random.value < 0.55f; }
            else { float s = Random.value < 0.5f ? -1 : 1; a = Bobinas[0]; b = new Vector3(s * 0.205f, 0.60f, -0.54f); sale = Random.value < 0.5f; }
            l.enabled = sale; if (!sale) return; for (int j = 0; j < 8; j++) { float t = j / 7f, c = Mathf.Sin(t * Mathf.PI); puntos[j] = Vector3.Lerp(a, b, t) + new Vector3(Random.Range(-1f, 1f), Random.Range(-0.6f, 1f) + 0.7f * (i < 3 ? 1 : 0.3f), Random.Range(-1f, 1f)) * (tuerce * (j is 0 or 7 ? 0 : 0.45f + 0.55f * c)); } l.SetPositions(puntos);
        }

        void LateUpdate()
        {
            float dt = Time.deltaTime, t = Time.time + fase; if (dt <= 0) return; var p = transform.position; var paso = p - antes; antes = p; if (paso.sqrMagnitude > 0.16f) { paso = Vector3.zero; foreach (var e in estelas) e.Clear(); }
            vel = Vector3.Lerp(vel, paso / dt, 1 - Mathf.Exp(-dt * 9)); vel.y = 0; float v = vel.magnitude; marcha = grande ? 0 : Mathf.MoveTowards(marcha, Mathf.Clamp01(v * 0.9f), dt * 3.5f);
            if (mLlama) { mLlama.SetFloat(Vel, Quieto ? 0.45f : 1); if (!grande) { mLlama.SetFloat(Marcha, marcha); mLlama.SetVector(Viento, Vector3.ClampMagnitude(vel * -0.42f, 0.95f)); } }
            bool anda = !grande && v > 0.10f; foreach (var e in estelas) if (e.emitting != anda) e.emitting = anda;
            if (pez) Nada(Quieto ? t * 0.25f : t);
            if (hilos != null) Truena(dt, t);
        }

        /// El pececito da vueltas en su pecera, mirando hacia donde nada.
        void Nada(float t)
        {
            float a = t * 1.25f; var c = new Vector3(Mathf.Cos(a) * 0.030f, Mathf.Sin(t * 1.9f) * 0.010f, Mathf.Sin(a) * 0.024f); pez.localPosition = pez0 + c; var d = new Vector3(-Mathf.Sin(a) * 0.030f, 0.0f, Mathf.Cos(a) * 0.024f);
            pez.localRotation = Quaternion.LookRotation(d, Vector3.up) * Quaternion.Euler(Mathf.Cos(t * 1.9f) * -10, Mathf.Sin(t * 8.5f) * 9, 0);
        }

        void Truena(float dt, float t)
        {
            for (int i = 0; i < hilos.Length; i++) if ((cambio[i] -= dt) < 0) { cambio[i] = Quieto ? Random.Range(0.45f, 0.7f) : Random.Range(0.05f, 0.12f); Raya(i); }
            if (golpe <= 0 && Random.value < dt * 0.55f && !Quieto) golpe = 1; golpe = Mathf.Max(0, golpe - dt * 3.2f); float late = 0.72f + 0.16f * Mathf.Sin(t * 11) + 0.45f * golpe; // un destello suave de vez en cuando, nunca un flash
            var c = Paleta.H("#7AE0FF") * (1.1f * late); c.a = 0.85f; mBrillo.SetColor(Base, c); var s = f.Suelo * 1; s.a = f.Suelo.a * Mathf.Min(1.5f, late); mSuelo.SetColor(Base, s);
            var mira = vista ? vista.transform.rotation * Quaternion.Euler(-90, 0, 0) : Quaternion.identity;
            for (int i = 0; i < 3; i++) { brillos[i].rotation = mira; float g = (i == 0 ? 0.30f : 0.24f) * (0.9f + 0.25f * golpe) * (grande ? 1 : 1.35f); brillos[i].localScale = new Vector3(g, 1, g); }
        }
        Camera vista; // la del Garaje; sin ella, la del tablero, que mira derecho hacia abajo

        void OnDestroy() { foreach (var m in propios) if (m) Destroy(m); }

        // ------------------------------------------------------------------ Inicio: encima de la lamina del bus
        /// «capa» es la lamina del bus (los efectos van pegados a ella y se mueven con ella); los puntos, de 0 a 1 desde abajo a la izquierda, estan en laminas.md.
        public static void EnInicio(RectTransform capa, string lamina)
        {
            if (!capa || lamina == null || !Fichas.TryGetValue(Corto(lamina), out var f)) return;
            void Halo(float x, float y, float t, Color c, float tit) { var h = HaloUI.Crear(capa, Vector2.zero, 10, c, tit); h.gameObject.AddComponent<PegadoA>().Poner(new Vector2(x, y), new Vector2(t, t * 0.4614f)); }
            if (f.Tipo == 0) { Halo(0.655f, 0.600f, 0.62f, Paleta.A(Paleta.H("#FF7A1E"), 0.34f), 0.30f); Halo(0.822f, 0.598f, 0.30f, Paleta.A(Paleta.H("#FF8A2A"), 0.42f), 0.35f); Halo(0.60f, 0.335f, 0.95f, Paleta.A(Paleta.H("#FF5A14"), 0.16f), 0.30f); }
            else if (f.Tipo == 1) { Halo(0.633f, 0.580f, 0.50f, Paleta.A(Paleta.H("#5AD8FF"), 0.24f), 0.08f); Halo(0.60f, 0.335f, 0.95f, Paleta.A(Paleta.H("#2AA8FF"), 0.14f), 0.10f); }
            else { Halo(0.60f, 0.335f, 0.95f, Paleta.A(Paleta.H("#7A5CFF"), 0.18f), 0.25f); }
            if (f.Lenguas.Length > 0) { var l = Kit.Caja(capa, "Llamas").gameObject.AddComponent<LlamasUI>(); l.Llena(); l.Poner(f.Tipo, Pinta("Ruta13/UI/Llama", f, f.Tapa)); }
            var v = Kit.Caja(capa, "Vivo").gameObject.AddComponent<ElementoUI>(); v.Llena(); v.Poner((int)f.Tipo);
        }
        internal static Color[] Colores(float tipo) { foreach (var f in Fichas.Values) if (f.Tipo == tipo) return new[] { f.Fuera, f.Dentro, f.Nucleo }; return null; }
    }

    /// Las llamas (o la espuma) sobre la lamina del Inicio: una malla quieta; las mueve el sombreador.
    [RequireComponent(typeof(CanvasRenderer))]
    public sealed class LlamasUI : MaskableGraphic
    {
        // x, y de la raiz; ancho y alto en anchos de lamina
        static readonly Vector4[] Fuego = { new(0.822f, 0.574f, 0.105f, 0.200f), new(0.664f, 0.622f, 0.140f, 0.205f), new(0.572f, 0.552f, 0.065f, 0.105f), new(0.728f, 0.552f, 0.070f, 0.115f) };
        static readonly Vector4[] Espuma = { new(0.712f, 0.578f, 0.130f, 0.085f), new(0.785f, 0.581f, 0.140f, 0.095f), new(0.858f, 0.571f, 0.120f, 0.080f) };
        float tipo; Material propio;
        public void Poner(float t, Material m) { tipo = t; propio = m; m.SetFloat("_Vel", Opciones.MovimientoReducido ? 0.45f : 1); material = m; raycastTarget = false; SetAllDirty(); }
        public override Texture mainTexture => EfectosBus.Ruido;
        protected override void OnRectTransformDimensionsChange() { base.OnRectTransformDimensionsChange(); SetVerticesDirty(); }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = rectTransform.rect; var L = tipo == 0 ? Fuego : Espuma; var v = UIVertex.simpleVert; v.color = Color.white;
            for (int i = 0; i < L.Length; i++)
            {
                float x = r.xMin + L[i].x * r.width, y = r.yMin + L[i].y * r.height, w = L[i].z * r.width * 0.5f, h = L[i].w * r.width, f = i * 0.37f + 0.2f; int k = vh.currentVertCount;
                void P(float a, float b) { v.position = new Vector3(x + a * w, y + b * h); v.uv0 = new Vector4(a, b, f, 0); vh.AddVert(v); } P(-1, 0); P(-1, 1); P(1, 1); P(1, 0); vh.AddTriangle(k, k + 1, k + 2); vh.AddTriangle(k, k + 2, k + 3);
            }
        }
        protected override void OnDestroy() { if (propio) Destroy(propio); base.OnDestroy(); }
    }

    /// Chispas de Candela, gotas y burbujas de Aguacero, rayos de Centella: cuadritos sobre la lamina del Inicio.
    public sealed class ElementoUI : Cuadritos
    {
        int tipo; float t, sig; readonly List<Vector2[]> rayos = new(); float fuerza = 1; static readonly Vector2 B0 = new(0.7718f, 0.5979f), BA = new(0.7952f, 0.5812f), BB = new(0.6408f, 0.5786f), Nube = new(0.632f, 0.585f), AletaA = new(0.955f, 0.560f);
        public void Poner(int que) { tipo = que; Dibujo = tipo == 2 ? EfectosBus.Hilo : Formas.Punto; material = Sumar; t = 40; if (tipo == 2) Truena(); SetAllDirty(); }
        protected override void Update()
        {
            float d = Time.unscaledDeltaTime; t += Opciones.MovimientoReducido ? 0 : d; if (tipo == 2 && (sig -= d) < 0) { sig = Opciones.MovimientoReducido ? 0.8f : Random.Range(0.06f, 0.13f); Truena(); SetVerticesDirty(); } base.Update();
        }
        void Truena()
        {
            rayos.Clear(); fuerza = Random.Range(0.75f, 1.1f); void Uno(Vector2 a, Vector2 b, float prob, float sube) { if (Random.value > prob) return; var p = new Vector2[8]; for (int i = 0; i < 8; i++) { float k = i / 7f, c = Mathf.Sin(k * Mathf.PI); p[i] = Vector2.Lerp(a, b, k) + new Vector2(Random.Range(-0.012f, 0.012f), Random.Range(-0.004f, 0.006f) + sube * c) * (i is 0 or 7 ? 0 : 1); } rayos.Add(p); }
            Uno(BB, B0, 0.9f, 0.012f); Uno(BB, BA, 0.7f, 0.004f); Uno(BA, B0, 0.8f, 0.006f); Uno(BB, Nube + new Vector2(0, 0.012f), 0.5f, 0.004f); Uno(B0, AletaA, 0.35f, 0.006f);
        }
        static float Frac(float v) => v - Mathf.Floor(v);
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); var r = rectTransform.rect; float w = r.width; Vector2 A(Vector2 p) => new(r.xMin + p.x * r.width, r.yMin + p.y * r.height);
            if (tipo == 2)
            {
                foreach (var p in rayos) for (int i = 0; i < 7; i++) { Vector2 a = A(p[i]), b = A(p[i + 1]), d = b - a, n = new Vector2(-d.y, d.x).normalized * (w * 0.022f); Cuadro(vh, (a + b) * 0.5f, d * 0.54f, n, Paleta.A(i % 2 == 0 ? new Color(0.62f, 0.94f, 1) : new Color(0.78f, 0.80f, 1), Mathf.Clamp01(fuerza))); }
                return;
            }
            int cuantas = tipo == 0 ? 22 : 26;
            for (int i = 0; i < cuantas; i++)
            {
                float a = Frac(i * 0.7548777f), b = Frac(i * 0.5698403f), c = Frac(i * 0.3183099f), vida = 1.5f + 1.3f * b, k = Frac(t / vida + a); int vuelta = Mathf.FloorToInt(t / vida + a); float z = Frac(Mathf.Sin(i * 12.99f + vuelta * 78.23f) * 43758.5f); Vector2 p; float s; Color col;
                if (tipo == 0) { bool boca = i % 3 == 0; p = new Vector2(boca ? 0.822f : 0.60f + 0.11f * z, boca ? 0.60f : 0.585f) + new Vector2(0.035f * Mathf.Sin(t * 1.7f + i) * k + (z - 0.5f) * 0.05f * k, 0.105f * k); s = w * (0.0050f + 0.0055f * c); col = Color.Lerp(new Color(1, 0.92f, 0.5f), new Color(1, 0.25f, 0.05f), k); col.a = Mathf.Clamp01((1 - k) * 2.2f) * Mathf.Clamp01(k * 10); }
                else if (i % 4 == 0) { p = new Vector2(0.575f + 0.115f * z + 0.006f * Mathf.Sin(t * 5 + i), 0.552f + 0.046f * k); s = w * (0.0035f + 0.0035f * c); col = new Color(0.85f, 1, 1, 0.85f * Mathf.Clamp01(k * 8) * Mathf.Clamp01((1 - k) * 8)); } // burbujas de la pecera
                else { float q = k * vida * 0.75f, x0 = 0.665f + 0.21f * z, lado = (c - 0.35f) * 0.16f; p = new Vector2(x0 + lado * q, 0.590f - 0.010f * Mathf.Abs(z - 0.4f) + 0.052f * q - 0.060f * q * q); s = w * (0.0036f + 0.0050f * b); col = new Color(0.72f, 0.95f, 1, 0.9f * Mathf.Clamp01((1 - k) * 3)); }
                Cuadro(vh, A(p), new Vector2(s, 0), new Vector2(0, s * (tipo == 1 && i % 4 != 0 ? 1.35f : 1)), col);
            }
        }
    }
}
