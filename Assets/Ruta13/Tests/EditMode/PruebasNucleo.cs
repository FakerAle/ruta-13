using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using NUnit.Framework;
using Ruta13.Nucleo;

namespace Ruta13.Pruebas
{
    public class PruebasNucleo
    {
        static Nivel N(string id) => Archivos.Tablero(id);

        /// <summary>Tablero a mano. Cada celda son tres letras: clase, cómo empieza y cómo queda.</summary>
        static Nivel Hecho(string id, int ancho, int alto, int salida, int meta, int limite, string celdas, string paradas = "", string cadenas = "", string sueltas = "") =>
            new Nivel(string.Join("|", id, ancho, alto, salida, meta, 1, limite, celdas.Replace(" ", ""), paradas, cadenas, sueltas, 0));

        static ResultadoGiro Tocar(Intento i, params int[] celdas)
        {
            ResultadoGiro r = default;
            foreach (int c in celdas)
            {
                r = i.Girar(c);
                Assert.AreEqual(TipoGiro.Aceptado, r.Tipo, i.Nivel.Id + " celda " + c);
            }
            return r;
        }

        /// <summary>Sigue las pistas hasta ganar.</summary>
        static void Resolver(Intento i)
        {
            for (int k = 0; !i.Ganado && k < 400; k++)
            {
                EstadoPista p = i.Pista();
                Assert.IsTrue(p.Disponible, i.Nivel.Id + " " + p.Motivo);
                Assert.IsTrue(i.Mover(p.Celda, p.Accion).Acerco, i.Nivel.Id);
            }
            Assert.IsTrue(i.Ganado, i.Nivel.Id);
        }

        /// <summary>Un movimiento al azar de los que se pueden hacer, que no gane.</summary>
        static bool Enredar(Intento i, Random azar)
        {
            var o = new List<Accion>();
            for (int k = 0; k < 60; k++)
            {
                int c = azar.Next(i.Nivel.Celdas);
                i.Opciones(c, o);
                if (o.Count == 0) continue;
                if (i.Mover(c, o[azar.Next(o.Count)]).Gano) return false;
                return i.Minimo >= 0 || i.Deshacer(out _);
            }
            return true;
        }

        [Test]
        public void LosViajesSeRepartenEnCapitulos()
        {
            Assert.AreEqual(1000, Viajes.Temporadas.Sum(t => t.Hasta - t.Desde + 1));
            foreach (Viaje v in new[] { Viaje.Historia, Viaje.Curva32 })
            {
                int n = 1;
                for (int c = 1; c <= Viajes.Capitulos(v); c++)
                {
                    (int desde, int hasta) = Viajes.Rango(v, c);
                    Assert.AreEqual(n, desde, v + " " + c);
                    for (int i = desde; i <= hasta; i++)
                    {
                        Assert.AreEqual(c, Viajes.CapituloDe(Viajes.Id(v, i)));
                        Assert.AreEqual(i == hasta, Viajes.CierraCapitulo(Viajes.Id(v, i)));
                    }
                    n = hasta + 1;
                }
                Assert.AreEqual(Viajes.Niveles(v) + 1, n);
            }
            CollectionAssert.AreEqual(new[] { 1, 1, 2, 2, 3, 3, 4, 4 }, new[] { 1, 130, 131, 300, 301, 700, 701, 1000 }.Select(x => Viajes.TemporadaDe(x).Numero));
            CollectionAssert.AreEqual(new[] { 1, 1, 2, 2, 3, 3, 4, 4 }, new[] { 1, 10, 11, 20, 21, 40, 41, 55 }.Select(x => Viajes.TemporadaDelCapitulo(x).Numero));
            foreach (string malo in new[] { null, "", "N", "N0", "N000", "N1001", "T151", "F101", "F000", "X11", "M001", "N-01", "N 01", "N+1" })
                Assert.Throws<FormatException>(() => Viajes.Partir(malo), malo);
        }

