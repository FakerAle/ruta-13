using System.Collections.Generic;
using System.IO;
using System.Linq;
using Ruta13.Nucleo;

namespace Ruta13.Pruebas
{
    /// <summary>Datos de referencia. Sirve igual en el corredor de Unity y en la consola: los dos arrancan en la carpeta del proyecto.</summary>
    static class Archivos
    {
        static string raiz;
        static Catalogo catalogo;

        public static string Raiz
        {
            get
            {
                if (raiz != null) return raiz;
                for (DirectoryInfo d = new DirectoryInfo(Directory.GetCurrentDirectory()); d != null; d = d.Parent)
                    if (File.Exists(Path.Combine(d.FullName, "Assets/Ruta13/Resources/Datos/tableros.txt"))) return raiz = d.FullName;
                throw new FileNotFoundException("No encuentro la carpeta del proyecto desde " + Directory.GetCurrentDirectory());
            }
        }

        public static string Recurso(string nombre) => nombre == "tableros.txt" ? Tableros : File.ReadAllText(Path.Combine(Raiz, "Assets/Ruta13/Resources/Datos", nombre));
        public static string Referencia(string nombre) => File.ReadAllText(Path.Combine(Raiz, "Data/datos", nombre));

        /// <summary>Los tableros del juego. RUTA13_TABLEROS pone otros en su lugar (ver probar_nucleo.sh).</summary>
        static string Tableros => File.ReadAllText(System.Environment.GetEnvironmentVariable("RUTA13_TABLEROS") ?? Path.Combine(Raiz, "Assets/Ruta13/Resources/Datos/tableros.txt"));
        public static Catalogo Catalogo => catalogo ?? (catalogo = Catalogo.Leer(Tableros));
        public static Nivel Tablero(string id) => Catalogo.Buscar(id);

        public static IEnumerable<Nivel> Niveles => Catalogo.Ids.Select(Catalogo.Buscar);
    }
}
