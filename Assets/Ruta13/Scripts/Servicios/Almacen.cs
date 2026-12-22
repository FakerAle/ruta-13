using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    public interface IReloj
    {
        /// <summary>Hora universal.</summary>
        DateTime Ahora { get; }
    }

    public sealed class RelojDelSistema : IReloj
    {
        public DateTime Ahora => DateTime.UtcNow;
    }

    /// <summary>Lo poco que se le pide al disco, para poder simular un corte a mitad de una escritura.</summary>
    public interface IDisco
    {
        bool Existe(string ruta);
        byte[] Leer(string ruta);
        /// <summary>Escribe el archivo entero. Con <paramref name="duradero"/> espera a que llegue al disco de verdad.</summary>
        void Escribir(string ruta, byte[] datos, bool duradero);
        void Mover(string desde, string hasta);
        void Borrar(string ruta);
    }

    public sealed class DiscoReal : IDisco
    {
        public bool Existe(string ruta) => File.Exists(ruta);
        public byte[] Leer(string ruta) => File.ReadAllBytes(ruta);

        public void Escribir(string ruta, byte[] datos, bool duradero)
        {
            string carpeta = Path.GetDirectoryName(ruta);
            if (!string.IsNullOrEmpty(carpeta)) Directory.CreateDirectory(carpeta);
            using (var f = new FileStream(ruta, FileMode.Create, FileAccess.Write, FileShare.None))
            {
                f.Write(datos, 0, datos.Length);
                f.Flush(duradero);
            }
        }

        public void Mover(string desde, string hasta) => File.Move(desde, hasta);
        public void Borrar(string ruta) => File.Delete(ruta);
    }

    /// <summary>De dónde salieron los datos al abrir.</summary>
    public enum Origen
    {
        /// <summary>No había nada guardado.</summary>
        Vacio,
        Principal,
        /// <summary>Se cortó entre escribir y reemplazar: el temporal estaba completo y era el más nuevo.</summary>
        Temporal,
        /// <summary>El archivo principal estaba roto o faltaba.</summary>
        Respaldo,
        /// <summary>Había archivos, pero ninguno servía. Quedan guardados con la extensión «.roto».</summary>
        Perdido
    }

    /// <summary>
    /// Un archivo JSON que nunca queda a medias: se escribe aparte, se pasa el anterior a respaldo y se
    /// pone el nuevo en su sitio. Cada copia lleva su número de serie y una suma de verificación, así que
    /// al abrir se elige la más nueva que esté entera, se haya cortado donde se haya cortado.
    /// </summary>
    public sealed class ArchivoAtomico
    {
        public string Ruta { get; }
        public string RutaRespaldo => Ruta + ".respaldo";
        public string RutaTemporal => Ruta + ".nuevo";
        public Origen Origen { get; private set; } = Origen.Vacio;
        /// <summary>Texto de los datos que hay ahora mismo en el disco (sin el sobre), o null.</summary>
        public string Cuerpo { get; private set; }
        /// <summary>Último fallo al escribir, para el registro.</summary>
        public Exception UltimoFallo { get; private set; }

        readonly IDisco disco;
        readonly int formato;
        long serie;

        public ArchivoAtomico(string ruta, int formato, IDisco disco = null)
        {
            Ruta = ruta ?? throw new ArgumentNullException(nameof(ruta));
            this.formato = formato;
            this.disco = disco ?? new DiscoReal();
        }

        /// <summary>Datos guardados y el formato con que se escribieron, o null si no hay nada que sirva.</summary>
        public Dictionary<string, object> Abrir(out int formatoLeido)
        {
            formatoLeido = formato;
            Copia principal = Leer(Ruta, Origen.Principal), temporal = Leer(RutaTemporal, Origen.Temporal), respaldo = Leer(RutaRespaldo, Origen.Respaldo);
            Copia mejor = null;
            foreach (Copia c in new[] { principal, temporal, respaldo })
                if (c.datos != null && (mejor == null || c.serie > mejor.serie)) mejor = c;

            if (mejor == null)
            {
                bool habia = principal.existe || temporal.existe || respaldo.existe;
                Origen = habia ? Origen.Perdido : Origen.Vacio;
                if (principal.existe) Apartar(Ruta);
                if (respaldo.existe) Apartar(RutaRespaldo);
                return null;
            }

            // Un principal dañado no puede acabar de respaldo en el próximo guardado.
            if (principal.existe && principal.datos == null) Apartar(Ruta);
            Origen = mejor.origen;
            serie = mejor.serie;
            Cuerpo = mejor.cuerpo;
            formatoLeido = mejor.formato;
            return mejor.datos;
        }

        /// <summary>Verdadero si los datos quedaron guardados. Si algo falla, el archivo anterior sigue en su sitio.</summary>
        public bool Guardar(Dictionary<string, object> datos, bool duradero = true)
        {
            string cuerpo = Json.Escribir(datos);
            long nueva = serie + 1;
            string texto = "{\"formato\":" + formato.ToString(CultureInfo.InvariantCulture) + ",\"serie\":" + nueva.ToString(CultureInfo.InvariantCulture) +
                           ",\"suma\":\"" + Suma(formato, nueva, cuerpo) + "\",\"datos\":" + cuerpo + "}";
            try
            {
                disco.Escribir(RutaTemporal, Encoding.UTF8.GetBytes(texto), duradero);
                if (disco.Existe(Ruta))
                {
                    if (disco.Existe(RutaRespaldo)) disco.Borrar(RutaRespaldo);
                    disco.Mover(Ruta, RutaRespaldo);
                }
                disco.Mover(RutaTemporal, Ruta);
                serie = nueva;
                Cuerpo = cuerpo;
                UltimoFallo = null;
                return true;
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException)
            {
                UltimoFallo = e;
                // Lo que no se pudo guardar no puede aparecer la próxima vez: fuera el temporal y de vuelta el anterior.
                try
                {
                    if (disco.Existe(RutaTemporal)) disco.Borrar(RutaTemporal);
                    if (!disco.Existe(Ruta) && disco.Existe(RutaRespaldo)) disco.Mover(RutaRespaldo, Ruta);
                }
                catch (Exception otra) when (otra is IOException || otra is UnauthorizedAccessException) { }
                return false;
            }
        }

        public void Borrar()
        {
            foreach (string r in new[] { Ruta, RutaRespaldo, RutaTemporal })
                if (disco.Existe(r)) disco.Borrar(r);
            serie = 0;
            Cuerpo = null;
        }

        sealed class Copia
        {
            public bool existe;
            public Origen origen;
            public long serie;
            public int formato;
            public string cuerpo;
            public Dictionary<string, object> datos;
        }

        Copia Leer(string ruta, Origen origen)
        {
            var c = new Copia { origen = origen };
            try
            {
                if (!disco.Existe(ruta)) return c;
                c.existe = true;
                string texto = Encoding.UTF8.GetString(disco.Leer(ruta));
                Dictionary<string, object> sobre = Json.LeerObjeto(texto);
                int f = Json.Entero(sobre, "formato");
                long s = sobre["serie"] is long n ? n : throw new FormatException("serie");
                const string marca = ",\"datos\":";
                int corte = texto.IndexOf(marca, StringComparison.Ordinal) + marca.Length;
                string cuerpo = texto.Substring(corte, texto.Length - corte - 1);
                if (Json.Texto(sobre, "suma") != Suma(f, s, cuerpo)) return c;
                if (f > formato) return c; // lo escribió una versión más nueva del juego
                c.serie = s;
                c.formato = f;
                c.cuerpo = cuerpo;
                c.datos = Json.Objeto(sobre, "datos");
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException || e is FormatException || e is KeyNotFoundException || e is ArgumentException) { }
            return c;
        }

        void Apartar(string ruta)
        {
            try
            {
                string destino = ruta + ".roto";
                if (disco.Existe(destino)) disco.Borrar(destino);
                disco.Mover(ruta, destino);
            }
            catch (Exception e) when (e is IOException || e is UnauthorizedAccessException) { }
        }

        static string Suma(int formato, long serie, string cuerpo)
        {
            using (var h = new SHA256Managed()) // sin SHA256.Create(): busca la clase por su nombre y IL2CPP puede haberla quitado
            {
                byte[] r = h.ComputeHash(Encoding.UTF8.GetBytes(formato.ToString(CultureInfo.InvariantCulture) + "|" + serie.ToString(CultureInfo.InvariantCulture) + "|" + cuerpo));
                var b = new StringBuilder(r.Length * 2);
                foreach (byte x in r) b.Append(x.ToString("x2", CultureInfo.InvariantCulture));
                return b.ToString();
            }
        }
    }
}
