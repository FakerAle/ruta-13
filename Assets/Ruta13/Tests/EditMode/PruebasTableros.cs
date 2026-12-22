using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using NUnit.Framework;
using Ruta13.Nucleo;

namespace Ruta13.Pruebas
{
    /// <summary>Los 1.260 tableros contra un buscador escrito aparte (<see cref="Buscador"/>).</summary>
    public class PruebasTableros
    {
        static readonly Lazy<Buscador[]> todos = new Lazy<Buscador[]>(() =>
            Archivos.Recurso("tableros.txt").Split('\n').Select(x => x.TrimEnd('\r')).Where(x => x != "").Select(x => new Buscador(x)).ToArray());
        static Buscador[] Todos => todos.Value;

        /// <summary>Prueba todos a la vez y junta los fallos: con uno solo no se sabe si es un descuido o es general.</summary>
        static void EnCadaUno(Func<Buscador, string> prueba)
        {
            var mal = new ConcurrentBag<string>();
            Parallel.ForEach(Todos, b =>
            {
                string x;
                try { x = prueba(b); }
                catch (Exception e) { x = e.GetType().Name + ": " + e.Message; }
                if (x != null) mal.Add(b.Id + " " + x);
            });
            Assert.IsTrue(mal.IsEmpty, mal.Count + " tableros mal:\n" + string.Join("\n", mal.OrderBy(x => x).Take(25)));
        }

        [Test]
        public void EstanLosMilDoscientosSesenta()
        {
            string[] ids = Enumerable.Range(1, 1000).Select(i => "N" + i.ToString("000")).Concat(Enumerable.Range(1, 150).Select(i => "T" + i.ToString("000"))).Concat(Enumerable.Range(1, 100).Select(i => "F" + i.ToString("000")))
                .Concat(Enumerable.Range(1, 10).Select(i => "X" + i.ToString("00"))).ToArray();
            CollectionAssert.AreEquivalent(ids, Todos.Select(b => b.Id));
            CollectionAssert.AreEqual(Todos.Select(b => b.Id), Archivos.Catalogo.Ids);
            string[] repetidos = Todos.GroupBy(b => b.Ancho + ":" + b.Salida + ":" + b.Meta + ":" + new string(b.Tipo) + string.Join(",", b.Inicio)).Where(g => g.Count() > 1).Select(g => string.Join("=", g.Select(b => b.Id))).ToArray();
            CollectionAssert.IsEmpty(repetidos, "tableros iguales");
            Buscador[][] porFinal = Todos.GroupBy(b => b.Ancho + ":" + b.AspectoFinal.Replace('m', 'f')).Where(g => g.Count() > 1).Select(g => g.ToArray()).ToArray();
            Assert.AreEqual(0, porFinal.Length, "la misma carretera con otras losas revueltas: " + string.Join(", ", porFinal.Take(10).Select(g => string.Join("=", g.Select(b => b.Id)))));
        }

        [Test]
        public void CadaUnoTieneUnaSolaSolucionConSuMinimo()
        {
            int lejos = 0;
            EnCadaUno(b =>
            {
                List<Buscador.Forma> formas = b.Formas(), llega = formas.Where(f => f.Movimientos >= 0).ToList();
                System.Threading.Interlocked.Add(ref lejos, formas.Count - llega.Count);
                if (llega.Count != 1) return "tiene " + llega.Count + " soluciones (" + string.Join(", ", llega.Select(f => f.Movimientos)) + " movimientos)";
                if (llega[0].Aspecto != b.AspectoFinal) return "la solución guardada no es la que sale";
                if (llega[0].Movimientos != b.Minimo) return "pide " + llega[0].Movimientos + " y dice " + b.Minimo;
                if (b.Minimo < 1) return "empieza resuelto";
                return b.Limite < b.Minimo ? "no alcanza: da " + b.Limite + " para " + b.Minimo : null;
            });
            Console.WriteLine("        " + Todos.Length + " tableros; " + lejos + " formas de ganar más a las que no se puede llegar");
        }