        [Test]
        public void ElCatalogoArmaLoQueSePide()
        {
            Catalogo c = Catalogo.Leer(Archivos.Recurso("tableros.txt"));
            Assert.AreEqual(1260, c.Ids.Count);
            Assert.IsTrue(c.Existe("N1000") && c.Existe("T100") && c.Existe("X10"));
            Assert.IsFalse(c.Existe("N1001") || c.Existe(null) || c.Existe(""));
            Assert.IsNull(c.Buscar("N1001"));
            Assert.IsNull(c.Buscar(null));
            Assert.AreSame(c.Buscar("N001"), c.Buscar("N001"));
            foreach (string id in c.Ids)
            {
                Nivel n = c.Buscar(id);
                Assert.AreEqual(id, n.Id);
                Assert.AreEqual(id[0] == 'T' ? Viaje.Curva32 : id[0] == 'F' ? Viaje.Futuro : Viaje.Historia, n.Viaje);
                Assert.AreEqual(id[0] == 'X', n.EsExtra);
                Assert.AreEqual(Viajes.CapituloDe(id), n.Capitulo);
            }
            Assert.Throws<FormatException>(() => Catalogo.Leer("N001|1\nN001|1"), "repetido");
            Assert.Throws<FormatException>(() => Catalogo.Leer("hola"));
            string buena = PruebasTableros.Linea("N012");
            for (int k = 0; k < buena.Length; k++)
            {
                try { new Nivel(buena.Substring(0, k)); } // cortado: o vale o avisa con su nombre, nunca otra excepción
                catch (FormatException) { }
            }
        }

        [Test]
        public void SiguiendoLasPistasSeGanaConElMinimo()
        {
            foreach (Nivel n in Archivos.Niveles)
            {
                var i = new Intento(n);
                Assert.IsFalse(i.Ganado, n.Id);
                Assert.AreEqual(n.Limite, i.GirosRestantes, n.Id);
                Assert.AreEqual(n.Minimo, i.Minimo, n.Id);
                Assert.IsFalse(Trazador.UnidasALaMeta(n, i.Clases, i.Mascaras).Contains(n.Salida) && i.Trazo.Motivo != MotivoCorte.FaltanLosas && i.Trazo.Motivo != MotivoCorte.ParadasFueraDeOrden, n.Id);
                Resolver(i);
                Assert.IsTrue(i.ConMinimo, n.Id);
                Assert.AreEqual(n.Minimo, i.GirosUsados, n.Id);
                Assert.AreEqual(0, i.Errores, n.Id);
                Assert.AreEqual(n.Paradas.Count, i.Trazo.ParadasVisitadas, n.Id);
                Assert.AreEqual(n.Tramos, i.Trazo.Camino.Count, n.Id + " todas las losas se usan");
                Assert.AreEqual(0, i.Trazo.Faltan, n.Id);
                CollectionAssert.AreEquivalent(Enumerable.Range(0, n.Celdas).Where(c => Nivel.TieneVia(i.Clases[c])), i.Trazo.Camino.Distinct(), n.Id);
                CollectionAssert.AreEqual(i.Trazo.Camino.Reverse(), Trazador.UnidasALaMeta(n, i.Clases, i.Mascaras), n.Id);
                Assert.AreEqual(MotivoPista.YaGanado, i.Pista().Motivo);
            }
        }

        [Test]
        public void CadaMovimientoSeResuelveEnUnCuadro()
        {
            Catalogo c = Catalogo.Leer(Archivos.Recurso("tableros.txt"));
            Resolver(new Intento(c.Buscar("N700"))); // calentar
            double peor = 0, abrir = 0;
            string cual = "", cualAbrir = "";
            foreach (string id in c.Ids)
            {
                var r = Stopwatch.StartNew();
                var i = new Intento(c.Buscar(id));
                if (r.Elapsed.TotalMilliseconds > abrir) (abrir, cualAbrir) = (r.Elapsed.TotalMilliseconds, id);
                foreach (int m in i.Nivel.Moviles.Take(4))
                {
                    if (i.Ganado) break;
                    r.Restart();
                    i.Girar(m);
                    if (r.Elapsed.TotalMilliseconds > peor) (peor, cual) = (r.Elapsed.TotalMilliseconds, id);
                }
            }
            Console.WriteLine("        abrir el más lento: " + cualAbrir + " " + abrir.ToString("0.00") + " ms; mover el más lento: " + cual + " " + peor.ToString("0.00") + " ms");
            Assert.Less(Math.Max(peor, abrir), 25);
        }

        // 0 1 2 / 3 4 5 / 6 7 8: sube de 6 a 3, dobla, sigue por 4 y 5, y sube a 2.
        static Nivel Ese(string id = "N999", int limite = 9) => Hecho(id, 3, 3, 6, 2, limite, ".00 .00 s44  mc6 m5a m99  s11 .00 .00");

