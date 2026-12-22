using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// El camino llega a la casa y esa no es la ruta: tarjeta abajo (como las de la historia) con cuantas fichas estan mal puestas,
    /// y la orilla de la pantalla en rojo. Dice cuantas, nunca cuales. No tapa los toques: se puede seguir jugando debajo.
    public sealed class AvisoMal : MonoBehaviour
    {
        const float Alto = 132, AltoCorto = 62, Base = 200, Espera = 5.5f; public const float Tope = Base + Alto;
        RawImage orilla; RectTransform tarjeta, ficha; CanvasGroup grupo, largo, corto; TextMeshProUGUI titulo, detalle, resumen; float golpe, luz, abierta, desde; bool seVa, cabe; int antes = -1;

        public static AvisoMal Crear(RectTransform raiz, RectTransform segura, bool terror, bool cabe)
        {
            var o = Kit.Lamina(raiz, "Orilla roja", Formas.Orilla); o.Llena(); o.raycastTarget = false; o.color = Color.clear; o.transform.SetSiblingIndex(1); // encima del tablero, debajo de los botones
            var a = o.gameObject.AddComponent<AvisoMal>(); a.orilla = o; a.cabe = cabe; a.Armar(segura, terror); return a;
        }

        void Armar(RectTransform segura, bool terror)
        {
            tarjeta = Kit.Caja(segura, "Aviso mal"); tarjeta.En(0.5f, 0, 0.5f, 0, 0, Base, 1000, Alto); grupo = tarjeta.gameObject.Grupo(); grupo.blocksRaycasts = false; grupo.alpha = 0;
            var p = Kit.Panel(tarjeta, "Fondo", 40).Llena(); p.Filo(Rojo, 4); if (terror) p.Fondo(Paleta.A(Paleta.H("#3A1420"), 0.96f), Paleta.A(Paleta.H("#12070C"), 0.98f)); else p.Fondo(Paleta.A(Paleta.H("#54182A"), 0.96f), Paleta.A(Paleta.H("#260C1E"), 0.98f));
            var l = Kit.Caja(p.transform, "Largo").Llena(); largo = l.gameObject.Grupo(); ficha = Ficha(l, terror); ficha.En(0, 0.5f, 0.5f, 0.5f, 82, 2, 86, 86);
            titulo = Kit.Texto(l, "", 45, Paleta.Blanco, 900, TextAlignmentOptions.Left); titulo.Llena(156, 52, 34, 12); titulo.Encoge(28); detalle = Kit.Texto(l, "", 32, Paleta.H("#FFC4B4"), 700, TextAlignmentOptions.Left); detalle.Llena(156, 16, 34, 74); detalle.Encoge(22);
            resumen = Kit.Texto(p.transform, "", 34, Paleta.Blanco, 900); resumen.Llena(24, 4, 24, 8); resumen.Encoge(22); corto = resumen.gameObject.Grupo(); corto.alpha = 0;
        }
        static Color Rojo => Paleta.H("#FF5A45");

        /// Una losa torcida con su carretera y un signo de admiracion.
        static RectTransform Ficha(RectTransform padre, bool terror)
        {
            var r = Kit.Caja(padre, "Ficha"); var d = Kit.Panel(r, "Losa", 18).Llena(); if (terror) d.Fondo(Paleta.H("#7C98A3"), Paleta.H("#3E5762")); else d.Fondo(Paleta.H("#7BC24A"), Paleta.H("#3F8A2B")); d.Filo(Rojo, 5).Lustre(0); var v = Kit.Lamina(d.transform, "Via", Formas.GlifoCodo); v.Llena(5, 5, 5, 5); v.color = Paleta.Tinta; Piezas.Burbuja(r, "!", Paleta.Cereza, -4, -4, 44, new Vector2(1, 1)); return r;
        }

        /// Cambia el numero si ya estaba a la vista; si es nuevo, entra con golpe de luz, sonido y vibracion.
        public void Poner(int cuantas, string porque)
        {
            bool nuevo = antes < 0; detalle.text = T.De(porque); if (!nuevo && cuantas == antes) return; antes = cuantas; titulo.text = T.De("nivel.mal", cuantas); resumen.text = T.De("nivel.mal.corto", cuantas); golpe = nuevo ? 1 : Mathf.Max(golpe, 0.5f);
            if (nuevo) { desde = Time.unscaledTime; abierta = 1; Suena.Error(); Vibra.Fuerte(); } else this.Ir(0.3f, k => { if (tarjeta) tarjeta.localScale = Vector3.one * (1 + 0.06f * Mathf.Sin(k * Mathf.PI)); });
        }

        public void Quitar() { if (seVa) return; seVa = true; if (!isActiveAndEnabled) Fuera(); }
        void Fuera() { if (tarjeta) Destroy(tarjeta.gameObject); if (this) Destroy(gameObject); }

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f), t = Time.unscaledTime - desde; bool quieto = Opciones.MovimientoReducido; golpe = Mathf.MoveTowards(golpe, 0, dt * 1.1f); luz = Mathf.MoveTowards(luz, seVa ? 0 : 1, dt * (seVa ? 4 : 6)); if (seVa && luz <= 0) { Fuera(); return; }
            float late = quieto ? 0.5f : 0.5f - 0.5f * Mathf.Cos(t * 3.4f); orilla.color = Paleta.A(Paleta.H("#F80826"), luz * Mathf.Clamp01(0.5f + 0.28f * late + 0.5f * golpe));
            // Si debajo del tablero hay sitio se queda entera; si no, a los segundos se recoge en una pastilla para no tapar la ultima fila.
            abierta = Mathf.MoveTowards(abierta, cabe || t < Espera ? 1 : 0, dt * 4); float a = Anim.Suave(abierta), sube = seVa ? 1 : Anim.Rebote(t / 0.34f); tarjeta.sizeDelta = new Vector2(Mathf.Lerp(330, 1000, a), Mathf.Lerp(AltoCorto, Alto, a)); tarjeta.anchoredPosition = new Vector2(0, Base - (1 - sube) * 90); grupo.alpha = luz * Mathf.Clamp01(t / 0.15f); largo.alpha = Mathf.Clamp01(a * 3 - 2); corto.alpha = Mathf.Clamp01(1 - a * 3);
            ficha.localRotation = Quaternion.Euler(0, 0, quieto ? 14 : 14 + 9 * Mathf.Sin(t * 9) * Mathf.Exp(-Mathf.Repeat(t, 2.2f) * 2));
        }
    }
}
