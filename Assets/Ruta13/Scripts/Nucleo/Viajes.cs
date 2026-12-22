using System;
using System.Collections.Generic;
using System.Globalization;

namespace Ruta13.Nucleo
{
    /// <summary>Las tres historias del juego.</summary>
    public enum Viaje
    {
        Historia,
        /// <summary>La curva 32: el modo de terror.</summary>
        Curva32,
        /// <summary>Ruta 3013: el bus cayó en un hoyo negro y busca cómo volver.</summary>
        Futuro
    }

    /// <summary>Un tramo largo de la historia. La primera va con el juego; las otras se abren pagando su peaje.</summary>
    public sealed class Temporada
    {
        public int Numero { get; }
        public int Desde { get; }
        public int Hasta { get; }
        public int PorCapitulo { get; }
        public int PrimerCapitulo { get; }
        public int Capitulos => (Hasta - Desde + 1) / PorCapitulo;
        public int UltimoCapitulo => PrimerCapitulo + Capitulos - 1;
        internal Temporada(int numero, int desde, int hasta, int porCapitulo, int primerCapitulo)
        {
            Numero = numero;
            Desde = desde;
            Hasta = hasta;
            PorCapitulo = porCapitulo;
            PrimerCapitulo = primerCapitulo;
        }
    }

    /// <summary>Cómo se reparten los niveles: N001–N1000 (historia), T001–T150 (La curva 32), F001–F100 (Ruta 3013) y X01–X10 (rutas extra).</summary>
    public static class Viajes
    {
        public const int NivelesHistoria = 1000, NivelesTerror = 150, NivelesFuturo = 100, Extras = 10;
        /// <summary>La curva 32 y Ruta 3013 van en capítulos de diez.</summary>
        public const int PorDiez = 10;
        /// <summary>Nivel de la historia que abre cada viaje.</summary>
        public const int TerrorSeAbreEn = 30, FuturoSeAbreEn = 20;
        /// <summary>Donde termina la primera parte de La curva 32, la de los trece nombres. Después se lleva a cada uno a su casa.</summary>
        public const int FinDeLosNombres = 100;
        public const int CapitulosHistoria = 55;
        public static IReadOnlyList<Viaje> Todos { get; } = Array.AsReadOnly(new[] { Viaje.Historia, Viaje.Curva32, Viaje.Futuro });

        public static IReadOnlyList<Temporada> Temporadas { get; } = Array.AsReadOnly(new[]
        {
            new Temporada(1, 1, 130, 13, 1), new Temporada(2, 131, 300, 17, 11), new Temporada(3, 301, 700, 20, 21), new Temporada(4, 701, 1000, 20, 41)
        });

        public static int Niveles(Viaje v) => v == Viaje.Historia ? NivelesHistoria : v == Viaje.Curva32 ? NivelesTerror : NivelesFuturo;
        public static int Capitulos(Viaje v) => v == Viaje.Historia ? CapitulosHistoria : Niveles(v) / PorDiez;

        static char Letra(Viaje v) => v == Viaje.Historia ? 'N' : v == Viaje.Curva32 ? 'T' : 'F';
        /// <summary>Viaje al que pertenece un id. Las rutas extra son de la historia.</summary>
        public static Viaje De(string id) => id[0] == 'T' ? Viaje.Curva32 : id[0] == 'F' ? Viaje.Futuro : Viaje.Historia;
        /// <summary>Nivel de la historia que hay que ganar para abrir ese viaje, o 0 si siempre está abierto.</summary>
        public static int SeAbreEn(Viaje v) => v == Viaje.Curva32 ? TerrorSeAbreEn : v == Viaje.Futuro ? FuturoSeAbreEn : 0;

        public static string Id(Viaje v, int numero) => Letra(v) + numero.ToString("000", CultureInfo.InvariantCulture);
        public static string IdExtra(int capitulo) => "X" + capitulo.ToString("00", CultureInfo.InvariantCulture);

        public static Temporada TemporadaDe(int numeroHistoria)
        {
            foreach (Temporada t in Temporadas)
                if (numeroHistoria <= t.Hasta) return t;
            return Temporadas[Temporadas.Count - 1];
        }

        public static Temporada TemporadaDelCapitulo(int capitulo)
        {
            foreach (Temporada t in Temporadas)
                if (capitulo <= t.UltimoCapitulo) return t;
            return Temporadas[Temporadas.Count - 1];
        }

        /// <summary>Capítulo dentro de su viaje. La ruta extra X04 es del capítulo 4 de la historia.</summary>
        public static int CapituloDe(string id)
        {
            (char tipo, int n) = Partir(id);
            if (tipo == 'X') return n;
            if (tipo != 'N') return (n - 1) / PorDiez + 1;
            Temporada t = TemporadaDe(n);
            return t.PrimerCapitulo + (n - t.Desde) / t.PorCapitulo;
        }

        /// <summary>Primer y último nivel de un capítulo.</summary>
        public static (int desde, int hasta) Rango(Viaje v, int capitulo)
        {
            if (v != Viaje.Historia) return ((capitulo - 1) * PorDiez + 1, capitulo * PorDiez);
            Temporada t = TemporadaDelCapitulo(capitulo);
            int desde = t.Desde + (capitulo - t.PrimerCapitulo) * t.PorCapitulo;
            return (desde, desde + t.PorCapitulo - 1);
        }

        /// <summary>Último nivel de su capítulo (las rutas extra no cierran nada).</summary>
        public static bool CierraCapitulo(string id)
        {
            (char tipo, int n) = Partir(id);
            return tipo != 'X' && Rango(De(id), CapituloDe(id)).hasta == n;
        }

        /// <summary>Letra y número de un id. Lanza <see cref="FormatException"/> si no es de los nuestros.</summary>
        public static (char tipo, int numero) Partir(string id)
        {
            if (string.IsNullOrEmpty(id) || id.Length < 2 || (id[0] != 'N' && id[0] != 'X' && id[0] != 'T' && id[0] != 'F') ||
                !int.TryParse(id.Substring(1), NumberStyles.None, CultureInfo.InvariantCulture, out int n) || n < 1 ||
                n > (id[0] == 'X' ? Extras : Niveles(De(id))))
                throw new FormatException("Nivel con un id que no vale: " + id);
            return (id[0], n);
        }
    }
}