        /// <summary>
        /// ¿Y si el que falla es el buscador? En miles de tableros pequeños al azar, con y sin solución, se prueban a lo bruto
        /// todas las posiciones de todas las losas con las reglas del juego: tienen que salir las mismas formas de ganar.
        /// </summary>
        [Test]
        public void ElBuscadorNoSeDejaNada()
        {
            int conVarias = 0, conNinguna = 0, dobles = 0, redondas = 0, cruces = 0;
            for (int semilla = 0; semilla < 16000; semilla++)
            {
                string linea = AlAzar(new Random(semilla));
                if (linea == null) continue;
                var b = new Buscador(linea);
                var n = new Nivel(linea);
                var brutas = new Dictionary<string, int>();
                int[] m = n.Mascaras.ToArray(), mov = n.Moviles.ToArray(), giros = new int[mov.Length];
                for (int caso = 0; caso < 1 << 2 * mov.Length; caso++)
                {
                    int coste = 0;
                    for (int i = 0; i < mov.Length; i++)
                    {
                        int k = caso >> 2 * i & 3;
                        coste += k;
                        m[mov[i]] = Mascara.Girar(n.Mascaras[mov[i]], k);
                    }
                    if (!Trazador.Seguir(n, n.Clases, m).Completa) continue;
                    string a = string.Concat(Enumerable.Range(0, m.Length).Select(c => b.Tipo[c] + (b.Tipo[c] == 'b' ? (m[c] == 3 || m[c] == 12 ? "0" : "1") : m[c].ToString("x"))));
                    if (!brutas.TryGetValue(a, out int antes) || coste < antes) brutas[a] = coste;
                }
                Dictionary<string, int> suyas = b.Formas().ToDictionary(f => f.Aspecto, f => f.Movimientos);
                CollectionAssert.AreEquivalent(brutas.Select(x => x.Key + " " + x.Value), suyas.Select(x => x.Key + " " + x.Value), linea);
                if (brutas.Count > 1) conVarias++;
                if (brutas.Count == 0) conNinguna++;
                if (b.Tipo.Contains('b') && brutas.Count > 0) dobles++;
                if (b.Tipo.Any(c => c == 'g' || c == 'c') && brutas.Count > 0) redondas++;
                if (b.Tipo.Contains('x') && brutas.Count > 0) cruces++;
            }
            Console.WriteLine("        a lo bruto: " + conVarias + " con varias soluciones, " + conNinguna + " sin ninguna; resueltos con doble " + dobles + ", redonda " + redondas + ", cruce " + cruces);
            Assert.Greater(conVarias, 10);
            Assert.Greater(Math.Min(conNinguna, Math.Min(dobles, Math.Min(redondas, cruces))), 50);
        }

        /// <summary>Un paseo al azar por un tablero de 3×4, con sus losas revueltas. A veces con una parada cambiada o una losa de más.</summary>
        static string AlAzar(Random azar)
        {
            const int w = 3, h = 4;
            int Vecina(int c, int d) => d == 0 ? c - w : d == 1 ? (c % w < w - 1 ? c + 1 : -1) : d == 2 ? (c + w < w * h ? c + w : -1) : c % w > 0 ? c - 1 : -1;
            var lados = new List<(int entra, int sale)>[w * h];
            for (int i = 0; i < lados.Length; i++) lados[i] = new List<(int, int)>();
            int inicio = azar.Next(w * h), celda = inicio, entra = -1;
            var camino = new List<int> { inicio };
            int largo = azar.Next(5, 13);
            bool muchas = azar.Next(2) == 0; // redondas: son las que dan varias formas de ganar
            while (camino.Count < largo)
            {
                int d = azar.Next(4), v = Vecina(celda, d);
                if (v < 0 || d == entra || v == inicio || lados[v].Count > 1 || camino.Count(x => x == v) > 1) { if (azar.Next(30) == 0) return null; continue; }
                bool libre = lados[celda].All(l => l.entra != d && l.sale != d), suyo = entra < 0 || lados[celda].All(l => l.entra != entra && l.sale != entra);
                if (!libre || !suyo || entra < 0 && camino.Count > 1) { if (azar.Next(30) == 0) return null; continue; }
                lados[celda].Add((entra, d));
                camino.Add(celda = v);
                entra = (d + 2) % 4;
            }
            if (lados[celda].Count > 0 || celda == inicio) return null;
            lados[celda].Add((entra, -1));
            var t = new System.Text.StringBuilder();
            var paradas = new List<int>();
            int mueven = 0;
            for (int c = 0; c < w * h; c++)
            {
                int M((int entra, int sale) l) => (l.entra < 0 ? 0 : 1 << l.entra) | (l.sale < 0 ? 0 : 1 << l.sale);
                char tipo;
                int m = 0;
                if (lados[c].Count == 0)
                {
                    tipo = azar.Next(25) == 0 ? 'm' : '.';
                    if (tipo == 'm') m = azar.Next(2) == 0 ? 5 : 3;
                }
                else if (c == inicio || c == celda) (tipo, m) = ('s', M(lados[c][0]));
                else if (lados[c].Count == 2)
                {
                    m = M(lados[c][0]);
                    (tipo, m) = m == 5 || m == 10 ? ('x', 15) : ('b', m);
                }
                else if (azar.Next(muchas ? 2 : 4) == 0) tipo = azar.Next(2) == 0 ? 'g' : 'c';
                else (tipo, m) = (azar.Next(6) == 0 ? 'f' : 'm', M(lados[c][0]));
                if (tipo == 'm' || tipo == 'b') mueven++;
                int empieza = tipo == 'm' || tipo == 'b' ? Mascara.Girar(m, azar.Next(4)) : m;
                t.Append(tipo).Append(empieza.ToString("x")).Append(m.ToString("x"));
            }
            if (mueven > 7) return null;
            foreach (int c in camino)
                if (c != inicio && c != celda && lados[c].Count == 1 && azar.Next(5) == 0) paradas.Add(c);
            if (azar.Next(6) == 0) paradas.Reverse();
            return string.Join("|", "N999", w, h, inicio, celda, 1, 99, t, string.Join(",", paradas), "", "", 0);
        }