        [Test]
        public void MotivosDelCorte()
        {
            Nivel n = Ese();
            Trazo Con(params int[] m) => Trazador.Seguir(n, n.Clases, m);
            Assert.AreEqual(MotivoCorte.Ninguno, Con(0, 0, 4, 6, 10, 9, 1, 0, 0).Motivo);
            Assert.AreEqual(-1, Con(0, 0, 4, 6, 10, 9, 1, 0, 0).CeldaCorte);
            Trazo t = Con(0, 0, 4, 12, 10, 9, 1, 0, 0);
            Assert.AreEqual(MotivoCorte.FueraDelTablero, t.Motivo, "no salta a la última celda de la fila de arriba");
            Assert.AreEqual(3, t.CeldaCorte);
            t = Con(0, 0, 4, 5, 10, 9, 1, 0, 0);
            Assert.AreEqual((MotivoCorte.Terreno, 0), (t.Motivo, t.CeldaCorte));
            t = Con(0, 0, 4, 6, 5, 9, 1, 0, 0);
            Assert.AreEqual((MotivoCorte.SinConexion, 4, 3), (t.Motivo, t.CeldaCorte, t.Faltan));
            CollectionAssert.AreEqual(new[] { 6, 3 }, t.Camino);
            Assert.AreEqual(1, Con(0, 0, 4, 9, 10, 9, 1, 0, 0).Camino.Count, "3 no mira al sur");
        }

        [Test]
        public void SobrarCarreteraNoGana()
        {
            // El mismo trayecto con una losa suelta de nadie en la celda 8.
            Nivel n = Hecho("N999", 3, 3, 6, 2, 9, ".00 .00 s44  mc6 m5a m99  s11 .00 ma5");
            Trazo t = Trazador.Seguir(n, n.Clases, new[] { 0, 0, 4, 6, 10, 9, 1, 0, 5 });
            Assert.IsFalse(t.Completa);
            Assert.AreEqual((MotivoCorte.FaltanLosas, 1), (t.Motivo, t.Faltan));
        }

        [Test]
        public void CuentaLasLosasMalPuestas()
        {
            int llegan = 0;
            foreach (Nivel n in Archivos.Niveles)
            {
                var i = new Intento(n);
                Assert.Greater(i.MalPuestas, 0, n.Id + " sin empezar");
                for (int k = 0; !i.Ganado && k < 400; k++)
                {
                    EstadoPista p = i.Pista();
                    i.Mover(p.Celda, p.Accion);
                    // Llegar a la casa sin ganar siempre deja por lo menos una mal, y mientras falte algo nunca dice cero.
                    if (!i.Ganado) Assert.Greater(i.MalPuestas, 0, n.Id);
                    if (i.Trazo.LlegaMal) llegan++;
                }
                Assert.AreEqual((true, 0, false), (i.Ganado, i.MalPuestas, i.Trazo.LlegaMal), n.Id);
            }
            Assert.Greater(llegan, 20, "el caso casi no se dio: la prueba no prueba nada");

            // El N029 con el circulo suelto: toda la ruta bien menos la losa doble de la celda 31.
            Nivel n29 = N("N029");
            var m = new int[n29.Celdas];
            var bien = new Intento(n29);
            Resolver(bien);
            for (int c = 0; c < m.Length; c++) m[c] = bien.Mascaras[c];
            m[31] = Mascara.Girar(m[31], 1);
            Trazo t = Trazador.Seguir(n29, bien.Clases, m);
            Assert.AreEqual((MotivoCorte.FaltanLosas, 4, 1), (t.Motivo, t.Faltan, Solucionador.MalPuestas(n29, bien.Clases, m)));
            m[31] = Mascara.Girar(m[31], 1); // media vuelta a una doble la deja igual
            Assert.AreEqual(0, Solucionador.MalPuestas(n29, bien.Clases, m));
        }

