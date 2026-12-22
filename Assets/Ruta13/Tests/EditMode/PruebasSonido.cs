using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NUnit.Framework;
using Ruta13.Sonido;

namespace Ruta13.Pruebas
{
    public class PruebasSonido
    {
        const float Cuadro = 1f / 60;

        static void Pasar(Mezcla m, double segundos, ref double pos)
        {
            for (double t = 0; t < segundos; t += Cuadro)
            {
                pos = (pos + Cuadro) % 40;
                m.Avanzar(Cuadro, pos);
            }
        }

        static float Db(float v) => v <= 0 ? float.NegativeInfinity : 20 * (float)Math.Log10(v);

        static void Igual(Mezcla m, params float[] db)
        {
            for (int i = 0; i < 4; i++)
                if (float.IsNaN(db[i])) Assert.AreEqual(0, m.Capa(i), 1e-6, m.Estado + " capa " + (i + 1));
                else Assert.AreEqual(db[i] - 6, Db(m.Capa(i)), 0.01, m.Estado + " capa " + (i + 1));
        }

        const float No = float.NaN;

        [Test]
        public void LaTablaDeLaPagina17()
        {
            var m = new Mezcla();
            double pos = 0;
            foreach (KeyValuePair<EstadoDeSonido, float[]> x in new Dictionary<EstadoDeSonido, float[]>
            {
                [EstadoDeSonido.Terminal] = new[] { -6, -15, -4, No }, [EstadoDeSonido.Resolviendo] = new[] { -8, -13, No, No },
                [EstadoDeSonido.UltimosGiros] = new[] { -10, -14, No, -9 }, [EstadoDeSonido.EnMarcha] = new[] { -7, -10, -8, No },
                [EstadoDeSonido.Mensaje] = new[] { -16, No, No, No }, [EstadoDeSonido.Pausa] = new[] { -21, No, No, No }, [EstadoDeSonido.Silencio] = new[] { No, No, No, No }
            })
            {
                m.Poner(x.Key);
                Pasar(m, 0.65, ref pos);
                Igual(m, x.Value);
            }
        }

        [Test]
        public void LosFundidosNoSaltan()
        {
            var m = new Mezcla();
            var azar = new Random(13);
            double pos = 0;
            var antes = new float[4];
            float salto = 0;
            for (int i = 0; i < 60 * 600; i++)
            {
                if (azar.Next(20) == 0) m.Poner((EstadoDeSonido)azar.Next(8));
                if (azar.Next(40) == 0) m.Voz(!m.Hablando);
                if (azar.Next(200) == 0) m.Apartar(1.6f);
                if (azar.Next(30) == 0) m.Jugada(azar.Next(5), azar.Next(2));
                Pasar(m, Cuadro * 0.9, ref pos);
                for (int c = 0; c < 4; c++)
                {
                    salto = Math.Max(salto, Math.Abs(m.Capa(c) - antes[c]));
                    antes[c] = m.Capa(c);
                }
            }
            // El cambio más brusco posible es -4 dB a silencio en 120 ms: 0,316 x 1,5 / 7,2 cuadros.
            Assert.Less(salto, 0.316f * 1.5f / 7.2f + 0.02f);
        }

        [Test]
        public void LaTensionDuraOchoCompasesComoMucho()
        {
            var m = new Mezcla();
            double pos = 0;
            m.Poner(EstadoDeSonido.Resolviendo);
            m.Jugada(2, 0);
            Assert.IsFalse(m.HayTension, "sin errores no hay tensión");
            m.Jugada(3, 4);
            Assert.IsFalse(m.HayTension, "con tres giros todavía no");
            m.Jugada(2, 1);
            Assert.IsTrue(m.HayTension);
            Pasar(m, 10, ref pos);
            m.Jugada(1, 1); // otra jugada no reinicia la cuenta
            m.Poner(EstadoDeSonido.Pausa);
            Pasar(m, 30, ref pos); // en pausa no corre
            m.Reanudar();
            Assert.IsTrue(m.HayTension);
            Pasar(m, 9.5, ref pos);
            Assert.IsTrue(m.HayTension);
            Pasar(m, 1.2, ref pos);
            Assert.IsFalse(m.HayTension);
            Igual(m, -8, -13, No, No);
            m.Jugada(1, 2);
            Assert.IsFalse(m.HayTension);
            m.Jugada(4, 2); // con +3 giros se sale…
            m.Jugada(2, 2); // …y al volver a quedar dos puede entrar otra vez
            Assert.IsTrue(m.HayTension);
        }

