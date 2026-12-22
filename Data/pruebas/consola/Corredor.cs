using System;
using System.Diagnostics;
using System.Linq;
using System.Reflection;
using NUnit.Framework;

/// <summary>
/// Corredor mínimo de las mismas pruebas NUnit de Assets/Ruta13/Tests, sin abrir Unity.
/// Uso: Corredor [texto que debe contener el nombre]
/// </summary>
static class Corredor
{
    static int Main(string[] args)
    {
        System.Threading.Thread.CurrentThread.CurrentCulture = new System.Globalization.CultureInfo("es-CO"); // coma decimal: que nada dependa del idioma
        string filtro = args.Length > 0 ? args[0] : "";
        int bien = 0, mal = 0;
        var total = Stopwatch.StartNew();
        foreach (Type tipo in typeof(Corredor).Assembly.GetTypes().Where(t => t.IsClass && !t.IsAbstract).OrderBy(t => t.Name))
        {
            MethodInfo[] metodos = tipo.GetMethods(BindingFlags.Public | BindingFlags.Instance | BindingFlags.DeclaredOnly);
            MethodInfo antes = metodos.FirstOrDefault(m => m.IsDefined(typeof(SetUpAttribute), true));
            MethodInfo despues = metodos.FirstOrDefault(m => m.IsDefined(typeof(TearDownAttribute), true));
            foreach (MethodInfo m in metodos.Where(m => m.IsDefined(typeof(TestAttribute), true)))
            {
                string nombre = tipo.Name + "." + m.Name;
                if (nombre.IndexOf(filtro, StringComparison.OrdinalIgnoreCase) < 0) continue;
                var reloj = Stopwatch.StartNew();
                object o = Activator.CreateInstance(tipo);
                try
                {
                    antes?.Invoke(o, null);
                    m.Invoke(o, null);
                    bien++;
                    Console.WriteLine("  bien  " + nombre + "  (" + reloj.ElapsedMilliseconds + " ms)");
                }
                catch (TargetInvocationException e)
                {
                    mal++;
                    Console.WriteLine("  MAL   " + nombre + "\n" + e.InnerException);
                }
                finally
                {
                    try { despues?.Invoke(o, null); } catch (TargetInvocationException e) { Console.WriteLine("  (al limpiar) " + e.InnerException.Message); }
                }
            }
        }
        Console.WriteLine(bien + " pruebas bien, " + mal + " mal, en " + total.Elapsed.TotalSeconds.ToString("0.0") + " s");
        return mal == 0 && bien > 0 ? 0 : 1;
    }
}
