using System.Collections.Generic;

namespace Ruta13.Sonido
{
    /// <summary>Sonido suelto con el que empieza un mensaje, detrás del chasquido de la radio.</summary>
    public enum ToqueDeSenal { Campana, Cruce, CuatroNotas, Cajita, Casete, Hoyo }

    /// <summary>
    /// La señal sonora de cada capítulo (pág. 9): qué se oye alrededor de la voz en la conversación que lo abre.
    /// El nombre viene en «senal» de radio.json. Mientras alguien habla manda la fila «Mensaje» de la pág. 17.
    /// </summary>
    public sealed class SenalDeRadio
    {
        const float No = float.NegativeInfinity;

        /// <summary>dB de cada capa entre frase y frase. Cuando se oye una voz, las cuerdas bajan a los −16 de la pág. 17.</summary>
        public float Cuerdas { get; private set; } = -8;
        public float Pulso { get; private set; } = No;
        public float Llamada { get; private set; } = No;
        /// <summary>Segundos de música callada antes de que entre, y en cuántos entra.</summary>
        public float Espera { get; private set; }
        public float Entrada { get; private set; } = 0.6f;
        /// <summary>Lluvia de 0 a 1, o null para dejar la que hubiera.</summary>
        public float? Lluvia { get; private set; }
        /// <summary>Bucle de fondo y su volumen, de 0 a 1.</summary>
        public BucleDeFondo Bucle { get; private set; }
        public float Fondo { get; private set; }
        /// <summary>Música que trae puesta, o null para dejar la que hubiera.</summary>
        public TemaMusical? Tema { get; private set; }
        /// <summary>El bus espera en marcha lenta.</summary>
        public bool Motor { get; private set; }
        /// <summary>Segundo después del chasquido, qué suena, volumen y tono.</summary>
        public IReadOnlyList<(float en, ToqueDeSenal que, float volumen, float tono)> Toques { get; private set; } = new (float, ToqueDeSenal, float, float)[0];

        /// <summary>Mensaje a pantalla completa sin señal propia: solo las cuerdas, al mismo nivel que los demás.</summary>
        public static readonly SenalDeRadio Ninguna = new SenalDeRadio();

        static readonly Dictionary<string, SenalDeRadio> Todas = new Dictionary<string, SenalDeRadio>
        {
            // 01 Tiple y lluvia. La capa de la llamada es la del tiple.
            ["tiple_lluvia"] = new SenalDeRadio { Cuerdas = -16, Llamada = -11, Lluvia = 0.8f },
            // 02 Cuerdas más claras: al frente y sin nada encima.
            ["cuerdas_claras"] = new SenalDeRadio { Cuerdas = -6 },
            // 03 Río en el fondo
            ["rio"] = new SenalDeRadio { Cuerdas = -12, Bucle = BucleDeFondo.Rio, Fondo = 0.35f },
            // 04 Campana breve
            ["campana"] = new SenalDeRadio { Toques = new[] { (0f, ToqueDeSenal.Campana, 0.8f, 1f) } },
            // 05 Cruce discreto: dos avisos bajitos, uno por arriba y otro por debajo.
            ["cruce"] = new SenalDeRadio { Toques = new[] { (0f, ToqueDeSenal.Cruce, 0.45f, 1f), (0.42f, ToqueDeSenal.Cruce, 0.35f, 0.75f) } },
            // 06 Solo la llamada: se va todo lo demás.
            ["llamada"] = new SenalDeRadio { Cuerdas = No, Lluvia = 0, Toques = new[] { (0.1f, ToqueDeSenal.CuatroNotas, 0.8f, 1f) } },
            // 07 Dos campanas: la plaza y la casa del farol.
            ["dos_campanas"] = new SenalDeRadio { Toques = new[] { (0f, ToqueDeSenal.Campana, 0.8f, 1f), (0.55f, ToqueDeSenal.Campana, 0.8f, 1.125f) } },
            // 08 Regresa el bajo. Va en las capas de cuerdas y pulso: se callan un momento y vuelven.
            ["bajo"] = new SenalDeRadio { Cuerdas = -8, Pulso = -13, Espera = 0.9f, Entrada = 1.4f },
            // 09 Pulso contenido
            ["pulso"] = new SenalDeRadio { Pulso = -11 },
            // 10 Motor y silencio
            ["motor"] = new SenalDeRadio { Cuerdas = No, Lluvia = 0, Motor = true },
            // Último plano de N130: ya no queda ni el motor.
            ["motor_silencio"] = new SenalDeRadio { Cuerdas = No, Lluvia = 0 },
            // Los casetes de Inés y Alma (N148 y N216): se hunde la tecla y queda el soplo de la cinta.
            ["casete"] = new SenalDeRadio { Cuerdas = -13, Lluvia = 0, Bucle = BucleDeFondo.Cinta, Fondo = 0.45f, Toques = new[] { (0f, ToqueDeSenal.Casete, 1f, 1f) } },
            // N300: apagan el motor y se oye el mar. Nada más.
            ["mar"] = new SenalDeRadio { Cuerdas = No, Lluvia = 0, Entrada = 1.4f, Bucle = BucleDeFondo.Mar, Fondo = 0.45f },
            // El páramo cerrado y el desierto: viento por detrás de la voz.
            ["viento"] = new SenalDeRadio { Cuerdas = -13, Lluvia = 0, Bucle = BucleDeFondo.Viento, Fondo = 0.35f },
            // La curva 32: el nocturno llama. Dron, viento y las cuatro notas en la cajita.
            ["nocturno"] = new SenalDeRadio { Tema = TemaMusical.Curva32, Cuerdas = -9, Pulso = -10, Lluvia = 0, Toques = new[] { (0.5f, ToqueDeSenal.Cajita, 0.7f, 1f) } },
            // T100: dicen los trece nombres. Todo callado, y las cuatro notas vuelven a ser las de la ruta, en mayor.
            ["trece"] = new SenalDeRadio { Tema = TemaMusical.Cordillera, Cuerdas = No, Lluvia = 0, Toques = new[] { (0.1f, ToqueDeSenal.CuatroNotas, 0.8f, 1f) } },
            // El nocturno ya sabe a dónde va: los lleva a su casa. La misma carretera, con menos viento.
            ["vuelta"] = new SenalDeRadio { Tema = TemaMusical.Curva32, Cuerdas = -8, Pulso = -14, Lluvia = 0, Toques = new[] { (0.5f, ToqueDeSenal.Cajita, 0.6f, 1.125f) } },
            // F001: el bus cae en el hueco. Se va todo y queda un soplo.
            ["hueco"] = new SenalDeRadio { Tema = TemaMusical.Futuro, Cuerdas = No, Lluvia = 0, Entrada = 1.6f, Bucle = BucleDeFondo.Cinta, Fondo = 0.3f, Toques = new[] { (0f, ToqueDeSenal.Hoyo, 1f, 0.8f) } },
            // Ruta 3013: Tuerca habla por la radio. El colchón, el pulso lejos y las cuatro notas un poco más arriba.
            ["futuro"] = new SenalDeRadio { Tema = TemaMusical.Futuro, Cuerdas = -7, Pulso = -13, Lluvia = 0, Toques = new[] { (0.3f, ToqueDeSenal.CuatroNotas, 0.45f, 1.125f) } }
        };

        public static IEnumerable<string> Nombres => Todas.Keys;

        /// <summary>Null si el mensaje no trae señal o no se conoce: queda la mezcla normal de un mensaje.</summary>
        public static SenalDeRadio De(string nombre) => nombre != null && Todas.TryGetValue(nombre, out SenalDeRadio s) ? s : null;
    }
}