        [Test]
        public void PensarMuchoQuitaLaPercusionOchoCompases()
        {
            var m = new Mezcla();
            double pos = 0;
            m.Poner(EstadoDeSonido.Resolviendo);
            Pasar(m, 20, ref pos);
            m.Jugada(9, 0); // un toque vuelve a empezar la cuenta
            Pasar(m, 23, ref pos);
            Assert.IsFalse(m.SinPulso);
            Pasar(m, 4.2, ref pos);
            Assert.IsTrue(m.SinPulso);
            double resto = pos % Mezcla.Compas;
            Assert.AreEqual(0, m.Capa(Mezcla.Pulso), 1e-6);
            Assert.Greater(m.Capa(Mezcla.Cuerdas), 0.19f);
            Pasar(m, 21, ref pos);
            Assert.IsFalse(m.SinPulso);
            Igual(m, -8, -13, No, No);
            Assert.GreaterOrEqual(resto, 0);
        }

        [Test]
        public void LaVozApartaLaMusica()
        {
            var m = new Mezcla();
            double pos = 0;
            m.Poner(EstadoDeSonido.Terminal);
            Pasar(m, 1, ref pos);
            m.Voz(true);
            Pasar(m, 0.12 + Cuadro, ref pos);
            Igual(m, -16, No, No, No);
            m.Voz(false);
            Pasar(m, 0.3, ref pos);
            Assert.Less(Db(m.Capa(Mezcla.Llamada)), -10.5f, "a los 300 ms todavía está volviendo");
            Pasar(m, 0.17, ref pos);
            Igual(m, -6, -15, -4, No);
        }

        [Test]
        public void CadaCapituloTieneSuSenal()
        {
            string radio = Archivos.Recurso("radio.json");
            var usadas = new List<string>();
            foreach (object x in Ruta13.Nucleo.Json.Lista(Ruta13.Nucleo.Json.LeerObjeto(radio), "mensajes"))
            {
                var m = (Dictionary<string, object>)x;
                string s = Ruta13.Nucleo.Json.Texto(m, "senal", null);
                if (s == null) continue;
                Assert.IsNotNull(SenalDeRadio.De(s), s);
                usadas.Add(s);
            }
            CollectionAssert.AreEquivalent(SenalDeRadio.Nombres, usadas.Distinct(), "ni señales sin usar ni mensajes con una que no existe");
            Assert.AreEqual(19, usadas.Distinct().Count());
            Assert.IsNull(SenalDeRadio.De(null));
            Assert.IsNull(SenalDeRadio.De("otra"));
        }

        [Test]
        public void LaSenalAcompanaYLaVozVaDelante()
        {
            double pos = 0;
            foreach (string nombre in SenalDeRadio.Nombres)
            {
                SenalDeRadio s = SenalDeRadio.De(nombre);
                var m = new Mezcla();
                m.Poner(EstadoDeSonido.Terminal);
                Pasar(m, 1, ref pos);
                if (s.Tema.HasValue) m.Tema = s.Tema.Value; // lo hace SonidoRuta
                m.Mensaje(s);
                if (nombre == "bajo")
                {
                    Pasar(m, 0.6, ref pos);
                    Assert.IsTrue(m.Callada, "para que regrese, primero se tiene que ir");
                }
                Pasar(m, 2.6, ref pos);
                Igual(m, Nan(s.Cuerdas), Nan(s.Pulso), Nan(s.Llamada), No);
                foreach (BucleDeFondo b in Enum.GetValues(typeof(BucleDeFondo))) Assert.AreEqual(b == s.Bucle ? s.Fondo : 0, m.Fondo(b), 1e-5, nombre + " " + b);
                m.Voz(true);
                Pasar(m, 0.9, ref pos);
                Igual(m, float.IsNegativeInfinity(s.Cuerdas) ? No : -16, No, No, No);
                m.Voz(false);
                m.Poner(EstadoDeSonido.Pausa);
                Pasar(m, 1, ref pos);
                Assert.AreEqual(0, m.Fondo(s.Bucle));
                m.Reanudar();
                Assert.AreSame(s, m.Senal, "la pausa no la borra");
                m.Poner(EstadoDeSonido.Resolviendo);
                Assert.IsNull(m.Senal);
                Pasar(m, 1.5, ref pos); // el fundido más lento de una señal dura 1,4
                if (m.Tema == TemaMusical.Curva32) Igual(m, -9, -10, -10, No);
                else Igual(m, -8, -13, No, No);
                Assert.AreEqual(0, m.Fondo(s.Bucle));
                Assert.AreEqual(1, m.Motor, 1e-5);
            }
            var sin = new Mezcla();
            sin.Mensaje(null);
            Pasar(sin, 0.6, ref pos);
            Igual(sin, -16, No, No, No);
        }

