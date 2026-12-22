using System.Collections;
using System.Collections.Generic;
using Ruta13.Nucleo;
using TMPro;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Paradas, la gente que espera (o las hojas en La curva 32 y los registros en Ruta 3013) y el viaje del bus.
    public sealed partial class Tablero
    {
        sealed class Persona { public Transform raiz, brazo; public Vector3 sitio; public float fase, saluda, tam; public bool subio; }
        sealed class Parada { public int celda; public Transform raiz, hoja, numero; public TextMeshPro texto; public MeshRenderer disco; public readonly List<Persona> gente = new(); public int visto = -1; public bool hecha; }
        readonly List<Parada> paradas = new(); readonly List<Persona> gente = new();
        static readonly string[] Quienes = { "Campesino", "Senora", "Nino", "Musico", "Abuela", "Estudiante", "Panadero", "Enfermera" };

        /// En los otros viajes no se sube nadie: se recoge algo, sin parar el bus.
        bool Recoge => Nivel.Viaje != Nucleo.Viaje.Historia;
        /// Cuanta gente espera en todo el tablero.
        public int Pasajeros { get { int n = 0; foreach (var p in paradas) n += p.gente.Count; return n; } }
        public int Abordo { get; private set; }

        void Paradas(System.Random azar)
        {
            Abordo = 0; int barajo = azar.Next(Quienes.Length); for (int i = 0; i < Nivel.Paradas.Count; i++)
            {
                int c = Nivel.Paradas[i]; var p = new Parada { celda = c, raiz = new GameObject("Parada " + (i + 1)).transform }; p.raiz.SetParent(raiz, false); p.raiz.localPosition = Centro(c); bool casa = Nivel.Clases[c] == Clase.Casita; Vector3 lugarNumero;
                if (Recoge)
                {
                    float y = casa ? 0.02f : AlturaLosa * 0.4f; p.hoja = CatalogoArte.Crear(Nivel.Viaje == Nucleo.Viaje.Futuro ? "Pieza_F" : "Hoja", p.raiz, casa ? new Vector3(0, y + 0.2f, -0.3f) : new Vector3(0, y + 0.3f, 0), 0, 1.05f).transform; Formas.Destello(p.raiz, casa ? new Vector3(0, y + 0.05f, -0.3f) : new Vector3(0, y + 0.05f, 0), 0.85f, mHaloFarol, "Luz"); lugarNumero = casa ? new Vector3(0.36f, 0.12f, 0.33f) : new Vector3(-0.34f, 0.14f, 0.33f);
                }
                else
                {
                    Vector3 base_; float tam = 1.1f; if (casa) { base_ = new Vector3(0, 0.012f, -0.25f); lugarNumero = new Vector3(0.37f, 0.12f, 0.36f); }
                    else { var l = LadoLibre(Nivel.Mascaras[c]); var s = new Vector3(Mathf.Sign(l.x) * 0.34f, 0, Mascara.EsRecta(Nivel.Mascaras[c]) && Nivel.Mascaras[c] == Mascara.Horizontal ? 0.36f : Mathf.Sign(l.z) * 0.27f); if (Nivel.Mascaras[c] == Mascara.Vertical) s = new Vector3(0.36f, 0, 0.14f); tam = Mascara.EsRecta(Nivel.Mascaras[c]) ? 1 : 1.22f; CatalogoArte.Crear("Paradero", fijos, Centro(c) + s, 0, tam); base_ = s + new Vector3(0.01f, 0, -0.13f * tam); lugarNumero = s + new Vector3(0, 0.46f * tam, 0.03f); }
                    int cuantos = Nivel.Paradas.Count > 5 ? 1 + azar.Next(2) : 2; for (int k = 0; k < cuantos; k++) Persona_(p, Quienes[(barajo + i * 2 + k) % Quienes.Length], base_ + new Vector3((k - (cuantos - 1) * 0.5f) * 0.17f * tam, 0, k % 2 * -0.015f), azar, 0.95f * tam);
                    if (casa) Formas.Destello(p.raiz, new Vector3(0, 0.12f, -0.22f), 0.8f, mHaloFarol, "Luz");
                }
                p.numero = new GameObject("Numero").transform; p.numero.SetParent(p.raiz, false); p.numero.localPosition = lugarNumero; p.disco = Formas.Destello(p.numero, Vector3.zero, TamDisco, DiscoMat(0), "Disco").GetComponent<MeshRenderer>();
                p.texto = new GameObject("Texto").AddComponent<TextMeshPro>(); p.texto.transform.SetParent(p.numero, false); p.texto.transform.localPosition = new Vector3(0, 0.008f, 0); p.texto.transform.localRotation = Quaternion.Euler(90, 0, 0);
                p.texto.font = Kit.Fuente(900); p.texto.text = (i + 1).ToString(); p.texto.fontSize = 2.25f; p.texto.alignment = TextAlignmentOptions.Center; p.texto.color = Paleta.Tinta; p.texto.rectTransform.sizeDelta = Vector2.one * 0.5f; p.texto.sortingOrder = 2; paradas.Add(p);
            }
        }

        void Persona_(Parada p, string quien, Vector3 sitio, System.Random azar, float tam)
        {
            var g = CatalogoArte.Crear("Gente_" + quien, p.raiz, sitio, azar.Next(-12, 12), tam); var s = new Persona { tam = tam, raiz = g.transform, sitio = sitio, fase = (float)azar.NextDouble() * 6, saluda = 1.5f + (float)azar.NextDouble() * 6 };
            foreach (var t in g.GetComponentsInChildren<Transform>()) if (t.name.StartsWith("Brazo")) s.brazo = t; p.gente.Add(s); gente.Add(s);
        }

        const float TamDisco = 0.32f;
        static Vector3 LadoLibre(int m)
        {
            // Esquina de la celda que no pisa la via.
            bool n = (m & 1) != 0, e = (m & 2) != 0, s = (m & 4) != 0, o = (m & 8) != 0;
            if (!e && !n) return new Vector3(1, 0, 1); if (!o && !n) return new Vector3(-1, 0, 1); if (!e && !s) return new Vector3(1, 0, -1); if (!o && !s) return new Vector3(-1, 0, -1);
            return new Vector3(1, 0, 1);
        }

        static readonly Material[] discos = new Material[3];
        /// 0 espera, 1 el bus ya pasa por ahi en orden, 2 pasa antes de tiempo.
        static Material DiscoMat(int cual)
        {
            if (discos[cual]) return discos[cual]; var (borde, centro) = cual switch { 1 => (Paleta.H("#0F6B48"), Paleta.Menta), 2 => (Paleta.H("#7A2A18"), Paleta.H("#FF9C7A")), _ => (Paleta.H("#1B2C55"), Paleta.H("#FFF3D0")) };
            const int n = 128; var t = new Texture2D(n, n, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave };
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float d = new Vector2((x + .5f) / n * 2 - 1, (y + .5f) / n * 2 - 1).magnitude; var c = d < 0.74f ? centro : borde; c.a = Mathf.Clamp01((0.95f - d) * 22); t.SetPixel(x, y, c); }
            t.Apply(true, true); var m = new Material(Shader.Find("Ruta13/Superficie")) { hideFlags = HideFlags.HideAndDontSave }; m.SetTexture("_BaseMap", t); m.SetFloat("_Src", 5); m.SetFloat("_Dst", 10); m.SetFloat("_ZW", 0); m.renderQueue = 2950; m.SetFloat("_Brillo", 0.1f); m.SetTexture("_EmisionMap", t); m.SetColor("_Emision", centro.linear * 0.45f); return discos[cual] = m;
        }

        /// Los numeros dicen en que orden hay que pasar: se encienden a medida que la carretera los va uniendo.
        void OrdenDeParadas()
        {
            if (Viajando) return; int va = 0; bool bien = true; foreach (var p in paradas) p.visto = p.hecha ? 1 : 0; foreach (int c in Intento.Trazo.Camino) { int i = Nivel.IndiceParada(c); if (i < 0) continue; if (bien && i == va) { va++; paradas[i].visto = 1; } else { bien = false; paradas[i].visto = 2; } }
            foreach (var p in paradas) p.disco.sharedMaterial = DiscoMat(p.visto);
        }

        /// La gente respira, mira y a ratos saluda; la hoja flota.
        void Vida(bool quieto)
        {
            if (quieto) return; float t = Time.time; foreach (var g in gente)
            {
                if (g.subio || !g.raiz) continue; float r = Mathf.Sin(t * 2.1f + g.fase); g.raiz.localScale = new Vector3(1, 1 + 0.018f * r, 1) * g.tam; float ciclo = Mathf.Repeat(t + g.fase * 3, 5.5f + g.saluda); bool saluda = ciclo < 1.5f; float sube = saluda ? Mathf.Clamp01(Mathf.Min(ciclo, 1.5f - ciclo) * 5) : 0; if (g.brazo) g.brazo.localRotation = Quaternion.Euler(0, 0, -sube * (140 + 20 * Mathf.Sin(t * 13)));
            }
            for (int i = 0; i < paradas.Count; i++) { var h = paradas[i].hoja; if (!h || paradas[i].hecha) continue; var p = h.localPosition; p.y = (Nivel.Clases[paradas[i].celda] == Clase.Casita ? 0.24f : 0.32f) + 0.035f * Mathf.Sin(t * 1.7f + i); h.localPosition = p; h.localRotation = Quaternion.Euler(6 * Mathf.Sin(t * 1.1f + i), 14 * Mathf.Sin(t * 0.8f + i * 2), 5 * Mathf.Sin(t * 1.4f + i)); }
        }

        // ---------------------------------------------------------------- viaje

        void AlInicio() { var t = DirSalida(); Bus.transform.localPosition = Centro(Nivel.Salida) - t * 0.04f; Bus.transform.localRotation = Quaternion.LookRotation(t, Vector3.up); Bus.Motor(false); }
        Vector3 DirSalida() { int m = Nivel.Mascaras[Nivel.Salida]; return (m & 1) != 0 ? Vector3.forward : (m & 2) != 0 ? Vector3.right : (m & 4) != 0 ? Vector3.back : Vector3.left; }

        public bool Saltar { get; set; }
        public void Viajar() { if (!Viajando) StartCoroutine(Viaje()); }

        IEnumerator Viaje()
        {
            Viajando = true; Saltar = false; QuitarMarcas(); Bus.Motor(true); var camino = Intento.Trazo.Camino; var r = Recorrido.De(Nivel, camino, Intento.Clases, Intento.Mascaras, Centro, AlturaCruce, AlturaPuente);
            for (float w = 0; w < 0.35f && !Saltar; w += Time.deltaTime) yield return null;
            float fin = r.Largo - 0.06f, d = 0, v = 0, vmax = Mathf.Clamp(r.Largo / 6.5f, 2.1f, 7.5f); int sig = 0; float espera = 0; Bus.Desde(0);
            var alto = new List<(float d, int i)>(); for (int k = 0; k < camino.Count; k++) { int i = Nivel.IndiceParada(camino[k]); if (i >= 0) alto.Add((r.Centro[k] - (Nivel.Clases[camino[k]] == Clase.Casita && !Recoge ? r.Media(k) - 0.10f : 0), i)); }
            int salto = 0; while (d < fin && !Saltar)
            {
                float dt = Mathf.Min(Time.deltaTime, 0.04f);
                if (espera > 0) { espera -= dt; Bus.Poner(r, d, dt); yield return null; continue; }
                float hasta = sig < alto.Count ? alto[sig].d : fin, acel = Mathf.Lerp(5.5f, 14, Mathf.InverseLerp(2, 7, vmax)); if (Recoge && sig < alto.Count) hasta = fin; // las hojas se recogen sin parar
                float freno = Mathf.Sqrt(Mathf.Max(0.002f, 2 * acel * (hasta - d))); v = Mathf.MoveTowards(v, vmax, acel * dt); v = Mathf.Min(v, freno); if (salto < r.Saltos.Count) { float q = r.Saltos[salto] - d; if (q < 0.7f) v = Mathf.Min(v, Mathf.Lerp(1.5f, vmax, q / 0.7f)); if (q <= 0) { salto++; AlSaltar?.Invoke(); } } d = Mathf.Min(hasta, d + Mathf.Max(v, 0.05f) * dt); Bus.Poner(r, d, dt);
                if (Recoge) { while (sig < alto.Count && d >= alto[sig].d - 0.2f) PasarParada(alto[sig++].i); }
                else if (sig < alto.Count && hasta - d < 0.012f) { var p = paradas[alto[sig].i]; PasarParada(alto[sig].i); espera = Nivel.Paradas.Count > 5 ? 0.42f + 0.15f * p.gente.Count : 0.5f + 0.2f * p.gente.Count; v = 0; sig++; }
                yield return null;
            }
            for (; sig < alto.Count; sig++) PasarParada(alto[sig].i, true);
            Bus.Desde(fin); Bus.Poner(r, fin, 0); Bus.Motor(false); Viajando = false; Bajan(); AlLlegar?.Invoke();
        }

        void PasarParada(int i, bool mudo = false)
        {
            var p = paradas[i]; if (p.hecha) return; p.hecha = true; p.disco.sharedMaterial = DiscoMat(1); p.texto.gameObject.SetActive(false); Visto(p.disco.transform); this.Ir(0.4f, t => p.disco.transform.localScale = Vector3.one * (TamDisco * (1 + 0.5f * Mathf.Sin(t * Mathf.PI)))); Abordo += p.gente.Count;
            if (p.hoja) { var h = p.hoja; var de = h.position; if (mudo) h.gameObject.SetActive(false); else this.Ir(0.5f, t => { if (!h) return; h.position = Vector3.Lerp(de, Bus.transform.position + Vector3.up * 0.4f, t * t) + Vector3.up * (0.35f * Mathf.Sin(t * Mathf.PI)); h.rotation = Quaternion.Euler(0, t * 540, 0); h.localScale = Vector3.one * Mathf.Lerp(1.05f, 0.25f, t * t); }, () => { if (h) h.gameObject.SetActive(false); }); }
            for (int k = 0; k < p.gente.Count; k++) Sube(p.gente[k], mudo ? 0 : 0.06f + k * 0.2f, mudo); if (!mudo) AlPasarParada?.Invoke(i, p.gente.Count);
        }

        /// Un par de brinquitos y adentro.
        void Sube(Persona g, float espera, bool mudo)
        {
            g.subio = true; if (mudo) { g.raiz.gameObject.SetActive(false); return; } var de = g.raiz.position; if (g.brazo) g.brazo.localRotation = Quaternion.Euler(0, 0, -150);
            this.Ir(0.46f, t =>
            {
                if (!g.raiz) return; var puerta = Bus.transform.position + Vector3.up * 0.12f; float e = t * t * (3 - 2 * t); g.raiz.position = Vector3.Lerp(de, puerta, e) + Vector3.up * (0.24f * Mathf.Abs(Mathf.Sin(t * Mathf.PI * 1.5f)) * (1 - 0.35f * t)); float s = g.tam * (t < 0.72f ? 1 : Mathf.Lerp(1, 0.25f, (t - 0.72f) / 0.28f)); g.raiz.localScale = Vector3.one * s; g.raiz.rotation = Quaternion.Euler(0, 0, Mathf.Sin(t * 20) * 9);
            }, () => { if (g.raiz) g.raiz.gameObject.SetActive(false); if (Bus) Bus.Brinco(); }, espera);
        }

        /// En la casa grande se bajan todos y saludan.
        void Bajan()
        {
            if (Recoge || gente.Count == 0) return; if (pin) { var a0 = pin; var e0 = a0.localScale; this.Ir(0.28f, t => { if (a0) a0.localScale = e0 * (1 - t); }, () => { if (a0) a0.gameObject.SetActive(false); }); } int n = Mathf.Min(gente.Count, 8); const float paso = 0.2f; var casa = Ambiente.Puerta; for (int k = 0; k < n; k++)
            {
                var g = gente[k]; if (!g.raiz) continue; int lado = k % 2 == 0 ? 1 : -1; float x = casa.x + lado * (0.31f + k / 2 * paso); var a = new Vector3(x, 0.02f, casa.z + (k % 2) * 0.05f); var de = Bus.transform.position + Vector3.up * 0.1f;
                this.Ir(0.5f, t => { if (!g.raiz) return; if (!g.raiz.gameObject.activeSelf) { g.raiz.gameObject.SetActive(true); g.raiz.rotation = Quaternion.identity; Bus.Brinco(); } g.raiz.position = Vector3.Lerp(de, a, t * (2 - t)) + Vector3.up * (0.26f * Mathf.Abs(Mathf.Sin(t * Mathf.PI * 1.5f)) * (1 - 0.4f * t)); g.raiz.localScale = Vector3.one * (g.tam * Mathf.Lerp(0.3f, 1, Mathf.Clamp01(t * 3.5f))); g.raiz.rotation = Quaternion.Euler(0, 0, Mathf.Sin(t * 18) * 8 * (1 - t)); }, () => { g.subio = false; g.fase = k * 0.9f; g.saluda = -2.5f; }, 0.12f + k * 0.11f);
            }
        }

        static Texture2D visto; static Material vistoM;
        void Visto(Transform disco)
        {
            if (!vistoM)
            {
                const int n = 96; visto = new Texture2D(n, n, TextureFormat.RGBA32, true) { hideFlags = HideFlags.HideAndDontSave, wrapMode = TextureWrapMode.Clamp };
                float Seg(Vector2 p, Vector2 a, Vector2 b) { var ab = b - a; float t = Mathf.Clamp01(Vector2.Dot(p - a, ab) / ab.sqrMagnitude); return (p - a - ab * t).magnitude; }
                for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { var p = new Vector2((x + .5f) / n * 2 - 1, (y + .5f) / n * 2 - 1); float d = Mathf.Min(Seg(p, new Vector2(-.42f, 0), new Vector2(-.1f, -.34f)), Seg(p, new Vector2(-.1f, -.34f), new Vector2(.45f, .36f))); var c = Paleta.Tinta; c.a = Mathf.Clamp01((0.13f - d) * 24); visto.SetPixel(x, y, c); }
                visto.Apply(true, true); vistoM = new Material(Shader.Find("Ruta13/Plano")) { hideFlags = HideFlags.HideAndDontSave, renderQueue = 2960 }; vistoM.SetTexture("_BaseMap", visto);
            }
            Formas.Destello(disco, new Vector3(0, 0.01f, 0), 0.8f, vistoM, "Visto");
        }
    }
}
