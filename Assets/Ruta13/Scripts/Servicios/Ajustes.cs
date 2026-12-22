using System;
using System.Collections.Generic;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    /// <summary>
    /// Preferencias de este teléfono. Van en su propio archivo: no viajan con la cuenta ni se pierden al
    /// cambiar de partida. Cambiar un valor avisa al momento; los volúmenes se guardan con
    /// <see cref="Guardar"/> al soltar la barra y los interruptores se guardan solos.
    /// </summary>
    public sealed class Ajustes
    {
        const int Formato = 1;
        public static readonly IReadOnlyList<string> Idiomas = new[] { "es", "en", "pt" };

        readonly ArchivoAtomico archivo;
        float musica = 1, efectos = 1, ambiente = 1, voz = 1; // a tope suena la mezcla de la pág. 17
        bool subtitulos = true, movimientoReducido, vibracion = true, tutorialVisto;
        string idioma;

        public event Action Cambio;

        /// <param name="idiomaDelTelefono">Código de dos letras; se usa solo la primera vez.</param>
        public Ajustes(string ruta, string idiomaDelTelefono = "es", IDisco disco = null)
        {
            archivo = new ArchivoAtomico(ruta, Formato, disco);
            idioma = Admitido(idiomaDelTelefono);
            Dictionary<string, object> o = archivo.Abrir(out int _);
            if (o == null) return;
            try
            {
                musica = Volumen(Json.Decimal(o, "musica", musica));
                efectos = Volumen(Json.Decimal(o, "efectos", efectos));
                ambiente = Volumen(Json.Decimal(o, "ambiente", ambiente));
                voz = Volumen(Json.Decimal(o, "voz", voz));
                subtitulos = Json.Booleano(o, "subtitulos", subtitulos);
                movimientoReducido = Json.Booleano(o, "movimientoReducido", movimientoReducido);
                vibracion = Json.Booleano(o, "vibracion", vibracion);
                tutorialVisto = Json.Booleano(o, "tutorialVisto", tutorialVisto);
                idioma = Admitido(Json.Texto(o, "idioma", idioma));
            }
            catch (FormatException) { } // lo que no se entienda queda como de fábrica
        }

        public float Musica { get => musica; set => Volumen(ref musica, value); }
        public float Efectos { get => efectos; set => Volumen(ref efectos, value); }
        /// <summary>Lluvia y motor.</summary>
        public float Ambiente { get => ambiente; set => Volumen(ref ambiente, value); }
        /// <summary>Voces de la radio.</summary>
        public float Voz { get => voz; set => Volumen(ref voz, value); }
        public bool Subtitulos { get => subtitulos; set => Interruptor(ref subtitulos, value); }
        public bool MovimientoReducido { get => movimientoReducido; set => Interruptor(ref movimientoReducido, value); }
        public bool Vibracion { get => vibracion; set => Interruptor(ref vibracion, value); }
        public bool TutorialVisto { get => tutorialVisto; set => Interruptor(ref tutorialVisto, value); }

        /// <summary>«es», «en» o «pt».</summary>
        public string Idioma
        {
            get => idioma;
            set
            {
                string nuevo = Admitido(value);
                if (nuevo == idioma) return;
                idioma = nuevo;
                Guardar();
                Cambio?.Invoke();
            }
        }

        public bool Guardar() => archivo.Guardar(new Dictionary<string, object>
        {
            ["musica"] = (double)musica, ["efectos"] = (double)efectos, ["ambiente"] = (double)ambiente, ["voz"] = (double)voz,
            ["subtitulos"] = subtitulos, ["movimientoReducido"] = movimientoReducido, ["vibracion"] = vibracion, ["tutorialVisto"] = tutorialVisto, ["idioma"] = idioma
        }, false);

        void Volumen(ref float campo, float valor)
        {
            valor = Volumen(valor);
            if (campo == valor) return;
            campo = valor;
            Cambio?.Invoke();
        }

        void Interruptor(ref bool campo, bool valor)
        {
            if (campo == valor) return;
            campo = valor;
            Guardar();
            Cambio?.Invoke();
        }

        static float Volumen(double v) => double.IsNaN(v) ? 0 : (float)Math.Min(1, Math.Max(0, v));

        static string Admitido(string codigo)
        {
            string dos = codigo == null || codigo.Length < 2 ? "" : codigo.Substring(0, 2).ToLowerInvariant();
            foreach (string i in Idiomas)
                if (i == dos) return i;
            return dos == "" ? "es" : "en"; // un teléfono en francés o japonés se entiende mejor en inglés
        }
    }
}