        [Test]
        public void CadaTemporadaTieneSuMusica()
        {
            foreach ((string id, TemaMusical t) in new[]
            {
                ("N001", TemaMusical.Cordillera), ("N130", TemaMusical.Cordillera), ("N131", TemaMusical.Costa), ("N300", TemaMusical.Costa), ("N301", TemaMusical.Paramo), ("N700", TemaMusical.Paramo),
                ("N701", TemaMusical.Desierto), ("N1000", TemaMusical.Desierto), ("T001", TemaMusical.Curva32), ("T100", TemaMusical.Curva32), ("T150", TemaMusical.Curva32), ("F001", TemaMusical.Futuro), ("F100", TemaMusical.Futuro), ("X01", TemaMusical.Cordillera), ("X10", TemaMusical.Cordillera)
            }) Assert.AreEqual(t, Mezcla.TemaDe(Archivos.Tablero(id)), id);
            Assert.AreEqual(TemaMusical.Cordillera, Mezcla.TemaDe(null));

            // Mismo largo y mismo compás: se puede cambiar una por otra a mitad de la música.
            foreach (string tema in new[] { "", "_costa", "_paramo", "_desierto", "_curva", "_futuro" })
            {
                foreach (string capa in new[] { "01_cuerdas", "02_pulso", "03_llamada" }) Assert.AreEqual(40 * 48000, Wav(capa + tema).Length, capa + tema);
                float[] cuerdas = Wav("01_cuerdas" + tema);
                foreach (int c in new[] { Mezcla.CompasDeSol, Mezcla.CompasDeSol + 1, 0 }) // los compases en que vuelve la música al final de cada temporada
                {
                    int desde = (int)(c * Mezcla.Compas * 48000);
                    Assert.Greater(Energia(cuerdas, desde, 195.998), new[] { 184.997, 207.652 }.Max(f => Energia(cuerdas, desde, f)) * 4, "sol" + tema + ", compás " + (c + 1));
                }
            }
            // El dron de la curva no tiene tercera: la campana de llegada, que es en mayor, nunca choca.
            float[] dron = Wav("01_cuerdas_curva");
            foreach (double tercera in new[] { 116.541, 123.471, 233.082, 246.942 }) Assert.Less(Energia(dron, 14 * 120000, tercera), Energia(dron, 14 * 120000, 195.998) * 0.02);
        }

        /// <summary>«Se callaron los grillos»: de golpe en los últimos movimientos y al perder, y tardan en volver.</summary>
        [Test]
        public void LosGrillosSeCallan()
        {
            var m = new Mezcla { Tema = TemaMusical.Curva32 };
            double pos = 0;
            m.Poner(EstadoDeSonido.Resolviendo);
            Pasar(m, 3.1, ref pos);
            float cantan = m.Fondo(BucleDeFondo.Grillos);
            Assert.AreEqual(-14, Db(cantan), 0.01);
            m.Jugada(5, 2);
            Pasar(m, 0.2, ref pos);
            Assert.AreEqual(cantan, m.Fondo(BucleDeFondo.Grillos));
            m.Jugada(2, 2);
            Pasar(m, 0.1, ref pos);
            Assert.AreEqual(0, m.Fondo(BucleDeFondo.Grillos), "en una décima");
            m.Jugada(5, 2); // deshizo, o compró tres más
            Pasar(m, 1, ref pos);
            Assert.That(m.Fondo(BucleDeFondo.Grillos), Is.InRange(0.01f, cantan * 0.6f), "todavía desconfían");
            Pasar(m, 2.2, ref pos);
            m.Perder(2.7f);
            Pasar(m, 4, ref pos);
            Assert.AreEqual(0, m.Fondo(BucleDeFondo.Grillos));
            m.Poner(EstadoDeSonido.Pausa);
            m.Reanudar();
            Pasar(m, 4, ref pos);
            Assert.AreEqual(0, m.Fondo(BucleDeFondo.Grillos), "la pausa no los despierta");
            m.Jugada(20, 0);
            Pasar(m, 3.1, ref pos);
            Assert.AreEqual(cantan, m.Fondo(BucleDeFondo.Grillos), 1e-5);
            m.Tema = TemaMusical.Costa;
            Pasar(m, 1, ref pos);
            Assert.AreEqual(0, m.Fondo(BucleDeFondo.Grillos), "fuera de la curva no hay");
        }

        static float Nan(float db) => float.IsNegativeInfinity(db) ? No : db;

        /// <summary>Final de N130: la campana y la música vuelven juntas en los compases de sol.</summary>
        [Test]
        public void ElSilencioDelFinalSeCallaDelTodo()
        {
            var m = new Mezcla();
            var bus = new MotorDeBus();
            double pos = 0;
            m.Poner(EstadoDeSonido.EnMarcha);
            bus.Encender(true);
            for (int i = 0; i < 120; i++) bus.Avanzar(Cuadro);
            Pasar(m, 1, ref pos);
            Assert.IsFalse(m.Callada);
            m.Poner(EstadoDeSonido.Silencio);
            bus.Encender(false);
            for (int i = 0; i < 37; i++) bus.Avanzar(Cuadro);
            Pasar(m, 0.6, ref pos);
            Assert.IsTrue(m.Callada);
            Assert.AreEqual(0, bus.Volumen, 1e-6, "a los 0,6 s ya no queda motor: desde ahí cuenta el medio segundo de aire");
            Assert.AreEqual(0, m.Lluvia, 1e-6);

            // En la partitura, los compases 15, 16 y 1 tienen el bajo en sol: más grave de 100 Hz solo puede haber 98.
            float[] cuerdas = Wav("01_cuerdas");
            foreach (int c in new[] { Mezcla.CompasDeSol, Mezcla.CompasDeSol + 1, 0 })
            {
                int desde = (int)(c * Mezcla.Compas * 48000);
                double sol = Energia(cuerdas, desde, 97.999), otras = new[] { 65.406, 73.416, 82.407, 92.499 }.Max(f => Energia(cuerdas, desde, f));
                Assert.Greater(sol, otras * 4, "compás " + (c + 1));
            }
        }

