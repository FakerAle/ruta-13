using System.Collections.Generic;
using Ruta13.Nucleo;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Como se ve la tierra por la que va la carretera: suelo, matas, lomas y la casa del fondo.
    public sealed class Paisaje
    {
        public string Clave; public string Suelo = "M_Hierba", Surcos; public string[] Relleno, Bajos, Altos; public string[] Lomas = { "Loma" }; public string Frente = "Cafeto_Grande", Lateral = "Risco_Cascada", Llegada = "Terminal", Casita = "Isla_Casita_"; public string[] Islas = { "Isla_Palma", "Isla_Fuente", "Isla_Farol" }; public string[] Flores = { "Flores_Suelo_A", "Flores_Suelo_B", "Flores_Suelo_C" }; /// Cuantos puñados de florecitas por metro cuadrado de campo.
        public float Riego = 0.75f; public bool Terror, Humedo = true; public string Sufijo = "";

        public static readonly Paisaje Cafetal = new()
        {
            Clave = "cafetal", Relleno = new[] { "Deco_Cafetal_A", "Deco_Guayacan", "Deco_Jardin", "Deco_Cafetal_B", "Deco_Heliconia", "Deco_Arbol", "Deco_Roca_A", "Deco_Ocobo", "Deco_Cafetal_A", "Deco_Cayena", "Deco_Roca_B", "Deco_Flores" },
            Bajos = new[] { "Deco_Cafetal_A", "Deco_Heliconia", "Deco_Jardin", "Deco_Cafetal_B", "Deco_Roca_A", "Deco_Flores", "Deco_Guayacan", "Deco_Cayena", "Roca_Grande", "Deco_Arbol" }, Altos = new[] { "Palma_Cera_A", "Deco_Guayacan", "Palma_Cera_B", "Deco_Ocobo", "Palma_Cera_C", "Deco_Gualanday" }
        };
        /// Tierra caliente: todavia hay hierba, pero ya salen palmas de coco.
        public static readonly Paisaje Calida = new()
        {
            Clave = "calida", Relleno = new[] { "Deco_Costa_A", "Deco_Gualanday", "Deco_Cayena", "Deco_Costa_B", "Deco_Arbol", "Deco_Heliconia", "Deco_Ocobo", "Deco_Roca_A", "Deco_Flores", "Deco_Jardin" },
            Bajos = new[] { "Deco_Cayena", "Deco_Arbol", "Deco_Heliconia", "Deco_Costa_A", "Deco_Flores", "Roca_Grande", "Deco_Jardin", "Deco_Gualanday", "Deco_Costa_B" }, Altos = new[] { "Palma_Coco_A", "Deco_Ocobo", "Palma_Coco_B", "Deco_Gualanday" }, Frente = "Deco_Arbol", Lateral = null
        };
        public static readonly Paisaje Costa = new()
        {
            Clave = "costa", Suelo = "M_Arena", Surcos = "M_HojaPalma", Flores = new[] { "Flores_Suelo_P" }, Riego = 0.42f, Relleno = new[] { "Deco_Costa_A", "Deco_Cayena", "Deco_Costa_B", "Canoa", "Deco_Almendro", "Deco_Costa_A", "Palma_Coco_B" },
            Bajos = new[] { "Deco_Costa_A", "Deco_Cayena", "Deco_Costa_B", "Mangle", "Deco_Almendro", "Canoa" }, Altos = new[] { "Palma_Coco_A", "Deco_Almendro", "Palma_Coco_B" }, Frente = "Palma_Coco_B", Lateral = "Mangle", Llegada = "Posada", Casita = "Isla_Casita_Costa"
        };
        public static readonly Paisaje Paramo = new()
        {
            Clave = "paramo", Suelo = "M_Paramo", Surcos = "M_PajaSeca", Flores = new[] { "Flores_Suelo_C", "Flores_Suelo_B", "Flores_Suelo_A" }, Relleno = new[] { "Frailejon_A", "Deco_Lupino", "Frailejon_B", "Roca_Paramo", "Deco_Lupino", "Pino", "Deco_Jardin" },
            Bajos = new[] { "Frailejon_A", "Deco_Lupino", "Roca_Paramo", "Frailejon_B", "Deco_Jardin", "Pino" }, Altos = new[] { "Pino", "Frailejon_A" }, Frente = "Frailejon_B", Lateral = "Risco_Cascada", Llegada = "Casa_Correo", Casita = "Isla_Casita_Paramo"
        };
        public static readonly Paisaje Desierto = new()
        {
            Clave = "desierto", Suelo = "M_TierraRoja", Surcos = "M_RocaRoja", Flores = new[] { "Flores_Suelo_D" }, Riego = 0.42f, Relleno = new[] { "Cactus_A", "Deco_Agave", "Roca_Roja_A", "Deco_Trupillo", "Cactus_B", "Deco_Agave", "Roca_Roja_B" },
            Bajos = new[] { "Cactus_A", "Deco_Agave", "Roca_Roja_A", "Cactus_B", "Deco_Trupillo", "Roca_Roja_B" }, Altos = new[] { "Deco_Trupillo", "Cactus_B", "Roca_Roja_B" }, Lomas = new[] { "Roca_Roja_B", "Loma" }, Frente = "Cactus_B", Lateral = "Roca_Roja_B", Llegada = "Estacion_Nueva", Casita = "Isla_Casita_Desierto", Humedo = false
        };
        public static readonly Paisaje Curva = new()
        {
            Clave = "curva", Terror = true, Suelo = "M_HierbaSeca", Flores = new[] { "Flores_Suelo_T" }, Riego = 0.30f, Relleno = new[] { "Arbol_Seco_A", "Piedra_Musgo", "Valla_Rota", "Arbol_Seco_B", "Deco_Hongos", "Lampara_Vieja", "Arbol_Seco_C", "Piedra_Musgo" },
            Bajos = new[] { "Arbol_Seco_A", "Piedra_Musgo", "Arbol_Seco_B", "Deco_Hongos", "Valla_Rota", "Arbol_Seco_C" }, Altos = new[] { "Arbol_Seco_A", "Arbol_Seco_B", "Arbol_Seco_C" }, Lomas = new[] { "Loma_T" }, Frente = "Arbol_Seco_B", Lateral = "Bus_Abandonado", Llegada = "Casona", Casita = "Isla_Casa_Abandonada", Islas = new[] { "Isla_Arbol_Seco" }
        };
        /// La segunda parte de la curva: la misma carretera, pero ya hay flores y casas con la luz prendida.
        public static readonly Paisaje Vuelta = new()
        {
            Clave = "vuelta", Terror = true, Suelo = "M_HierbaSeca", Flores = new[] { "Flores_Suelo_T", "Flores_Suelo_B" }, Riego = 0.5f, Relleno = new[] { "Arbol_Seco_A", "Deco_Jardin", "Piedra_Musgo", "Deco_Arbol", "Lampara_Vieja", "Deco_Ocobo", "Deco_Hongos", "Deco_Cafetal_A", "Deco_Flores" },
            Bajos = new[] { "Arbol_Seco_A", "Deco_Flores", "Deco_Hongos", "Piedra_Musgo", "Deco_Jardin", "Deco_Arbol" }, Altos = new[] { "Arbol_Seco_B", "Deco_Ocobo", "Palma_Cera_A", "Deco_Arbol" }, Lomas = new[] { "Loma_T", "Loma" }, Frente = "Deco_Arbol", Lateral = "Risco_Cascada", Llegada = "Casona", Islas = new[] { "Isla_Farol", "Isla_Arbol_Seco" }
        };
        public static readonly Paisaje Amanece = new()
        {
            Clave = "amanece", Terror = true, Relleno = new[] { "Deco_Flores", "Deco_Guayacan", "Deco_Cafetal_A", "Deco_Jardin", "Piedra_Musgo", "Deco_Ocobo", "Deco_Cafetal_B", "Deco_Heliconia" },
            Bajos = new[] { "Deco_Flores", "Deco_Jardin", "Deco_Arbol", "Deco_Cafetal_A", "Deco_Guayacan", "Deco_Roca_A", "Deco_Cayena" }, Altos = new[] { "Palma_Cera_A", "Deco_Guayacan", "Deco_Arbol", "Deco_Ocobo", "Palma_Cera_B" }, Lateral = "Risco_Cascada", Llegada = "Casona", Islas = new[] { "Isla_Farol", "Isla_Palma" }
        };
        public static readonly Paisaje Futuro = new()
        {
            Clave = "futuro", Sufijo = "_F", Flores = new[] { "Flores_Suelo_F" }, Riego = 0.5f, Suelo = "M_SueloFuturo", Surcos = "M_SurcoFuturo", Relleno = new[] { "Deco_Cafeto_F", "Deco_Cristal_F", "Deco_Antena_F", "Deco_Cafeto_F", "Deco_Cristal_F", "Deco_Dron_F", "Deco_Cafeto_F", "Deco_Cristal_F", "Deco_Cupula_F" },
            Bajos = new[] { "Deco_Cafeto_F", "Deco_Cristal_F", "Deco_Cupula_F", "Deco_Cafeto_F", "Deco_Cristal_F", "Deco_Antena_F", "Deco_Dron_F" }, Altos = new[] { "Palma_Luz_A_F", "Torre_F", "Palma_Luz_B_F" }, Lomas = new[] { "Loma_F" }, Frente = "Cafeto_Grande_F", Lateral = "Cascada_F", Llegada = "Terminal_F", Casita = "Isla_Casita_F", Islas = new[] { "Isla_Holo_F", "Isla_Palma_F" }
        };

        public static Paisaje De(Nivel n)
        {
            int c = n.Capitulo; if (n.Viaje == Viaje.Futuro) return Futuro; if (n.Viaje == Viaje.Curva32) return c <= 10 ? Curva : c <= 12 ? Vuelta : Amanece; if (n.EsExtra || c <= 10) return Cafetal;
            if (c <= 20) return c <= 11 ? Cafetal : c <= 16 ? Calida : Costa;
            if (c <= 40) return (c % 5) switch { 1 or 3 => Paramo, 4 => Calida, _ => Cafetal };
            return c <= 41 || c >= 53 ? Cafetal : Desierto;
        }

        public string Uno(string[] de, System.Random azar) { for (int i = 0; i < 6; i++) { var m = de[azar.Next(de.Length)]; if (CatalogoArte.Hay(m)) return m; } return Terror ? "Deco_Roca_A" : "Deco_Arbol"; }
        /// La pieza de este mundo (Via_Recta_F) o, si no tiene una propia, la de siempre.
        public string Pieza(string m) => Sufijo.Length > 0 && CatalogoArte.Hay(m + Sufijo) ? m + Sufijo : m;
        public string ConRespaldo(string m, string si) => m != null && CatalogoArte.Hay(m) ? m : si;
        public string UnaCasita(int k) { if (Sufijo.Length > 0 && CatalogoArte.Hay("Isla_Casita_C" + Sufijo)) return "Isla_Casita_" + new[] { "", "B_", "C_" }[k % 3] + Sufijo.Substring(1); if (Casita != "Isla_Casita_" && CatalogoArte.Hay(Casita) && (Terror || Sufijo.Length > 0 || k % 3 != 2)) return Casita; return "Isla_Casita_" + "ABC"[k % 3]; }

        /// Cambia la hierba de siempre por el suelo de este paisaje.
        public void Vestir(GameObject g)
        {
            if (Suelo == "M_Hierba") return; var m = CatalogoArte.Material(Suelo); if (!m) return; var surco = Surcos != null ? CatalogoArte.Material(Surcos) : null;
            foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true)) { var ms = r.sharedMaterials; bool toca = false; for (int i = 0; i < ms.Length; i++) if (ms[i] && (ms[i].name == "M_Hierba" || ms[i].name == "M_HierbaClara")) { ms[i] = m; toca = true; } else if (surco && ms[i] && ms[i].name == "M_Follaje") { ms[i] = surco; toca = true; } if (toca) r.sharedMaterials = ms; }
        }
    }
}