        [Test]
        public void LaRedondaElCruceYLaDoble()
        {
            // Casita en el centro: entra por abajo y sale por la derecha; con tres carreteras pegadas ya no sabe seguir.
            Nivel casa = Hecho("N999", 3, 3, 7, 2, 9, "mc6 mcc s44  m33 c00 m99  .00 s11 .00", "4");
            Trazo Con(params int[] m) => Trazador.Seguir(casa, casa.Clases, m);
            Trazo t = Con(6, 12, 4, 3, 0, 9, 0, 1, 0); // 7 4 … con 1, 3 y 5 abiertas hacia la casa
            Assert.AreEqual(MotivoCorte.MuchasSalidas, t.Motivo);
            t = Con(6, 12, 4, 12, 0, 9, 0, 1, 0);
            Assert.AreEqual(MotivoCorte.MuchasSalidas, t.Motivo);
            t = Con(6, 9, 4, 12, 0, 9, 0, 1, 0);
            Assert.AreEqual((MotivoCorte.FaltanLosas, 1, 3), (t.Motivo, t.ParadasVisitadas, t.Faltan));
            CollectionAssert.AreEqual(new[] { 7, 4, 5, 2 }, t.Camino);

            // Cruce: sale de 9, sube por 5, da la vuelta por 1, 2 y 6, y vuelve a pasar por 5 de lado hasta 4.
            Nivel cruce = Hecho("N999", 4, 3, 9, 4, 9, ".00 f66 fcc .00  s22 x00 f99 .00  .00 s11 .00 .00".Replace("x00", "xff"));
            t = Trazador.Seguir(cruce, cruce.Clases, cruce.Mascaras);
            Assert.IsTrue(t.Completa, t.Motivo + " " + string.Join(" ", t.Camino));
            CollectionAssert.AreEqual(new[] { 9, 5, 1, 2, 6, 5, 4 }, t.Camino);
            Assert.AreEqual(7, cruce.Tramos);

            // Doble: el mismo dibujo pero en 5 hay dos curvas. Entra por el sur y sale por el oeste: no pasa por la vuelta.
            Nivel doble = Hecho("N999", 4, 3, 9, 4, 9, ".00 f66 fcc .00  s22 b36 f99 .00  .00 s11 .00 .00");
            t = Trazador.Seguir(doble, doble.Clases, new[] { 0, 6, 12, 0, 2, 3, 9, 0, 0, 1, 0, 0 });
            Assert.AreEqual((MotivoCorte.FaltanLosas, 4), (t.Motivo, t.Faltan));
            t = Trazador.Seguir(doble, doble.Clases, new[] { 0, 6, 12, 0, 2, 6, 9, 0, 0, 1, 0, 0 });
            Assert.IsTrue(t.Completa, t.Motivo.ToString());
            CollectionAssert.AreEqual(new[] { 9, 5, 6, 2, 1, 5, 4 }, t.Camino);
        }

        [Test]
        public void ParadasFueraDeOrdenNoGanan()
        {
            int probados = 0;
            foreach (string id in Archivos.Catalogo.Ids)
            {
                string[] p = PruebasTableros.Linea(id).Split('|');
                if (!p[8].Contains(",")) continue;
                p[8] = string.Join(",", p[8].Split(',').Reverse());
                var n = new Nivel(string.Join("|", p));
                Nivel bueno = Archivos.Tablero(id);
                var i = new Intento(bueno);
                Resolver(i);
                Trazo t = Trazador.Seguir(n, i.Clases, i.Mascaras);
                Assert.AreEqual((MotivoCorte.ParadasFueraDeOrden, n.Meta, 0, 0), (t.Motivo, t.CeldaCorte, t.Faltan, t.ParadasVisitadas), id);
                probados++;
            }
            Assert.Greater(probados, 300);
        }

        [Test]
        public void EnLaHistoriaSoloSeGiraALaDerecha()
        {
            var o = new List<Accion>();
            var i = new Intento(Ese());
            i.Opciones(3, o);
            CollectionAssert.AreEqual(new[] { Accion.Derecha }, o);
            Assert.AreEqual(TipoGiro.Invalida, i.Mover(3, Accion.Izquierda).Tipo);
            Assert.AreEqual(TipoGiro.Invalida, i.Mover(3, Accion.Norte).Tipo);
            Assert.AreEqual(0, i.Toques);
            ResultadoGiro r = Tocar(i, 3, 3);
            Assert.AreEqual(3, i.Mascaras[3]);
            Assert.AreEqual(1, i.Cambios.Single().Cuartos);
            Assert.IsFalse(r.EnlaceUtil);
            var t = new Intento(Ese("T099"));
            t.Opciones(3, o);
            CollectionAssert.AreEqual(new[] { Accion.Izquierda, Accion.Derecha }, o);
            Assert.AreEqual(1, t.Minimo - 1, "dos losas fuera de sitio: un toque a la izquierda y otro a la recta");
            Assert.IsTrue(t.Mover(3, Accion.Izquierda).Acerco);
            Assert.AreEqual(-1, t.Cambios.Single().Cuartos);
            Assert.IsTrue(t.Mover(4, Accion.Derecha).Gano);
        }