        static double Energia(float[] x, int desde, double f)
        {
            double a = 0, b = 0;
            for (int i = 0; i < 48000; i++)
            {
                double v = x[desde + i] * (0.5 - 0.5 * Math.Cos(2 * Math.PI * i / 48000));
                a += v * Math.Cos(2 * Math.PI * f * i / 48000);
                b += v * Math.Sin(2 * Math.PI * f * i / 48000);
            }
            return a * a + b * b;
        }

        [Test]
        public void LimitesDeConexionYTope()
        {
            var t = new Turnos();
            Assert.AreEqual(10, t.Conexion(10));
            Assert.AreEqual(10.25, t.Conexion(10.16));
            Assert.IsNull(t.Conexion(10.2), "ya hay una esperando");
            Assert.AreEqual(10.5, t.Conexion(10.32));
            Assert.AreEqual(12, t.Conexion(12));
            Assert.IsTrue(t.Tope(5));
            Assert.IsFalse(t.Tope(5.9));
            Assert.IsTrue(t.Tope(6));
        }

        [Test]
        public void ElMotorSubeHastaSeisPorCiento()
        {
            var m = new MotorDeBus();
            m.Encender(true);
            float alto = 0;
            for (int i = 0; i < 180; i++)
            {
                m.Avanzar(Cuadro);
                alto = Math.Max(alto, m.Tono);
            }
            Assert.AreEqual(1.06f, alto, 1e-4);
            Assert.AreEqual(1, m.Volumen, 1e-6);
            m.Velocidad(0);
            for (int i = 0; i < 60; i++) m.Avanzar(Cuadro);
            Assert.AreEqual(1, m.Tono, 1e-4);
            m.Encender(false);
            for (int i = 0; i < 60; i++) m.Avanzar(Cuadro);
            Assert.AreEqual(0, m.Volumen, 1e-6);
        }

        [Test]
        public void ElLimitadorParaCualquierGolpe()
        {
            var l = new Limitador();
            var azar = new Random(7);
            for (int b = 0; b < 400; b++)
            {
                var x = new float[1024];
                float fuerza = b % 10 < 3 ? 1 : 0.1f;
                for (int i = 0; i < x.Length; i++) x[i] = (float)(azar.NextDouble() * 2 - 1) * fuerza;
                l.Procesar(x, 2, 48000);
                Assert.LessOrEqual(x.Max(Math.Abs), l.Techo + 1e-5f);
            }
            var flojo = new float[48000];
            for (int i = 0; i < flojo.Length; i++) flojo[i] = 0.1f * (float)Math.Sin(i * 0.05);
            l.Procesar(flojo, 1, 48000);
            Assert.AreEqual(0.1f * l.Ganancia, flojo.Skip(40000).Max(Math.Abs), 0.002f, "después del golpe vuelve al volumen normal");
        }

        // ---- La mezcla con los WAV de verdad ----

        static float[] Wav(string nombre)
        {
            byte[] b = File.ReadAllBytes(Path.Combine(Archivos.Raiz, "Assets/Ruta13/Audio", nombre + ".wav"));
            int i = 12;
            while (System.Text.Encoding.ASCII.GetString(b, i, 4) != "data") i += 8 + BitConverter.ToInt32(b, i + 4);
            var r = new float[BitConverter.ToInt32(b, i + 4) / 2];
            for (int k = 0; k < r.Length; k++) r[k] = BitConverter.ToInt16(b, i + 8 + 2 * k) / 32768f;
            return r;
        }

        /// <summary>
        /// La mezcla como sale por el teléfono: los mismos estados y niveles que usa SonidoRuta, un mono centrado a
        /// 0,707 por canal (Unity reparte la potencia entre los dos lados) y el limitador con la salida de cada estado.
        /// </summary>
        sealed class Simulada
        {
            const int F = 48000, Trozo = 240; // 5 ms
            static readonly Dictionary<TemaMusical, float[][]> Temas = new Dictionary<TemaMusical, float[][]>();
            static readonly float[] Agua = Wav("lluvia_8s"), Ronco = Wav("motor_8s");
            static readonly float[][] Fondos = new[] { "rio_8s", "mar_8s", "viento_8s", "cinta_8s", "grillos_8s" }.Select(Wav).ToArray(); // en el orden de BucleDeFondo
            readonly float[][] capas;
            public readonly Mezcla M = new Mezcla();
            public readonly MotorDeBus Bus = new MotorDeBus();
            public readonly Limitador Final = new Limitador();
            public readonly List<float> Salida = new List<float>(), Freno = new List<float>(); // un canal (los dos son iguales); freno en dB cada 5 ms
            public bool Cama = true, Efectos = true;
            public float PicoSinFreno;
            readonly List<(float[] x, long desde, float v)> sonando = new List<(float[], long, float)>();
            Fundido lluvia;
            double fase, musica;
            long n;

