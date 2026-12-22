using System.Collections.Generic;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// La ruta entera en 3D: una carretera que sube por la montana, con un paradero por nivel.
    /// Solo existen los capitulos cercanos a la camara.
    public sealed class MapaMundo : MonoBehaviour
    {
        /// Entre dos temporadas hay mas carretera: cabe la terminal, la caseta y el letrero.
        const float Frontera = 2.8f; public const float Paso = 1.32f, Hueco = 3.1f, Radio = 0.33f; public const float MedioAncho = 2.45f;
        static Material aquiMat; sealed class Tramo { public GameObject raiz; } readonly Dictionary<int, Tramo> vivos = new(); BusVista bus; Transform halo; float limite; Progreso P; string siguiente;
        public Viaje Viaje { get; private set; } bool Normal => Viaje == Viaje.Historia; Mundo M => Mundo.De(Viaje); int Ultimo => Viajes.Niveles(Viaje) - 1; int Caps => Viajes.Capitulos(Viaje);

        // ---- por donde va la carretera: nodo de cada nivel y comienzo de cada capitulo
        sealed class Plano { public Vector3[] nodo; public float[] z; }
        static readonly Plano[] planos = new Plano[3];
        static Plano PlanoDe(Viaje v)
        {
            var p = planos[(int)v]; if (p != null) return p; int n = Viajes.Niveles(v), caps = Viajes.Capitulos(v); p = new Plano { nodo = new Vector3[n], z = new float[caps + 2] }; float f = (int)v * 0.8f, corre = 0;
            for (int c = 1; c <= caps; c++) { var (a, b) = Viajes.Rango(v, c); if (c > 1) corre += Hueco; if (v == Viaje.Historia && c > 1 && Viajes.TemporadaDelCapitulo(c).PrimerCapitulo == c) corre += Frontera; for (int i = a - 1; i < b; i++) p.nodo[i] = new Vector3(Mathf.Sin(i * 0.93f + (c - 1) * 1.4f + f) * 1.28f + Mathf.Sin(i * 0.37f + f) * 0.28f, 0, i * Paso + corre); p.z[c] = p.nodo[a - 1].z - (c == 1 ? 2.3f : Hueco * 0.55f); }
            p.z[caps + 1] = p.nodo[n - 1].z + 7; return planos[(int)v] = p;
        }
        public static Vector3 Nodo(Viaje v, int i) { var p = PlanoDe(v); return p.nodo[Mathf.Clamp(i, 0, p.nodo.Length - 1)]; }
        Vector3 Nodo(int i) => Nodo(Viaje, i);
        /// Ruta extra: un desvio al lado del ultimo nivel de los diez primeros capitulos.
        public static Vector3 NodoExtra(int c) { var p = Nodo(Viaje.Historia, Viajes.Rango(Viaje.Historia, c).hasta - 1); return new Vector3(p.x > 0 ? -1.62f : 1.62f, 0, p.z + 0.95f); }
        public static float FinDe(Viaje v) => Nodo(v, Viajes.Niveles(v) - 1).z;
        public static float ZCapitulo(Viaje v, int c) => PlanoDe(v).z[c]; float ZCapitulo(int c) => PlanoDe(Viaje).z[c];
        public static int CapituloEn(Viaje v, float z) { var p = PlanoDe(v).z; int a = 1, b = Viajes.Capitulos(v); while (a < b) { int m = (a + b + 1) / 2; if (p[m] <= z) a = m; else b = m - 1; } return a; }
        static Paisaje PaisajeDe(Viaje v, int c) => Paisaje.De(Datos.P.BuscarNivel(Viajes.Id(v, Viajes.Rango(v, c).desde)));

        public static MapaMundo Crear(Viaje v) { var m = new GameObject("Mapa").AddComponent<MapaMundo>(); m.Viaje = v; m.Armar(); return m; }
        void Armar()
        {
            P = Datos.P; siguiente = P.Proximo(Viaje); int abiertos = 1; for (int c = 2; c <= Caps; c++) if (P.CapituloAbierto(Viaje, c)) abiertos = c; else break; limite = abiertos == Caps ? FinDe(Viaje) + 8 : ZCapitulo(abiertos + 1) + (P.Superados(Viaje, abiertos) == Progreso.NivelesDe(Viaje, abiertos) ? 2.6f : 0.2f); int aqui = siguiente == null ? Ultimo : P.BuscarNivel(siguiente).Numero - 1; if (siguiente != null && !P.Abierto(siguiente) && aqui > 0) aqui--;
            var h = Formas.Destello(transform, Nodo(aqui) + Vector3.up * 0.03f, 1.5f, aquiMat ? aquiMat : aquiMat = Formas.Luz(Formas.Halo, Paleta.A(Paleta.Oro, 0.6f), 1.1f, 0.1f), "Aqui"); halo = h; bus = BusVista.Crear(transform, Datos.ModeloDe(P.Equipado)); var t = (Punto(aqui - 0.66f), Punto(aqui - 0.54f)); bus.transform.localPosition = t.Item1; bus.transform.localRotation = Quaternion.LookRotation(t.Item2 - t.Item1);
        }

        /// Punto de la carretera en el nivel fraccionario `i` (Catmull-Rom).
        Vector3 Punto(float i)
        {
            int k = Mathf.FloorToInt(i); float t = i - k; Vector3 N(int j) => j < 0 ? Nodo(0) + new Vector3(0.2f * j, 0, Paso * j) : j > Ultimo ? Nodo(Ultimo) + new Vector3(0, 0, Paso * (j - Ultimo)) : Nodo(j); Vector3 a = N(k - 1), b = N(k), c = N(k + 1), d = N(k + 2);
            return 0.5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
        }

        public void Ver(float z, float medioAlto)
        {
            Shader.SetGlobalVector("_R13_BrumaZ", new Vector4(Mathf.Min(limite, z + medioAlto * 0.72f), Mathf.Min(limite + 2.2f, z + medioAlto * 1.25f), 0, 0)); for (int c = 1; c <= Caps; c++)
            {
                float a = ZCapitulo(c) - 1, b = ZCapitulo(c + 1) + 1; bool cerca = b > z - medioAlto - 1.5f && a < z + medioAlto + 1.5f; if (cerca && !vivos.ContainsKey(c)) vivos[c] = Hacer(c); else if (!cerca && vivos.TryGetValue(c, out var t) && (b < z - medioAlto - 8 || a > z + medioAlto + 8)) { Destroy(t.raiz); vivos.Remove(c); }
            }
        }

        static readonly string[][] Temas =
        {
            new[] { "Deco_Cafetal_A", "Deco_Arbol", "Palma_Cera_A", "Deco_Flores", "Deco_Roca_A", "Deco_Guayacan", "Deco_Jardin" }, new[] { "Deco_Cafetal_A", "Deco_Cafetal_B", "Deco_Cafetal_A", "Deco_Casita", "Palma_Cera_B", "Deco_Heliconia", "Deco_Ocobo" }, new[] { "Deco_Roca_A", "Roca_Grande", "Deco_Arbol", "Deco_Roca_B", "Deco_Cafetal_B", "Deco_Heliconia", "Deco_Jardin", "Deco_Gualanday" }, new[] { "Deco_Casita", "Deco_Flores", "Deco_Casita", "Farol", "Deco_Arbol", "Deco_Cayena", "Deco_Guayacan", "Deco_Jardin" }, new[] { "Palma_Cera_A", "Deco_Arbol", "Deco_Roca_B", "Palma_Cera_C", "Deco_Flores", "Deco_Ocobo", "Deco_Jardin", "Deco_Guayacan" },
            new[] { "Deco_Roca_A", "Palma_Cera_B", "Deco_Arbol", "Roca_Grande", "Deco_Roca_B", "Deco_Guayacan", "Deco_Heliconia" }, new[] { "Deco_Casita", "Deco_Cafetal_A", "Farol", "Deco_Flores", "Deco_Cafetal_B", "Deco_Cayena", "Deco_Ocobo" }, new[] { "Deco_Derrumbe", "Deco_Arbol", "Deco_Roca_A", "Cerca", "Palma_Cera_C", "Deco_Gualanday", "Deco_Jardin" }, new[] { "Roca_Grande", "Deco_Arbol", "Deco_Cafetal_A", "Deco_Roca_B", "Deco_Flores", "Deco_Guayacan", "Deco_Heliconia" }, new[] { "Deco_Casita", "Deco_Flores", "Farol", "Deco_Cafetal_A", "Palma_Cera_A", "Deco_Ocobo", "Deco_Guayacan", "Deco_Jardin" },
        };

        Tramo Hacer(int c)
        {
            var g = new GameObject("Capitulo " + c); g.transform.SetParent(transform, false); var (desde, hasta) = Viajes.Rango(Viaje, c); int i0 = desde - 1, porCap = hasta - desde + 1; float z0 = ZCapitulo(c), z1 = ZCapitulo(c + 1); if (c == 1) z0 -= 7; var azar = new System.Random(c * 977 + (int)Viaje * 5); float R(float a, float b) => a + (float)azar.NextDouble() * (b - a); var ps = PaisajeDe(Viaje, c);
            Suelo(g.transform, z0, z1); Via(g.transform, c == 1 ? -5f : i0 - 1 + 0.55f, c == Caps ? Ultimo + 0.9f : i0 + porCap - 0.45f);
            // Adornos a los lados, sin pisar carretera, nodos ni el letrero.
            var ads = new Dictionary<int, Transform>(); Transform Ad(float z) { int k = Mathf.FloorToInt(z / 4); if (!ads.TryGetValue(k, out var a)) { ads[k] = a = new GameObject("Adornos " + k).transform; a.SetParent(g.transform, false); } return a; } // por franjas: lo que no se ve no se dibuja
            string[] tema; if (Normal && c <= 10) tema = Temas[c - 1]; else { var l = new List<string>(); foreach (var m in ps.Relleno) if (CatalogoArte.Hay(m)) l.Add(m); foreach (var m in ps.Altos) if (CatalogoArte.Hay(m)) l.Add(m); if (l.Count == 0) l.Add(Normal ? "Deco_Arbol" : "Deco_Roca_A"); tema = l.ToArray(); } int casas = 0; var puestos = new List<Vector3>(); for (int k = 0; k < 1100 && puestos.Count < 120; k++)
            {
                var p = new Vector3(R(-3.3f, 3.3f), 0, R(z0, z1)); bool mal = false; foreach (var q in puestos) if ((q - p).sqrMagnitude < 0.36f) { mal = true; break; } if (mal || Cerca(p, 0.74f) || Tapa(p, c, 1.35f) || Extra(c, p, 0.75f)) continue;
                string m = tema[azar.Next(tema.Length)]; if (m == "Deco_Casita" && ++casas > 5) m = "Deco_Cafetal_A"; if (!CatalogoArte.Hay(m)) m = "Deco_Roca_A"; bool alto = m.StartsWith("Palma") || m.StartsWith("Arbol_Seco") || m.StartsWith("Pino") || m.StartsWith("Cactus") || m.StartsWith("Frailejon") || m.StartsWith("Torre") || m.StartsWith("Deco_Antena");
                // Lo alto se proyecta hacia el norte: no puede tapar carretera, nodos ni letrero.
                if ((m == "Roca_Grande" || m == "Deco_Derrumbe" || m == "Deco_Casita") && (Cerca(p, 0.95f) || Cerca(p + new Vector3(0, 0, 0.5f), 0.75f) || Extra(c, p, 1.05f))) { if (m == "Deco_Casita") casas--; continue; } // lo ancho no pisa los numeros
                if (alto) { bool tapa = Tapa(p, c, 2.6f) || Extra(c, p + new Vector3(0, 0, 1), 1.1f); for (float k2 = 0.4f; k2 < (m.StartsWith("Palma") ? 2.6f : 1.9f) && !tapa; k2 += 0.35f) tapa = Cerca(p + new Vector3(0, 0, k2), 0.95f); if (tapa) continue; } puestos.Add(p); CatalogoArte.Crear(m, Ad(p.z), p, alto || m.StartsWith("Roca") ? R(0, 360) : R(-18, 18), R(0.8f, 1.1f));
            }
            // Florecitas por todo el campo, lejos de la carretera y de los numeros.
            int riego = Mathf.RoundToInt((z1 - z0) * 6.6f * ps.Riego * 0.62f); for (int k = 0, i = 0; k < riego * 4 && i < riego; k++) { var p = new Vector3(R(-2.9f, 2.9f), 0, R(z0, z1)); if (Cerca(p, 0.62f) || Tapa(p, c, 0.95f) || Extra(c, p, 0.6f)) continue; CatalogoArte.Crear(ps.ConRespaldo(ps.Flores[i % ps.Flores.Length], "Flores_Suelo_A"), Ad(p.z), p, R(0, 360), R(0.9f, 1.3f)); i++; }
            foreach (var a in ads.Values) { var j = Juntar.Todo(a); if (j) ps.Vestir(j); } ps.Vestir(g); if (Normal && (c == 3 || c == 9)) Rio(g.transform, Punto(i0 + 5.5f));
            if (Normal && Viajes.TemporadaDelCapitulo(c).UltimoCapitulo == c) { var f = Nodo(hasta - 1); if (c == Caps) CatalogoArte.Crear("Terminal", g.transform, f + new Vector3(0, 0, 1.55f), 0, 1.1f); else CatalogoArte.Crear(ps.ConRespaldo(ps.Llegada, "Terminal"), g.transform, new Vector3(f.x > 0 ? -1.75f : 1.75f, 0, f.z + (c == 10 ? 2.35f : 1.2f)), 0, 0.72f); }
            else if (!Normal && c == Caps) CatalogoArte.Crear(ps.ConRespaldo(ps.Llegada, "Terminal"), g.transform, Nodo(Ultimo) + new Vector3(0, 0, 1.6f), 0, 1.05f);
            var t = Normal ? Viajes.TemporadaDelCapitulo(c) : null; if (t != null && t.Numero > 1 && t.PrimerCapitulo == c) Caseta(g.transform, t.Numero, i0);
            Letreros(g.transform, c); return new Tramo { raiz = g };
        }
        bool Extra(int c, Vector3 p, float r) => Normal && c <= 10 && (p - NodoExtra(c)).magnitude < r;
        /// Temporada que se acaba de pagar: la talanquera sube delante del jugador.
        public static int SubePeaje;
        /// Entre temporada y temporada hay un peaje: la talanquera se levanta cuando ya se pago.
        void Caseta(Transform g, int temporada, int i0)
        {
            if (!CatalogoArte.Hay("Peaje")) return; float z = Nodo(i0).z - 3.2f, a = i0 - 1, b = i0; for (int k = 0; k < 20; k++) { float m = (a + b) / 2; if (Punto(m).z < z) a = m; else b = m; } var p = Punto(a); var o = CatalogoArte.Crear("Peaje", g, p, 0, 1); var d = Punto(a + 0.03f) - Punto(a - 0.03f); o.transform.localRotation = Quaternion.LookRotation(d); bool recien = SubePeaje == temporada; if (recien) SubePeaje = 0; if (P.TieneTemporada(temporada)) foreach (var t in o.GetComponentsInChildren<Transform>()) if (t.name.StartsWith("Barra")) { if (!recien) { t.localRotation = Quaternion.Euler(0, 0, 80); continue; } var barra = t; bool sono = false; this.Ir(1.1f, k => { if (!barra) return; if (!sono) { sono = true; Suena.Talanquera(); } barra.localRotation = Quaternion.Euler(0, 0, 80 * Anim.Rebote(k)); }, null, 1.1f); }
        }
        /// Algo con la base en `p` y `alto` metros hacia el norte se mete en el letrero de este capitulo o del siguiente.
        bool Tapa(Vector3 p, int c, float alto) { if (Normal && Viajes.TemporadaDelCapitulo(c).PrimerCapitulo == c && c > 1 && Mathf.Abs(p.z - Nodo(Viajes.Rango(Viaje, c).desde - 1).z + 3.4f) < 0.9f) return true; for (int k = c; k <= Mathf.Min(Caps, c + 1); k++) { float d = p.z - ZCapitulo(k) - 0.35f; if (d > -alto && d < 0.8f) return true; } return false; }
        bool Cerca(Vector3 p, float r) { int cap = CapituloEn(Viaje, p.z), k = Viajes.Rango(Viaje, cap).desde - 1 + Mathf.RoundToInt((p.z - Nodo(Viajes.Rango(Viaje, cap).desde - 1).z) / Paso); for (float i = Mathf.Max(-3, k - 5); i < k + 5; i += 0.25f) { var q = Punto(i); if (Mathf.Abs(q.z - p.z) < r && (q - p).sqrMagnitude < r * r) return true; } return false; }

        void Suelo(Transform g, float z0, float z1)
        {
            var t = new GameObject("Suelo"); t.transform.SetParent(g, false); const float X = 4; int n = Mathf.CeilToInt(z1 - z0); var v = new List<Vector3>(); var uv = new List<Vector2>(); var tr = new List<int>(); for (int j = 0; j <= n; j++) for (int i = 0; i <= 8; i++) { var p = new Vector3(-X + i, 0, Mathf.Lerp(z0, z1, j / (float)n)); v.Add(p); uv.Add(new Vector2(p.x, p.z)); }
            for (int j = 0; j < n; j++) for (int i = 0; i < 8; i++) { int k = j * 9 + i; tr.Add(k); tr.Add(k + 9); tr.Add(k + 10); tr.Add(k); tr.Add(k + 10); tr.Add(k + 1); } Malla(t, v, uv, tr, "M_Hierba");
        }
        static void Malla(GameObject g, List<Vector3> v, List<Vector2> uv, List<int> t, string mat) { var m = new Mesh { hideFlags = HideFlags.DontSave }; m.SetVertices(v); m.SetUVs(0, uv); var c = new Color32[v.Count]; for (int i = 0; i < c.Length; i++) c[i] = new Color32(240, 240, 240, 255); m.colors32 = c; m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateTangents(); m.RecalculateBounds(); g.AddComponent<MeshFilter>().sharedMesh = m; g.AddComponent<MeshRenderer>().sharedMaterial = CatalogoArte.Material(mat); g.AddComponent<SueltaMalla>(); }

        /// Carretera continua: asfalto, dos bordillos y la linea central.
        void Via(Transform g, float a, float b)
        {
            int n = Mathf.CeilToInt((b - a) * 26); var pts = new List<Vector3>(); for (int i = 0; i <= n; i++) pts.Add(Punto(Mathf.Lerp(a, b, i / (float)n))); Tira(g, pts, "Asfalto", "M_Asfalto", new[] { -0.17f, 0.17f }, new[] { 0.006f, 0.006f }); for (int s = -1; s <= 1; s += 2) { float i0 = s < 0 ? -0.205f : 0.165f; Tira(g, pts, "Bordillo", "M_Bordillo", new[] { i0, i0 + 0.004f, i0 + 0.036f, i0 + 0.04f }, new[] { 0, 0.022f, 0.022f, 0 }); }
            float d = 0; var raya = new List<Vector3>(); for (int i = 1; i < pts.Count; i++) { d += (pts[i] - pts[i - 1]).magnitude; if (d % 0.36f < 0.2f) raya.Add(pts[i]); else { if (raya.Count > 1) Tira(g, raya, "Raya", "M_LineaVia", new[] { -0.011f, 0.011f }, new[] { 0.009f, 0.009f }); raya = new List<Vector3>(); } }
        }
        static void Tira(Transform g, List<Vector3> p, string nombre, string mat, float[] x, float[] y)
        {
            var o = new GameObject(nombre); o.transform.SetParent(g, false); var v = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>(); float d = 0; int w = x.Length; for (int i = 0; i < p.Count; i++) { var dir = (p[Mathf.Min(i + 1, p.Count - 1)] - p[Mathf.Max(i - 1, 0)]).normalized; var der = new Vector3(dir.z, 0, -dir.x); if (i > 0) d += (p[i] - p[i - 1]).magnitude; for (int k = 0; k < w; k++) { v.Add(p[i] + der * x[k] + Vector3.up * y[k]); uv.Add(new Vector2(x[k], d)); } }
            for (int i = 0; i < p.Count - 1; i++) for (int k = 0; k < w - 1; k++) { int a = i * w + k; t.Add(a); t.Add(a + w); t.Add(a + w + 1); t.Add(a); t.Add(a + w + 1); t.Add(a + 1); } Malla(o, v, uv, t, mat);
        }
        void Rio(Transform g, Vector3 p) { for (int k = -4; k <= 4; k++) { float x = Mathf.Round(p.x) + k; if (Mathf.Abs(x - p.x) < 0.75f) continue; CatalogoArte.Crear("Deco_Rio", g, new Vector3(x, 0.004f, p.z), 0); } }

        /// Nodos y letrero, sobre un lienzo acostado en el suelo.
        void Letreros(Transform g, int c)
        {
            var o = new GameObject("Lienzo", typeof(Canvas)); o.transform.SetParent(g, false); o.transform.localRotation = Quaternion.Euler(90, 0, 0); const float E = 0.0046f; o.transform.localScale = Vector3.one * E; float z = ZCapitulo(c); o.transform.localPosition = new Vector3(0, 0.035f, z); var cv = o.GetComponent<Canvas>(); cv.renderMode = RenderMode.WorldSpace; cv.additionalShaderChannels = (AdditionalCanvasShaderChannels)~0; var r = (RectTransform)o.transform; r.sizeDelta = Vector2.zero;
            var (desde, hasta) = Viajes.Rango(Viaje, c); bool abierto = P.CapituloAbierto(Viaje, c); string primero = Viajes.Id(Viaje, desde); var cierre = P.PorQueCerrado(primero); bool peaje = cierre.Motivo == MotivoCierre.Peaje, gratis = peaje && P.Economia.EsGratis(cierre.Temporada);
            var let = Kit.PanelOro(r, "Letrero", 40); let.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 70, 860, 200); let.Fondo(M.Panel1, M.Panel2); if (peaje) let.Filo(gratis ? Paleta.Menta : Paleta.Cereza, 7); var tt = Kit.Texto(let.transform, Historia.Capitulo(Viaje, c), 70, abierto || peaje ? Paleta.OroClaro : Paleta.Gris, 900); tt.Llena(120, 78, 30, 18); tt.Encoge(40);
            var sub = Kit.Texto(let.transform, abierto ? T.De("mapa.progreso", P.Superados(Viaje, c), hasta - desde + 1) : peaje ? T.De(gratis ? "peaje.gratis" : "peaje.titulo") + "  ·  " + T.De("temporada." + cierre.Temporada + ".nombre") : T.De("mapa.capitulo_cerrado", desde - 1), 38, abierto || gratis ? Paleta.Menta : peaje ? Paleta.H("#FFB08A") : Paleta.Gris, 700); sub.Llena(120, 20, 30, 130); sub.Encoge(24);
            var num = Kit.Panel(let.transform, "Numero", 60); num.En(0, 0.5f, 0.5f, 0.5f, 34, 0, 150, 150); num.Fondo(M.Num1, M.Num2).Filo(M.NumFilo, 6); Kit.Texto(num.transform, c.ToString("00"), 80, Paleta.Tinta, 900).Llena(4, 4, 4, 12);
            for (int i = desde - 1; i < hasta; i++) { var p = Nodo(i); Ficha(r, p.x / E, (p.z - z) / E, (i + 1).ToString(), Viajes.Id(Viaje, i + 1), i == hasta - 1); } if (!Normal || c > 10) return; var x = NodoExtra(c); Ficha(r, x.x / E, (x.z - z) / E, "X" + c, Progreso.IdExtra(c), false);
        }
        void Ficha(RectTransform r, float x, float y, string texto, string id, bool cierre)
        {
            bool ganado = P.Ganado(id), abierto = P.Abierto(id), aqui = id == siguiente, extra = id[0] == 'X'; float d = aqui ? 164 : cierre ? 152 : 132; var b = Kit.Panel(r, id, d); b.En(0.5f, 0.5f, 0.5f, 0.5f, x, y, d, d); if (aqui) b.Fondo(Paleta.H("#FFD257"), Paleta.H("#F7A01C")).Filo(Paleta.Blanco, 9); else if (extra && abierto) b.Fondo(Paleta.H("#B48CFF"), Paleta.H("#6A43C8")).Filo(Paleta.Blanco, 7); else if (ganado) b.Fondo(M.Gano1, M.Gano2).Filo(Paleta.Blanco, 7); else if (abierto) b.Fondo(Paleta.H("#FFD257"), Paleta.H("#F7A01C")).Filo(Paleta.Blanco, 7); else b.Fondo(Paleta.H("#33415F"), Paleta.H("#1C2742")).Filo(Paleta.H("#5F6E92"), 6);
            var t = Kit.Texto(b.transform, texto, d * (texto.Length > 3 ? 0.32f : texto.Length > 2 ? 0.40f : 0.48f), aqui || abierto && !ganado && !extra ? Paleta.Tinta : abierto ? Paleta.Blanco : Paleta.H("#8E9BB8"), 900); t.Llena(6, 6, 6, 12); t.textWrappingMode = TextWrappingModes.NoWrap; if (P.Insignia(id)) { var s = Kit.Imagen(b.transform, "Insignia", Piezas.S("Insignia"), Color.white); s.En(0.5f, 1, 0.5f, 0.5f, 0, 8, 78, 78); if (s.sprite == null) { var e = Piezas.Burbuja(b.transform, "★", Paleta.OroHondo, 0, 6, 46, new Vector2(0.5f, 1)); e.text = ""; } }
        }

        /// Nivel bajo un punto del suelo, o null.
        public string En(Vector3 p)
        {
            float mejor = 0.2f; string id = null; int c = CapituloEn(Viaje, p.z); for (int k = Mathf.Max(1, c - 1); k <= Mathf.Min(Caps, c + 1); k++) { var (a, b) = Viajes.Rango(Viaje, k); for (int i = a - 1; i < b; i++) { float q = (Nodo(i) - p).sqrMagnitude; if (q < mejor) { mejor = q; id = Viajes.Id(Viaje, i + 1); } } if (Normal && k <= 10) { float q = (NodoExtra(k) - p).sqrMagnitude; if (q < mejor) { mejor = q; id = Progreso.IdExtra(k); } } } return id;
        }
        /// Temporada cuyo letrero de peaje esta bajo el dedo, o 0.
        public int PeajeEn(Vector3 p)
        {
            if (!Normal) return 0; foreach (var t in Viajes.Temporadas) { if (t.Numero == 1 || P.TieneTemporada(t.Numero)) continue; float d = p.z - ZCapitulo(t.PrimerCapitulo); if (d > -0.5f && d < 1.4f) return t.Numero; } return 0;
        }
        public static Viaje ViajeDe(string id) => Viajes.De(id);
        public static Vector3 PosicionDe(string id) => id[0] == 'X' ? NodoExtra(int.Parse(id.Substring(1))) : Nodo(ViajeDe(id), int.Parse(id.Substring(1)) - 1);
        void Update() { if (halo && !Opciones.MovimientoReducido) halo.localScale = Vector3.one * (1.5f + 0.16f * Mathf.Sin(Time.time * 3.2f)); }
    }

    /// Libera la malla generada al destruir el objeto.
    public sealed class SueltaMalla : MonoBehaviour { void OnDestroy() { var f = GetComponent<MeshFilter>(); if (f && f.sharedMesh) Destroy(f.sharedMesh); } }
}