        [Test]
        public void LasAmarradasGiranJuntas()
        {
            // 3, 4 y 5 en cadena: al girar la de la mitad giran las tres; al girar una punta, ella y la de la mitad.
            string celdas = ".00 .00 s44  mc6 m5a m99  s11 .00 .00";
            var i = new Intento(Hecho("N999", 3, 3, 6, 2, 30, celdas, "", "3-4-5"));
            Tocar(i, 4);
            CollectionAssert.AreEqual(new[] { 9, 10, 3 }, i.Mascaras.Skip(3).Take(3));
            CollectionAssert.AreEquivalent(new[] { 3, 4, 5 }, i.Cambios.Select(c => c.A));
            Tocar(i, 3);
            CollectionAssert.AreEqual(new[] { 3, 5, 3 }, i.Mascaras.Skip(3).Take(3));
            Assert.IsTrue(i.Deshacer(out _) && i.Deshacer(out _));
            CollectionAssert.AreEqual(i.Nivel.Mascaras, i.Mascaras);
            // En el terror las vecinas van al revés.
            var t = new Intento(Hecho("T099", 3, 3, 6, 2, 30, celdas, "", "3-4-5"));
            t.Mover(4, Accion.Derecha);
            CollectionAssert.AreEqual(new[] { 6, 10, 12 }, t.Mascaras.Skip(3).Take(3));
            CollectionAssert.AreEquivalent(new[] { -1, 1, -1 }, t.Cambios.Select(c => c.Cuartos));
            Assert.IsTrue(t.Deshacer(out int cual));
            Assert.AreEqual(4, cual);
            CollectionAssert.AreEqual(t.Nivel.Mascaras, t.Mascaras);
        }

        [Test]
        public void LaAgrietadaAguantaUnMovimiento()
        {
            // 3 se arregla con un giro a la izquierda; a la derecha queda mal para siempre.
            var i = new Intento(Hecho("T099", 3, 3, 6, 2, 9, ".00 .00 s44  rc6 m5a m99  s11 .00 .00"));
            Assert.AreEqual(2, i.Minimo);
            ResultadoGiro r = i.Mover(3, Accion.Derecha);
            Assert.IsTrue(r.Aceptado && !r.Acerco && i.Gastada(3));
            Assert.AreEqual(-1, i.Minimo);
            Assert.AreEqual(MotivoPista.SinSolucion, i.Pista().Motivo);
            Assert.AreEqual(-1, i.MarcarPista(), "sin solución no se cobra");
            Assert.AreEqual(TipoGiro.Trabada, i.Mover(3, Accion.Derecha).Tipo);
            var o = new List<Accion> { Accion.Norte };
            i.Opciones(3, o);
            CollectionAssert.IsEmpty(o);
            Intento j = Intento.Cargar(i.Nivel, i.Guardar());
            Assert.IsTrue(j.Gastada(3) && j.Minimo == -1);
            Assert.IsTrue(i.Deshacer(out int c) && c == 3 && !i.Gastada(3));
            Assert.AreEqual(2, i.Minimo);
            Resolver(i);
            Assert.AreEqual(1, i.Errores);
        }

        [Test]
        public void LaSueltaSeDeslizaALosHuecos()
        {
            // La recta de 4 empieza en 7: hay que subirla y girarla.
            var i = new Intento(Hecho("T099", 3, 3, 6, 2, 9, ".00 .00 s44  f66 h00 f99  s11 d5a h00", "", "", "7>4"));
            var o = new List<Accion>();
            i.Opciones(7, o);
            CollectionAssert.AreEqual(new[] { Accion.Izquierda, Accion.Derecha, Accion.Norte, Accion.Este }, o);
            Assert.AreEqual(TipoGiro.Invalida, i.Mover(7, Accion.Oeste).Tipo, "ahí está el bus");
            Assert.AreEqual(TipoGiro.Invalida, i.Mover(4, Accion.Derecha).Tipo, "un hueco no es una losa");
            Assert.AreEqual(2, i.Minimo);
            Assert.IsTrue(i.MarcarPista() == 7);
            Accion a = i.PistaAccion;
            ResultadoGiro r = i.Mover(7, Accion.Este);
            Assert.IsTrue(r.Aceptado && !r.Acerco);
            Assert.AreEqual(Clase.Suelta, i.Clases[8]);
            Assert.AreEqual(Clase.Hueco, i.Clases[7]);
            Assert.AreEqual((7, 8, 0), (i.Cambios.Single().De, i.Cambios.Single().A, i.Cambios.Single().Cuartos));
            Assert.AreEqual(8, i.PistaMarcada, "la marca va con la losa");
            Assert.AreEqual(3, i.Minimo);
            Assert.IsTrue(i.Deshacer(out _));
            Assert.AreEqual((7, a), (i.PistaMarcada, i.PistaAccion));
            Assert.AreEqual(Clase.Suelta, i.Clases[7]);
            Resolver(i);
            Assert.AreEqual(Clase.Suelta, i.Clases[4]);
            Assert.AreEqual(-1, i.PistaMarcada);
        }