            public Simulada(TemaMusical tema = TemaMusical.Cordillera)
            {
                M.Tema = tema;
                if (Temas.TryGetValue(tema, out capas)) return;
                string t = tema == TemaMusical.Cordillera ? "" : tema == TemaMusical.Curva32 ? "_curva" : "_" + tema.ToString().ToLowerInvariant();
                Temas[tema] = capas = new[] { "01_cuerdas" + t, "02_pulso" + t, "03_llamada" + t, tema == TemaMusical.Curva32 ? "04_tension_curva" : "04_tension" }.Select(Wav).ToArray();
            }
            public double Ahora => (double)n / F;
            public void Lluvia(float nivel) => lluvia.Ir(nivel, 0.8f);
            public void Suena(string nombre, float volumen, double tras = 0)
            {
                if (Efectos) sonando.Add((Wav(nombre), n + (long)(tras * F), volumen));
            }

            public void Pasar(double segundos)
            {
                for (long fin = n + (long)(segundos * F); n < fin; n += Trozo)
                {
                    float[] v0 = Volumenes();
                    const float dt = (float)Trozo / F;
                    M.Avanzar(dt, musica % 40);
                    Bus.Avanzar(dt);
                    lluvia.Avanzar(dt);
                    float[] v1 = Volumenes();
                    var x = new float[Trozo * 2];
                    long s0 = (long)(musica * F);
                    for (int k = 0; k < Trozo; k++)
                    {
                        float p = (float)k / Trozo, y = 0;
                        if (Cama)
                        {
                            float V(int i) => v0[i] + (v1[i] - v0[i]) * p;
                            for (int c = 0; c < 4; c++) y += capas[c][(s0 + k) % 1920000] * V(c);
                            fase += Bus.Tono;
                            y += Agua[(n + k) % Agua.Length] * V(4) + Ronco[(long)fase % Ronco.Length] * V(5);
                            for (int c = 0; c < 5; c++) y += Fondos[c][(n + k) % Fondos[c].Length] * V(6 + c);
                        }
                        foreach ((float[] e, long desde, float v) in sonando)
                            if (n + k >= desde && n + k - desde < e.Length) y += e[n + k - desde] * v;
                        x[2 * k] = x[2 * k + 1] = y * 0.70711f;
                    }
                    Final.Ganancia = M.Salida;
                    PicoSinFreno = Math.Max(PicoSinFreno, x.Max(Math.Abs) * M.Salida);
                    Final.Procesar(x, 2, F);
                    for (int k = 0; k < Trozo; k++) Salida.Add(x[2 * k]);
                    Freno.Add(-Db(Final.Freno));
                    musica += dt;
                    sonando.RemoveAll(e => n + Trozo - e.desde > e.x.Length);
                }
            }

            float[] Volumenes() => new[] { M.Capa(0), M.Capa(1), M.Capa(2), M.Capa(3), lluvia.Valor * M.Lluvia, Bus.Volumen * M.Motor * Niveles.Motor }.Concat(Enumerable.Range(0, 5).Select(i => M.Fondo((BucleDeFondo)i))).ToArray();

            /// <summary>LUFS de un tramo, sin compuerta: lo que de verdad se oye en esos segundos.</summary>
            public float Lufs(double desde, double hasta) => 10 * (float)Math.Log10(Potencia().Skip((int)(desde * 10)).Take((int)((hasta - desde) * 10)).Average()) - 0.691f;

            /// <summary>Lo más fuerte que se oye en unas cuantas décimas seguidas.</summary>
            public float Momento(double desde, double hasta, int decimas)
            {
                double[] p = Potencia();
                double alto = 0;
                for (int i = (int)(desde * 10); i + decimas <= Math.Min(p.Length, (int)(hasta * 10)); i++) alto = Math.Max(alto, p.Skip(i).Take(decimas).Average());
                return 10 * (float)Math.Log10(alto) - 0.691f;
            }

            double[] potencia;
            /// <summary>Potencia con la ponderación K de la norma BS.1770, sumando los dos canales, cada 100 ms.</summary>
            double[] Potencia()
            {
                if (potencia != null && potencia.Length == Salida.Count / 4800) return potencia;
                potencia = new double[Salida.Count / 4800];
                double a1 = 0, a2 = 0, b1 = 0, b2 = 0, c1 = 0, c2 = 0;
                for (int i = 0; i < potencia.Length * 4800; i++)
                {
                    double x = Salida[i], y = 1.53512485958697 * x - 2.69169618940638 * a1 + 1.19839281085285 * a2 + 1.69065929318241 * b1 - 0.73248077421585 * b2;
                    a2 = a1; a1 = x;
                    double z = y - 2 * b1 + b2 + 1.99004745483398 * c1 - 0.99007225036621 * c2;
                    b2 = b1; b1 = y;
                    c2 = c1; c1 = z;
                    potencia[i / 4800] += 2 * z * z / 4800;
                }
                return potencia;
            }
        }

