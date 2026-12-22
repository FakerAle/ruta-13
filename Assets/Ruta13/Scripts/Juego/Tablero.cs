using System;
using System.Collections;
using System.Collections.Generic;
using Ruta13.Nucleo;
using TMPro;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Dibuja un Intento: losas, carretera fija, linea del recorrido, paradas, bus y su viaje. No decide reglas.
    public sealed partial class Tablero : MonoBehaviour
    {
        public const float DuracionGiro = 0.16f, DuracionDesliz = 0.22f;
        public const float AlturaLosa = 0.09f;   // cara superior de la losa movil en el modelo
        const float Realce = 0.018f;             // cuanto sobresale del terreno en reposo
        public const float AlturaCruce = 0.19f, AlturaPuente = 0.03f;

        /// Una losa que se mueve. Las sueltas cambian de celda.
        sealed class Pieza
        {
            public int celda, cadena = -1, estado = -1; public Transform raiz, giro; public float angulo, alza; public bool ocupada;
            public MeshRenderer cuerpo, halo, marca; public int marco; public Vector3 reposo; public readonly List<Transform> engranes = new();
        }
        enum Estado { Suelta, Unida, Pista, Apagada, Trabada, Elegida, Amarrada, Mala }

        public Nivel Nivel { get; private set; }
        public Intento Intento { get; private set; }
        public BusVista Bus { get; private set; }
        public Paisaje Paisaje { get; private set; } = Paisaje.Cafetal;
        public bool Ocupado { get; private set; }
        public bool Viajando { get; private set; }
        /// Parada por la que pasa el bus y cuanta gente sube.
        public Action<int, int> AlPasarParada; public Action AlLlegar;
        /// El bus se metio por un hoyo negro.
        public Action AlSaltar;

        Pieza[] piezas; Transform raiz, fijos; MeshFilter linea; MeshRenderer lineaR; Mesh malla; Recorrido tramo; int pistaEn = -1, elegida = -1; float fasePuntos; Transform pin; float lineaHasta; bool muchas;
        static Material mOro, mMenta, mPista, mApagado, mPiedra, mTrabado, mHaloOro, mHaloMenta, mHaloPista, mFlecha, mVisto, mCandado, mPuntos, mPuntosOk, mPuntosMal, mMala, mHaloMala, mHaloFarol, mHaloMeta;

        static void Materiales()
        {
            if (mOro) return;
            var b = CatalogoArte.Material("M_MarcoDorado"); Material Marco(Color c, float e)
            {
                var m = b ? new Material(b) : new Material(Shader.Find("Ruta13/Superficie")); m.hideFlags = HideFlags.HideAndDontSave;
                m.SetTexture("_BaseMap", null); m.SetColor("_BaseColor", c); m.SetFloat("_Metal", 0.35f); m.SetFloat("_Brillo", 0.7f); m.SetColor("_Emision", c.linear * e); return m;
            }
            mOro = Marco(Paleta.Oro, 0.75f); mMenta = Marco(Paleta.Menta, 1.0f); mPista = Marco(Paleta.Blanco, 1.5f); mApagado = Marco(Paleta.H("#7E8C6A"), 0.05f); mPiedra = Marco(Paleta.H("#7FA6B8"), 0.45f); mTrabado = Marco(Paleta.H("#7A3B34"), 0.35f);
            mHaloOro = Formas.Luz(Formas.Anillo, Paleta.A(Paleta.H("#FFB21F"), 0.42f), 1f); mHaloMenta = Formas.Luz(Formas.Anillo, Paleta.A(Paleta.Menta, 0.75f), 1.2f); mHaloPista = Formas.Luz(Formas.Anillo, Paleta.A(Paleta.Blanco, 1f), 1.7f);
            mHaloFarol = Formas.Luz(Formas.Halo, Paleta.A(Paleta.Farol, 0.5f), 1f, 0.15f); mHaloMeta = Formas.Luz(Formas.Halo, Paleta.A(Paleta.Menta, 0.5f), 0.9f);
            mFlecha = Formas.Luz(Formas.Flecha, Paleta.A(Paleta.Blanco, 0.85f), 1f); mVisto = Formas.Luz(Formas.Visto, Paleta.A(Paleta.Menta, 1f), 1.25f); mCandado = Formas.Luz(Formas.Candado, Paleta.A(Paleta.H("#FFB08A"), 0.95f), 1.1f);
            mPuntos = Formas.Luz(Formas.Halo, Paleta.A(Paleta.H("#FFC069"), 0.55f), 1f); mPuntosOk = Formas.Luz(Formas.Punto, Paleta.A(Paleta.Menta, 1f), 1.5f);
            mPuntosMal = Formas.Luz(Formas.Halo, Paleta.A(Paleta.H("#FF4A38"), 0.8f), 1.1f); mMala = Marco(Paleta.H("#F0402F"), 0.95f); mHaloMala = Formas.Luz(Formas.Anillo, Paleta.A(Paleta.H("#FF3B2B"), 0.55f), 1.1f);
        }

        public Vector3 Centro(int celda) => new(celda % Nivel.Ancho - (Nivel.Ancho - 1) * 0.5f, 0, (Nivel.Alto - 1) * 0.5f - celda / Nivel.Ancho);

        public void Montar(Intento intento, string vehiculo)
        {
            Materiales(); Limpiar(); Intento = intento; Nivel = intento.Nivel; Paisaje = Paisaje.De(Nivel); muchas = Nivel.Moviles.Count > 14; mHaloOro.SetColor("_BaseColor", Paleta.A(Paleta.H("#FFB21F"), Mathf.Lerp(0.42f, 0.18f, (Nivel.Ancho - 3) / 4f))); // con muchas piezas, menos brillo
            raiz = new GameObject("Piezas").transform; raiz.SetParent(transform, false); fijos = new GameObject("Fijos").transform; fijos.SetParent(raiz, false); piezas = new Pieza[Nivel.Celdas];
            var azar = new System.Random(Nivel.Id.GetHashCode2()); for (int c = 0; c < Nivel.Celdas; c++) { Fijo(c, azar); if (Nivel.SeMueve(Intento.Clases[c])) piezas[c] = Losa(c); }
            Paradas(azar); var junto = Juntar.Todo(fijos); if (junto) Paisaje.Vestir(junto); Cadenas(); if (!Muestra) Meta(); Linea();
            Bus = BusVista.Crear(raiz, vehiculo); AlInicio(); pistaEn = intento.PistaMarcada; if (!Muestra) Refrescar(true); else tramo = null;
        }

        public void Limpiar() { StopAllCoroutines(); Ocupado = Viajando = false; paradas.Clear(); gente.Clear(); eslabones.Clear(); senales.Clear(); remolinos.Clear(); pistaEn = elegida = -1; tramo = null; if (raiz) Destroy(raiz.gameObject); raiz = null; }

        /// Todo lo que no se mueve de una celda; se une en una sola malla.
        void Fijo(int c, System.Random azar)
        {
            var p = Centro(c); var k = Nivel.Clases[c]; int m = Nivel.Mascaras[c]; if (Muestra && k == Clase.Punta) k = Clase.Terreno; float R(float a) => ((float)azar.NextDouble() * 2 - 1) * a;
            switch (k)
            {
                case Clase.Rio: Agua(c, false); return;
                case Clase.Puente: Agua(c, true); return;
                case Clase.Agujero: Agujero(c, m); return; // trae su suelo, con el hueco abierto
                case Clase.Hueco: case Clase.Suelta: CatalogoArte.Crear("Hueco_Barro", fijos, p); return;
                case Clase.Movil: case Clase.Doble: case Clase.Fragil: Formas.Destello(fijos, p + Vector3.down * 0.02f, 1.0f, HuecoMat(Paisaje.Sufijo.Length > 0), "Hueco"); return;
            }
            CatalogoArte.Crear(Paisaje.Pieza("Suelo_Fijo"), fijos, p);
            switch (k)
            {
                case Clase.Terreno: CatalogoArte.Crear(Paisaje.Uno(Paisaje.Relleno, azar), fijos, p + new Vector3(R(0.06f), 0, R(0.05f) - 0.03f), azar.Next(4) == 0 ? azar.Next(-14, 14) : 0, 0.86f + (float)azar.NextDouble() * 0.16f); break;
                case Clase.Glorieta: case Clase.Casita:
                    CatalogoArte.Crear(Paisaje.Pieza("Glorieta"), fijos, p + Vector3.up * 0.001f); for (int d = 0; d < 4; d++) if (!Puede(c, d)) CatalogoArte.Crear(Paisaje.Pieza("Glorieta_Cierre"), fijos, p + Vector3.up * 0.0015f, d * 90);
                    CatalogoArte.Crear(k == Clase.Casita ? Paisaje.UnaCasita(Mathf.Max(0, Nivel.IndiceParada(c)) + Nivel.Numero) : Paisaje.Uno(Paisaje.Islas, azar) is var i && i.StartsWith("Isla") ? i : "Isla_Farol", fijos, p + Vector3.up * 0.001f); break;
                default: Via(m, fijos, p + Vector3.up * 0.001f); break;
            }
        }
        /// A la via redonda le puede llegar carretera por ese lado: la vecina es una losa, un hueco o una via que mira hacia aca.
        bool Puede(int c, int d)
        {
            int v = Mascara.Vecina(Nivel, c, d); if (v < 0) return false; var k = Nivel.Clases[v]; return Nivel.SeMueve(k) || k == Clase.Hueco || Nivel.TieneVia(k) && Trazador.Abre(k, Nivel.Mascaras[v], Mascara.Opuesta(d));
        }
        void Agua(int c, bool puente)
        {
            var p = Centro(c); bool hay = CatalogoArte.Hay("Rio"); int x = c % Nivel.Ancho; string t = Paisaje.Terror && CatalogoArte.Hay("Rio_T") ? "Rio_T" : Paisaje.Pieza("Rio"); if (hay) Paisaje.Vestir(CatalogoArte.Crear(puente || t == "Rio_T" || x % 2 == 0 ? t : Paisaje.Pieza("Rio_B"), raiz, p)); else if (!puente) CatalogoArte.Crear("Deco_Rio", fijos, p);
            if (puente) { bool ns = Nivel.Mascaras[c] == Mascara.Vertical; CatalogoArte.Crear(hay && ns ? Paisaje.Pieza("Puente_Rio") : "Puente_Madera", fijos, p, ns ? 0 : 90); }
            if (!hay) return; bool Moja(int v) => v >= 0 && Nivel.Clases[v] is Clase.Rio or Clase.Puente; if (x > 0 && !Moja(c - 1)) CatalogoArte.Crear(Paisaje.Pieza("Rio_Boca"), fijos, p, 180); if (x < Nivel.Ancho - 1 && !Moja(c + 1)) CatalogoArte.Crear(Paisaje.Pieza("Rio_Boca"), fijos, p);
        }

        Pieza Losa(int c)
        {
            var k = Intento.Clases[c]; int m = Intento.Mascaras[c]; var p = new Pieza { celda = c, raiz = new GameObject("Losa " + c).transform, cadena = Nivel.CadenaDe(c) }; p.raiz.SetParent(raiz, false); p.reposo = Centro(c); p.reposo.y = Realce - AlturaLosa; p.raiz.localPosition = p.reposo;
            p.giro = new GameObject("Giro").transform; p.giro.SetParent(p.raiz, false); bool recta = Mascara.EsRecta(m); int b = recta ? 5 : 3, q = 0; while (q < 4 && Mascara.Girar(b, q) != m) q++; p.angulo = q * 90; p.giro.localRotation = Quaternion.Euler(0, p.angulo, 0);
            var g = Moldes.Losa(k == Clase.Doble ? "Doble" : recta ? "Recta" : "Codo", Paisaje.Terror ? "Losa_Movil_T" : Paisaje.Pieza("Losa_Movil"), k == Clase.Fragil ? "Losa_Grieta" : k == Clase.Suelta ? "Losa_Riel" : "", Paisaje, p.giro);
            p.cuerpo = g.GetComponent<MeshRenderer>(); p.marco = -1; if (p.cuerpo) { var ms = p.cuerpo.sharedMaterials; for (int i = 0; i < ms.Length; i++) if (ms[i] && ms[i].name.StartsWith("M_MarcoDorado")) p.marco = i; }
            p.halo = Formas.Destello(p.raiz, new Vector3(0, AlturaLosa + 0.012f, 0), 1.4f, mHaloOro, "HaloMarco").GetComponent<MeshRenderer>(); p.halo.enabled = false;
            p.marca = Formas.Destello(p.raiz, new Vector3(p.cadena >= 0 ? -0.33f : 0.33f, AlturaLosa + 0.05f, p.cadena >= 0 ? -0.33f : 0.32f), muchas ? 0.22f : 0.26f, mFlecha, "Marca").GetComponent<MeshRenderer>(); p.marca.enabled = false; return p;
        }

        static Material hueco;
        static Material HuecoMat(bool futuro)
        {
            if (!hueco) { hueco = new Material(Shader.Find("Ruta13/Superficie")) { hideFlags = HideFlags.HideAndDontSave }; hueco.SetFloat("_Brillo", 0.1f); }
            hueco.SetColor("_BaseColor", Paleta.H(futuro ? "#0E0A24" : "#2A1D16")); return hueco;
        }

        void Via(int m, Transform padre, Vector3 p)
        {
            string modelo; int baseM;
            switch (Mascara.Salidas(m)) { case 1: modelo = "Via_Tope"; baseM = 1; break; case 4: modelo = "Via_Cruce"; baseM = 15; break; default: if (Mascara.EsRecta(m)) { modelo = "Via_Recta"; baseM = 5; } else { modelo = "Via_Codo"; baseM = 3; } break; }
            int q = 0; while (q < 4 && Mascara.Girar(baseM, q) != m) q++;
            CatalogoArte.Crear(Paisaje.Pieza(modelo), padre, p, q * 90);
        }

        // ---------------------------------------------------------------- hoyos negros

        static readonly string[] TintesAgujero = { "#3FE0FF", "#FF5FD0", "#FFC24A", "#8CFF6A" }; static readonly Dictionary<(string, int), Material> aros = new(); readonly List<Transform> remolinos = new();
        /// Lo que entra por uno sale por el que tiene el aro del mismo color.
        void Agujero(int c, int m)
        {
            int k = 0; for (int i = 0; i < Nivel.Agujeros.Count; i++) if (Nivel.Agujeros[i].a == c || Nivel.Agujeros[i].b == c) k = i; int q = 0; while (q < 4 && Mascara.Girar(1, q) != m) q++; var p = Centro(c) + Vector3.up * 0.001f; var tinte = Paleta.H(TintesAgujero[k % TintesAgujero.Length]);
            var g = CatalogoArte.Crear("Agujero_F", raiz, p, q * 90); Paisaje.Vestir(g); foreach (var r in g.GetComponentsInChildren<MeshRenderer>())
            {
                var ms = r.sharedMaterials; for (int i = 0; i < ms.Length; i++) { if (!ms[i] || ms[i].name != "M_AroAgujero") continue; var llave = (ms[i].name, k % TintesAgujero.Length); if (!aros.TryGetValue(llave, out var t) || !t) { t = new Material(ms[i]) { hideFlags = HideFlags.HideAndDontSave }; t.SetColor("_BaseColor", tinte); t.SetColor("_Emision", tinte.linear * 1.5f); aros[llave] = t; } ms[i] = t; } r.sharedMaterials = ms;
            }
            foreach (var t in g.GetComponentsInChildren<Transform>()) if (t.name.StartsWith("Remolino")) remolinos.Add(t); Formas.Destello(raiz, p + Vector3.up * 0.03f, 1.5f, HaloAgujero(k % TintesAgujero.Length), "HaloAgujero");
        }
        static readonly Material[] halosAgujero = new Material[4]; static Material HaloAgujero(int k) => halosAgujero[k] ? halosAgujero[k] : halosAgujero[k] = Formas.Luz(Formas.Anillo, Paleta.A(Paleta.H(TintesAgujero[k]), 0.55f), 1.2f);

        // ---------------------------------------------------------------- losas amarradas

        static readonly string[] TintesCadena = { "#FFFFFF", "#5FE3D2", "#FF9A86", "#C8A2FF", "#A8E06A" }; static readonly Dictionary<(string, int), Material> tintes = new(); readonly List<(Transform t, int a, int b)> eslabones = new();
        static void Tenir(GameObject g, int k)
        {
            if (k == 0) return; foreach (var r in g.GetComponentsInChildren<MeshRenderer>()) { var ms = r.sharedMaterials; for (int i = 0; i < ms.Length; i++) { if (!ms[i]) continue; var llave = (ms[i].name, k); if (!tintes.TryGetValue(llave, out var m) || !m) { var c = Paleta.H(TintesCadena[k]); m = new Material(ms[i]) { name = ms[i].name, hideFlags = HideFlags.HideAndDontSave }; m.SetColor("_BaseColor", Color.Lerp(ms[i].GetColor("_BaseColor"), c, 0.85f)); m.SetColor("_Emision", c.linear * 0.3f); tintes[llave] = m; } ms[i] = m; } r.sharedMaterials = ms; }
        }
        /// Un engrane en cada losa y la cadena que las une por encima del borde que comparten.
        void Cadenas()
        {
            for (int g = 0; g < Nivel.Cadenas.Count; g++)
            {
                var l = Nivel.Cadenas[g]; int k = g % TintesCadena.Length; var puestos = new HashSet<(int, int, int)>(); for (int i = 0; i + 1 < l.Count; i++)
                {
                    int a = l[i], b = l[i + 1], d = Recorrido.Hacia(Nivel, a, b); if (d < 0) continue; if (d is 2 or 3) { (a, b) = (b, a); d -= 2; } const float e = 0.345f; bool este = d == 1; var pa = este ? new Vector3(e, 0, e) : new Vector3(e, 0, e); var pb = este ? new Vector3(-e, 0, e) : new Vector3(e, 0, -e);
                    foreach (var (c, o) in new[] { (a, pa), (b, pb) }) { var llave = (c, (int)Mathf.Sign(o.x), (int)Mathf.Sign(o.z)); if (!puestos.Add(llave) || piezas[c] == null) continue; var en = CatalogoArte.Crear("Engrane", piezas[c].raiz, o + Vector3.up * 0.092f, 0, 0.92f); Tenir(en, k); piezas[c].engranes.Add(en.transform); }
                    var t = new GameObject("Cadena").transform; t.SetParent(raiz, false); t.localPosition = (Centro(a) + pa + Centro(b) + pb) * 0.5f + Vector3.up * (0.11f + Realce - AlturaLosa + 0.012f); t.localRotation = Quaternion.Euler(0, este ? 90 : 0, 0); for (int j = 0; j < 1; j++) Tenir(CatalogoArte.Crear("Eslabon", t, Vector3.zero), k); eslabones.Add((t, a, b));
                }
            }
        }

        /// Circuito para ver el bus («Probar»): sin salida, meta ni recorrido.
        public bool Muestra;

        void Meta()
        {
            var c = Centro(Nivel.Meta); if (!Paisaje.Terror) { pin = CatalogoArte.Crear("Pin_Meta", raiz, c + new Vector3(0, 0.02f, 0.06f), 0, 1).transform; Formas.Destello(raiz, c + new Vector3(0, 0.03f, 0), 1.5f, mHaloMeta, "HaloMeta"); }
            else Formas.Destello(raiz, c + new Vector3(0, 0.03f, 0), 1.7f, mHaloFarol, "HaloMeta");
        }

        // ---------------------------------------------------------------- linea del recorrido

        void Linea()
        {
            var g = new GameObject("Recorrido"); g.transform.SetParent(raiz, false); linea = g.AddComponent<MeshFilter>(); lineaR = g.AddComponent<MeshRenderer>(); lineaR.sharedMaterial = mPuntos; g.AddComponent<SueltaMalla>();
            malla = new Mesh { name = "Recorrido", hideFlags = HideFlags.HideAndDontSave }; malla.MarkDynamic(); linea.sharedMesh = malla;
        }

        static readonly List<Vector3> vs = new(); static readonly List<Vector2> us = new(); static readonly List<Color32> cs = new(); static readonly List<int> ts = new();
        void PintarLinea()
        {
            if (tramo == null || malla == null) return;
            vs.Clear(); us.Clear(); cs.Clear(); ts.Clear(); bool gano = Intento.Ganado; float fin = Mathf.Min(tramo.Largo, lineaHasta);
            if (!gano)
            {
                // Mientras falta camino: la carretera ya unida se enciende, una cinta de luz con un pulso que avanza.
                const float q = 0.05f; float pulso = Mathf.Repeat(fasePuntos * 14, tramo.Largo + 1.4f); int n = 0, corte = 0; for (float d = 0; ; d += q)
                {
                    bool ultimo = !(d < fin) || n > 4000; float e = ultimo ? fin : d; var p = tramo.En(e, out var dir); p.y += (EnLosa(tramoCelda(e)) ? Realce : 0) + 0.03f; dir.y = 0; dir.Normalize(); var lado = new Vector3(dir.z, 0, -dir.x) * 0.19f;
                    bool parte = false; while (corte < tramo.Saltos.Count && e >= tramo.Saltos[corte]) { corte++; parte = true; } /* al otro lado de un hoyo empieza otra cinta */ float orilla = Mathf.Clamp01(e / 0.25f) * Mathf.Clamp01((fin - e) / 0.22f) * (tramo.Saltos.Count > 0 ? Mathf.Clamp01((tramo.Fuera(e, 1) - 0.12f) / 0.18f) : 1), golpe = Mathf.Exp(-(e - pulso) * (e - pulso) * 9); var c = new Color32(255, 255, 255, (byte)(255 * orilla * (0.5f + 0.5f * golpe))); int k = vs.Count;
                    vs.Add(p - lado); vs.Add(p + lado); us.Add(new Vector2(0, 0.5f)); us.Add(new Vector2(1, 0.5f)); cs.Add(c); cs.Add(c); if (n++ > 0 && !parte) { ts.Add(k - 2); ts.Add(k); ts.Add(k + 1); ts.Add(k - 2); ts.Add(k + 1); ts.Add(k - 1); } if (ultimo) break;
                }
            }
            else
            {
                const float paso = 0.125f, h = 0.066f; float desliza = Mathf.Repeat(fasePuntos, paso); for (float d = desliza; d <= fin; d += paso)
                {
                    var p = tramo.En(d, out _); p.y += (EnLosa(tramoCelda(d)) ? Realce : 0) + 0.028f; float orilla = Mathf.Clamp01(d / 0.15f) * Mathf.Clamp01((fin - d) / 0.06f + 0.3f), onda = 0.75f + 0.25f * Mathf.Sin(d * 5 - Time.time * 9); var c = new Color32(255, 255, 255, (byte)(255 * orilla * onda)); int k = vs.Count;
                    vs.Add(p + new Vector3(-h, 0, -h)); vs.Add(p + new Vector3(-h, 0, h)); vs.Add(p + new Vector3(h, 0, h)); vs.Add(p + new Vector3(h, 0, -h)); us.Add(Vector2.zero); us.Add(Vector2.up); us.Add(Vector2.one); us.Add(Vector2.right); for (int j = 0; j < 4; j++) cs.Add(c);
                    ts.Add(k); ts.Add(k + 1); ts.Add(k + 2); ts.Add(k); ts.Add(k + 2); ts.Add(k + 3);
                }
            }
            malla.Clear(); malla.SetVertices(vs); malla.SetUVs(0, us); malla.SetColors(cs); malla.SetTriangles(ts, 0); malla.bounds = new Bounds(Vector3.zero, Vector3.one * 30);
        }
        bool EnLosa(int c) => Nivel.SeMueve(Intento.Clases[c]);
        int tramoCelda(float d) { int i = tramo.Distancia.BinarySearch(d); if (i < 0) i = ~i; return tramo.Celda[Mathf.Clamp(i, 0, tramo.Celda.Count - 1)]; }

        // ---------------------------------------------------------------- estado visual

        public void Refrescar(bool deInmediato = false)
        {
            var camino = Intento.Trazo.Camino; unidas.Clear(); foreach (int c in camino) unidas.Add(c); bool gano = Intento.Ganado, mal = Intento.Trazo.LlegaMal; int cadena = elegida >= 0 ? Nivel.CadenaDe(elegida) : -1;
            foreach (var p in piezas)
            {
                if (p == null) continue; int c = p.celda;
                Pintar(p, gano ? (unidas.Contains(c) ? Estado.Unida : Estado.Apagada) : c == elegida ? Estado.Elegida : elegida >= 0 && Vecinas(cadena, elegida, c) ? Estado.Amarrada : Intento.Gastada(c) ? Estado.Trabada : c == pistaEn ? Estado.Pista : mal && unidas.Contains(c) ? Estado.Mala : unidas.Contains(c) && Trazador.Encajada(Nivel, Intento.Clases, Intento.Mascaras, c) ? Estado.Unida : Estado.Suelta);
            }
            float antes = tramo == null ? 0 : lineaHasta; tramo = Recorrido.De(Nivel, camino, Intento.Clases, Intento.Mascaras, Centro, AlturaCruce, AlturaPuente, true);
            lineaHasta = deInmediato ? tramo.Largo : Mathf.Min(antes, tramo.Largo); lineaR.sharedMaterial = gano ? mPuntosOk : mal ? mPuntosMal : mPuntos; OrdenDeParadas();
        }
        readonly HashSet<int> unidas = new();
        /// Al mover una, se mueve la otra.
        bool Vecinas(int cadena, int a, int b) { if (cadena < 0) return false; var l = Nivel.Cadenas[cadena]; for (int i = 0; i < l.Count; i++) if (l[i] == a) return i > 0 && l[i - 1] == b || i + 1 < l.Count && l[i + 1] == b; return false; }

        void Pintar(Pieza p, Estado e)
        {
            if (p.estado == (int)e) return; p.estado = (int)e; var normal = Paisaje.Terror ? mPiedra : mOro;
            if (p.marco >= 0) { var ms = p.cuerpo.sharedMaterials; ms[p.marco] = e switch { Estado.Unida => mMenta, Estado.Pista or Estado.Elegida or Estado.Amarrada => mPista, Estado.Apagada => mApagado, Estado.Trabada => mTrabado, Estado.Mala => mMala, _ => normal }; p.cuerpo.sharedMaterials = ms; }
            p.halo.sharedMaterial = e switch { Estado.Unida => mHaloMenta, Estado.Mala => mHaloMala, Estado.Pista or Estado.Elegida or Estado.Amarrada => mHaloPista, _ => mHaloOro }; p.halo.enabled = e is Estado.Pista or Estado.Elegida or Estado.Amarrada || e is Estado.Unida or Estado.Mala && !muchas || e == Estado.Suelta && !muchas && !Paisaje.Terror; p.halo.transform.localScale = Vector3.one * 1.4f;
            p.marca.sharedMaterial = e switch { Estado.Unida => mVisto, Estado.Trabada => mCandado, _ => mFlecha }; p.marca.transform.localRotation = Quaternion.identity; p.marca.enabled = e is Estado.Trabada or Estado.Pista || e == Estado.Unida && !Intento.Ganado || e == Estado.Suelta && Nivel.Capitulo == 1 && !Nivel.EsExtra && !Paisaje.Terror;
            float alza = e == Estado.Elegida ? 0.1f : e == Estado.Amarrada ? 0.04f : 0; if (p.alza != alza) { float a0 = p.alza; p.alza = alza; if (!p.ocupada) this.Ir(0.12f, t => { if (p.raiz && !p.ocupada) p.raiz.localPosition = p.reposo + Vector3.up * Mathf.Lerp(a0, alza, t); }); }
        }

        /// La pista señala la losa; hacia donde moverla lo dice la pantalla.
        public void MarcarPista(int celda) { pistaEn = celda; Refrescar(); }
        public void QuitarMarcas() { foreach (var p in piezas) if (p != null) p.marca.enabled = false; }
        readonly List<Transform> senales = new(); static Material mSenal, mSenalSuave; float anchoSenal = 1.42f;
        /// Hace latir unas celdas mientras se explica algo. null las suelta.
        public void Senalar(List<int> celdas)
        {
            foreach (var s in senales) if (s) Destroy(s.gameObject); senales.Clear(); if (celdas == null || raiz == null) return; if (!mSenal) mSenal = Formas.Luz(Formas.Anillo, Paleta.A(Paleta.Blanco, 1f), 1.5f); if (!mSenalSuave) mSenalSuave = Formas.Luz(Formas.Anillo, Paleta.A(Paleta.Menta, 0.34f), 1.1f); bool todas = celdas.Count > 12; anchoSenal = todas ? 1.2f : 1.42f; /* con medio tablero encendido, mas suave */ foreach (int c in celdas) senales.Add(Formas.Destello(raiz, Centro(c) + Vector3.up * 0.07f, 1.4f, todas ? mSenalSuave : mSenal, "Senal"));
        }

        /// En La curva 32 primero se toca la losa y despues se elige el lado. -1 la suelta.
        public void Elegir(int celda) { if (elegida == celda) return; elegida = celda; Refrescar(); }

        /// Celda bajo un punto del suelo, o -1.
        public int CeldaEn(Vector3 suelo)
        {
            int x = Mathf.FloorToInt(suelo.x + Nivel.Ancho * 0.5f), y = Mathf.FloorToInt(Nivel.Alto * 0.5f - suelo.z);
            return x < 0 || y < 0 || x >= Nivel.Ancho || y >= Nivel.Alto ? -1 : y * Nivel.Ancho + x;
        }

        /// Anima lo que cambio con el ultimo movimiento (o con Deshacer). La regla ya se aplico.
        public void Animar(Action fin)
        {
            Ocupado = true; elegida = -1; var mueve = new List<(Pieza p, float a0, float a1, Vector3 d0, Vector3 d1)>(); bool desliza = false;
            foreach (var c in Intento.Cambios)
            {
                var p = piezas[c.De]; if (p == null) continue; var d0 = p.reposo; if (c.A != c.De) { piezas[c.De] = null; piezas[c.A] = p; p.celda = c.A; p.reposo = Centro(c.A); p.reposo.y = d0.y; desliza = true; }
                mueve.Add((p, p.angulo, p.angulo + c.Cuartos * 90, d0, p.reposo)); p.angulo += c.Cuartos * 90; p.ocupada = true; p.raiz.SetAsLastSibling();
            }
            this.Ir(desliza ? DuracionDesliz : DuracionGiro, t =>
            {
                float e = Anim.Encaje(t), alza = Mathf.Sin(Mathf.Clamp01(t) * Mathf.PI) * (desliza ? 0.05f : 0.13f); foreach (var (p, a0, a1, d0, d1) in mueve) { p.giro.localRotation = Quaternion.Euler(0, Mathf.LerpUnclamped(a0, a1, e), 0); p.raiz.localPosition = Vector3.LerpUnclamped(d0, d1, desliza ? Mathf.SmoothStep(0, 1, t) : 1) + Vector3.up * alza; p.raiz.localScale = Vector3.one * (1 + 0.38f * alza); foreach (var g in p.engranes) g.localRotation = Quaternion.Euler(0, (a1 - a0) * 2 * t, 0); }
                foreach (var (tr, a, b) in eslabones) foreach (var m in mueve) if (m.p.celda == a) { var q = tr.localPosition; q.y = 0.11f + Realce - AlturaLosa + 0.012f + alza; tr.localPosition = q; }
            }, () =>
            {
                foreach (var (p, _, _, _, d1) in mueve) { p.angulo = Mathf.Repeat(p.angulo, 360); p.giro.localRotation = Quaternion.Euler(0, p.angulo, 0); p.alza = 0; p.raiz.localPosition = d1; p.raiz.localScale = Vector3.one; p.ocupada = false; p.estado = -1; }
                Ocupado = false; pistaEn = Intento.PistaMarcada; Refrescar(); fin?.Invoke();
            });
        }

        /// Pieza que no se puede mover: un temblor corto (o un destello sobre la via fija), sin castigo.
        public void Negar(int celda)
        {
            var p = piezas[celda]; if (p != null) { var r = p.raiz; var b = p.reposo; this.Ir(0.22f, t => r.localPosition = b + new Vector3(Mathf.Sin(t * 26) * 0.028f * (1 - t), 0, 0), () => r.localPosition = b); return; }
            var m = new Material(mHaloPista); var d = Formas.Destello(raiz, Centro(celda) + Vector3.up * 0.06f, 1.25f, m, "Negar"); var c = Paleta.A(Paleta.H("#FF9C7A"), 0.8f); this.Ir(0.3f, t => { if (d) m.SetColor("_BaseColor", Paleta.A(c, 0.8f * (1 - t))); }, () => { if (d) Destroy(d.gameObject); Destroy(m); });
        }

        /// El camino llega a la casa y no es: el bus amaga con salir y se arrepiente, y el aviso de la casa dice que no.
        public void Amagar()
        {
            if (Viajando || Opciones.MovimientoReducido) return; var b = Bus.transform; var d = DirSalida(); var p = Centro(Nivel.Salida) - d * 0.04f; var giro = pin ? pin.localRotation : Quaternion.identity;
            this.Ir(0.75f, t => { if (Viajando || !b) return; b.localPosition = p + d * (0.085f * Mathf.Sin(Mathf.Clamp01(t * 1.5f) * Mathf.PI * 3) * (1 - t)); if (pin) pin.localRotation = giro * Quaternion.Euler(0, Mathf.Sin(t * 22) * 26 * (1 - t), 0); }, () => { if (Viajando || !b) return; b.localPosition = p; if (pin) pin.localRotation = giro; });
        }

        public void Encajar(int celda)
        {
            foreach (var x in Intento.Cambios) if (x.De == celda) celda = x.A; var p = piezas[celda]; if (p == null) return;
            var m = new Material(mHaloMenta); var d = Formas.Destello(p.raiz, new Vector3(0, AlturaLosa + 0.03f, 0), 1.4f, m, "Encaje"); var c = m.GetColor("_BaseColor");
            this.Ir(0.45f, t => { if (!d) return; d.localScale = Vector3.one * (1.4f + t * 0.5f); m.SetColor("_BaseColor", Paleta.A(c * 1.8f, 1 - t)); }, () => { if (d) Destroy(d.gameObject); Destroy(m); });
        }

        void Update()
        {
            if (raiz == null || Nivel == null) return; bool quieto = Opciones.MovimientoReducido; Vida(quieto); if (tramo == null) return;
            lineaHasta = Mathf.MoveTowards(lineaHasta, tramo.Largo, Time.deltaTime * (Intento.Ganado ? 18 : 9)); fasePuntos += Time.deltaTime * (Intento.Ganado ? 0.35f : 0.06f); PintarLinea();
            if (pin && !quieto) pin.localPosition = Centro(Nivel.Meta) + new Vector3(0, 0.05f + 0.045f * Mathf.Sin(Time.time * 2.4f), 0.06f);
            if (!quieto) for (int i = 0; i < remolinos.Count; i++) if (remolinos[i]) remolinos[i].localRotation = Quaternion.Euler(0, -Time.time * 95 + i * 40, 0);
            if (senales.Count > 0) { float k = anchoSenal + 0.1f * Mathf.Sin(Time.time * 5); foreach (var s in senales) if (s) s.localScale = new Vector3(k, 1, k); }
            if (pistaEn >= 0 && !quieto && piezas[pistaEn] is { } q && !q.ocupada && q.estado == (int)Estado.Pista) { float k = 1.4f + 0.085f * Mathf.Sin(Time.time * 7); q.halo.transform.localScale = new Vector3(k, 1, k); int s = Intento.PistaAccion == Accion.Izquierda ? -1 : 1; q.marca.transform.localScale = new Vector3(s * (muchas ? 0.3f : 0.34f), 1, muchas ? 0.3f : 0.34f); q.marca.transform.localRotation = Quaternion.Euler(0, s * Mathf.Repeat(Time.time * 110, 360), 0); }
        }
    }

    static class Semilla
    {
        /// Huella estable entre ejecuciones (string.GetHashCode no lo es).
        public static int GetHashCode2(this string s) { unchecked { int h = 17; foreach (char c in s) h = h * 31 + c; return h; } }
    }
}