        [Test]
        public void MovimientosInvalidosNoCobran()
        {
            var i = new Intento(Ese(limite: 3));
            Assert.AreEqual(TipoGiro.Fija, i.Girar(6).Tipo, "el bus");
            Assert.AreEqual(TipoGiro.Invalida, i.Girar(0).Tipo, "terreno");
            Assert.AreEqual(TipoGiro.Invalida, i.Girar(-1).Tipo);
            Assert.AreEqual(TipoGiro.Invalida, i.Girar(9).Tipo);
            Assert.AreEqual((3, 0), (i.GirosRestantes, i.Toques));
            Tocar(i, 5, 5, 5);
            Assert.IsTrue(i.Agotado);
            Assert.AreEqual(TipoGiro.SinGiros, i.Girar(5).Tipo);
            Assert.AreEqual(TipoGiro.Fija, i.Girar(6).Tipo, "una fija sigue siendo fija sin movimientos");
            Assert.IsTrue(i.Deshacer(out int c) && c == 5);
            Assert.AreEqual((1, 2, 3), (i.GirosRestantes, i.GirosUsados, i.Toques));
            Assert.IsTrue(i.AgregarGiros());
            Assert.AreEqual(2, i.GirosRestantes, "de uno en uno");
            Assert.IsTrue(i.AgregarGiros(), "las veces que haga falta");
            Assert.AreEqual((3, 2), (i.GirosRestantes, i.GirosExtra));
            i.Reiniciar();
            CollectionAssert.AreEqual(i.Nivel.Mascaras, i.Mascaras);
            Assert.AreEqual((3, 0, 0), (i.GirosRestantes, i.Errores, i.Toques));
            Assert.IsFalse(i.ExtraUsado || i.PuedeDeshacer || i.Deshacer(out _));
            Assert.IsTrue(i.AgregarGiros());
            Resolver(i);
            Assert.AreEqual(TipoGiro.YaGanado, i.Girar(3).Tipo);
            Assert.IsFalse(i.Deshacer(out _) || i.AgregarGiros());
        }

        /// <summary>«Si pide 25 son 25 de 25, a no ser que compre un paquete, y entonces 26»: el bono suma, se guarda, sigue al reiniciar y no toca el mínimo.</summary>
        [Test]
        public void ElBonoDeLosPaquetes()
        {
            foreach (Nivel n in Archivos.Niveles)
            {
                Assert.AreEqual(n.Limite, new Intento(n).GirosRestantes, n.Id);
                Assert.AreEqual(n.Limite + 1, new Intento(n, 1).GirosRestantes, n.Id);
            }
            var i = new Intento(Ese(limite: 3), 1);
            Tocar(i, 5, 5, 5);
            Assert.IsFalse(i.Agotado, "queda el del paquete");
            Assert.AreEqual((1, 4, 1), (i.GirosRestantes, i.Limite, i.Bono));
            Intento otra = Intento.Cargar(i.Nivel, i.Guardar());
            Assert.AreEqual((1, 1), (otra.GirosRestantes, otra.Bono));
            Assert.IsTrue(!otra.SubirBono(1) && !otra.SubirBono(0) && otra.SubirBono(2), "solo sube");
            Assert.AreEqual(2, otra.GirosRestantes);
            i.Reiniciar();
            Assert.AreEqual((4, 1), (i.GirosRestantes, i.Bono));
            Resolver(i);
            Assert.IsTrue(i.Ganado && !i.SubirBono(5));
            // Un intento guardado por la 1.0.0 no dice nada del bono.
            var viejo = new Intento(i.Nivel);
            viejo.Girar(5);
            Dictionary<string, object> o = Json.LeerObjeto(viejo.Guardar());
            Assert.IsTrue(o.Remove("bono"));
            Assert.IsNull(Intento.Cargar(i.Nivel, Json.Escribir(o)), "sin firma no vale");
            Assert.AreEqual(0, Intento.Cargar(i.Nivel, viejo.Guardar()).Bono);
        }