        static readonly float[] LluviaPorCapitulo = { 0.55f, 0, 0.35f, 0, 0, 0.8f, 0, 0.15f, 0.25f, 0 }; // Ambiente.Climas

        static void Entre(float valor, float desde, float hasta, string que)
        {
            Console.WriteLine("        " + que.PadRight(34) + valor.ToString("0.0").PadLeft(6) + " LUFS");
            Assert.That(valor, Is.InRange(desde, hasta), que);
        }

        /// <summary>Cada pantalla por separado: un promedio de toda la partida esconde los tramos flojos.</summary>
        [Test]
        public void LaCamaSeOyeIgualEnTodasLasPantallas()
        {
            float Cama(Action<Simulada> preparar, TemaMusical tema = TemaMusical.Cordillera)
            {
                var s = new Simulada(tema);
                preparar(s);
                s.Pasar(42);
                return s.Lufs(2, 42); // la vuelta entera: hay temas con compases más llenos que otros
            }

            Entre(Cama(s => { s.M.Poner(EstadoDeSonido.Terminal); s.Lluvia(0.25f); }), -24.5f, -21, "terminal");
            Entre(Cama(s => s.M.Poner(EstadoDeSonido.Garaje)), -25, -21, "garaje");
            for (int c = 0; c < 10; c++)
            {
                float agua = LluviaPorCapitulo[c];
                Entre(Cama(s => { s.M.Poner(EstadoDeSonido.Resolviendo); s.Lluvia(agua); }), -24.9f, -21, "resolviendo, capítulo " + (c + 1));
            }
            Entre(Cama(s => { s.M.Poner(EstadoDeSonido.Resolviendo); s.M.Jugada(2, 1); }), -24.9f, -21, "últimos giros");
            Entre(Cama(s => { s.M.Mensaje(SenalDeRadio.Ninguna); }), -24.9f, -21, "radio, sin señal");
            foreach (string nombre in SenalDeRadio.Nombres)
            {
                SenalDeRadio x = SenalDeRadio.De(nombre);
                if (float.IsNegativeInfinity(x.Cuerdas)) continue; // las que van calladas a propósito
                Entre(Cama(s => { s.Lluvia(x.Lluvia ?? 0.25f); s.M.Mensaje(x); }, x.Tema ?? TemaMusical.Cordillera), -24.9f, -21, "radio, " + nombre);
            }
            Entre(Cama(s => { s.M.Poner(EstadoDeSonido.EnMarcha); s.Bus.Encender(true); s.Bus.Velocidad(0.7f); }), -18.5f, -15.5f, "viaje sin lluvia");
            Entre(Cama(s => { s.M.Poner(EstadoDeSonido.EnMarcha); s.Bus.Encender(true); s.Bus.Velocidad(0.7f); s.Lluvia(0.8f); }), -18.5f, -15.5f, "viaje con aguacero");
            Entre(Cama(s => { s.M.Poner(EstadoDeSonido.Silencio); s.M.Mensaje(SenalDeRadio.De("mar")); }), -26, -21, "N300, solo el mar");
            foreach (TemaMusical t in new[] { TemaMusical.Costa, TemaMusical.Paramo, TemaMusical.Desierto, TemaMusical.Curva32, TemaMusical.Futuro })
            {
                Entre(Cama(s => s.M.Poner(EstadoDeSonido.Terminal), t), -24.9f, -21, t + ", terminal");
                Entre(Cama(s => s.M.Poner(EstadoDeSonido.Garaje), t), -25, -21, t + ", garaje");
                Entre(Cama(s => s.M.Poner(EstadoDeSonido.Resolviendo), t), -24.9f, -21, t + ", resolviendo");
                Entre(Cama(s => { s.M.Poner(EstadoDeSonido.Resolviendo); s.M.Jugada(2, 1); }, t), -24.9f, -21, t + ", últimos giros");
                Entre(Cama(s => { s.M.Poner(EstadoDeSonido.EnMarcha); s.Bus.Encender(true); s.Bus.Velocidad(0.7f); }, t), -18.5f, -15.5f, t + ", viaje");
            }
        }

