#if R13_PRUEBA || UNITY_EDITOR
using System;
using System.Collections;
using System.IO;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Recorrido automatico para grabar el juego: sigue «demo.txt» (carpeta de datos), una orden por linea.
    /// Solo existe en las compilaciones de prueba. Los toques se ven como un circulo suave.
    ///   espera s · pantalla Nombre [dato] · nivel N013 · juega ritmo [cuantos] · viaje · boton clave.de.texto · icono Nombre · desliza dy s · cierra
    public sealed class Demo : MonoBehaviour
    {
        public static string Estado = "";
        public static void Empezar(string archivo) { if (!File.Exists(archivo)) return; var d = new GameObject("Demo").AddComponent<Demo>(); DontDestroyOnLoad(d.gameObject); d.StartCoroutine(d.Sigue(File.ReadAllLines(archivo))); }
        static Navegador Nav => Navegador.Uno; static WaitForSecondsRealtime S(float s) => new(s);

        IEnumerator Sigue(string[] lineas)
        {
            while (!Nav || !Nav.Actual) yield return null; foreach (var k in Opciones.Guias) Opciones.Primera(k); /* sin explicaciones en la grabacion */ foreach (var l0 in lineas)
            {
                var l = l0.Trim(); if (l.Length == 0 || l[0] == '#') continue; Estado = l; var p = l.Split(' '); float n = p.Length > 1 && float.TryParse(p[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var v) ? v : 0;
                switch (p[0])
                {
                    case "espera": yield return S(n); break;
                    case "pantalla": while (Nav.Moviendo) yield return null; Ir(p[1], p.Length > 2 ? p[2] : null); break;
                    case "nivel": while (Nav.Moviendo) yield return null; Nav.Ir<PantNivel>(Datos.P.BuscarNivel(p[1])); yield return null; while (Nav.Moviendo) yield return null; break;
                    case "juega": yield return Juega(n, p.Length > 2 ? int.Parse(p[2]) : 999); break;
                    case "viaje": for (float t = 0; t < 60 && !FindFirstObjectByType<HojaLlegada>() && Nav.Actual is PantNivel; t += Time.unscaledDeltaTime) yield return null; break;
                    case "boton": Pulsa(b => b.Rotulo && b.Rotulo.text == T.De(p[1])); break;
                    case "icono": Pulsa(b => b.name == "Icono " + p[1]); break;
                    case "desliza": { var s = FindFirstObjectByType<UnityEngine.UI.ScrollRect>(); float seg = p.Length > 2 ? float.Parse(p[2], System.Globalization.CultureInfo.InvariantCulture) : 1; if (s) { float y = s.content.anchoredPosition.y; for (float t = 0; t < seg && s; t += Time.unscaledDeltaTime) { s.content.anchoredPosition = new Vector2(0, y + n * Anim.Suave(t / seg)); yield return null; } } break; }
                    case "nombre": Datos.C.Ranking.PonerNombre(p[1]); break;
                    case "cierra": Nav.CerrarModales(); break;
                }
            }
            Estado = "fin";
        }
        static void Ir(string q, string d)
        {
            var via = d == "curva" ? Viaje.Curva32 : d == "futuro" ? Viaje.Futuro : Viaje.Historia; switch (q) { case "Inicio": Nav.Ir<PantInicio>(); break; case "Mapa": if (d != null && char.IsDigit(d[^1])) Nav.Ir<PantMapa>(d); else Nav.Ir<PantMapa>(via); break; case "Curva": Nav.Ir<PantCurva>(d == "nueva"); break; case "Futuro": Nav.Ir<PantFuturo>(d == "nueva"); break; case "Radio": Nav.Ir<PantRadio>(via); break; case "Ranking": Nav.Ir<PantRanking>(via); break; case "Garaje": Nav.Ir<PantGaraje>(d == null ? null : new PantGaraje.D { id = d }); break; case "Tienda": Nav.Ir<PantTienda>(d == null ? 0 : int.Parse(d)); break; }
        }
        void Pulsa(Func<Boton, bool> cual) { foreach (var b in FindObjectsByType<Boton>(FindObjectsSortMode.None)) if (b.isActiveAndEnabled && b.Activo && cual(b)) { var r = (RectTransform)b.transform; var v = new Vector3[4]; r.GetWorldCorners(v); Dedo((v[0] + v[2]) * 0.5f); b.Al(); return; } }

        IEnumerator Juega(float ritmo, int cuantos)
        {
            for (int k = 0; k < cuantos && Nav.Actual is PantNivel p && !p.Partida.Intento.Ganado; k++)
            {
                while (Arranque.Uno.Tablero.Ocupado || Nav.HayModal || p.ConGuia) yield return null; var e = p.Partida.Intento.Pista(); if (e.Celda < 0) yield break; Dedo(Arranque.Uno.Camara.EnPantalla(Arranque.Uno.Tablero.Centro(e.Celda)));
                if (p.Partida.Nivel.SeElige) { p.Elegir(e.Celda); yield return S(Mathf.Max(0.3f, ritmo)); Pulsa(b => b.name == "Icono Lado " + e.Accion); } else p.Mover(e.Celda, e.Accion); yield return S(ritmo);
            }
        }

        /// Circulo claro donde se toca.
        void Dedo(Vector2 pantalla)
        {
            RectTransformUtility.ScreenPointToLocalPointInRectangle(Nav.Lienzo, pantalla, null, out var l); var i = Kit.Lamina(Nav.Lienzo, "Dedo", Formas.Anillo); i.raycastTarget = false; var r = i.rectTransform; r.anchorMin = r.anchorMax = r.pivot = new Vector2(0.5f, 0.5f); r.anchoredPosition = l - Nav.Lienzo.rect.center; i.color = Paleta.A(Color.white, 0.9f); r.SetAsLastSibling(); this.Ir(0.38f, k => { if (!i) return; r.sizeDelta = Vector2.one * Mathf.Lerp(90, 190, k); i.color = Paleta.A(Color.white, 0.85f * (1 - k)); }, () => { if (i) Destroy(i.gameObject); });
        }
    }
}
#endif