        [Test]
        public void ElBuscadorNotaUnTableroEstropeado()
        {
            int notados = 0, probados = 0;
            foreach (Buscador b in Todos.Where((_, i) => i % 7 == 0))
            {
                string[] p = Linea(b.Id).Split('|');
                int c = Enumerable.Range(0, b.Celdas).First(x => b.Tipo[x] == 'm' || b.Tipo[x] == 'f');
                char[] t = p[7].ToCharArray();
                int m = Convert.ToInt32(t[3 * c + 2].ToString(), 16);
                t[3 * c] = 'm';
                t[3 * c + 1] = t[3 * c + 2] = m == 5 || m == 10 ? '3' : '5'; // recta por curva
                p[7] = new string(t);
                probados++;
                if (new Buscador(string.Join("|", p)).Formas().Count(f => f.Movimientos >= 0) == 0) notados++;
            }
            Assert.AreEqual(probados, notados);
        }

        /// <summary>Unir salida y meta dejando losas sin pisar no puede ganar, ni siquiera por error.</summary>
        [Test]
        public void SaltarseLosasNoGana()
        {
            int con = 0, dudas = 0;
            EnCadaUno(b =>
            {
                int[] m = b.Atajo(400000, out bool seguro);
                if (!seguro) System.Threading.Interlocked.Increment(ref dudas);
                if (m == null) return null;
                System.Threading.Interlocked.Increment(ref con);
                Nivel n = new Nivel(Linea(b.Id));
                Trazo t = Trazador.Seguir(n, n.Clases, m);
                if (t.Completa) return "da por buena una ruta que se salta losas";
                if (t.Camino.Count + t.Faltan != n.Tramos) return "cuenta mal lo que falta";
                return t.Motivo == MotivoCorte.FaltanLosas && t.Faltan > 0 || t.Motivo == MotivoCorte.MuchasSalidas ? null : "para por " + t.Motivo;
            });
            Console.WriteLine("        en " + con + " se puede llegar a la meta sin usar todas las losas y el juego no lo acepta; en " + dudas + " la búsqueda se cortó");
        }

        static readonly Lazy<Dictionary<string, string>> lineas = new Lazy<Dictionary<string, string>>(() =>
            Archivos.Recurso("tableros.txt").Split('\n').Where(x => x != "").ToDictionary(x => x.Split('|')[0], x => x.TrimEnd('\r')));
        internal static string Linea(string id) => lineas.Value[id];