        [Test]
        public void LosEfectosPasanPorEncimaDeLaCama()
        {
            foreach ((string nombre, float volumen, EstadoDeSonido e) in new[]
            {
                ("giro", Niveles.Giro, EstadoDeSonido.Resolviendo), ("tope", Niveles.Tope, EstadoDeSonido.Resolviendo), ("conexion", Niveles.Conexion, EstadoDeSonido.Resolviendo), ("parada", Niveles.Parada, EstadoDeSonido.EnMarcha),
                ("llegada", Niveles.Llegada, EstadoDeSonido.Terminal), ("ui_monedas", Niveles.Monedas, EstadoDeSonido.Terminal), ("ui_compra", Niveles.Compra, EstadoDeSonido.Garaje),
                ("ui_desbloqueo", Niveles.Desbloqueo, EstadoDeSonido.Terminal), ("bocina", Niveles.Bocina, EstadoDeSonido.Garaje), ("radio", Niveles.Radio, EstadoDeSonido.Mensaje), ("ui_error", Niveles.Error, EstadoDeSonido.Terminal),
                ("suben_1", Niveles.Suben, EstadoDeSonido.EnMarcha), ("suben_2", Niveles.Suben, EstadoDeSonido.EnMarcha), ("suben_3", Niveles.Suben, EstadoDeSonido.EnMarcha), ("cadena", Niveles.Cadena, EstadoDeSonido.Resolviendo),
                ("desliza", Niveles.Desliza, EstadoDeSonido.Resolviendo), ("agrieta", Niveles.Agrieta, EstadoDeSonido.Resolviendo), ("rompe", Niveles.Rompe, EstadoDeSonido.Resolviendo), ("hoja", Niveles.Hoja, EstadoDeSonido.EnMarcha),
                ("nota", Niveles.Nota, EstadoDeSonido.EnMarcha), ("talanquera", Niveles.Talanquera, EstadoDeSonido.Terminal), ("casete", Niveles.Casete, EstadoDeSonido.Mensaje), ("pierde", Niveles.Pierde, EstadoDeSonido.UltimosGiros), ("hoyo", Niveles.Hoyo, EstadoDeSonido.EnMarcha)
            })
            {
                float Medir(bool cama)
                {
                    var s = new Simulada { Cama = cama, Efectos = !cama };
                    s.M.Poner(e);
                    s.Lluvia(0.25f);
                    if (e == EstadoDeSonido.Mensaje) s.M.Mensaje(SenalDeRadio.De("campana"));
                    if (e == EstadoDeSonido.EnMarcha) s.Bus.Encender(true);
                    s.Pasar(3);
                    s.Suena(nombre, volumen);
                    s.Pasar(cama ? 10 : 3);
                    // 400 ms como pide la norma; un sonido de menos de 300 (giro y tope) se mide en 200, que es lo que tarda el oído en sumarlo
                    return cama ? s.Lufs(3, 13) : s.Momento(2.5, 6, Wav(nombre).Length < 48000 * 0.3f ? 2 : 4);
                }
                float encima = Medir(false) - Medir(true);
                Console.WriteLine("        " + nombre.PadRight(34) + ("+" + encima.ToString("0.0")).PadLeft(6) + " dB");
                Assert.That(encima, Is.InRange(5.9f, 13), nombre);
            }
        }

        /// <summary>Una partida entera de N001, de la terminal a la hoja de llegada, con los WAV de verdad.</summary>
        [Test]
        public void LaMezclaNuncaPasaDelTecho()
        {
            var s = new Simulada();
            s.M.Poner(EstadoDeSonido.Terminal);
            s.Lluvia(0.25f);
            s.Pasar(6);
            s.Suena("ui_clic", Niveles.Clic);
            s.Pasar(2);
            s.M.Mensaje(SenalDeRadio.De("tiple_lluvia"));
            s.Lluvia(0.8f);
            s.Suena("radio", Niveles.Radio);
            s.Pasar(12);
            s.Suena("ui_panel", Niveles.Panel);
            s.M.Poner(EstadoDeSonido.Resolviendo);
            s.Lluvia(0.55f);
            s.Pasar(1);
            for (int k = 0; k < 28; k++) // giros seguidos con sus enlaces y toques en piezas fijas
            {
                s.Suena("giro", Niveles.Giro);
                if (k % 2 == 0) s.Suena("conexion", Niveles.Conexion, 0.16);
                if (k % 5 == 0) s.Suena("tope", Niveles.Tope, 0.4);
                if (k == 18) s.M.Jugada(2, 1);
                s.Pasar(1.07);
            }
            double marcha = s.Ahora;
            s.M.Poner(EstadoDeSonido.EnMarcha);
            s.Bus.Encender(true);
            s.Bus.Velocidad(0.7f);
            for (int k = 0; k < 2; k++)
            {
                s.Pasar(2.5);
                s.Suena("parada", Niveles.Parada);
            }
            s.Pasar(2.5);
            double llegada = s.Ahora;
            s.Bus.Encender(false);
            s.M.Apartar(1.6f);
            s.Suena("llegada", Niveles.Llegada);
            s.M.Poner(EstadoDeSonido.Terminal);
            s.Pasar(2);
            s.Suena("ui_monedas", Niveles.Monedas);
            s.Pasar(2);
            double fin = s.Ahora;
            s.Suena("ui_compra", Niveles.Compra);
            s.Pasar(1.5);
            s.Suena("ui_desbloqueo", Niveles.Desbloqueo);
            s.Pasar(2.5);

            Entre(s.Lufs(1, 8), -24.5f, -21, "terminal");
            Entre(s.Lufs(9, 20), -24.9f, -21, "radio");
            Entre(s.Lufs(21, marcha), -22, -14, "tablero, girando sin parar");
            Entre(s.Lufs(marcha + 0.5, llegada), -18.5f, -14.5f, "viaje");
            Entre(s.Lufs(llegada, fin), -18.5f, -14.5f, "llegada");
            Frenar(s, 4, 1);

            string ruta = Environment.GetEnvironmentVariable("RUTA13_ESCUCHA");
            if (!string.IsNullOrEmpty(ruta)) Escribir(ruta, s.Salida.SelectMany(v => new[] { v, v }).ToArray(), 48000);
        }

