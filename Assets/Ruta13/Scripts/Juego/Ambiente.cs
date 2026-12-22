using System.Collections.Generic;
using Ruta13.Nucleo;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Ruta13.Juego
{
    /// El mundo alrededor del tablero: terreno, terminal o casa de llegada, palmas, cafetos, cascada, lomas,
    /// luces de farol, luciernagas, lluvia y bruma. Cambia por capitulo.
    public sealed class Ambiente : MonoBehaviour
    {
        public struct Clima
        {
            public Color luna, ambienteAlto, ambienteMedio, ambienteBajo, bruma, pasto; public float luzLuna, lluvia, exposicion, luciernagas;
        }

        static Clima C(string luna, float luz, string a, string m, string b, string bruma, string pasto, float lluvia, float luci) => new()
        { luna = Paleta.H(luna), luzLuna = luz, ambienteAlto = Paleta.H(a), ambienteMedio = Paleta.H(m), ambienteBajo = Paleta.H(b), bruma = Paleta.H(bruma), pasto = Paleta.H(pasto), lluvia = lluvia, luciernagas = luci, exposicion = 0.15f };

        // Diez capitulos de una sola noche: lluvia al empezar, cielo que se abre, amanecer que se insinua al final.
        public static readonly Clima[] Climas =
        {
            C("#A9C4FF", 1.15f, "#4D72B8", "#3B5E86", "#2A3B3E", "#16325E", "#FFFFFF", 0.55f, 0.3f),
            C("#B5CCFF", 1.25f, "#5479B5", "#436B7E", "#2E4236", "#1B3F5C", "#F4FFE4", 0.0f, 1f),
            C("#9FC4FF", 1.10f, "#4670B5", "#356082", "#26393D", "#123A5E", "#E6FFF2", 0.35f, 0.4f),
            C("#C2CCFF", 1.20f, "#5A70B8", "#4A5E86", "#383A44", "#24305E", "#FFF6E0", 0.0f, 0.6f),
            C("#B0D0FF", 1.25f, "#4F7CC0", "#3F6A8C", "#2C4040", "#15406A", "#EFFFE8", 0.0f, 0.8f),
            C("#8FB0E8", 0.95f, "#3C5C9C", "#304F74", "#222F38", "#0E2748", "#DDEBFF", 0.8f, 0.1f),
            C("#C0D2FF", 1.30f, "#5C80C4", "#4A7088", "#324638", "#1E4468", "#FAFFE2", 0.0f, 1f),
            C("#B8BEF2", 1.15f, "#5664AE", "#46587E", "#33363E", "#262E5A", "#FFF2D8", 0.15f, 0.5f),
            C("#A4D2FF", 1.25f, "#4A80C6", "#3A7090", "#2A4444", "#124A72", "#E2FFF4", 0.25f, 0.7f),
            C("#D6C4F4", 1.35f, "#7A78C4", "#6A6C92", "#4A4448", "#4A4078", "#FFF4E0", 0.0f, 1f),
        };

        // Otros cielos: las temporadas siguientes ya no son una sola noche.
        static readonly Clima Alba = C("#FFD2B0", 1.30f, "#8C9CD0", "#8F8A9C", "#4E4A46", "#E9AE92", "#FFFFFF", 0, 0.2f), Dia = C("#FFF4E0", 1.55f, "#9DBDE4", "#8FA8B4", "#565E4C", "#A9CFE8", "#FFFFFF", 0, 0), Tarde = C("#FFD596", 1.50f, "#A4AFD6", "#A0958E", "#564C3E", "#F2BE86", "#FFFFFF", 0, 0.1f),
            Ocaso = C("#FF9F70", 1.35f, "#7A76B4", "#86687E", "#483A40", "#D9735F", "#FFFFFF", 0, 0.5f), Azul = C("#A9C2FF", 1.20f, "#5A74BC", "#4A5F8C", "#33394A", "#27406E", "#FFFFFF", 0, 1f), Estrellas = C("#C8C8FF", 1.30f, "#5C62B0", "#4E5684", "#34364A", "#1C1F52", "#FFFFFF", 0, 0.8f), Aguacero = C("#9DB6D8", 1.05f, "#506C94", "#46607A", "#2E3A40", "#2A4658", "#FFFFFF", 0.85f, 0);
        static readonly Clima[] Curvas =
        {
            C("#9FC2C8", 0.80f, "#35545E", "#2A434A", "#1A2426", "#16302F", "#FFFFFF", 0, 0.25f), C("#A6B8D8", 0.78f, "#39496E", "#2C3A54", "#1B2028", "#182440", "#FFFFFF", 0, 0.15f), C("#8FA8B8", 0.72f, "#2F4656", "#263844", "#181F24", "#1A2C36", "#FFFFFF", 0.95f, 0), C("#A8C0B0", 0.78f, "#3A5448", "#2E423A", "#1B2420", "#1E3A2C", "#FFFFFF", 0, 0.5f), C("#B8A8C8", 0.80f, "#4A3E66", "#3A3250", "#221E2C", "#2E2148", "#FFFFFF", 0, 0.2f)
        };
        // Segunda parte de la curva: de la noche cerrada al sol.
        static readonly Clima[] Vueltas =
        {
            C("#A6C2D8", 0.90f, "#3F5E78", "#32495C", "#202A30", "#1C3848", "#FFFFFF", 0, 0.7f), C("#B4C4F0", 1.00f, "#5064A0", "#43527C", "#2A2E40", "#2A3A6C", "#FFFFFF", 0, 0.8f), C("#D8BCE8", 1.10f, "#7A70B4", "#6A628C", "#3C3846", "#6A5890", "#FFFFFF", 0, 0.6f), C("#FFC09C", 1.22f, "#8C8CC4", "#8C7C94", "#4C4246", "#D08A88", "#FFFFFF", 0, 0.3f), Alba
        };
        // Ruta 3013: noches de neon, y al final la misma noche de la que se salio.
        static readonly Clima[] Futuros =
        {
            C("#A8C8FF", 1.15f, "#4A62C0", "#3C4C94", "#262A4C", "#231F66", "#FFFFFF", 0, 0.9f), // El hueco: violeta hondo
            C("#FFD9B8", 1.20f, "#6C66C4", "#5C5494", "#33304E", "#3A2A7A", "#FFFFFF", 0, 0.8f), // Aqui terminal: luz de farol
            C("#9FE0FF", 1.20f, "#3F7CC4", "#34628E", "#22384A", "#0E4470", "#FFFFFF", 0, 0.9f), // El costal: turquesa
            C("#FFC4D8", 1.20f, "#8A64B8", "#70568E", "#3A2E48", "#6E3480", "#FFFFFF", 0, 0.6f), // Trancon en el aire: magenta de avisos
            C("#9CB0FF", 1.05f, "#3E4CA8", "#323C80", "#1E2042", "#150F4A", "#FFFFFF", 0, 0.8f), // Fuera de turno: la mas oscura
            C("#E0C8FF", 1.25f, "#7A68C8", "#64589C", "#363050", "#48308C", "#FFFFFF", 0, 0.7f), // El museo: lila claro
            C("#B0FFE8", 1.20f, "#3E8C9C", "#347078", "#22403F", "#0F5460", "#FFFFFF", 0, 1f),   // Los turnos: verde agua
            C("#C8B0FF", 1.10f, "#5A48B8", "#46388C", "#241E48", "#1C0E54", "#FFFFFF", 0, 1f),   // La noche de los huecos
            C("#FFD0A8", 1.20f, "#8A6CB0", "#785C8C", "#40344A", "#7A3C74", "#FFFFFF", 0, 0.8f), // El cajon: la mas calida
            C("#A9C4FF", 1.15f, "#4D72B8", "#3B5E86", "#2A3B3E", "#16325E", "#FFFFFF", 0, 1f),   // El mismo hueco: casi la noche del nivel 1
        };
        static readonly Clima[] T2 = { Alba, Dia, Tarde, Ocaso, Azul, Estrellas, Aguacero, Ocaso, Azul, Alba }, T3 = { Dia, Alba, Dia, Tarde, Ocaso, Dia, Estrellas, Tarde, Aguacero, Azul }, T4 = { Alba, Dia, Tarde, Estrellas, Dia, Ocaso, Dia, Tarde, Dia, Estrellas, Ocaso, Aguacero, Azul, Estrellas, Alba };
        public static Clima ClimaDe(Viaje v, int cap) => v == Viaje.Futuro ? Futuros[Mathf.Clamp(cap - 1, 0, 9)] : v == Viaje.Curva32 ? (cap > 10 ? Vueltas[Mathf.Clamp(cap - 11, 0, 4)] : Curvas[Mathf.Max(0, cap - 1) % Curvas.Length]) : cap <= 10 ? Climas[Mathf.Clamp(cap - 1, 0, 9)] : cap <= 20 ? T2[cap - 11] : cap <= 40 ? T3[(cap - 21) % 10] : T4[Mathf.Clamp(cap - 41, 0, 14)];
        static float Claridad(Clima c) => Mathf.InverseLerp(0.42f, 0.72f, c.ambienteAlto.grayscale);

        Transform raiz; Light luna; readonly List<Transform> niebla = new(); ParticleSystem lluvia;
        static VolumeProfile perfil; bool Tablero_Terror, Tablero_Futuro;

        public void Luces()
        {
            if (luna) return;
            var g = new GameObject("Luna"); g.transform.SetParent(transform, false); luna = g.AddComponent<Light>(); luna.type = LightType.Directional; luna.shadows = LightShadows.None; RenderSettings.sun = luna;
            g.transform.rotation = Quaternion.LookRotation(new Vector3(0.42f, -1f, 0.38f));
            var v = new GameObject("Color").AddComponent<Volume>(); v.transform.SetParent(transform, false); v.isGlobal = true;
            if (!perfil)
            {
                perfil = ScriptableObject.CreateInstance<VolumeProfile>(); perfil.hideFlags = HideFlags.HideAndDontSave;
                var b = perfil.Add<Bloom>(true); b.threshold.value = 0.92f; b.intensity.value = 0.75f; b.scatter.value = 0.62f; b.tint.value = Color.white;
                var c = perfil.Add<ColorAdjustments>(true); c.contrast.value = 18; c.saturation.value = 6; c.postExposure.value = 0.15f;
                var t = perfil.Add<Tonemapping>(true); t.mode.value = TonemappingMode.Neutral;
            }
            v.sharedProfile = perfil;
        }

        public static void Aplicar(Clima c, Light luna)
        {
            // La noche tine, pero sin lavar de azul el asfalto ni la hierba.
            static Color Menos(Color k, float q) { float g = k.r * 0.3f + k.g * 0.55f + k.b * 0.15f; return Color.Lerp(k, new Color(g, g, g, k.a), q); }
            if (luna) { luna.color = Menos(c.luna, 0.45f); luna.intensity = c.luzLuna; }
            RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = Menos(c.ambienteAlto, 0.5f); RenderSettings.ambientEquatorColor = Menos(c.ambienteMedio, 0.5f); RenderSettings.ambientGroundColor = Menos(c.ambienteBajo, 0.3f);
            RenderSettings.fog = false; RenderSettings.reflectionIntensity = 0.6f;
            if (perfil && perfil.TryGet<ColorAdjustments>(out var a)) a.postExposure.value = c.exposicion;
            Shader.SetGlobalVector("_R13_Rafaga", new Vector4(1, 1, 0, 0));
        }

        readonly List<Material> propios = new(); Material Propio(Material m) { propios.Add(m); return m; }
        public void Quitar() { foreach (var m in propios) if (m) Destroy(m); propios.Clear(); if (raiz) Destroy(raiz.gameObject); niebla.Clear(); faroles.Clear(); halos.Clear(); encendido = pide = 1; }

        float encendido = 1, pide = 1; readonly List<(Light l, float f)> faroles = new(); readonly List<(Material m, Color c)> halos = new(); float capVisto = -1;
        /// Donde se para la gente frente a la casa de llegada.
        public static Vector3 Puerta { get; private set; }
        /// Sube la luz de los faroles de la llegada.
        public void Encender() { pide = 1.9f; }
        /// Solo clima, sin escenario (mapa).
        public void Solo(Viaje v, float c) { Luces(); Quitar(); capVisto = -1; Hacia(v, c); }
        /// Lleva el clima poco a poco hacia el de un capitulo.
        public void Hacia(Viaje v, float c)
        {
            if (capVisto < 0 || Mathf.Abs(capVisto - c) > 3) capVisto = c; capVisto = Mathf.MoveTowards(capVisto, c, Time.unscaledDeltaTime * 1.5f); int a = Mathf.Clamp((int)capVisto, 1, Viajes.Capitulos(v)), b = Mathf.Min(Viajes.Capitulos(v), a + 1); float t = Mathf.Clamp01(capVisto - a); var x = ClimaDe(v, a); var y = ClimaDe(v, b);
            Aplicar(new Clima { luna = Color.Lerp(x.luna, y.luna, t), luzLuna = Mathf.Lerp(x.luzLuna, y.luzLuna, t), ambienteAlto = Color.Lerp(x.ambienteAlto, y.ambienteAlto, t), ambienteMedio = Color.Lerp(x.ambienteMedio, y.ambienteMedio, t), ambienteBajo = Color.Lerp(x.ambienteBajo, y.ambienteBajo, t), exposicion = 0.15f }, luna); Shader.SetGlobalColor("_R13_Bruma", Paleta.A(Color.Lerp(x.bruma, y.bruma, t), v == Viaje.Historia && a > 9 ? 0.62f : 0.97f));
        }

        public void Montar(Nivel n, float medioAncho, float norte, float sur, bool llegada = true)
        {
            Luces(); Quitar(); raiz = new GameObject("Alrededores").transform; raiz.SetParent(transform, false);
            var cl = ClimaDe(n.Viaje, n.Capitulo); if (n.EsExtra) cl = Climas[Mathf.Clamp(n.Capitulo - 1, 0, 9)]; var ps = Paisaje.De(n); Tablero_Terror = ps.Terror; Tablero_Futuro = n.Viaje == Viaje.Futuro; Aplicar(cl, luna); var azar = new System.Random(n.Id.GetHashCode2() ^ 0x5f3);
            float w = n.Ancho * 0.5f, h = n.Alto * 0.5f; float R(float a, float b) => a + (float)azar.NextDouble() * (b - a);
            Shader.SetGlobalColor("_R13_Bruma", Paleta.A(cl.bruma, Mathf.Lerp(0.94f, 0.62f, Claridad(cl)))); Shader.SetGlobalVector("_R13_BrumaZ", new Vector4(h + 0.7f, h + 3.6f, 0, 0));

            Terreno(n, medioAncho, norte, sur);
            // Llegada: la terminal (o casa) detras de la bandera.
            var meta = new Vector3(n.Meta % n.Ancho - (n.Ancho - 1) * 0.5f, 0, (n.Alto - 1) * 0.5f);
            float escalaCasa = Mathf.Lerp(0.8f, 0.96f, (n.Ancho - 3) / 4f), tope = Mathf.Min(w - 0.5f, medioAncho - 1.1f * escalaCasa), casaX = Mathf.Clamp(meta.x, -tope, tope); var casa = new Vector3(casaX, 0, h + 0.62f); Puerta = new Vector3(casaX, 0, h + 0.04f);
            if (llegada) CatalogoArte.Crear(ps.ConRespaldo(ps.Llegada, "Terminal"), raiz, casa, 0, escalaCasa);
            if (llegada) { Farol(casa + new Vector3(-0.6f, 0.95f, -0.95f), 1.9f, 0.62f, false); Farol(casa + new Vector3(0.6f, 0.95f, -0.95f), 1.9f, 0.62f, false); Resplandor(casa + new Vector3(0, 0.3f, -0.55f), 2.6f); }

            // Fondo hacia el norte: lomas con surcos y palmas de cera.
            for (int i = 0; i < 5; i++) CatalogoArte.Crear(ps.ConRespaldo(ps.Lomas[i % ps.Lomas.Length], "Loma"), raiz, new Vector3(-medioAncho * 1.1f + i * medioAncho * 0.55f + R(-.3f, .3f), -0.15f, h + 2.1f + R(0, 0.5f) + (i % 2) * 0.55f), R(-25, 25), R(1.0f, 1.5f));
            int palmas = 4 + azar.Next(3); for (int i = 0; i < palmas; i++)
            {
                float x = R(-medioAncho, medioAncho); if (Mathf.Abs(x - casaX) < 1.0f) x = casaX + Mathf.Sign(x - casaX + 0.01f) * R(1.05f, 1.6f);
                CatalogoArte.Crear(ps.ConRespaldo(ps.Altos[i % ps.Altos.Length], ps.Terror ? "Deco_Arbol" : "Palma_Cera_" + "ABC"[i % 3]), raiz, new Vector3(x, 0, h + R(0.5f, 1.5f)), R(0, 360), R(0.75f, 1.0f));
            }
            // Orillas: risco con cascada a la izquierda cuando cabe, matas y rocas a los lados.
            float margen = medioAncho - w;
            bool lateral = margen > 0.45f && ps.Lateral != null && CatalogoArte.Hay(ps.Lateral); if (lateral) CatalogoArte.Crear(ps.Lateral, raiz, new Vector3(-w - Mathf.Min(margen * 0.75f, 1.0f), 0, h * 0.35f), 0, Mathf.Clamp(margen, 0.7f, 1.15f));
            for (int lado = -1; lado <= 1; lado += 2)
                for (float z = -h - 0.5f; z < h; z += R(0.5f, 0.9f))
                { float x = lado * (w + R(0.34f, Mathf.Max(0.4f, margen))); if (lado < 0 && lateral && z > -h * 0.25f) continue; CatalogoArte.Crear(ps.Uno(ps.Bajos, azar), raiz, new Vector3(x, 0, z), R(-40, 40), R(0.75f, 1.05f)); }
            for (float x = -medioAncho; x < medioAncho; x += R(0.45f, 0.8f)) CatalogoArte.Crear(ps.Uno(ps.Bajos, azar), raiz, new Vector3(x, 0, -h - R(0.45f, 0.9f)), R(-40, 40), R(0.8f, 1.1f));
            // Primer plano: cafetos grandes con cerezas en las esquinas de abajo, por fuera del tablero.
            float zf = -h - 1.15f; string fr = ps.ConRespaldo(ps.Frente, ps.Terror ? "Deco_Arbol" : "Cafeto_Grande"); CatalogoArte.Crear(fr, raiz, new Vector3(medioAncho * 0.93f, 0, zf), 20, 1.1f); CatalogoArte.Crear(fr, raiz, new Vector3(-medioAncho * 0.98f, 0, zf - 0.15f), 200, 0.95f);
            // Mas abajo, la pradera: algunas matas sueltas; y florecitas por todo el campo, nunca dentro del tablero ni en la puerta.
            for (float z = -h - 1.7f; z > sur - 0.4f; z -= R(0.75f, 1.05f)) for (int lado = -1; lado <= 1; lado += 2) CatalogoArte.Crear(ps.Uno(ps.Bajos, azar), raiz, new Vector3(lado * R(medioAncho * 0.30f, medioAncho * 1.02f), 0, z), R(-60, 60), R(0.8f, 1.1f));
            float x0 = medioAncho + 0.2f, z0 = sur - 0.3f, z1 = h + 1.5f; int riego = Mathf.Min(46, Mathf.RoundToInt((2 * x0 * (z1 - z0) - 4 * w * h) * ps.Riego)); for (int i = 0, k = 0; i < riego && k < riego * 6; k++)
            { var p = new Vector3(R(-x0, x0), 0, R(z0, z1)); if (Mathf.Abs(p.x) < w + 0.30f && Mathf.Abs(p.z) < h + 0.24f || p.z > h && Mathf.Abs(p.x - casaX) < 1.25f) continue; CatalogoArte.Crear(ps.ConRespaldo(ps.Flores[i % ps.Flores.Length], "Flores_Suelo_A"), raiz, p, R(0, 360), R(0.9f, 1.35f)); i++; }
            var junto = Juntar.Todo(raiz); if (junto) ps.Vestir(junto); Niebla(medioAncho, h, cl); if (ps.Terror) Bancos(medioAncho, h, cl); float claro = Claridad(cl); foreach (var (hm, hc) in halos) hm.SetColor("_BaseColor", hc * (1 - 0.75f * claro)); if (!Opciones.MovimientoReducido) Luciernagas(medioAncho, h, cl); if (cl.lluvia > 0.01f && !Opciones.MovimientoReducido) Lluvia(medioAncho, norte, sur, cl.lluvia);
        }

        void Terreno(Nivel n, float mw, float norte, float sur)
        {
            // Plano grande con la misma hierba del suelo, con hueco para el tablero.
            float w = n.Ancho * 0.5f, h = n.Alto * 0.5f, X = mw + 1.5f, N = norte + 2, S = sur - 2; var mat = CatalogoArte.Material("M_Hierba");
            var v = new List<Vector3>(); var t = new List<int>(); var c = new List<Color32>(); var uv = new List<Vector2>();
            void Q(float x0, float z0, float x1, float z1)
            { int nx = Mathf.Max(1, Mathf.CeilToInt((x1 - x0) / 1f)), nz = Mathf.Max(1, Mathf.CeilToInt((z1 - z0) / 1f)); for (int i = 0; i < nx; i++) for (int j = 0; j < nz; j++) { int k = v.Count; float a = Mathf.Lerp(x0, x1, i / (float)nx), b = Mathf.Lerp(x0, x1, (i + 1f) / nx), d = Mathf.Lerp(z0, z1, j / (float)nz), e = Mathf.Lerp(z0, z1, (j + 1f) / nz); v.Add(new Vector3(a, 0, d)); v.Add(new Vector3(a, 0, e)); v.Add(new Vector3(b, 0, e)); v.Add(new Vector3(b, 0, d)); for (int q = 0; q < 4; q++) { c.Add(new Color32(235, 235, 235, 255)); var p = v[k + q]; uv.Add(new Vector2(p.x, p.z)); } t.Add(k); t.Add(k + 1); t.Add(k + 2); t.Add(k); t.Add(k + 2); t.Add(k + 3); } }
            Q(-X, h, X, N); Q(-X, S, X, -h); Q(-X, -h, -w, h); Q(w, -h, X, h);
            var m = new Mesh { name = "Terreno", hideFlags = HideFlags.DontSave }; m.SetVertices(v); m.SetColors(c); m.SetUVs(0, uv); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateTangents(); m.RecalculateBounds();
            var g = new GameObject("Terreno"); g.transform.SetParent(raiz, false); g.AddComponent<SueltaMalla>(); g.AddComponent<MeshFilter>().sharedMesh = m; g.AddComponent<MeshRenderer>().sharedMaterial = mat;
        }

        /// Brillo suave sobre la fachada, sin quemar las paredes; crece al llegar.
        void Resplandor(Vector3 p, float tam) { var m = Propio(Formas.Luz(Formas.Halo, Paleta.A(Paleta.H("#FF9A3C"), 0.13f), 1f, 0.1f)); Formas.Destello(raiz, p, tam, m, "Resplandor"); halos.Add((m, m.GetColor("_BaseColor"))); }

        /// Luz puntual calida con su halo.
        public Light Farol(Vector3 p, float alcance, float fuerza, bool halo)
        {
            var g = new GameObject("Farol"); g.transform.SetParent(raiz, false); g.transform.localPosition = p; var l = g.AddComponent<Light>(); l.type = LightType.Point; l.color = Paleta.H("#FFA45E"); l.range = alcance; l.intensity = fuerza; l.shadows = LightShadows.None; faroles.Add((l, fuerza));
            if (halo) { var m = Propio(Formas.Luz(Formas.Halo, Paleta.A(Paleta.H("#FFB05A"), 0.34f), 1f, 0.12f)); Formas.Destello(g.transform, Vector3.zero, 1.1f, m); halos.Add((m, m.GetColor("_BaseColor"))); } return l;
        }

        void Niebla(float mw, float h, Clima c)
        {
            var m = Propio(Formas.Luz(Formas.Halo, Paleta.A(Color.Lerp(c.bruma, Color.white, 0.35f), 0.22f)));
            for (int i = 0; i < 7; i++)
            {
                var t = Formas.Destello(raiz, new Vector3(Random.Range(-mw, mw), 1.2f, h + 0.6f + i * 0.35f), 1, m, "Niebla"); t.localScale = new Vector3(Random.Range(3f, 5f), 1, Random.Range(0.8f, 1.4f)); niebla.Add(t);
            }
        }

        /// En la curva la niebla tambien se mete por los lados del tablero, baja y despacio.
        void Bancos(float mw, float h, Clima c)
        {
            var m = Propio(Formas.Luz(Formas.Halo, Paleta.A(Color.Lerp(c.bruma, Color.white, 0.28f), 0.16f))); for (int i = 0; i < 8; i++) { var t = Formas.Destello(raiz, new Vector3(Random.Range(-mw, mw), 0.5f, Mathf.Lerp(-h - 1, h, i / 7f)), 1, m, "Banco"); t.localScale = new Vector3(Random.Range(2.4f, 4.2f), 1, Random.Range(0.7f, 1.2f)); niebla.Add(t); }
        }

        void Luciernagas(float mw, float h, Clima c)
        {
            if (c.luciernagas <= 0) return; var g = new GameObject("Luciernagas"); g.transform.SetParent(raiz, false); g.transform.localPosition = new Vector3(0, 0.6f, 0); var p = g.AddComponent<ParticleSystem>();
            var m = p.main; m.startLifetime = new ParticleSystem.MinMaxCurve(4, 8); m.startSpeed = 0.05f; m.startSize = new ParticleSystem.MinMaxCurve(0.05f, 0.11f); m.startColor = Tablero_Futuro ? new ParticleSystem.MinMaxGradient(Paleta.H("#6FE9FF"), Paleta.H("#FF8AE0")) : Tablero_Terror ? new ParticleSystem.MinMaxGradient(Paleta.H("#7FE0D0"), Paleta.H("#9FB8FF")) : new ParticleSystem.MinMaxGradient(Paleta.H("#FFD76A"), Paleta.H("#D8FF8A")); m.maxParticles = 40; m.prewarm = true;
            var e = p.emission; e.rateOverTime = 4.5f * c.luciernagas; var s = p.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(mw * 2, 0.4f, h * 2 + 3);
            var n = p.noise; n.enabled = true; n.strength = 0.22f; n.frequency = 0.4f; var col = p.colorOverLifetime; col.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(0.9f, 0.2f), new GradientAlphaKey(0.2f, 0.45f), new GradientAlphaKey(0.9f, 0.7f), new GradientAlphaKey(0, 1) }); col.color = gr;
            g.GetComponent<ParticleSystemRenderer>().sharedMaterial = Propio(Formas.Luz(Formas.Halo, Color.white, 1.3f));
        }

        void Lluvia(float mw, float norte, float sur, float k)
        {
            var g = new GameObject("Lluvia"); g.transform.SetParent(raiz, false); g.transform.localPosition = new Vector3(0, 0.04f, (norte + sur) * 0.5f); var p = g.AddComponent<ParticleSystem>(); lluvia = p;
            var m = p.main; m.startLifetime = 0.5f; m.startSpeed = 0; m.startSize = new ParticleSystem.MinMaxCurve(0.05f, 0.12f); m.startColor = new Color(0.75f, 0.87f, 1, 0.5f); m.maxParticles = 220; m.startRotation3D = false;
            var e = p.emission; e.rateOverTime = 230 * k; var s = p.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(mw * 2, 0.01f, norte - sur); var z = p.sizeOverLifetime; z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.EaseInOut(0, 0.15f, 1, 1));
            var col = p.colorOverLifetime; col.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0) }, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(0, 1) }); col.color = gr;
            var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = Propio(Formas.Luz(Formas.Gota, Color.white)); r.renderMode = ParticleSystemRenderMode.HorizontalBillboard;
        }

        void Update()
        {
            if (!Mathf.Approximately(encendido, pide)) { encendido = Mathf.MoveTowards(encendido, pide, Time.deltaTime * 1.6f); foreach (var (l, f) in faroles) if (l) l.intensity = f * encendido; foreach (var (m, c) in halos) if (m) m.SetColor("_BaseColor", c * Mathf.Lerp(1, encendido, 0.7f)); }
            if (!Opciones.MovimientoReducido) for (int i = 0; i < niebla.Count; i++) if (niebla[i]) { var p = niebla[i].localPosition; p.x += Time.deltaTime * (0.05f + 0.02f * i) * (i % 2 == 0 ? 1 : -1); if (Mathf.Abs(p.x) > 6) p.x = -Mathf.Sign(p.x) * 6; niebla[i].localPosition = p; }
        }
    }
}