        /// <summary>
        /// Partidas al azar, mal jugadas a propósito: en cada paso el juego y el buscador tienen que estar de acuerdo en si
        /// está ganado, en cuántos movimientos faltan y en si todavía se puede.
        /// </summary>
        [Test]
        public void ElJuegoYElBuscadorCuentanLoMismo()
        {
            int estados = 0, sinSalida = 0;
            EnCadaUno(b =>
            {
                var n = new Nivel(Linea(b.Id));
                var azar = new Random(b.Id.GetHashCode() & 0 | b.Celdas * 31 + n.Numero);
                var i = new Intento(n);
                i.AgregarGiros(1000);
                var opciones = new List<Accion>();
                int pasos = b.Terror ? 40 : 14;
                for (int k = 0; k < pasos && !i.Ganado; k++)
                {
                    int[] donde = Enumerable.Range(0, n.Celdas).Where(c => { i.Opciones(c, opciones); return opciones.Count > 0; }).ToArray();
                    if (donde.Length == 0) break;
                    // En terror se buscan sobre todo las sueltas: son las que pueden quedar en cualquier orden.
                    int[] sueltas = donde.Where(c => i.Clases[c] == Clase.Suelta).ToArray();
                    int celda = sueltas.Length > 0 && azar.Next(3) > 0 ? sueltas[azar.Next(sueltas.Length)] : donde[azar.Next(donde.Length)];
                    i.Opciones(celda, opciones);
                    ResultadoGiro r = i.Mover(celda, opciones[azar.Next(opciones.Count)]);
                    if (!r.Aceptado) return "no acepta una opción que ofrece: " + celda + " " + r.Accion + " " + r.Tipo;
                    if (azar.Next(6) == 0) i.Deshacer(out _);
                    System.Threading.Interlocked.Increment(ref estados);
                    int minimo = Minimo(b, i);
                    if (minimo < 0) System.Threading.Interlocked.Increment(ref sinSalida);
                    if ((minimo == 0) != i.Ganado) return "ganado: " + i.Ganado + " y faltan " + minimo + " · " + Cuenta(i);
                    if (minimo != i.Minimo) return "el juego dice que faltan " + i.Minimo + " y son " + minimo + " · " + Cuenta(i);
                    EstadoPista p = i.Pista();
                    if (i.Ganado || minimo < 0)
                    {
                        if (minimo < 0 && p.Motivo != MotivoPista.SinSolucion) return "ofrece pista sin solución";
                        continue;
                    }
                    // La pista tiene que acercar de verdad.
                    Intento j = Copia(i);
                    ResultadoGiro q = j.Mover(p.Celda, p.Accion);
                    if (!q.Aceptado || !q.Acerco || Minimo(b, j) != minimo - 1) return "la pista no acerca (" + p.Celda + " " + p.Accion + ") · " + Cuenta(i);
                }
                return null;
            });
            Console.WriteLine("        " + estados + " estados comparados, " + sinSalida + " sin salida por una losa agrietada");
            Assert.Greater(sinSalida, 50);
        }

        static Intento Copia(Intento i) => Intento.Cargar(i.Nivel, i.Guardar());

        static string Cuenta(Intento i) => string.Join(" ", i.Historial.Select(h => h.celda + ":" + h.accion));

        static int Minimo(Buscador b, Intento i)
        {
            const string letras = ".~fmbrdhpxgcso"; // en el orden de Clase
            char[] t = i.Clases.Select(c => letras[(int)c]).ToArray();
            bool[] gastada = Enumerable.Range(0, t.Length).Select(i.Gastada).ToArray();
            int[] m = b.Formas(t, i.Mascaras, gastada).Where(f => f.Movimientos >= 0).Select(f => f.Movimientos).ToArray();
            return m.Length == 0 ? -1 : m.Min();
        }

        /// <summary>Lo que pidió el dueño: suave del 1 al 5, se nota desde el 10, mapas cada vez más largos y todas las losas en uso.</summary>
        [Test]
        public void LaDificultadSube()
        {
            Buscador[] h = Todos.Where(b => b.Id[0] == 'N').OrderBy(b => int.Parse(b.Id.Substring(1))).ToArray();
            double Media(int desde, int hasta, Func<Buscador, double> que) => h.Skip(desde - 1).Take(hasta - desde + 1).Average(que);
            int Losas(Buscador b) => b.Tipo.Count(t => "mbrd".IndexOf(t) >= 0);
            foreach ((int a, int z) in new[] { (1, 5), (6, 10), (11, 30), (31, 130), (131, 300), (301, 700), (701, 1000) })
                Console.WriteLine("        N" + a.ToString("000") + "–N" + z.ToString("000") + ": mínimo " + Media(a, z, b => b.Minimo).ToString("0.0") + ", margen " + Media(a, z, b => b.Limite - b.Minimo).ToString("0.00") +
                    ", losas que se mueven " + Media(a, z, b => Losas(b)).ToString("0.0") + ", celdas " + Media(a, z, b => b.Celdas).ToString("0") + ", dificultad " + Media(a, z, b => b.Dificultad).ToString("0"));
            Buscador[] t100 = Todos.Where(b => b.Terror).ToArray();
            Console.WriteLine("        T001–T150: mínimo " + t100.Average(b => b.Minimo).ToString("0.0") + ", margen " + t100.Average(b => b.Limite - b.Minimo).ToString("0.00") + " (máximo " + t100.Max(b => b.Limite - b.Minimo) + "), celdas " + t100.Average(b => b.Celdas).ToString("0"));
            Assert.Less(Media(1, 5, b => b.Minimo), Media(11, 30, b => b.Minimo));
            Assert.Less(Media(11, 30, b => b.Minimo), Media(131, 300, b => b.Minimo));
            Assert.Less(Media(1, 5, b => b.Celdas), Media(31, 130, b => b.Celdas));
            Assert.IsTrue(t100.All(b => b.Limite - b.Minimo <= 2), "un movimiento mal dado cuesta dos: con el segundo ya es perder");
        }
    }
}
