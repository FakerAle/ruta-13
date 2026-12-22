using System.Collections.Generic;
using Ruta13.Nucleo;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Convierte un camino de celdas en una curva: rectas, codos de radio medio, el paso elevado y los hoyos (que cortan la curva en dos).
    public sealed class Recorrido
    {
        public readonly List<Vector3> Puntos = new();
        public readonly List<float> Distancia = new();
        public readonly List<int> Celda = new();
        public float Largo => Distancia.Count == 0 ? 0 : Distancia[^1];
        /// Distancia a la que se llega al centro de cada celda del camino.
        public readonly List<float> Centro = new();
        /// Distancias donde el camino entra por un hoyo y sale por su pareja: alli la curva da un salto.
        public readonly List<float> Saltos = new();

        /// Media longitud del tramo k del camino.
        public float Media(int k) => (Fin[k] - (k > 0 ? Fin[k - 1] : 0)) * 0.5f; readonly List<float> Fin = new();

        static readonly Vector3[] Dir = { new(0, 0, 1), new(1, 0, 0), new(0, 0, -1), new(-1, 0, 0) };

        public static int Hacia(Nivel n, int a, int b)
        {
            for (int d = 0; d < 4; d++) if (Mascara.Vecina(n, a, d) == b) return d;
            return -1;
        }

        /// Carril de la glorieta: a esta distancia del centro se da la vuelta.
        const float Anillo = 0.325f;

        public static Recorrido De(Nivel n, IReadOnlyList<int> camino, IReadOnlyList<Clase> clases, IReadOnlyList<int> mascaras, System.Func<int, Vector3> centro, float alturaCruce, float alturaPuente, bool hastaElBorde = false)
        {
            var r = new Recorrido(); const int pasos = 12;
            for (int i = 0; i < camino.Count; i++)
            {
                int c = camino[i]; var p = centro(c);
                bool cae = i > 0 && n.ParejaDe(c) == camino[i - 1], salta = i < camino.Count - 1 && n.ParejaDe(c) == camino[i + 1]; int entra = i > 0 && !cae ? Hacia(n, c, camino[i - 1]) : -1, sale = i < camino.Count - 1 && !salta ? Hacia(n, c, camino[i + 1]) : -1;
                if (sale < 0 && !salta && (entra >= 0 || cae) && hastaElBorde && c != n.Meta) { int s = Trazador.SalidaDe(n, clases, mascaras, c, cae ? Trazador.Salto : entra, out _); if (s >= 0 && s < 4) sale = s; }
                if (cae) { r.Saltos.Add(r.Largo); r.Distancia.Add(r.Largo); r.Puntos.Add(p); r.Celda.Add(c); }
                float ini = r.Largo; bool redonda = Nivel.EsRedonda(clases[c]);
                if (redonda && entra >= 0 && sale >= 0) r.Vuelta(p, entra, sale, c);
                else if (redonda && entra >= 0) { r.Pon(p + Dir[entra] * 0.5f, c); r.Pon(p + Dir[entra] * Anillo, c); }
                else if (entra >= 0 && sale >= 0 && sale != (entra + 2) % 4)
                {
                    var eje = p + (Dir[entra] + Dir[sale]) * 0.5f; // centro del arco, en la esquina
                    var a = p + Dir[entra] * 0.5f - eje; var b = p + Dir[sale] * 0.5f - eje;
                    for (int k = 0; k <= pasos; k++) { float t = k / (float)pasos * Mathf.PI * 0.5f; r.Pon(eje + a * Mathf.Cos(t) + b * Mathf.Sin(t), c); }
                }
                else
                {
                    var a = entra >= 0 ? p + Dir[entra] * 0.5f : p; var b = sale >= 0 ? p + Dir[sale] * 0.5f : p;
                    bool arriba = clases[c] == Clase.Cruce && (entra == 1 || entra == 3); bool puente = clases[c] == Clase.Puente;
                    for (int k = 0; k <= pasos; k++)
                    {
                        float t = k / (float)pasos; var q = Vector3.Lerp(a, b, t);
                        float lomo = Mathf.Max(0, Mathf.Sin(t * Mathf.PI)); // seno(pi) sale -8e-8 y Pow daria NaN
                        if (arriba) q.y += alturaCruce * Mathf.Pow(lomo, 0.6f); else if (puente) q.y += alturaPuente * Mathf.Pow(lomo, 0.5f);
                        r.Pon(q, c);
                    }
                }
                r.Fin.Add(r.Largo); r.Centro.Add(i == 0 ? 0 : i == camino.Count - 1 && sale < 0 ? r.Largo : (ini + r.Largo) * 0.5f);
            }
            return r;
        }

        /// Glorieta: se entra, se rodea la isla por la derecha (contra el reloj) y se sale, con las esquinas suavizadas.
        void Vuelta(Vector3 p, int entra, int sale, int c)
        {
            float a0 = 90 - 90 * entra, giro = Mathf.Repeat(90 - 90 * sale - a0, 360); if (giro < 1) giro = 360;
            var l = new List<Vector3> { p + Dir[entra] * 0.5f, p + Dir[entra] * 0.43f };
            for (float a = 22; a <= giro - 21.9f; a += (giro - 44) / Mathf.Round(Mathf.Max(2, (giro - 44) / 23f))) { float q = (a0 + a) * Mathf.Deg2Rad; l.Add(p + new Vector3(Mathf.Cos(q), 0, Mathf.Sin(q)) * Anillo); }
            l.Add(p + Dir[sale] * 0.43f); l.Add(p + Dir[sale] * 0.5f);
            for (int k = 0; k < 2; k++) { var m = new List<Vector3> { l[0] }; for (int i = 0; i + 1 < l.Count; i++) { if (i > 0) m.Add(Vector3.Lerp(l[i], l[i + 1], 0.25f)); if (i + 2 < l.Count) m.Add(Vector3.Lerp(l[i], l[i + 1], 0.75f)); } m.Add(l[^1]); l = m; }
            foreach (var v in l) Pon(v, c);
        }

        void Pon(Vector3 p, int c)
        {
            if (Puntos.Count > 0) { float d = Vector3.Distance(Puntos[^1], p); if (d < 1e-4f) return; Distancia.Add(Largo + d); } else Distancia.Add(0);
            Puntos.Add(p); Celda.Add(c);
        }

        public Vector3 En(float d, out Vector3 tangente)
        {
            if (Puntos.Count == 0) { tangente = Vector3.forward; return Vector3.zero; }
            if (Puntos.Count == 1) { tangente = Vector3.forward; return Puntos[0]; }
            d = Mathf.Clamp(d, 0, Largo); int lo = 0, hi = Puntos.Count - 1;
            while (hi - lo > 1) { int m = (lo + hi) / 2; if (Distancia[m] <= d) lo = m; else hi = m; }
            float t = Mathf.InverseLerp(Distancia[lo], Distancia[hi], d); tangente = (Puntos[hi] - Puntos[lo]).normalized;
            return Vector3.Lerp(Puntos[lo], Puntos[hi], t);
        }

        /// Igual que En, pero con la direccion suavizada entre los dos ejes del bus.
        public Vector3 Bus(float d, float batalla, out Vector3 frente)
        {
            float ini = 0, fin = Largo; foreach (float s in Saltos) if (d < s) { fin = Mathf.Min(fin, s); break; } else ini = s; // el bus nunca queda a caballo entre dos hoyos
            float da = d + batalla * 0.5f, db = d - batalla * 0.5f; const float q = 1e-4f; var a = En(da > fin ? fin - q : da, out var ta); var b = En(db < ini ? ini + q : db, out var tb);
            if (da > fin) a += ta * (da - fin); if (db < ini) b += tb * (db - ini);
            frente = (a - b).normalized; return (a + b) * 0.5f;
        }

        /// 1 lejos de cualquier hoyo, 0 justo donde el bus lo cruza.
        public float Fuera(float d, float radio) { float k = 1; foreach (float s in Saltos) k = Mathf.Min(k, Mathf.Abs(d - s) / radio); return k; }
    }
}
