using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using NUnit.Framework;
using Ruta13.Nucleo;
using Ruta13.Servicios;

namespace Ruta13.Pruebas
{
    public class PruebasJuegoEntero
    {
        /// <summary>
        /// Los 1.260 seguidos, como los juega una persona: en el orden en que se abren, con los giros de cada tablero y la energía, y
        /// sin pistas, deshacer ni «+1 giro». Solo se pagan los dos peajes. Con los dos paquetes, lo mismo y cuatro giros más.
        /// </summary>
        [Test]
        public void SePasaDePrincipioAFin() => Parallel.Invoke(() => ElJuegoEntero(false), () => ElJuegoEntero(true));

        static void ElJuegoEntero(bool conPaquetes)
        {
            Central c = Central.Crear("/datos", n => Archivos.Recurso(n == "tableros" ? "tableros.txt" : n + ".json"), "es", disco: new DiscoDePrueba(), reloj: new RelojDePrueba());
            Progreso p = c.Progreso;
            if (conPaquetes) foreach (string id in new[] { p.Economia.Mejoras.Id, p.Economia.VideosLibres.Id }) Assert.IsTrue(c.Caja.Comprar(id));
            int bono = conPaquetes ? 4 : 0, justos = 0;
            Assert.AreEqual(bono, p.BonoDeGiros);
            int[] kit = { p.Guardadas(Ayuda.Pista), p.Guardadas(Ayuda.Deshacer), p.Guardadas(Ayuda.Extra) };
            var jugados = new HashSet<string>();
            while (true)
            {
                Cierre caseta = p.ProximoPendiente == null ? default : p.PorQueCerrado(p.ProximoPendiente);
                if (caseta.Motivo == MotivoCierre.Peaje) Assert.IsTrue(p.Economia.EsGratis(caseta.Temporada) ? p.AbrirGratis(caseta.Temporada) : c.Caja.Comprar(p.Economia.Peaje(caseta.Temporada).Id));
                string id = Enumerable.Range(1, 10).Select(i => "X" + i.ToString("00")).Concat(Viajes.Todos.Select(p.Proximo)).FirstOrDefault(x => x != null && !p.Ganado(x) && p.Abierto(x));
                if (id == null) break;
                Nivel n = p.BuscarNivel(id);
                var j = new Partida(p, n);
                Assert.AreEqual(CobroDeEnergia.Pagada, j.Entrada, id + ": no alcanza la energía");
                Assert.AreEqual(n.Limite + bono, j.Intento.GirosRestantes, id + ": no da los giros que promete");
                while (j.Llegada == null)
                {
                    Assert.Greater(j.Intento.GirosRestantes, 0, id + ": se acaban los giros antes de llegar");
                    EstadoPista e = j.Intento.Pista();
                    Assert.IsTrue(j.Mover(e.Celda, e.Accion).Aceptado, id);
                }
                Assert.AreEqual((n.Minimo, n.Limite + bono - n.Minimo), (j.Intento.GirosUsados, j.Intento.GirosRestantes), id);
                Assert.IsTrue(p.Ganado(id) && jugados.Add(id), id);
                Assert.AreEqual(p.TopeDeEnergia, p.Energia, id + ": quien gana no se queda sin energía");
                if (n.Limite == n.Minimo) justos++;
            }
            CollectionAssert.AreEquivalent(Archivos.Catalogo.Ids, jugados);
            foreach (Viaje v in Viajes.Todos) Assert.AreEqual((Viajes.Niveles(v), (string)null), (p.Superados(v), p.Proximo(v)));
            CollectionAssert.AreEqual(kit, new[] { p.Guardadas(Ayuda.Pista), p.Guardadas(Ayuda.Deshacer), p.Guardadas(Ayuda.Extra) }, "no gastó ninguna ayuda");
            Console.WriteLine("        " + jugados.Count + " niveles seguidos" + (conPaquetes ? " con los dos paquetes" : "") + ", " + justos + " de ellos con los giros exactos");
        }
    }
}