        [Test]
        public void ElUltimoMovimientoGana()
        {
            int probados = 0;
            var azar = new Random(5);
            foreach (Nivel n in Archivos.Niveles)
            {
                // Gasta el margen en movimientos que no acercan hasta que la solución pida justo los que quedan.
                var i = new Intento(n);
                for (int k = 0; k < 200 && i.Minimo < i.GirosRestantes; k++)
                {
                    if (!Enredar(i, azar)) break;
                    if (i.Minimo > i.GirosRestantes) i.Deshacer(out _);
                }
                if (i.Ganado || i.Minimo != i.GirosRestantes) continue;
                Resolver(i);
                Assert.AreEqual(0, i.GirosRestantes, n.Id);
                Assert.IsFalse(i.Agotado, n.Id);
                probados++;
            }
            Console.WriteLine("        ganados con el último movimiento: " + probados);
            Assert.Greater(probados, 700);
        }

        [Test]
        public void LaPistaAvisaAntesDeCobrar()
        {
            foreach (string id in new[] { "N014", "N126", "N500", "T020", "T090" })
            {
                Nivel n = N(id);
                var azar = new Random(8);
                var i = new Intento(n);
                EstadoPista p = i.Pista();
                Assert.IsTrue(p.Disponible && p.Necesarios == n.Minimo, id);
                Assert.AreEqual(0, i.Toques, "la pista no toca nada");
                for (int k = 0; k < 500 && i.Minimo <= i.GirosRestantes; k++) Assert.IsTrue(Enredar(i, azar));
                p = i.Pista();
                Assert.AreEqual(MotivoPista.NoAlcanzanLosGiros, p.Motivo, id);
                Assert.AreEqual(i.Minimo - i.GirosRestantes, p.Faltan);
                Assert.AreEqual(-1, p.Celda);
                Assert.AreEqual(-1, i.MarcarPista());
                Assert.AreEqual(0, i.PistasUsadas);
                i.AgregarGiros(p.Faltan);
                Assert.IsTrue(i.Pista().Disponible);
                Assert.AreEqual(i.Pista().Celda, i.MarcarPista());
                i.MarcarPista();
                Assert.AreEqual(1, i.PistasUsadas, "la misma pista no se cuenta dos veces");
            }
        }

        /// <summary>Fallo 2 de la primera auditoría: la marca se borraba con cualquier giro y la misma pista se volvía a cobrar.</summary>
        [Test]
        public void LaMarcaDuraHastaQueLaLosaQuedaEnSuSitio()
        {
            var azar = new Random(31);
            var o = new List<Accion>();
            int conVarios = 0;
            foreach (Nivel n in Archivos.Niveles)
            {
                var i = new Intento(n);
                i.AgregarGiros(400);
                int celda = i.MarcarPista();
                Assert.GreaterOrEqual(celda, 0, n.Id);
                if (i.Pista().Veces > 1) conVarios++;
                for (int k = 0; k < 12 && !i.Ganado; k++)
                {
                    int otra = azar.Next(n.Celdas);
                    if (otra == i.PistaMarcada || n.CadenaDe(otra) >= 0 && n.CadenaDe(otra) == n.CadenaDe(i.PistaMarcada)) continue; // su cadena sí la mueve
                    i.Opciones(otra, o);
                    if (o.Count == 0) continue;
                    i.Mover(otra, o[azar.Next(o.Count)]);
                    if (i.Ganado) break;
                    if (i.Minimo < 0) i.Deshacer(out _);
                    Assert.GreaterOrEqual(i.PistaMarcada, 0, n.Id + " tocar otra no borra lo pagado");
                    EstadoPista p = i.Pista();
                    Assert.IsTrue(p.Disponible && p.Celda == i.PistaMarcada && p.Veces > 0, n.Id + " pedir otra repite la pagada");
                    if (azar.Next(3) != 0) continue;
                    i.Deshacer(out _);
                    Assert.GreaterOrEqual(i.PistaMarcada, 0, n.Id + " al deshacer");
                    Intento j = Intento.Cargar(n, i.Guardar());
                    Assert.IsNotNull(j, n.Id);
                    Assert.AreEqual(i.PistaMarcada, j.PistaMarcada, n.Id + " al volver al nivel");
                }
                for (int k = 0; k < 40 && !i.Ganado && i.PistaMarcada >= 0; k++)
                {
                    EstadoPista p = i.Pista();
                    Assert.AreEqual((i.PistaMarcada, i.PistaAccion), (p.Celda, p.Accion), n.Id);
                    Assert.IsTrue(i.Mover(p.Celda, p.Accion).Acerco, n.Id);
                }
                Assert.AreEqual(-1, i.PistaMarcada, n.Id + " ya está en su sitio");
                Assert.AreEqual(1, i.PistasUsadas);
            }
            Assert.Greater(conVarios, 100, "hace falta probar losas que piden más de un movimiento");
        }