        static void Frenar(Simulada s, float golpe, float medio)
        {
            float alto = s.Salida.Max(Math.Abs), seguido = 0;
            for (int i = 0; i + 80 <= s.Freno.Count; i += 20) seguido = Math.Max(seguido, s.Freno.Skip(i).Take(80).Average()); // 400 ms
            Console.WriteLine("        pico " + Db(s.PicoSinFreno).ToString("0.0") + " dBFS antes del limitador, " + Db(alto).ToString("0.0") + " al salir; freno: " + s.Freno.Max().ToString("0.0") +
                " dB en un instante, " + seguido.ToString("0.0") + " dB en los peores 400 ms, " + s.Freno.Average().ToString("0.00") + " dB de media");
            Assert.LessOrEqual(alto, 0.8415f);
            Assert.Less(seguido, medio, "el limitador solo redondea picos: no bombea con los giros");
            Assert.Less(s.Freno.Max(), golpe);
        }

        /// <summary>Un tablero de La curva 32 que se pierde, se repite y se gana: las losas nuevas, las hojas y la llegada.</summary>
        [Test]
        public void LaCurvaTampocoPasaDelTecho()
        {
            var s = new Simulada(TemaMusical.Curva32);
            s.M.Mensaje(SenalDeRadio.De("nocturno"));
            s.Suena("radio", Niveles.Radio);
            s.Pasar(8);
            s.M.Poner(EstadoDeSonido.Resolviendo);
            s.Pasar(1);
            double jugando = s.Ahora;
            for (int k = 0; k < 24; k++)
            {
                s.Suena(k % 3 == 1 ? "desliza" : "giro", k % 3 == 1 ? Niveles.Desliza : Niveles.Giro);
                if (k % 3 == 2) s.Suena("cadena", Niveles.Cadena);
                if (k % 4 == 3 && k != 15) s.Suena("agrieta", Niveles.Agrieta, 0.12);
                if (k == 15) s.Suena("rompe", Niveles.Rompe, 0.12);
                if (k % 2 == 0) s.Suena("conexion", Niveles.Conexion, 0.16);
                if (k == 18) s.M.Jugada(2, 1);
                s.Pasar(1.07);
            }
            double pierde = s.Ahora;
            s.M.Perder(2.7f);
            s.Suena("pierde", Niveles.Pierde);
            s.Pasar(4);
            double marcha = s.Ahora;
            s.M.Poner(EstadoDeSonido.Resolviendo);
            s.M.Poner(EstadoDeSonido.EnMarcha);
            s.Bus.Encender(true);
            s.Bus.Velocidad(0.7f);
            for (int k = 0; k < 3; k++)
            {
                s.Pasar(1.8);
                s.Suena("hoja", Niveles.Hoja);
                s.Suena("nota", Niveles.Nota, 0.12);
            }
            s.Pasar(1.8);
            double llegada = s.Ahora;
            s.Bus.Encender(false);
            s.M.Apartar(1.6f);
            s.Suena("llegada", Niveles.Llegada);
            s.M.Poner(EstadoDeSonido.Terminal);
            s.Pasar(4);

            Entre(s.Lufs(0.5, 8), -25, -20, "curva, llamada del nocturno");
            Entre(s.Lufs(jugando, pierde), -22, -14, "curva, moviendo sin parar");
            Entre(s.Lufs(pierde, marcha), -21, -13, "curva, se pierde");
            Entre(s.Lufs(marcha + 0.5, llegada), -18.5f, -14, "curva, viaje con tres hojas");
            Entre(s.Lufs(llegada, llegada + 4), -20, -14.5f, "curva, llegada");
            Frenar(s, 6, 2); // una losa amarrada que además se raja son tres golpes secos a la vez
        }

        static void Escribir(string ruta, float[] x, int f)
        {
            using (var w = new BinaryWriter(File.Create(ruta)))
            {
                w.Write("RIFF".ToCharArray()); w.Write(36 + x.Length * 2); w.Write("WAVEfmt ".ToCharArray()); w.Write(16);
                w.Write((short)1); w.Write((short)2); w.Write(f); w.Write(f * 4); w.Write((short)4); w.Write((short)16);
                w.Write("data".ToCharArray()); w.Write(x.Length * 2);
                foreach (float v in x) w.Write((short)Math.Round(v * 32767));
            }
        }
    }
}
