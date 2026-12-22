using System.Collections.Generic;
using UnityEngine;

namespace Ruta13.Sonido
{
    /// <summary>Los audios del juego. Lo que quede vacío simplemente no suena.</summary>
    [CreateAssetMenu(menuName = "Ruta 13/Banco de sonido", fileName = "BancoDeSonido")]
    public sealed class BancoDeSonido : ScriptableObject
    {
        [Header("Musica: cuatro capas de 40 s con el mismo inicio")]
        public AudioClip cuerdas;
        public AudioClip pulso, llamada, tension;
        [Header("Temporadas 2, 3 y 4, La curva 32 y Ruta 3013: las mismas capas")]
        public AudioClip cuerdasCosta;
        public AudioClip pulsoCosta, llamadaCosta, cuerdasParamo, pulsoParamo, llamadaParamo, cuerdasDesierto, pulsoDesierto, llamadaDesierto;
        public AudioClip cuerdasCurva, pulsoCurva, llamadaCurva, tensionCurva, cuerdasFuturo, pulsoFuturo, llamadaFuturo;
        [Header("Tablero")]
        public AudioClip giro;
        public AudioClip conexion, tope, parada, radio, llegada, suben1, suben2, suben3, cadena, desliza, agrieta, rompe, hoja, nota, talanquera, casete, pierde, hoyo;
        [Header("Bucles")]
        public AudioClip lluvia;
        public AudioClip motor;
        public AudioClip rio, mar, viento, cinta, grillos;
        [Header("Interfaz")]
        public AudioClip clic;
        public AudioClip monedas, panel, desbloqueo, compra, error, perilla, bocina, puerta;

        /// <summary>Archivo de Assets/Ruta13/Audio (sin extensión) que va en cada campo, para rellenarlo por código.</summary>
        public static readonly IReadOnlyDictionary<string, string> Archivos = new Dictionary<string, string>
        {
            ["cuerdas"] = "01_cuerdas", ["pulso"] = "02_pulso", ["llamada"] = "03_llamada", ["tension"] = "04_tension",
            ["giro"] = "giro", ["conexion"] = "conexion", ["tope"] = "tope", ["parada"] = "parada", ["radio"] = "radio", ["llegada"] = "llegada",
            ["lluvia"] = "lluvia_8s", ["motor"] = "motor_8s", ["rio"] = "rio_8s", ["clic"] = "ui_clic", ["monedas"] = "ui_monedas", ["panel"] = "ui_panel",
            ["desbloqueo"] = "ui_desbloqueo", ["compra"] = "ui_compra", ["error"] = "ui_error", ["perilla"] = "ui_perilla", ["bocina"] = "bocina", ["puerta"] = "puerta",
            ["cuerdasCosta"] = "01_cuerdas_costa", ["pulsoCosta"] = "02_pulso_costa", ["llamadaCosta"] = "03_llamada_costa",
            ["cuerdasParamo"] = "01_cuerdas_paramo", ["pulsoParamo"] = "02_pulso_paramo", ["llamadaParamo"] = "03_llamada_paramo",
            ["cuerdasDesierto"] = "01_cuerdas_desierto", ["pulsoDesierto"] = "02_pulso_desierto", ["llamadaDesierto"] = "03_llamada_desierto",
            ["cuerdasCurva"] = "01_cuerdas_curva", ["pulsoCurva"] = "02_pulso_curva", ["llamadaCurva"] = "03_llamada_curva", ["tensionCurva"] = "04_tension_curva",
            ["cuerdasFuturo"] = "01_cuerdas_futuro", ["pulsoFuturo"] = "02_pulso_futuro", ["llamadaFuturo"] = "03_llamada_futuro",
            ["mar"] = "mar_8s", ["viento"] = "viento_8s", ["cinta"] = "cinta_8s", ["grillos"] = "grillos_8s",
            ["suben1"] = "suben_1", ["suben2"] = "suben_2", ["suben3"] = "suben_3", ["cadena"] = "cadena", ["desliza"] = "desliza", ["agrieta"] = "agrieta", ["rompe"] = "rompe",
            ["hoja"] = "hoja", ["nota"] = "nota", ["talanquera"] = "talanquera", ["casete"] = "casete", ["pierde"] = "pierde", ["hoyo"] = "hoyo"
        };

        /// <summary>Las cuatro capas de un tema. Si a uno le falta alguna, suena el de siempre.</summary>
        public AudioClip[] Capas(TemaMusical t)
        {
            AudioClip[] c = t == TemaMusical.Costa ? new[] { cuerdasCosta, pulsoCosta, llamadaCosta, tension } : t == TemaMusical.Paramo ? new[] { cuerdasParamo, pulsoParamo, llamadaParamo, tension }
                : t == TemaMusical.Desierto ? new[] { cuerdasDesierto, pulsoDesierto, llamadaDesierto, tension } : t == TemaMusical.Curva32 ? new[] { cuerdasCurva, pulsoCurva, llamadaCurva, tensionCurva } : t == TemaMusical.Futuro ? new[] { cuerdasFuturo, pulsoFuturo, llamadaFuturo, tension } : null;
            return c != null && System.Array.TrueForAll(c, x => x != null) ? c : new[] { cuerdas, pulso, llamada, tension };
        }
    }
}
