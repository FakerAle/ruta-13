using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ruta13.Juego
{
    /// Une en una sola malla (una parte por material) todo lo quieto que cuelga de una raiz. Mismo dibujo, muchas menos
    /// llamadas al procesador grafico. Solo toca lo que usa «Ruta13/Superficie»: agua, halos y particulas siguen aparte.
    public static class Juntar
    {
        sealed class Datos { public readonly List<Vector3> v = new(), n = new(); public readonly List<Vector4> t = new(); public readonly List<Color32> c = new(); public readonly List<Vector2> u = new(); public List<int>[] partes; }
        static readonly Dictionary<Mesh, Datos> vistos = new(); static readonly List<MeshFilter> filtros = new(); static readonly List<Material> mats = new();

        static Datos Leer(Mesh m, bool guardar)
        {
            if (vistos.TryGetValue(m, out var d)) return d; d = new Datos { partes = new List<int>[m.subMeshCount] }; m.GetVertices(d.v); m.GetNormals(d.n); m.GetTangents(d.t); m.GetColors(d.c); m.GetUVs(0, d.u);
            for (int i = 0; i < d.partes.Length; i++) m.GetTriangles(d.partes[i] = new List<int>(), i); if (guardar) vistos[m] = d; return d;
        }

        public static GameObject Todo(Transform raiz, bool suelta = true)
        {
            var v = new List<Vector3>(); var n = new List<Vector3>(); var t = new List<Vector4>(); var c = new List<Color32>(); var u = new List<Vector2>(); var partes = new Dictionary<Material, List<int>>(); var inversa = raiz.worldToLocalMatrix; raiz.GetComponentsInChildren(false, filtros);
            foreach (var f in filtros)
            {
                var m = f.sharedMesh; if (!m || !m.isReadable || !f.TryGetComponent<MeshRenderer>(out var r) || !r.enabled) continue; r.GetSharedMaterials(mats); if (mats.Count != m.subMeshCount) continue;
                bool sirve = true; foreach (var x in mats) if (!x || x.shader.name != "Ruta13/Superficie") { sirve = false; break; } if (!sirve) continue;
                bool propia = f.TryGetComponent<SueltaMalla>(out _); var d = Leer(m, !propia); var a = inversa * f.transform.localToWorldMatrix; int b = v.Count, q = d.v.Count; bool tn = d.n.Count == q, tt = d.t.Count == q, tc = d.c.Count == q, tu = d.u.Count == q;
                for (int i = 0; i < q; i++)
                {
                    v.Add(a.MultiplyPoint3x4(d.v[i])); n.Add(tn ? a.MultiplyVector(d.n[i]).normalized : Vector3.up); if (tt) { var w = d.t[i]; var g = a.MultiplyVector(w).normalized; t.Add(new Vector4(g.x, g.y, g.z, w.w)); } else t.Add(new Vector4(1, 0, 0, 1)); c.Add(tc ? d.c[i] : new Color32(255, 255, 255, 255)); u.Add(tu ? d.u[i] : Vector2.zero);
                }
                for (int i = 0; i < mats.Count; i++) { if (!partes.TryGetValue(mats[i], out var l)) partes[mats[i]] = l = new List<int>(); foreach (int k in d.partes[i]) l.Add(b + k); }
                r.enabled = false; Object.Destroy(r); if (!propia) Object.Destroy(f);
            }
            filtros.Clear(); if (partes.Count == 0) return null;
            var junta = new Mesh { name = "Junto", hideFlags = HideFlags.DontSave, indexFormat = v.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 }; junta.SetVertices(v); junta.SetNormals(n); junta.SetTangents(t); junta.SetColors(c); junta.SetUVs(0, u); junta.subMeshCount = partes.Count;
            var ms = new Material[partes.Count]; int p = 0; foreach (var (mat, l) in partes) { junta.SetTriangles(l, p, false); ms[p++] = mat; } junta.RecalculateBounds(); junta.UploadMeshData(true);
            var o = new GameObject("Junto"); o.transform.SetParent(raiz, false); o.AddComponent<MeshFilter>().sharedMesh = junta; if (suelta) o.AddComponent<SueltaMalla>(); o.AddComponent<MeshRenderer>().sharedMaterials = ms; return o;
        }
    }
}