        [Test]
        public void GuardarYCargarAMitadDelIntento()
        {
            var azar = new Random(99);
            var o = new List<Accion>();
            foreach (Nivel n in Archivos.Niveles)
            {
                var i = new Intento(n);
                for (int k = 0; k < n.Limite + 5 && !i.Ganado; k++)
                {
                    for (int v = 0; v < 30; v++)
                    {
                        int c = azar.Next(n.Celdas);
                        i.Opciones(c, o);
                        if (o.Count == 0) continue;
                        i.Mover(c, o[azar.Next(o.Count)]);
                        break;
                    }
                    if (azar.Next(4) == 0) i.Deshacer(out _);
                    if (azar.Next(6) == 0) i.AgregarGiros();
                    if (azar.Next(6) == 0) i.MarcarPista();
                }
                string datos = i.Guardar();
                Intento j = Intento.Cargar(n, datos);
                Assert.IsNotNull(j, n.Id + " " + datos);
                CollectionAssert.AreEqual(i.Clases, j.Clases, n.Id);
                CollectionAssert.AreEqual(i.Mascaras, j.Mascaras, n.Id);
                CollectionAssert.AreEqual(i.Historial, j.Historial, n.Id);
                Assert.AreEqual((i.GirosRestantes, i.GirosUsados, i.Ganado, i.ExtraUsado, i.PuedeDeshacer, i.Minimo), (j.GirosRestantes, j.GirosUsados, j.Ganado, j.ExtraUsado, j.PuedeDeshacer, j.Minimo), n.Id);
                Assert.AreEqual((i.Toques, i.Errores, i.PistasUsadas, i.DeshacerUsados, i.PistaMarcada), (j.Toques, j.Errores, j.PistasUsadas, j.DeshacerUsados, j.PistaMarcada), n.Id);
                Assert.AreEqual(datos, j.Guardar());
                while (i.PuedeDeshacer) Assert.IsTrue(i.Deshacer(out int a) && j.Deshacer(out int b) && a == b, n.Id);
                if (i.Ganado) continue;
                CollectionAssert.AreEqual(n.Clases, i.Clases, n.Id + " deshacer todo lo deja como empezó");
                CollectionAssert.AreEqual(n.Mascaras, i.Mascaras, n.Id);
            }
        }

        [Test]
        public void RechazaDatosRotos()
        {
            foreach (string id in new[] { "N126", "T055" })
            {
                Nivel n = N(id);
                var i = new Intento(n);
                for (int k = 0; k < 3; k++) { EstadoPista p = i.Pista(); i.Mover(p.Celda, p.Accion); }
                string bueno = i.Guardar();
                Assert.IsNotNull(Intento.Cargar(n, bueno));
                foreach (string malo in new[] { null, "", "{}", "hola" }) Assert.IsNull(Intento.Cargar(n, malo));
                Assert.IsNull(Intento.Cargar(N("N125"), bueno), "es de otro nivel");
                for (int corte = 0; corte < bueno.Length; corte++) Assert.IsNull(Intento.Cargar(n, bueno.Substring(0, corte)));
                for (int k = 0; k < bueno.Length; k++)
                    Assert.IsNull(Intento.Cargar(n, bueno.Substring(0, k) + (bueno[k] == '7' ? '3' : '7') + bueno.Substring(k + 1)), "letra " + k);
                // El mismo nivel con otro tablero (los que cambian en una actualización).
                string[] linea = PruebasTableros.Linea(id).Split('|');
                linea[6] = (n.Limite + 1).ToString();
                Assert.IsNull(Intento.Cargar(new Nivel(string.Join("|", linea)), bueno));
            }
        }

        [Test]
        public void JsonDeIdaYVuelta()
        {
            const string t = "{\"a\":[1,-2,3.5,true,false,null,\"ñ \\\"x\\\" \\\\ \\n\"],\"b\":{\"c\":[]},\"d\":0.1}";
            Assert.AreEqual(t, Json.Escribir(Json.Leer(t)));
            Assert.AreEqual("é", Json.Leer("\"\\u00e9\""));
            foreach (string malo in new[] { "", "{", "[1,]", "{\"a\":}", "[1 2]", "nulo", "\"a", "1.2.3", "{\"a\":1}x", "[01x]", "--1" })
                Assert.Throws<FormatException>(() => Json.Leer(malo), malo);
        }
    }
}
