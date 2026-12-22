using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using NUnit.Framework;
using Ruta13.Nucleo;
using Ruta13.Servicios;

namespace Ruta13.Pruebas
{
    /// <summary>Disco en memoria que puede quedarse sin luz en la operación que se le diga.</summary>
    sealed class DiscoDePrueba : IDisco
    {
        public sealed class SinLuz : Exception { }

        public readonly Dictionary<string, byte[]> archivos = new Dictionary<string, byte[]>();
        /// <summary>Operaciones de escritura que faltan para el corte. -1 = nunca.</summary>
        public int corteEn = -1;
        /// <summary>En el corte, una escritura alcanza a dejar esta parte del archivo (0..1).</summary>
        public double parte = 0.5;
        /// <summary>Disco lleno: falla al escribir, pero la app sigue viva.</summary>
        public bool lleno;
        public int operaciones;

        public bool Existe(string ruta) => archivos.ContainsKey(ruta);
        public byte[] Leer(string ruta) => archivos[ruta];

        public void Escribir(string ruta, byte[] datos, bool duradero)
        {
            if (lleno)
            {
                archivos[ruta] = datos.Take(10).ToArray();
                throw new IOException("disco lleno");
            }
            if (Corta())
            {
                archivos[ruta] = datos.Take((int)(datos.Length * parte)).ToArray();
                throw new SinLuz();
            }
            archivos[ruta] = datos;
        }

        public void Mover(string desde, string hasta)
        {
            if (Corta()) throw new SinLuz();
            if (archivos.ContainsKey(hasta)) throw new IOException("ya existe " + hasta);
            archivos[hasta] = archivos[desde];
            archivos.Remove(desde);
        }

        public void Borrar(string ruta)
        {
            if (Corta()) throw new SinLuz();
            archivos.Remove(ruta);
        }

        bool Corta()
        {
            operaciones++;
            return corteEn >= 0 && corteEn-- == 0;
        }
    }

    sealed class RelojDePrueba : IReloj
    {
        public DateTime ahora = new DateTime(2026, 12, 19, 4, 57, 0, DateTimeKind.Utc);
        public DateTime Ahora => ahora = ahora.AddSeconds(1);
    }

    public class PruebasServicios
    {
        const string Ruta = "/datos/perfil.json";

        static Economia Eco => Economia.Leer(Archivos.Recurso("economia.json"));

        static Progreso Abrir(IDisco d, string id = "p1") => new Progreso(Progreso.Archivo(Ruta, d), Eco, Archivos.Catalogo, new RelojDePrueba(), () => id);

        static string Dato(string n) => Archivos.Recurso(n == "tableros" ? "tableros.txt" : n + ".json");

        static Central Todo(DiscoDePrueba d) => Central.Crear("/datos", Dato, "es", disco: d, reloj: new RelojDePrueba());

        static Llegada Ganar(Progreso p, int numero) => p.RegistrarVictoria(p.BuscarNivel(Progreso.IdHistoria(numero)), p.BuscarNivel(Progreso.IdHistoria(numero)).Minimo);

        /// <summary>Un nivel con varias piezas y sitio para equivocarse.</summary>
        static Nivel Largo => Archivos.Catalogo.Ids.Where(x => x[0] == 'N').Skip(100).Select(Archivos.Tablero).First(n => n.Minimo >= 10 && n.Limite >= 10);

        static Llegada Ganar(Progreso p, Viaje v, int numero) => p.RegistrarVictoria(p.BuscarNivel(Viajes.Id(v, numero)), p.BuscarNivel(Viajes.Id(v, numero)).Minimo);
        static Llegada GanarTerror(Progreso p, int numero) => Ganar(p, Viaje.Curva32, numero);

        static void GanarHasta(Progreso p, int numero)
        {
            for (int i = 1; i <= numero; i++) Ganar(p, i);
        }

        // ---- Economía y perfiles ----

        [Test]
        public void EconomiaDelDocumento()
        {
            Economia e = Eco;
            Assert.AreEqual(300, e.Inicio);
            Assert.AreEqual(140, e.Premio);
            Assert.AreEqual(200, e.PremioTerror);
            Assert.IsTrue(e.PremioFuturo > e.Premio && e.PremioFuturo < e.PremioTerror);
            Assert.AreEqual(1000, e.CambioDeNombre);
            Assert.AreEqual(3, e.DeshacerPorNivel);
            CollectionAssert.AreEqual(new[] { 3, 3, 3 }, e.Kit);
            CollectionAssert.AreEqual(new[] { 100, 60, 100 }, e.Costes);
            Assert.AreEqual(19, e.Vehiculos.Count);
            Assert.AreEqual(8800 + 6000 + 3500 + 5000 + 7500 + 9000 + 10500 + 12000, e.Vehiculos.Where(v => v.Forma == FormaDeObtener.Monedas).Sum(v => v.Monedas));
            Assert.AreEqual(4900, e.Vehiculos.Where(v => v.Forma == FormaDeObtener.Compra).Sum(v => v.PesosPropuestos) - e.Duo.PesosPropuestos);
            Assert.AreEqual(15, e.Productos.Count);
            Assert.AreEqual(15, e.Productos.Select(p => p.Id).Distinct().Count());
            CollectionAssert.AreEqual(new[] { "monedas900", "monedas2000", "monedas4500", "morral" }, e.Productos.Where(p => p.Retirado).Select(p => p.Id.Split('.').Last()).ToArray(), "lo que vendía la 1.0.0 se sigue entregando");
            CollectionAssert.AreEqual(new[] { (5500, 4900), (13000, 9900), (30000, 19900) }, e.Paquetes.Select(p => (p.Monedas, p.PesosPropuestos)).ToArray());
            for (int i = 1; i < 3; i++) Assert.IsTrue((double)e.Paquetes[i].Monedas / e.Paquetes[i].PesosPropuestos > (double)e.Paquetes[i - 1].Monedas / e.Paquetes[i - 1].PesosPropuestos, "el más grande rinde más");
            Assert.IsTrue(e.Mejoras.PesosPropuestos == 4900 && e.VideosLibres.PesosPropuestos == 4900 && !e.Mejoras.Consumible && !e.VideosLibres.Consumible && e.Mejoras.Veces == 15 && e.VideosLibres.Veces == 15);
            CollectionAssert.AreEqual(new[] { "candela", "aguacero", "centella" }, e.Elementos.Vehiculos);
            Assert.AreEqual((30, 50, 5, 5, 15, 3), (e.TopeDeEnergia, e.TopeConMejoras, e.EnergiaPorJuego, e.EnergiaPorGanar, e.EnergiaPorVideo, e.VideosDeEnergia));
            Assert.AreEqual((15, 300), (e.EnergiaPorMonedas, e.CosteDeEnergia));
            Assert.AreEqual((e.EnergiaPorVideo, e.MonedasPorVideo), (e.EnergiaPorMonedas, e.CosteDeEnergia), "un video de energía vale lo mismo que uno de monedas");
            Assert.AreEqual((1000, 10d), (e.MonedasDeRegalo, e.TiempoDelRegalo.TotalMinutes));
            Assert.AreEqual((2, 2), (e.GirosDe(Producto.Mejoras), e.GirosDe(Producto.VideosLibres)));
            // «Vale x15» tiene que ser verdad: lo que trae, a precio de monedas, contra lo que da el mismo dinero en monedas.
            double porPeso = (double)e.Paquetes[0].Monedas / e.Paquetes[0].PesosPropuestos;
            int niveles = Archivos.Catalogo.Ids.Count();
            double mejoras = e.Mejoras.Monedas + niveles * (double)(e.PistasDeMejoras * e.Coste(Ayuda.Pista) + e.DeshacerDeMejoras * e.Coste(Ayuda.Deshacer) + e.GirosDe(Producto.Mejoras) * e.Coste(Ayuda.Extra));
            double videos = niveles * (double)(e.GirosDe(Producto.VideosLibres) * e.Coste(Ayuda.Extra) + e.Premio);
            Assert.GreaterOrEqual(mejoras / (e.Mejoras.PesosPropuestos * porPeso), e.Mejoras.Veces);
            Assert.GreaterOrEqual(videos / (e.VideosLibres.PesosPropuestos * porPeso), e.VideosLibres.Veces);
            Assert.IsTrue(e.Peaje(1) == null && e.Peaje(2) == null && e.EsGratis(2) && !e.EsGratis(3) && !e.EsGratis(4), "«Hasta el mar» es gratis");
            for (int i = 3; i <= 4; i++) Assert.IsTrue(e.Peaje(i).PesosPropuestos == 4900 && !e.Peaje(i).Consumible && e.Peaje(i).Id.EndsWith("viaje" + i));
        }

        /// <summary>Los números que tenía el documento, antes de la 1.1.0: con ellos se hizo saldos.csv.</summary>
        static string DatoDelDocumento(string n)
        {
            string t = Dato(n);
            if (n != "economia") return t;
            foreach ((string a, string b) in new[] { ("\"kit\": [3, 3, 3]", "\"kit\": [3, 3, 1]"), ("\"costes\": [100, 60, 100]", "\"costes\": [100, 60, 160]"), ("[\"oro5500\", 5500, 4900]", "[\"oro5500\", 900, 4900]"), ("\"bus_cada\": 25", "\"bus_cada\": 1000") })
            {
                Assert.IsTrue(t.Contains(a), a);
                t = t.Replace(a, b);
            }
            return t;
        }

        /// <summary>La cuenta del documento, que no conocía los «deshacer» de cada nivel: por eso se cobra sin nivel.</summary>
        [Test]
        public void DocePerfilesPorCientoTreintaNiveles()
        {
            // Solicitudes de cada perfil (pista, deshacer, extra, videos), como en Data/datos/perfiles.json.
            int[][] perfiles =
            {
                new[] { 0, 0, 0, 0 }, new[] { 16, 0, 0, 0 }, new[] { 0, 43, 0, 0 }, new[] { 43, 33, 19, 0 }, new[] { 43, 33, 19, 13 }, new[] { 43, 33, 19, 65 },
                new[] { 43, 33, 19, 130 }, new[] { 99, 22, 10, 0 }, new[] { 80, 60, 40, 0 }, new[] { 120, 110, 100, 0 }, new[] { 43, 33, 19, 0 }, new[] { 0, 0, 0, 130 }
            };
            int[][] filas = Archivos.Referencia("saldos.csv").TrimStart('\uFEFF').Split('\n').Skip(1).Where(l => l.Trim() != "")
                .Select(l => l.Trim().Split(',').Select(x => int.Parse(x, CultureInfo.InvariantCulture)).ToArray()).ToArray();
            Assert.AreEqual(12 * 130, filas.Length);

            int fila = 0, rechazadas = 0;
            for (int k = 0; k < 12; k++)
            {
                var disco = new DiscoDePrueba();
                Central c = Central.Crear("/datos", DatoDelDocumento, "es", disco: disco, reloj: new RelojDePrueba());
                Progreso p = c.Progreso;
                for (int n = 1; n <= 130; n++, fila++)
                {
                    int anterior = p.Saldo, compra = 0, gasto = 0, video = 0, no = 0;
                    var usadas = new int[3];
                    if (k == 10 && n == 8)
                    {
                        Assert.IsTrue(c.Caja.Comprar(c.Progreso.Economia.Paquetes[0].Id));
                        compra = p.Saldo - anterior;
                    }
                    for (int j = 0; j < 3; j++)
                    {
                        int veces = perfiles[k][j];
                        if (n < 4 || (n - 3) * veces / 127 == (n - 4) * veces / 127) continue;
                        int antes = p.Saldo;
                        ResultadoCobro r = p.Cobrar((Ayuda)j, null);
                        if (r == ResultadoCobro.SinSaldo) no++;
                        else usadas[j]++;
                        gasto += antes - p.Saldo;
                    }
                    Llegada l = Ganar(p, n);
                    if (140 * (n * perfiles[k][3] / 130 - (n - 1) * perfiles[k][3] / 130) > 0)
                    {
                        int antes = p.Saldo;
                        c.AnunciosDePrueba.Cargar();
                        Assert.IsTrue(c.Video.Ofrecer(l));
                        Assert.IsTrue(c.Video.Ver(l.Nivel));
                        video = p.Saldo - antes;
                    }
                    CollectionAssert.AreEqual(filas[fila], new[] { k + 1, n, anterior, compra, usadas[0], usadas[1], usadas[2], gasto, l.Premio, video, p.Saldo, no }, "perfil " + (k + 1) + " nivel " + n);
                    rechazadas += no;
                }
                // Lo que quedó en el disco dice lo mismo que la memoria.
                Assert.AreEqual(p.Exportar(), Abrir(disco).Exportar());
            }
            Console.WriteLine("        " + fila + " filas iguales a saldos.csv; " + rechazadas + " solicitudes rechazadas");
        }

        [Test]
        public void ElKitSeEntregaUnaVez()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            Assert.AreEqual(300, p.Saldo);
            CollectionAssert.AreEqual(new[] { 3, 3, 3 }, new[] { p.Guardadas(Ayuda.Pista), p.Guardadas(Ayuda.Deshacer), p.Guardadas(Ayuda.Extra) });
            for (int i = 0; i < 3; i++) p.Cobrar(Ayuda.Extra, "N001");
            for (int i = 0; i < 3; i++) p = Abrir(d, "otro");
            Assert.AreEqual("p1", p.Perfil.Id);
            Assert.AreEqual(300, p.Saldo);
            Assert.AreEqual(0, p.Gratis(Ayuda.Extra, "N001"));
            Assert.AreEqual(100, p.Precio(Ayuda.Extra, "N001"));
        }

        // ---- Premios ----

        [Test]
        public void CadaPremioUnaVez()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            Nivel n1 = Archivos.Tablero("N001");
            Llegada a = p.RegistrarVictoria(n1, n1.Minimo + 2);
            Assert.AreEqual(140, a.Premio);
            Assert.IsTrue(a.Primera);
            Assert.IsFalse(a.ConMinimo);
            p = Abrir(d);
            Llegada b = p.RegistrarVictoria(n1, n1.Minimo);
            Assert.AreEqual(0, b.Premio);
            Assert.IsTrue(b.MejoroMarca && b.InsigniaNueva && !b.Primera);
            Llegada c = p.RegistrarVictoria(n1, n1.Minimo + 1);
            Assert.AreEqual(n1.Minimo, c.MejorMarca);
            Assert.IsFalse(c.MejoroMarca || c.InsigniaNueva);
            Assert.IsTrue(p.Insignia("N001"));
            Assert.AreEqual(440, p.Saldo);
            Assert.AreEqual(3, p.MarcaDe("N001").Victorias);
            Assert.Throws<ArgumentException>(() => p.RegistrarVictoria(null, 1));
        }

        [Test]
        public void LasRutasExtraDanPostalYNoMonedas()
        {
            Progreso p = Abrir(new DiscoDePrueba());
            Assert.IsFalse(p.Abierto("X01"));
            GanarHasta(p, 13);
            Assert.IsTrue(p.Abierto("X01"));
            Assert.IsFalse(p.Abierto("X02"));
            int saldo = p.Saldo;
            Llegada l = p.RegistrarVictoria(Archivos.Tablero("X01"), 99);
            Assert.AreEqual("X01", l.PostalNueva);
            Assert.AreEqual(0, l.Premio);
            Assert.AreEqual(saldo, p.Saldo);
            Assert.IsFalse(p.VideoElegible("X01"));
            Assert.IsNull(p.RegistrarVictoria(Archivos.Tablero("X01"), 50).PostalNueva);
            Assert.AreEqual(1, p.Postales.Count);
        }

        /// <summary>Los mil niveles seguidos, pagando cada peaje al llegar: qué se abre, qué se gana y por qué está cerrado lo demás.</summary>
        [Test]
        public void LaHistoriaSeAbreEnOrdenYConPeajes()
        {
            var disco = new DiscoDePrueba();
            Central c = Todo(disco);
            Progreso p = c.Progreso;
            Assert.AreEqual("N001", p.ProximoPendiente);
            Assert.AreEqual(MotivoCierre.NoExiste, p.PorQueCerrado("N1001").Motivo);
            int capitulo = 1, saldo = 300;
            for (int i = 1; i <= 1000; i++)
            {
                string id = Progreso.IdHistoria(i), otro = Progreso.IdHistoria(i + 1);
                Assert.IsTrue(p.Abierto(id), id);
                if (i < 1000)
                {
                    Cierre falta = p.PorQueCerrado(otro);
                    Assert.AreEqual(MotivoCierre.FaltaAnterior, falta.Motivo, otro);
                    Assert.AreEqual(id, falta.Anterior);
                }
                Llegada l = Ganar(p, i);
                int temporada = i == 130 ? 1 : i == 300 ? 2 : i == 700 ? 3 : i == 1000 ? 4 : 0;
                bool cierra = i == Viajes.Rango(Viaje.Historia, capitulo).hasta;
                Assert.AreEqual(temporada, l.FinDeTemporada, id);
                Assert.AreEqual(temporada > 0 && temporada < 4 ? temporada + 1 : 0, l.PeajeSiguiente);
                Assert.AreEqual(cierra && capitulo <= 10 ? Progreso.IdExtra(capitulo) : null, l.ExtraAbierta);
                Assert.AreEqual(cierra && temporada == 0 ? capitulo + 1 : 0, l.CapituloAbierto, id);
                Assert.AreEqual(i == 13 ? "brisa" : null, l.VehiculoNuevo);
                Assert.AreEqual(i == 130 ? Progreso.PostalFinal : i == 300 ? "mar" : i == 700 ? "saca" : i == 1000 ? "nueva" : null, l.PostalNueva);
                Assert.AreEqual(i == 30, l.SeAbrioElTerror);
                Assert.AreEqual(i == 20, l.SeAbrioElFuturo);
                Assert.IsTrue(l.Final == null && l.HojaNueva == null);
                Assert.AreEqual(saldo += 140, p.Saldo);
                if (cierra)
                {
                    Assert.AreEqual(Progreso.NivelesDe(Viaje.Historia, capitulo), p.Superados(Viaje.Historia, capitulo));
                    capitulo++;
                }
                if (temporada == 0 || temporada == 4) continue;

                // En la caseta: toda la temporada dice lo mismo, y solo se abre la suya. La del mar, sin pagar.
                int sigue = temporada + 1;
                foreach (int k in new[] { i + 1, i + 2, i + 150 })
                {
                    Cierre peaje = p.PorQueCerrado(Progreso.IdHistoria(k));
                    Assert.AreEqual(MotivoCierre.Peaje, peaje.Motivo);
                    Assert.AreEqual(sigue, peaje.Temporada);
                }
                Assert.AreEqual(otro, p.ProximoPendiente, "el próximo se dice aunque esté detrás del peaje");
                Assert.IsFalse(p.CapituloAbierto(Viaje.Historia, capitulo));
                if (sigue < 4) Assert.IsFalse(c.Caja.SePuedeComprar(Eco.Peaje(sigue + 1).Id), "los peajes se pagan en orden");
                int antes = p.Saldo;
                Assert.AreEqual(sigue == 2, p.AbrirGratis(sigue));
                if (sigue > 2) Assert.IsTrue(c.Caja.Comprar(Eco.Peaje(sigue).Id));
                Assert.IsTrue(p.AbrirGratis(sigue), "ya abierta");
                Assert.IsTrue(p.Saldo == antes && (sigue > 2 || !p.Transacciones.Any()));
                Assert.IsTrue(p.TieneTemporada(sigue) && p.Abierto(otro) && p.CapituloAbierto(Viaje.Historia, capitulo));
                if (sigue > 2) Assert.IsFalse(c.Caja.SePuedeComprar(Eco.Peaje(sigue).Id));
            }
            Assert.IsNull(p.ProximoPendiente);
            Assert.AreEqual(1000, p.Superados(Viaje.Historia));
            Assert.AreEqual(55, capitulo - 1);
            Assert.AreEqual(20, p.Insignias(Viaje.Historia, 55));
            p = Abrir(disco);
            Assert.IsTrue(p.TieneTemporada(4) && p.ProximoPendiente == null);
        }

        [Test]
        public void ElPeajeSePuedePagarAntesDeLlegar()
        {
            Central c = Todo(new DiscoDePrueba());
            Cierre lejos = c.Progreso.PorQueCerrado("N131");
            Assert.AreEqual(MotivoCierre.FaltaAnterior, lejos.Motivo);
            Assert.AreEqual(2, lejos.Temporada);
            Assert.IsTrue(c.Progreso.AbrirGratis(2));
            Assert.IsTrue(c.Caja.Comprar(Eco.Peaje(3).Id), "con la segunda abierta ya se puede pagar la tercera");
            Assert.AreEqual(0, c.Progreso.PorQueCerrado("N131").Temporada);
            Assert.IsFalse(c.Progreso.Abierto("N131"));
            GanarHasta(c.Progreso, 129);
            Llegada l = Ganar(c.Progreso, 130);
            Assert.AreEqual(1, l.FinDeTemporada);
            Assert.AreEqual(0, l.PeajeSiguiente);
            Assert.AreEqual(11, l.CapituloAbierto);
            Assert.IsTrue(c.Progreso.Abierto("N131"));
        }

        [Test]
        public void LaCurva32SeAbreEnElTreintaYDejaHojas()
        {
            var disco = new DiscoDePrueba();
            Central c = Todo(disco);
            Progreso p = c.Progreso;
            IReadOnlyList<Hoja> hojas = c.Radio.Hojas(Viaje.Curva32);
            GanarHasta(p, 29);
            Assert.AreEqual("T001", p.ProximoTerror);
            foreach (string id in new[] { "T001", "T050" })
            {
                Assert.AreEqual(MotivoCierre.TerrorCerrado, p.PorQueCerrado(id).Motivo);
                Assert.AreEqual("N030", p.PorQueCerrado(id).Anterior);
            }
            Assert.IsTrue(Ganar(p, 30).SeAbrioElTerror && p.TerrorAbierto && p.Abierto("T001"));
            Assert.IsFalse(Ganar(p, 30).SeAbrioElTerror, "repetir no lo anuncia otra vez");
            int saldo = p.Saldo;
            for (int i = 1; i <= 150; i++)
            {
                if (i < 150) Assert.AreEqual(Progreso.IdTerror(i), p.PorQueCerrado(Progreso.IdTerror(i + 1)).Anterior);
                Hoja hoja = hojas[i - 1];
                Assert.AreEqual(EstadoMensaje.Bloqueado, c.Radio.Estado(hoja));
                c.Radio.Leida(hoja);
                Assert.AreEqual(EstadoMensaje.Bloqueado, c.Radio.Estado(hoja), "no se lee lo que no se tiene");
                Llegada l = GanarTerror(p, i);
                Assert.AreEqual(200, l.Premio);
                Assert.AreEqual(Progreso.IdTerror(i), l.HojaNueva);
                Assert.AreEqual(EstadoMensaje.Nuevo, c.Radio.Estado(hoja));
                Assert.AreEqual(i == 50 ? "espanto" : null, l.VehiculoNuevo);
                // El final de los nombres (T100) no cierra el viaje: detrás hay otro capítulo.
                string final = i == 100 ? "curva" : i == 150 ? "vuelta" : null;
                Assert.AreEqual(final, l.Final);
                Assert.AreEqual(final, l.PostalNueva);
                Assert.AreEqual(i % 10 == 0 && i < 150 ? i / 10 + 1 : 0, l.CapituloAbierto);
                Assert.IsTrue(l.FinDeTemporada == 0 && l.ExtraAbierta == null);
                Assert.AreEqual(i < 11 ? 0 : i < 13 ? 1 : i == 17 ? 5 : i == 54 ? 11 : i == 99 ? 12 : i >= 100 ? 13 : c.Radio.NombresHallados, c.Radio.NombresHallados, "nombres tras " + hoja.Nivel);
                Assert.AreEqual(i == 150 ? null : Progreso.IdTerror(i + 1), p.ProximoTerror);
            }
            Assert.AreEqual(saldo + 150 * 200, p.Saldo);
            Assert.AreEqual(150, c.Radio.HojasSinLeer(Viaje.Curva32));
            c.Radio.Leida(hojas[6]);
            Assert.IsNull(GanarTerror(p, 7).HojaNueva, "repetir no da otra hoja");
            c = Todo(disco);
            Assert.AreEqual(EstadoMensaje.Oido, c.Radio.Estado(c.Radio.Hojas(Viaje.Curva32)[6]));
            Assert.AreEqual(149, c.Radio.HojasSinLeer(Viaje.Curva32));
            Assert.AreEqual(150, c.Radio.HojasGanadas(Viaje.Curva32));
            Assert.AreEqual(0, c.Radio.HojasGanadas(Viaje.Futuro));
            Assert.AreEqual("N031", c.Progreso.ProximoPendiente, "un viaje no mueve el otro");
            Assert.AreEqual(10, c.Progreso.Superados(Viaje.Curva32, 3));
            Assert.AreEqual(10, c.Progreso.Insignias(Viaje.Curva32, 3));
            // El video de La curva 32 suma lo mismo que su victoria.
            saldo = c.Progreso.Saldo;
            c.AnunciosDePrueba.Cargar();
            Assert.IsTrue(c.Video.Ver("T009"));
            Assert.AreEqual(saldo + 200, c.Progreso.Saldo);
        }

        /// <summary>La historia futurista: gratis, se abre al ganar el nivel 20 y deja un registro en cada nivel.</summary>
        [Test]
        public void Ruta3013SeAbreEnElVeinteYDejaRegistros()
        {
            var disco = new DiscoDePrueba();
            Central c = Todo(disco);
            Progreso p = c.Progreso;
            GanarHasta(p, 19);
            Assert.AreEqual(MotivoCierre.FuturoCerrado, p.PorQueCerrado("F001").Motivo);
            Assert.AreEqual("N020", p.PorQueCerrado("F033").Anterior);
            Llegada abre = Ganar(p, 20);
            Assert.IsTrue(abre.SeAbrioElFuturo && !abre.SeAbrioElTerror && p.FuturoAbierto && !p.TerrorAbierto && p.Abierto("F001") && !p.Abierto("T001"));
            Assert.IsTrue(p.LlegadaPendiente.SeAbrioElFuturo, "y así queda guardado");
            int saldo = p.Saldo;
            for (int i = 1; i <= 100; i++)
            {
                Assert.AreEqual(Progreso.IdFuturo(i), p.ProximoFuturo);
                Llegada l = Ganar(p, Viaje.Futuro, i);
                Assert.AreEqual(Eco.PremioFuturo, l.Premio);
                Assert.AreEqual(Progreso.IdFuturo(i), l.HojaNueva);
                Assert.AreEqual(i == 50 ? "tuerca" : null, l.VehiculoNuevo);
                Assert.AreEqual(i == 100 ? "futuro" : null, l.Final);
                Assert.AreEqual(l.Final, l.PostalNueva);
                Assert.AreEqual(l.Final, p.LlegadaPendiente.Final);
                Assert.AreEqual(i % 10 == 0 && i < 100 ? i / 10 + 1 : 0, l.CapituloAbierto);
                Assert.AreEqual(0, c.Radio.NombresHallados, "los nombres son de la curva");
            }
            Assert.IsNull(p.ProximoFuturo);
            Assert.AreEqual(saldo + 100 * Eco.PremioFuturo, p.Saldo);
            Assert.IsTrue(p.Tiene("tuerca") && p.Superados(Viaje.Futuro) == 100 && p.Superados(Viaje.Curva32) == 0 && p.Superados(Viaje.Historia) == 20);
            Assert.AreEqual(100, c.Radio.HojasSinLeer(Viaje.Futuro));
            Assert.AreEqual(0, c.Radio.HojasSinLeer(Viaje.Curva32));
            c.AnunciosDePrueba.Cargar();
            Assert.IsTrue(c.Video.Ver("F009"));
            Assert.AreEqual(saldo + 101 * Eco.PremioFuturo, p.Saldo);
            // Cada viaje recuerda su sitio.
            p.Seleccionar("F044", 0.4);
            p.Seleccionar("N011", 0.1);
            p = Abrir(disco);
            Assert.IsTrue(p.Perfil.Seleccionado(Viaje.Futuro) == "F044" && p.Perfil.Seleccionado(Viaje.Historia) == "N011" && p.Perfil.PosicionMapa(Viaje.Futuro) == 0.4);
        }

        /// <summary>Abrir el juego no puede costar mil tableros: solo se arman los que se miran.</summary>
        [Test]
        public void AbrirNoArmaLosTableros()
        {
            string texto = Dato("tableros");
            var disco = new DiscoDePrueba();
            GanarHasta(Abrir(disco), 1000);
            var t = System.Diagnostics.Stopwatch.StartNew();
            Central c = Central.Crear("/datos", n => n == "tableros" ? texto : Dato(n), "es", disco: disco);
            Progreso p = c.Progreso;
            Assert.IsNull(p.ProximoPendiente);
            for (int k = 0; k < 1000; k++) Assert.AreEqual(1000, p.Superados(Viaje.Historia));
            double ms = t.Elapsed.TotalMilliseconds;
            t.Restart();
            for (int k = 0; k < 100000; k++) p.Proximo(Viaje.Historia);
            Console.WriteLine("        abrir con mil niveles ganados: " + ms.ToString("0") + " ms; preguntar cien mil veces por el próximo: " + t.Elapsed.TotalMilliseconds.ToString("0") + " ms");
            Assert.Less(ms, 400);
            Assert.Less(t.Elapsed.TotalMilliseconds, 100);
        }

        [Test]
        public void UnaLlegadaCortadaSeRecuperaSinRepetirElPremio()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            Ganar(p, 1);
            Assert.AreEqual("N001", p.LlegadaPendiente.Nivel, "sin reabrir: también se lee de la memoria");
            p = Abrir(d); // la app se cerró en la animación
            Assert.AreEqual("N001", p.LlegadaPendiente.Nivel);
            Assert.AreEqual(140, p.LlegadaPendiente.Premio);
            Assert.IsTrue(p.LlegadaPendiente.Primera);
            Assert.AreEqual(440, p.Saldo);
            p.CerrarLlegada();
            Assert.IsNull(Abrir(d).LlegadaPendiente);
        }

        // ---- Videos ----

        [Test]
        public void ElVideoTardioSeAbonaUnaVezAunqueEstesEnOtroNivel()
        {
            var d = new DiscoDePrueba();
            Central c = Todo(d);
            var abonos = new List<string>();
            c.Video.Abonado += x => abonos.Add(x.Para + "+" + x.Cantidad);
            bool? conPremio = null;
            c.Video.Cerrado += (n, b) => conPremio = b;

            Assert.IsFalse(c.Video.Ver("N001"), "antes de ganar no hay video");
            Llegada l = Ganar(c.Progreso, 1);
            c.AnunciosDePrueba.Proximo = AnunciosSimulados.Final.PremioTardio;
            Assert.IsTrue(c.Video.Ver("N001"));
            Assert.AreEqual(false, conPremio);
            Assert.AreEqual(440, c.Progreso.Saldo);
            Ganar(c.Progreso, 2);
            c.AnunciosDePrueba.EntregarTardios();
            Assert.AreEqual(300 + 280 + 140, c.Progreso.Saldo);
            CollectionAssert.AreEqual(new[] { "N001+140" }, abonos);
            Assert.IsFalse(c.Video.Ofrecer(l));
            Assert.IsFalse(c.Video.Ver("N001"));
            Assert.IsTrue(c.Progreso.VideoElegible("N002"));
        }

        [Test]
        public void ElPremioTardioSobreviveAlCierreDelJuego()
        {
            var d = new DiscoDePrueba();
            var red = new AnunciosSimulados { Proximo = AnunciosSimulados.Final.PremioTardio };
            Progreso p = Abrir(d);
            Ganar(p, 1);
            Assert.IsTrue(new Videos(p, red, () => "anuncio-7").Ver("N001"));
            p = Abrir(d);
            var v = new Videos(p, red);
            int abonos = 0;
            v.Abonado += x => abonos += x.Cantidad;
            red.RepetirPremio("anuncio-7");
            red.RepetirPremio("anuncio-7");
            red.RepetirPremio("desconocido");
            Assert.AreEqual(140, abonos);
            Assert.AreEqual(580, p.Saldo);
        }

        [Test]
        public void CerrarElVideoOSinCargarNoDaNada()
        {
            Central c = Todo(new DiscoDePrueba());
            Llegada l = Ganar(c.Progreso, 1);
            c.AnunciosDePrueba.Proximo = AnunciosSimulados.Final.CierreSinPremio;
            Assert.IsTrue(c.Video.Ver("N001"));
            Assert.AreEqual(440, c.Progreso.Saldo);
            Assert.IsTrue(c.Video.Ofrecer(l), "sin premio se puede volver a intentar");
            c.AnunciosDePrueba.Descargar();
            Assert.IsFalse(c.Video.Ofrecer(l) || c.Video.Ver("N001"));
            c.AnunciosDePrueba.Cargar();
            c.AnunciosDePrueba.Proximo = AnunciosSimulados.Final.NoSeMuestra;
            Assert.IsFalse(c.Video.Ver("N001"));
            c.AnunciosDePrueba.Proximo = AnunciosSimulados.Final.ConPremio;
            Assert.IsTrue(c.Video.Ver("N001"));
            Assert.AreEqual(580, c.Progreso.Saldo);
            Assert.IsFalse(c.Video.Ofrecer(Ganar(c.Progreso, 1)), "en una repetición no se ofrece");
        }

        // ---- Tienda ----

        [Test]
        public void CompraPendienteDuplicadaYSinConfirmar()
        {
            var d = new DiscoDePrueba();
            Central c = Todo(d);
            TiendaSimulada t = c.TiendaDePrueba;
            var pasos = new List<ResultadoTienda>();
            c.Caja.Resultado += (r, _) => pasos.Add(r);
            string paquete = Eco.Paquetes[0].Id;

            t.Proxima = TiendaSimulada.Respuesta.Cancelada;
            c.Caja.Comprar(paquete);
            t.Proxima = TiendaSimulada.Respuesta.SinRed;
            c.Caja.Comprar(paquete);
            t.Proxima = TiendaSimulada.Respuesta.Pendiente;
            c.Caja.Comprar(paquete);
            Assert.AreEqual(300, c.Progreso.Saldo);
            Assert.IsTrue(c.Caja.Procesando(paquete));
            t.ResolverPendientes(true);
            Assert.AreEqual(5800, c.Progreso.Saldo);
            Assert.IsFalse(c.Caja.Procesando(paquete));
            t.RepetirUltima();
            t.RepetirUltima();
            Assert.AreEqual(5800, c.Progreso.Saldo);
            Assert.AreEqual(0, t.SinConfirmar);
            c.Caja.Comprar(paquete);
            t.ResolverPendientes(false);
            Assert.AreEqual(5800, c.Progreso.Saldo);
            Assert.IsFalse(c.Caja.Procesando(paquete));
            t.Proxima = TiendaSimulada.Respuesta.Exito;
            c.Caja.Comprar(paquete);
            c.Caja.Comprar(paquete);
            Assert.AreEqual(300 + 3 * 5500, c.Progreso.Saldo, "dos compras distintas sí suman");
            CollectionAssert.AreEqual(new[]
            {
                ResultadoTienda.Cancelada, ResultadoTienda.Fallida, ResultadoTienda.Procesando, ResultadoTienda.Entregada, ResultadoTienda.Repetida, ResultadoTienda.Repetida,
                ResultadoTienda.Procesando, ResultadoTienda.Anulada, ResultadoTienda.Entregada, ResultadoTienda.Entregada
            }, pasos);
        }

        /// <summary>Fallo 3 de la auditoría: un paquete en «Procesando» se podía volver a comprar y entraban 1.800 en vez de 900.</summary>
        [Test]
        public void LoQueEstaEnTramiteNoSeVuelveACobrar()
        {
            var d = new DiscoDePrueba();
            Central c = Todo(d);
            string paquete = Eco.Paquetes[0].Id, otro = Eco.Paquetes[1].Id;
            c.TiendaDePrueba.Proxima = TiendaSimulada.Respuesta.Pendiente;
            Assert.IsTrue(c.Caja.Comprar(paquete));
            Assert.IsTrue(c.Caja.Procesando(paquete));
            Assert.IsFalse(c.Caja.SePuedeComprar(paquete));
            Assert.IsFalse(c.Caja.Comprar(paquete), "el segundo toque no abre otro cobro");
            Assert.IsTrue(c.Caja.SePuedeComprar(otro), "los demás paquetes siguen a la venta");

            c = Todo(d); // se cierra la app con el pago en trámite
            Assert.IsTrue(c.Caja.Procesando(paquete));
            Assert.IsFalse(c.Caja.Comprar(paquete));
            c.TiendaDePrueba.ResolverPendientes(true);
            Assert.AreEqual(5800, c.Progreso.Saldo, "5.500 una sola vez");
            Assert.IsTrue(c.Caja.SePuedeComprar(paquete));

            // El dúo y cada uno de sus buses: lo que llega en uno no se paga en el otro.
            string chiva = Eco.BuscarVehiculo("chiva").Producto, orbita = Eco.BuscarVehiculo("orbita").Producto;
            c.TiendaDePrueba.Proxima = TiendaSimulada.Respuesta.Pendiente;
            Assert.IsTrue(c.Caja.Comprar(chiva));
            Assert.IsFalse(c.Caja.SePuedeComprar(Eco.Duo.Id));
            Assert.IsTrue(c.Caja.SePuedeComprar(orbita));
            c.TiendaDePrueba.ResolverPendientes(false);
            Assert.IsTrue(c.Caja.Comprar(Eco.Duo.Id));
            Assert.IsFalse(c.Caja.SePuedeComprar(chiva) || c.Caja.SePuedeComprar(orbita));
            c.TiendaDePrueba.ResolverPendientes(true);
            Assert.IsTrue(c.Progreso.Tiene("chiva") && c.Progreso.Tiene("orbita"));
        }

        /// <summary>Tienda que tarda: contesta cuando se le dice.</summary>
        sealed class TiendaLenta : ITienda
        {
            public readonly List<string> pedidos = new List<string>();
            public bool Disponible => true;
            public string Precio(string producto) => "$ 1";
            public void Comprar(string producto) => pedidos.Add(producto);
            public void Restaurar() => RestauracionTerminada?.Invoke(true);
            public void ConfirmarEntrega(string transaccion) { }
            public event Action<AvisoDeTienda> Aviso;
            public event Action<bool> RestauracionTerminada;
            public event Action CambioDisponible;
            public void Contestar(TipoDeAviso t, string id, string producto) => Aviso?.Invoke(new AvisoDeTienda { Tipo = t, Transaccion = id, Producto = producto });
            public void Conectar() => CambioDisponible?.Invoke();
        }

        [Test]
        public void ElDobleToqueMientrasLaTiendaContestaAbreUnaSolaCompra()
        {
            var t = new TiendaLenta();
            Progreso p = Abrir(new DiscoDePrueba());
            var caja = new Caja(p, t);
            string paquete = Eco.Paquetes[0].Id;
            Assert.IsTrue(caja.Comprar(paquete));
            Assert.IsFalse(caja.Comprar(paquete));
            Assert.AreEqual(1, t.pedidos.Count);
            t.Contestar(TipoDeAviso.Cancelada, null, paquete);
            Assert.IsTrue(caja.Comprar(paquete), "al cancelar se puede intentar otra vez");
            t.Contestar(TipoDeAviso.Comprada, "t1", paquete);
            Assert.AreEqual(5800, p.Saldo);
            Assert.IsTrue(caja.SePuedeComprar(paquete));
        }

        /// <summary>Tienda real: un pago en trámite que llega pagado con otro número (Apple lo numera al aprobarlo) o que nunca se paga (efectivo vencido) no bloquea el producto para siempre.</summary>
        [Test]
        public void UnPagoEnTramiteNoBloqueaParaSiempre()
        {
            var t = new TiendaLenta();
            var reloj = new RelojDePrueba();
            var p = new Progreso(Progreso.Archivo(Ruta, new DiscoDePrueba()), Eco, Archivos.Catalogo, reloj, () => "p1");
            var caja = new Caja(p, t);
            string chiva = Eco.BuscarVehiculo("chiva").Producto, paquete = Eco.Paquetes[0].Id;
            caja.Comprar(chiva);
            t.Contestar(TipoDeAviso.Pendiente, "espera.chiva", chiva);
            Assert.IsTrue(caja.Procesando(chiva));
            t.Contestar(TipoDeAviso.Comprada, "2000001", chiva);
            Assert.IsTrue(p.Tiene("chiva"));
            Assert.IsFalse(caja.Procesando(chiva), "llegó pagado con otro número: ya no está en trámite");
            caja.Comprar(paquete);
            t.Contestar(TipoDeAviso.Pendiente, "efectivo1", paquete);
            Assert.IsFalse(caja.SePuedeComprar(paquete), "mientras se paga no se cobra otra vez");
            reloj.ahora = reloj.ahora.AddDays(8);
            Assert.IsTrue(caja.SePuedeComprar(paquete), "el efectivo que nunca se pagó deja de bloquear a los 7 días");
        }

        /// <summary>Fallo 6 de la auditoría: con una sola suscripción se oye todo, también lo que se resuelve tarde o antes de que haya pantalla.</summary>
        [Test]
        public void LasComprasTardiasSiempreAvisan()
        {
            var t = new TiendaLenta();
            var d = new DiscoDePrueba();
            string paquete = Eco.Paquetes[0].Id, chiva = Eco.BuscarVehiculo("chiva").Producto;
            var caja = new Caja(Abrir(d), t);
            var oido = new List<string>();
            caja.Resultado += (r, p) => oido.Add(r + " " + p.Id);
            caja.Comprar(paquete);
            t.Contestar(TipoDeAviso.Pendiente, "t1", paquete);
            t.Contestar(TipoDeAviso.Pendiente, "t1", paquete);
            caja.Comprar(chiva);
            t.Contestar(TipoDeAviso.Pendiente, "t2", chiva);
            t.Contestar(TipoDeAviso.Comprada, "t1", paquete); // horas después
            t.Contestar(TipoDeAviso.Anulada, "t2", chiva);
            t.Contestar(TipoDeAviso.Anulada, "t2", chiva);
            t.Contestar(TipoDeAviso.Reembolsada, "t1", paquete);
            CollectionAssert.AreEqual(new[] { "Procesando " + paquete, "Procesando " + chiva, "Entregada " + paquete, "Anulada " + chiva, "Reembolsada " + paquete }, oido);

            // Otro día la tienda contesta al conectarse, antes de que la interfaz se suscriba.
            t = new TiendaLenta();
            caja = new Caja(Abrir(d), t);
            t.Contestar(TipoDeAviso.Comprada, "t3", chiva);
            t.Contestar(TipoDeAviso.Comprada, "t3", chiva);
            oido.Clear();
            caja.Resultado += (r, p) => oido.Add(r + " " + p.Id);
            CollectionAssert.AreEqual(new[] { "Entregada " + chiva }, oido, "lo pendiente de contar, una vez; las repetidas no");
            caja.Resultado += (r, p) => oido.Add("segunda");
            Assert.AreEqual(1, oido.Count, "no se cuenta de nuevo a quien llega después");
        }

        [Test]
        public void SiNoSeGuardaNoSeConfirmaYLlegaDespues()
        {
            var d = new DiscoDePrueba();
            Central c = Todo(d);
            var pasos = new List<ResultadoTienda>();
            c.Caja.Resultado += (r, _) => pasos.Add(r);
            d.lleno = true;
            c.Caja.Comprar(Eco.Paquetes[2].Id);
            Assert.AreEqual(300, c.Progreso.Saldo);
            Assert.AreEqual(1, c.TiendaDePrueba.SinConfirmar);
            d.lleno = false;
            c.TiendaDePrueba.Reenviar();
            Assert.AreEqual(30300, c.Progreso.Saldo);
            Assert.AreEqual(0, c.TiendaDePrueba.SinConfirmar);
            CollectionAssert.AreEqual(new[] { ResultadoTienda.EntregaAplazada, ResultadoTienda.Entregada }, pasos);
        }

        [Test]
        public void ElReciboFalsoNoEntregaNada()
        {
            Progreso p = Abrir(new DiscoDePrueba());
            var t = new TiendaSimulada(Eco, "s");
            ResultadoTienda? r = null;
            var caja = new Caja(p, t, a => false);
            caja.Resultado += (x, _) => r = x;
            caja.Comprar(Eco.Duo.Id);
            Assert.AreEqual(ResultadoTienda.ReciboNoValido, r);
            Assert.IsFalse(p.Tiene("chiva"));
            Assert.AreEqual(1, t.SinConfirmar);
        }

        [Test]
        public void RestaurarDevuelveVehiculosYNoMonedas()
        {
            var tienda = new TiendaSimulada(Eco, "s");
            Progreso viejo = Abrir(new DiscoDePrueba());
            var caja = new Caja(viejo, tienda);
            caja.Comprar(Eco.Paquetes[1].Id);
            caja.Comprar(Eco.Duo.Id);
            Assert.AreEqual(13300, viejo.Saldo);
            Assert.IsTrue(viejo.Tiene("chiva") && viejo.Tiene("orbita"));
            Assert.IsFalse(caja.DuoVisible || caja.SePuedeComprar(Eco.Duo.Id) || caja.SePuedeComprar(Eco.BuscarVehiculo("chiva").Producto));

            Progreso nuevo = Abrir(new DiscoDePrueba(), "p2"); // teléfono nuevo, misma cuenta de tienda
            var otra = new Caja(nuevo, tienda);
            bool? fin = null;
            otra.RestauracionTerminada += b => fin = b;
            otra.Restaurar();
            otra.Restaurar();
            Assert.AreEqual(true, fin);
            Assert.AreEqual(300, nuevo.Saldo);
            Assert.IsTrue(nuevo.Tiene("chiva") && nuevo.Tiene("orbita"));
            tienda.Disponible = false;
            otra.Restaurar();
            Assert.AreEqual(false, fin);
            Assert.IsNull(otra.Precio(Eco.Duo.Id), "sin conexión no hay precio");
            Assert.IsFalse(otra.SePuedeComprar(Eco.Paquetes[0].Id));
        }

        [Test]
        public void ElReembolsoRetiraSinDejarDeuda()
        {
            Central c = Todo(new DiscoDePrueba());
            Progreso p = c.Progreso;
            string chiva = Eco.BuscarVehiculo("chiva").Producto;
            c.Caja.Comprar(chiva);
            Assert.IsTrue(p.Equipar("chiva"));
            c.TiendaDePrueba.ReembolsarUltima();
            Assert.IsFalse(p.Tiene("chiva"));
            Assert.AreEqual("ruta13", p.Equipado);
            Assert.IsTrue(c.Caja.DuoVisible);
            c.TiendaDePrueba.Restaurar();
            Assert.IsFalse(p.Tiene("chiva"), "lo devuelto no se restaura");

            c.Caja.Comprar(Eco.Paquetes[1].Id);
            Assert.AreEqual(ResultadoCompraMonedas.Comprado, p.Comprar("mirador"));
            Assert.AreEqual(11500, p.Saldo);
            c.TiendaDePrueba.ReembolsarUltima();
            Assert.AreEqual(0, p.Saldo);
            Assert.IsTrue(p.Tiene("mirador"));
        }

        [Test]
        public void ElDuoSeEscondeAlTenerUno()
        {
            Central c = Todo(new DiscoDePrueba());
            Assert.IsTrue(c.Caja.DuoVisible && c.Caja.SePuedeComprar(Eco.Duo.Id));
            c.Caja.Comprar(Eco.BuscarVehiculo("orbita").Producto);
            Assert.IsFalse(c.Caja.DuoVisible || c.Caja.SePuedeComprar(Eco.Duo.Id));
            Assert.IsTrue(c.Caja.SePuedeComprar(Eco.BuscarVehiculo("chiva").Producto));
            Assert.AreEqual("$ 19.900", c.Caja.Precio(Eco.Duo.Id));
        }

        [Test]
        public void GarajeConMonedas()
        {
            Progreso p = Abrir(new DiscoDePrueba());
            Assert.AreEqual(ResultadoCompraMonedas.SinSaldo, p.Comprar("mirador"));
            Assert.AreEqual(ResultadoCompraMonedas.NoSeVendeConMonedas, p.Comprar("chiva"));
            Assert.AreEqual(ResultadoCompraMonedas.NoSeVendeConMonedas, p.Comprar("brisa"));
            Assert.IsFalse(p.Equipar("brisa"));
            GanarHasta(p, 130);
            Assert.IsTrue(p.Equipar("brisa"));
            foreach (string v in new[] { "mirador", "lucero", "niebla" }) Assert.AreEqual(ResultadoCompraMonedas.Comprado, p.Comprar(v));
            Assert.AreEqual(18500 - 8800, p.Saldo);
            Assert.AreEqual(ResultadoCompraMonedas.YaEsTuyo, p.Comprar("niebla"));
        }

        // ---- Guardado ----

        /// <summary>
        /// Corta la luz en cada paso del guardado (y con distintas partes del archivo escritas): al volver a abrir,
        /// la victoria está entera o no está, y el dinero nunca se separa del progreso.
        /// </summary>
        [Test]
        public void ElCorteDeLuzNuncaDejaMediaVictoria()
        {
            int cortes = 0, conservadas = 0;
            foreach (double parte in new[] { 0, 0.1, 0.5, 0.97, 1 })
                for (int paso = 0; ; paso++)
                {
                    var d = new DiscoDePrueba();
                    Progreso p = Abrir(d);
                    Ganar(p, 1);
                    Ganar(p, 2);
                    d.parte = parte;
                    d.corteEn = paso;
                    bool corto = false;
                    try { Ganar(p, 3); }
                    catch (DiscoDePrueba.SinLuz) { corto = true; }
                    d.corteEn = -1;
                    Progreso q = Abrir(d, "nuevo");
                    Assert.AreEqual("p1", q.Perfil.Id, "parte " + parte + " paso " + paso);
                    bool esta = q.Ganado("N003");
                    Assert.AreEqual(300 + 280 + (esta ? 140 : 0), q.Saldo);
                    Assert.AreEqual(esta ? "N003" : "N002", q.LlegadaPendiente.Nivel);
                    if (!corto)
                    {
                        Assert.IsTrue(esta);
                        break;
                    }
                    cortes++;
                    if (esta) conservadas++;
                    Assert.AreEqual(esta ? 0 : 140, Ganar(q, 3).Premio);
                    Assert.AreEqual(720, Abrir(d).Saldo);
                }
            Assert.AreEqual(20, cortes);
            Console.WriteLine("        " + cortes + " cortes; en " + conservadas + " la victoria ya estaba a salvo, en el resto se volvió a la anterior");
        }

        [Test]
        public void UnArchivoDanadoVuelveAlRespaldo()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            Ganar(p, 1);
            Ganar(p, 2);
            string texto = System.Text.Encoding.UTF8.GetString(d.archivos[Ruta]);
            d.archivos[Ruta] = System.Text.Encoding.UTF8.GetBytes(texto.Replace("\"saldo\":580", "\"saldo\":999580"));
            p = Abrir(d);
            Assert.AreEqual(Origen.Respaldo, p.Origen);
            Assert.AreEqual(440, p.Saldo);
            Assert.IsTrue(d.Existe(Ruta) && d.Existe(Ruta + ".roto"));
            Assert.AreEqual(Origen.Principal, Abrir(d).Origen);

            foreach (string r in d.archivos.Keys.ToArray()) d.archivos[r] = new byte[] { 1, 2, 3 };
            p = Abrir(d, "p9");
            Assert.AreEqual(Origen.Perdido, p.Origen);
            Assert.AreEqual("p9", p.Perfil.Id);
            Assert.AreEqual(300, p.Saldo);
        }

        [Test]
        public void ConElDiscoLlenoNadaCambia()
        {
            var d = new DiscoDePrueba();
            Central c = Todo(d);
            Progreso p = c.Progreso;
            int avisos = 0, cambios = 0;
            p.FalloAlGuardar += _ => avisos++;
            p.Cambio += () => cambios++;
            Partida j = c.Jugar("N001");
            string antes = p.Exportar();
            d.lleno = true;
            Assert.AreEqual(ResultadoCobro.NoGuardado, j.Pista(out _));
            Assert.AreEqual(-1, j.Intento.PistaMarcada);
            Assert.AreEqual(antes, p.Exportar());
            Assert.AreEqual(0, cambios);
            ResultadoGiro r = default;
            int toques = 0;
            for (; !r.Gano; toques++) r = j.Girar(j.Intento.Pista().Celda);
            Assert.IsTrue(r.Gano);
            Assert.IsFalse(j.Llegada.Guardada);
            Assert.AreEqual(300, p.Saldo);
            Assert.IsFalse(j.AsegurarLlegada());
            d.lleno = false;
            Assert.IsTrue(j.AsegurarLlegada() && j.AsegurarLlegada());
            Assert.AreEqual(440, p.Saldo);
            Assert.AreEqual(2 + toques, avisos, "la pista, cada toque y el primer intento de asegurar la llegada");
            Assert.AreEqual(1, p.MarcaDe("N001").Victorias);
        }

        [Test]
        public void GuardaDeVerdadEnElTelefono()
        {
            string carpeta = Path.Combine(Path.GetTempPath(), "ruta13_" + Guid.NewGuid().ToString("N"));
            try
            {
                string ruta = Path.Combine(carpeta, "perfil.json");
                Progreso p = new Progreso(Progreso.Archivo(ruta), Eco, Archivos.Catalogo);
                GanarHasta(p, 5);
                Assert.IsTrue(File.Exists(ruta) && File.Exists(ruta + ".respaldo") && !File.Exists(ruta + ".nuevo"));
                File.WriteAllText(ruta, "{");
                p = new Progreso(Progreso.Archivo(ruta), Eco, Archivos.Catalogo);
                Assert.AreEqual(Origen.Respaldo, p.Origen);
                Assert.AreEqual(300 + 4 * 140, p.Saldo);
            }
            finally
            {
                if (Directory.Exists(carpeta)) Directory.Delete(carpeta, true);
            }
        }

        [Test]
        public void GuardarCadaToqueNoFrenaElJuego()
        {
            string carpeta = Path.Combine(Path.GetTempPath(), "ruta13_" + Guid.NewGuid().ToString("N"));
            try
            {
                Central c = Central.Crear(carpeta, Dato);
                GanarHasta(c.Progreso, 1000);
                for (int i = 1; i <= 150; i++) GanarTerror(c.Progreso, i);
                for (int i = 1; i <= 100; i++) Ganar(c.Progreso, Viaje.Futuro, i);
                foreach (Viaje v in Viajes.Todos) foreach (Mensaje m in c.Radio.MensajesDe(v)) c.Radio.Oido(m);
                Partida j = c.Jugar(Largo.Id);
                int celda = j.Nivel.Moviles[0];
                while (j.Intento.GirosRestantes > 0) j.Girar(celda); // calienta
                j.Reiniciar();
                var t = System.Diagnostics.Stopwatch.StartNew();
                for (int i = 0; i < 10; i++) Assert.IsTrue(j.Girar(celda).Aceptado);
                double ms = t.Elapsed.TotalMilliseconds / 10;
                Console.WriteLine("        partida completa: " + new FileInfo(Path.Combine(carpeta, "perfil.json")).Length / 1024 + " KB, " + ms.ToString("0.00") + " ms por toque");
                Assert.Less(ms, 10);
            }
            finally
            {
                if (Directory.Exists(carpeta)) Directory.Delete(carpeta, true);
            }
        }

        // ---- Partida ----

        [Test]
        public void LaPartidaSeRetomaTrasCadaToque()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            Nivel n = Largo;
            var j = new Partida(p, n);
            Assert.IsFalse(j.Retomada);
            int toques = 0;
            while (j.Llegada == null)
            {
                int celda = j.Intento.Pista().Celda;
                Assert.IsTrue(j.Girar(celda).Aceptado);
                toques++;
                if (j.Llegada != null) break;
                if (toques == 3)
                {
                    Assert.AreEqual(ResultadoCobro.Gratis, j.Deshacer(out int c));
                    Assert.AreEqual(celda, c);
                    Assert.AreEqual(ResultadoCobro.Gratis, j.MasGiros());
                    Assert.AreEqual(ResultadoCobro.Gratis, j.MasGiros());
                    Assert.AreEqual(ResultadoCobro.Gratis, j.Pista(out _));
                    Assert.AreEqual(ResultadoCobro.YaActiva, j.Pista(out _));
                }
                string antes = j.Intento.Guardar();
                p = Abrir(d);
                j = new Partida(p, n);
                Assert.IsTrue(j.Retomada);
                Assert.AreEqual(antes, j.Intento.Guardar());
            }
            Assert.AreEqual(n.Minimo, j.Llegada.Giros);
            Assert.AreEqual(n.Limite + 2 - n.Minimo, j.Intento.GirosRestantes);
            Assert.AreEqual(2, p.Guardadas(Ayuda.Pista));
            Assert.IsFalse(p.HayIntento(n.Id));
            Assert.AreEqual(440, p.Saldo);
        }

        /// <summary>Otra pieza que también acerca a la solución, o -1.</summary>
        static int OtraQueAcerca(Nivel n, Intento i, int menos)
        {
            foreach (int c in n.Moviles)
                if (c != menos && Intento.Cargar(n, i.Guardar()).Girar(c).Acerco) return c;
            return -1;
        }

        /// <summary>Fallo 2 de la auditoría: girar otra pieza hacía pagar dos veces la pista de la que estaba marcada.</summary>
        [Test]
        public void LaMismaPistaNoSeCobraDosVeces()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            Nivel n = Archivos.Catalogo.Ids.Where(x => x[0] == 'N').Skip(30).Select(Archivos.Tablero)
                .First(x => new Intento(x).Pista() is var e && e.Disponible && OtraQueAcerca(x, new Intento(x), e.Celda) >= 0);
            var j = new Partida(p, n);
            Assert.AreEqual(ResultadoCobro.Gratis, j.Pista(out EstadoPista e));
            int celda = e.Celda;
            j.Girar(OtraQueAcerca(n, j.Intento, celda));
            Assert.AreEqual(ResultadoCobro.YaActiva, j.Pista(out e));
            Assert.AreEqual(celda, e.Celda);
            Assert.AreEqual(2, p.Guardadas(Ayuda.Pista));
            j = new Partida(Abrir(d), n); // sale al mapa y vuelve
            Assert.AreEqual(celda, j.Intento.PistaMarcada, "con esto se vuelve a pintar");
            Assert.AreEqual(ResultadoCobro.YaActiva, j.Pista(out e));
            j.Deshacer(out _);
            Assert.AreEqual(ResultadoCobro.YaActiva, j.Pista(out e));
            for (int i = e.Veces; i > 1; i--)
            {
                j.Girar(celda);
                Assert.AreEqual(ResultadoCobro.YaActiva, j.Pista(out _));
            }
            j.Girar(celda);
            Assert.AreEqual(-1, j.Intento.PistaMarcada);
            Assert.AreEqual(ResultadoCobro.Gratis, j.Pista(out e), "la siguiente pieza sí es otra pista");
            Assert.AreNotEqual(celda, e.Celda);
            Assert.AreEqual(1, j.Progreso.Guardadas(Ayuda.Pista));
        }

        [Test]
        public void CadaMapaSeAbreDondeEstaba()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            Assert.AreEqual("N001", p.Perfil.Seleccionado(Viaje.Historia));
            Assert.IsNull(p.Perfil.Seleccionado(Viaje.Curva32));
            Assert.AreEqual(0, p.Perfil.PosicionMapa(Viaje.Historia));
            Assert.IsTrue(p.Seleccionar("N060", 123.5));
            Assert.IsFalse(p.Seleccionar("N060", 123.5), "sin cambios no se escribe");
            Assert.IsTrue(p.Seleccionar("N004", 7.25));
            Assert.IsTrue(p.Seleccionar("T008", 3.5));
            Assert.IsFalse(p.Seleccionar("N1001", 1) || p.Seleccionar("T151", 1) || p.Seleccionar("F101", 1) || p.Seleccionar(null, 1));
            p = Abrir(d);
            Assert.AreEqual("N004", p.Perfil.Seleccionado(Viaje.Historia));
            Assert.AreEqual(7.25, p.Perfil.PosicionMapa(Viaje.Historia), 1e-9);
            Assert.AreEqual("T008", p.Perfil.Seleccionado(Viaje.Curva32));
            Assert.AreEqual(3.5, p.Perfil.PosicionMapa(Viaje.Curva32), 1e-9);
        }

        [Test]
        public void LaPistaQueNoCabeNoSeCobra()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            var j = new Partida(p, Largo);
            int celda = j.Intento.Pista().Celda;
            while (j.Intento.Pista().Disponible) Assert.IsTrue(j.Girar(celda).Aceptado); // dar vueltas a la misma gasta sin acercar
            Assert.AreEqual(ResultadoCobro.NoAplica, j.Pista(out EstadoPista e));
            Assert.AreEqual(MotivoPista.NoAlcanzanLosGiros, e.Motivo);
            Assert.IsTrue(e.Faltan > 0);
            Assert.AreEqual(3, j.Gratis(Ayuda.Pista));
            // Sin saldo el intento sigue igual, y volver a empezar no pide monedas.
            while (j.Alcanza(Ayuda.Deshacer)) p.Cobrar(Ayuda.Deshacer, j.Nivel.Id);
            Assert.AreEqual(300 - 5 * 60, p.Saldo);
            string antes = j.Intento.Guardar();
            Assert.AreEqual(ResultadoCobro.SinSaldo, j.Deshacer(out _));
            Assert.AreEqual(antes, j.Intento.Guardar());
            int energia = p.Energia;
            Assert.AreEqual(CobroDeEnergia.Pagada, j.Reiniciar());
            Assert.AreEqual(energia - 5, p.Energia);
            Assert.AreEqual(j.Nivel.Limite, j.Intento.GirosRestantes);
            Assert.AreEqual(0, p.Saldo);
            Assert.AreEqual(ResultadoCobro.NoAplica, j.Deshacer(out _));
        }

        // ---- Ayudas por nivel, morral y peajes ----

        /// <summary>Tres «deshacer» de cada nivel, después los guardados y después monedas.</summary>
        [Test]
        public void CadaNivelTraeSusTresDeshacer()
        {
            foreach (string id in new[] { "N040", "T012" })
            {
                var d = new DiscoDePrueba();
                Progreso p = Abrir(d);
                Nivel n = Archivos.Tablero(id);
                var j = new Partida(p, n);
                int[] gratis = { 6, 5, 4, 3, 2, 1, 0 }, guardadas = { 3, 3, 3, 3, 2, 1, 0 };
                int celda = j.Intento.Pista().Celda;
                for (int i = 0; i <= 6; i++)
                {
                    Assert.AreEqual(gratis[i], j.Gratis(Ayuda.Deshacer), id);
                    Assert.AreEqual(Math.Max(0, 3 - i), j.DelNivel(Ayuda.Deshacer));
                    Assert.AreEqual(guardadas[i], p.Guardadas(Ayuda.Deshacer));
                    Assert.AreEqual(i < 6 ? 0 : 60, j.Precio(Ayuda.Deshacer));
                    Assert.IsTrue(j.Girar(celda).Aceptado);
                    Assert.AreEqual(i < 6 ? ResultadoCobro.Gratis : ResultadoCobro.Pagada, j.Deshacer(out int c));
                    Assert.AreEqual(celda, c);
                    if (i == 1) j.Reiniciar(); // no los recarga
                    if (i == 2) j = new Partida(p = Abrir(d), n); // ni salir y volver
                }
                Assert.AreEqual(240, p.Saldo);
                // Otro nivel trae los suyos, y este los vuelve a traer después de ganarlo.
                Assert.AreEqual(3, p.Gratis(Ayuda.Deshacer, "N041"));
                p.RegistrarVictoria(n, n.Limite);
                Assert.AreEqual(3, new Partida(p, n).Gratis(Ayuda.Deshacer));
                Assert.AreEqual(0, p.Precio(Ayuda.Deshacer, id));
                // Pista y «+1 giro» no tienen nada por nivel.
                Assert.AreEqual(3, p.Gratis(Ayuda.Pista, id));
                Assert.AreEqual(3, p.Gratis(Ayuda.Extra, id));
            }
        }

        [Test]
        public void ElDeshacerQueNoSeGuardaNoSeGasta()
        {
            var d = new DiscoDePrueba();
            var j = new Partida(Abrir(d), Archivos.Tablero("N040"));
            j.Girar(j.Intento.Pista().Celda);
            string antes = j.Intento.Guardar();
            d.lleno = true;
            Assert.AreEqual(ResultadoCobro.NoGuardado, j.Deshacer(out _));
            Assert.AreEqual(3, j.DelNivel(Ayuda.Deshacer));
            Assert.AreEqual(antes, j.Intento.Guardar());
        }

        [Test]
        public void ElMorralSeEntregaUnaVezYSeGastaDespuesDeLoDelNivel()
        {
            var t = new TiendaSimulada(Eco, "s");
            Progreso p = Abrir(new DiscoDePrueba());
            var caja = new Caja(p, t);
            string morral = Eco.Morral.Id;
            int[] Hay() => new[] { p.Guardadas(Ayuda.Pista), p.Guardadas(Ayuda.Deshacer), p.Guardadas(Ayuda.Extra) };
            Assert.IsTrue(caja.Precio(morral) == null && !caja.SePuedeComprar(morral) && !caja.Comprar(morral), "ya no se vende");
            t.Comprar(morral); // pero uno pagado con la 1.0.0 que llega ahora se entrega
            CollectionAssert.AreEqual(new[] { 13, 33, 33 }, Hay());
            t.RepetirUltima();
            t.Restaurar();
            CollectionAssert.AreEqual(new[] { 13, 33, 33 }, Hay(), "ni el aviso repetido ni restaurar lo entregan otra vez");
            Assert.AreEqual(300, p.Saldo);
            t.Comprar(morral);
            CollectionAssert.AreEqual(new[] { 23, 63, 63 }, Hay());
            for (int i = 0; i < 60; i++) p.Cobrar(Ayuda.Deshacer, "N001");
            Assert.AreEqual(63 - 57, p.Guardadas(Ayuda.Deshacer), "tres eran del nivel");
            t.ReembolsarUltima();
            CollectionAssert.AreEqual(new[] { 13, 0, 33 }, Hay(), "se retira lo que quede, sin deuda");

            // Las monedas que vendía la 1.0.0 llegan con lo que valen ahora.
            t.Proxima = TiendaSimulada.Respuesta.Pendiente;
            t.Comprar("com.jamstechnologies.ruta13.monedas900");
            Assert.AreEqual(300, p.Saldo);
            t.ResolverPendientes(true);
            Assert.AreEqual(5800, p.Saldo);
        }

        [Test]
        public void LosPeajesSeRestauranYSeDevuelven()
        {
            var tienda = new TiendaSimulada(Eco, "s");
            Progreso viejo = Abrir(new DiscoDePrueba());
            var caja = new Caja(viejo, tienda);
            Assert.IsFalse(caja.Comprar(Eco.Peaje(3).Id), "el 3 no se vende sin abrir el 2");
            Assert.IsTrue(viejo.AbrirGratis(2) && !caja.Comprar(Eco.Peaje(4).Id) && caja.Comprar(Eco.Peaje(3).Id));
            tienda.Comprar(Eco.Morral.Id);

            Progreso nuevo = Abrir(new DiscoDePrueba(), "p2");
            var otra = new Caja(nuevo, tienda);
            otra.Restaurar();
            Assert.IsTrue(!nuevo.TieneTemporada(2) && nuevo.TieneTemporada(3) && !nuevo.TieneTemporada(4), "la gratis no es una compra: se vuelve a tocar");
            Assert.AreEqual(3, nuevo.Guardadas(Ayuda.Pista), "el morral ya se usó o se perdió con el otro teléfono");

            GanarHasta(viejo, 301);
            tienda.ReembolsarUltima(); // morral
            tienda.ReembolsarUltima(); // temporada 3
            Assert.IsTrue(viejo.TieneTemporada(2) && !viejo.TieneTemporada(3));
            Assert.AreEqual(MotivoCierre.Peaje, viejo.PorQueCerrado("N302").Motivo);
            Assert.AreEqual(MotivoCierre.Peaje, viejo.PorQueCerrado("N301").Motivo);
            Assert.IsTrue(viejo.Ganado("N301") && viejo.Abierto("N300"), "lo ganado no se pierde");
            Assert.IsTrue(caja.SePuedeComprar(Eco.Peaje(3).Id));
        }

        [Test]
        public void LosNombresDeLosProductosSalenEnElIdiomaPuesto()
        {
            Textos.Cargar(Archivos.Recurso("textos.json"));
            Textos.Idioma = "es";
            CollectionAssert.AreEqual(new[] { "5.500 monedas", "13.000 monedas", "30.000 monedas", "5.500 monedas", "13.000 monedas", "30.000 monedas", "Paquete de mejoras", "Paquete de videos", "Chiva Cafetera", "Órbita 13", "Fuego, agua y rayo", "Dúo de carretera", "La saca del correo", "La ruta nueva", "Morral de ayudas" },
                Eco.Productos.Select(p => p.Nombre).ToArray());
        }

        // ---- Energía ----

        /// <summary>Reloj que solo se mueve cuando se le dice.</summary>
        sealed class RelojQuieto : IReloj
        {
            public DateTime ahora = new DateTime(2026, 12, 22, 15, 0, 0, DateTimeKind.Utc);
            public DateTime Ahora => ahora;
            public void Pasan(double minutos) => ahora = ahora.AddMinutes(minutos);
        }

        static Progreso Abrir(IDisco d, IReloj r) => new Progreso(Progreso.Archivo(Ruta, d), Eco, Archivos.Catalogo, r, () => "p1");

        /// <summary>Gasta giros en la misma ficha hasta quedarse sin ninguno.</summary>
        static void Perder(Partida j)
        {
            int celda = j.Intento.Pista().Celda;
            while (j.Intento.GirosRestantes > 0) Assert.IsTrue(j.Girar(celda).Aceptado);
            Assert.IsTrue(j.Intento.Agotado);
        }

        static void Resolver(Partida j)
        {
            while (j.Llegada == null) Assert.IsTrue(j.Girar(j.Intento.Pista().Celda).Aceptado);
        }

        /// <summary>Entrar cuesta 5, salir y volver nada, perder y repetir otros 5, y llegar devuelve 5.</summary>
        [Test]
        public void CadaJuegoGastaCincoYLlegarLosDevuelve()
        {
            var d = new DiscoDePrueba();
            var r = new RelojQuieto();
            Progreso p = Abrir(d, r);
            Assert.AreEqual((30, 30), (p.Energia, p.TopeDeEnergia));
            var j = new Partida(p, Largo);
            Assert.AreEqual((CobroDeEnergia.Pagada, 25), (j.Entrada, p.Energia));
            p = Abrir(d, r); // cierra el juego sin tocar nada
            Assert.AreEqual(25, p.Energia);
            Assert.IsTrue(p.HayIntento(Largo.Id), "ya está pagado");
            j = new Partida(p, Largo);
            Assert.AreEqual((CobroDeEnergia.Gratis, 25), (j.Entrada, p.Energia));
            Assert.AreEqual((0, CobroDeEnergia.Gratis), (j.EnergiaDeReiniciar, j.Reiniciar()), "sin mover nada no hay nada que repetir");
            Assert.AreEqual(25, p.Energia);
            Perder(j);
            Assert.AreEqual((5, CobroDeEnergia.Pagada, 20), (j.EnergiaDeReiniciar, j.Reiniciar(), p.Energia));
            Assert.AreEqual(Largo.Limite, j.Intento.GirosRestantes);
            j.Girar(j.Intento.Pista().Celda);
            Assert.AreEqual(CobroDeEnergia.Pagada, j.Reiniciar(), "por gusto también cuesta");
            Assert.AreEqual(15, p.Energia);
            Resolver(j);
            Assert.AreEqual((5, 20), (j.Llegada.Energia, p.Energia));
            Assert.AreEqual(20, Abrir(d, r).Energia);
            Assert.AreEqual(5, Abrir(d, r).LlegadaPendiente.Energia);
        }

        [Test]
        public void SinEnergiaNoSeJuegaYLoEmpezadoSigue()
        {
            var r = new RelojQuieto();
            Progreso p = Abrir(new DiscoDePrueba(), r);
            Nivel uno = Archivos.Tablero("N040"), otro = Archivos.Tablero("N041");
            var j = new Partida(p, uno);
            for (int i = 0; i < 5; i++) { Perder(j); Assert.AreEqual(CobroDeEnergia.Pagada, j.Reiniciar()); }
            Assert.AreEqual(0, p.Energia);
            Assert.IsTrue(!p.AlcanzaLaEnergia && !p.SePuedeEntrar(otro.Id) && p.SePuedeEntrar(uno.Id));
            Perder(j);
            string antes = j.Intento.Guardar();
            Assert.AreEqual(CobroDeEnergia.SinEnergia, j.Reiniciar());
            Assert.AreEqual(antes, j.Intento.Guardar(), "todo sigue como estaba: se puede deshacer o sumar un giro");
            Assert.AreEqual(ResultadoCobro.Gratis, j.Deshacer(out _));
            var k = new Partida(p, otro);
            Assert.IsTrue(k.Entrada == CobroDeEnergia.SinEnergia && !k.Vigente);
            Assert.AreEqual(TipoGiro.Invalida, k.Girar(otro.Moviles[0]).Tipo, "no se juega gratis por entrar sin energía");
            Assert.IsFalse(p.HayIntento(otro.Id));
            r.Pasan(14.9);
            Assert.IsFalse(p.AlcanzaLaEnergia);
            r.Pasan(0.2);
            Assert.AreEqual(CobroDeEnergia.Pagada, new Partida(p, otro).Entrada);
            Assert.AreEqual(0, p.Energia);
        }

        /// <summary>300 monedas por 15 de energía, las veces que se quiera; sin saldo o sin poder guardar no cambia nada.</summary>
        [Test]
        public void LaEnergiaSeCompraConMonedas()
        {
            var d = new DiscoDePrueba();
            var r = new RelojQuieto();
            Progreso p = Abrir(d, r);
            Assert.AreEqual((300, 30), (p.Saldo, p.Energia));
            new Partida(p, Archivos.Tablero("N040"));
            r.Pasan(4); // 25 + 1 que se cargó sola, y un minuto que ya iba
            Assert.AreEqual(ResultadoCompraMonedas.Comprado, p.ComprarEnergia());
            Assert.AreEqual((0, 41), (p.Saldo, p.Energia), "puede pasar el tope");
            Assert.AreEqual(ResultadoCompraMonedas.SinSaldo, p.ComprarEnergia());
            Assert.AreEqual((0, 41), (p.Saldo, p.Energia));
            p = Abrir(d, r);
            Assert.AreEqual((0, 41), (p.Saldo, p.Energia), "queda guardado");
            Assert.AreEqual(1000, p.CobrarRegalo());
            for (int i = 1; i <= 3; i++) Assert.AreEqual(ResultadoCompraMonedas.Comprado, p.ComprarEnergia());
            Assert.AreEqual((100, 86, ResultadoCompraMonedas.SinSaldo), (p.Saldo, p.Energia, p.ComprarEnergia()));
            Assert.AreEqual(3, p.VideosQueQuedan(Videos.Energia), "no gasta los videos del día");
        }

        /// <summary>+1 cada 3 minutos hasta el tope; los videos y las llegadas pueden pasarlo; el reloj hacia atrás no la rompe.</summary>
        [Test]
        public void LaEnergiaSeCargaSola()
        {
            var d = new DiscoDePrueba();
            var r = new RelojQuieto();
            Progreso p = Abrir(d, r);
            new Partida(p, Archivos.Tablero("N040"));
            new Partida(p, Archivos.Tablero("N041"));
            Assert.AreEqual(20, p.Energia);
            r.Pasan(2);
            Assert.AreEqual((20, 1d), (p.Energia, p.ProximoPunto.TotalMinutes));
            r.Pasan(2);
            Assert.AreEqual((21, 2d), (p.Energia, p.ProximoPunto.TotalMinutes));
            new Partida(p, Archivos.Tablero("N042")); // gastar no pierde el minuto que ya iba
            Assert.AreEqual((16, 2d), (p.Energia, p.ProximoPunto.TotalMinutes));
            p = Abrir(d, r);
            r.Pasan(2);
            Assert.AreEqual(17, p.Energia);
            r.Pasan(60 * 24);
            Assert.AreEqual((30, 0d), (p.Energia, p.ProximoPunto.TotalMinutes));
            new Partida(p, Archivos.Tablero("N043"));
            Assert.AreEqual((25, 3d), (p.Energia, p.ProximoPunto.TotalMinutes), "lleno no acumula tiempo");

            r.Pasan(-60 * 24 * 3); // alguien adelantó el reloj y lo devolvió
            Assert.AreEqual(25, p.Energia);
            p.PonerEnHora();
            r.Pasan(6);
            Assert.AreEqual(27, p.Energia, "vuelve a contar desde ahora");

            r.Pasan(60);
            for (int i = 1; i <= 3; i++) Ganar(p, i);
            Assert.AreEqual(45, p.Energia);
            r.Pasan(600);
            Assert.AreEqual(45, p.Energia, "por encima del tope no sube sola, pero tampoco se pierde");
        }

        /// <summary>Lo que viene de la 1.0.0: tanque lleno, los «+3 giros» guardados valen lo mismo y nada más cambia.</summary>
        [Test]
        public void UnPerfilDeLaVersionPublicadaRecibeEnergia()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d, new RelojQuieto());
            GanarHasta(p, 5);
            Dictionary<string, object> o = Json.LeerObjeto(p.Exportar());
            foreach (string k in new[] { "energia", "energia_desde", "paquetes", "videos_dia", "videos_hoy", "videos_vistos", "pistas_usadas", "repetidos" }) Assert.IsTrue(o.Remove(k), k);
            o["ayudas"] = new[] { 2, 0, 4 };
            var viejo = new DiscoDePrueba();
            new ArchivoAtomico(Ruta, 2, viejo).Guardar(o);
            for (int vez = 0; vez < 3; vez++)
            {
                p = Abrir(viejo, new RelojQuieto());
                Assert.AreEqual((30, 2, 0, 12), (p.Energia, p.Guardadas(Ayuda.Pista), p.Guardadas(Ayuda.Deshacer), p.Guardadas(Ayuda.Extra)), "vez " + vez);
                Assert.AreEqual((1000, "N006"), (p.Saldo, p.ProximoPendiente));
            }
            // Y si el viaje viejo está en la cuenta, al adoptarlo pasa lo mismo.
            var nube = new CuentaSimulada { Nube = Json.Escribir(o) };
            p = Abrir(new DiscoDePrueba(), new RelojQuieto());
            var v = new Vinculacion(p, nube);
            v.Vincular(Proveedor.Google, _ => { }); // recién instalado: no hay nada que preguntar
            Assert.AreEqual((30, 12, 1000), (p.Energia, p.Guardadas(Ayuda.Extra), p.Saldo));
        }

        // ---- Paquetes ----

        [Test]
        public void ElPaqueteDeMejoras()
        {
            var d = new DiscoDePrueba();
            var r = new RelojQuieto();
            Progreso p = Abrir(d, r);
            var t = new TiendaSimulada(Eco, "s");
            var caja = new Caja(p, t);
            Nivel n = Largo;
            var j = new Partida(p, n);
            for (int i = 0; i < 3; i++) p.Cobrar(Ayuda.Pista, n.Id); // sin guardadas
            Assert.AreEqual((25, 100), (p.Energia, j.Precio(Ayuda.Pista)));
            Assert.IsTrue(caja.Comprar(Eco.Mejoras.Id));
            Assert.AreEqual((50, 50, 15300), (p.Energia, p.TopeDeEnergia, p.Saldo));
            Assert.IsTrue(caja.EsMio(Eco.Mejoras) && !caja.SePuedeComprar(Eco.Mejoras.Id), "una sola vez");

            j = new Partida(p, n); // el nivel que estaba a medias ya tiene sus dos giros de más
            Assert.AreEqual(n.Limite + 2, j.Intento.GirosRestantes);
            for (int vez = 0; vez < 3; vez++)
            {
                Assert.AreEqual((2, 0), (j.DelNivel(Ayuda.Pista), j.Precio(Ayuda.Pista)));
                Assert.AreEqual(5, j.DelNivel(Ayuda.Deshacer));
                for (int k = 0; k < 2; k++)
                {
                    Assert.AreEqual(ResultadoCobro.Gratis, j.Pista(out EstadoPista e));
                    for (int g = 0; g < e.Veces; g++) j.Girar(e.Celda);
                }
                Assert.AreEqual((0, 100), (j.DelNivel(Ayuda.Pista), j.Precio(Ayuda.Pista)), "la tercera ya se paga");
                int energia = p.Energia;
                Perder(j);
                Assert.AreEqual((0, CobroDeEnergia.Gratis), (j.EnergiaDeReiniciar, j.Reiniciar()));
                j.Girar(j.Intento.Pista().Celda);
                Assert.AreEqual(1, p.RepetirGratis(n.Id));
                Assert.AreEqual(CobroDeEnergia.Gratis, j.Reiniciar());
                Assert.AreEqual(energia, p.Energia);
                j.Girar(j.Intento.Pista().Celda);
                Assert.AreEqual((5, CobroDeEnergia.Pagada, energia - 5), (j.EnergiaDeReiniciar, j.Reiniciar(), p.Energia), "la tercera gasta energía");
                Assert.AreEqual((n.Limite + 2, 0), (j.Intento.GirosRestantes, j.DelNivel(Ayuda.Pista)), "repetir no devuelve las pistas");
                Resolver(j);
                Assert.AreEqual((2, 2), (p.RepetirGratis(n.Id), p.DelNivel(Ayuda.Pista, n.Id)), "al llegar vuelven");
                p = Abrir(d, r);
                caja = new Caja(p, t);
                j = new Partida(p, n);
            }
            while (p.Energia < 50) r.Pasan(3);
            r.Pasan(300);
            Assert.AreEqual(50, p.Energia);

            // Teléfono nuevo: vuelven las ventajas, no las monedas.
            Progreso nuevo = Abrir(new DiscoDePrueba(), "p2");
            var otra = new Caja(nuevo, t);
            otra.Restaurar();
            otra.Restaurar();
            Assert.IsTrue(nuevo.TienePaquete(Producto.Mejoras));
            Assert.AreEqual((300, 50, 2), (nuevo.Saldo, nuevo.TopeDeEnergia, nuevo.BonoDeGiros));

            int saldo = p.Saldo;
            t.ReembolsarUltima();
            Assert.IsFalse(p.TienePaquete(Producto.Mejoras));
            Assert.AreEqual((30, 0, 0, saldo - 15000), (p.TopeDeEnergia, p.BonoDeGiros, p.RepetirGratis("N050"), p.Saldo));
            Assert.AreEqual(3, p.DelNivel(Ayuda.Deshacer, "N050"));
        }

        [Test]
        public void LosDosPaquetesSumanSusGiros()
        {
            var t = new TiendaSimulada(Eco, "s");
            Progreso p = Abrir(new DiscoDePrueba());
            var caja = new Caja(p, t);
            Assert.AreEqual(25, new Partida(p, Archivos.Catalogo.Ids.Select(Archivos.Tablero).First(x => x.Limite == 25)).Intento.GirosRestantes);
            caja.Comprar(Eco.VideosLibres.Id);
            Assert.AreEqual(2, p.BonoDeGiros);
            Assert.AreEqual(27, new Partida(p, Archivos.Catalogo.Ids.Select(Archivos.Tablero).First(x => x.Limite == 25)).Intento.GirosRestantes);
            caja.Comprar(Eco.Mejoras.Id);
            Assert.AreEqual(4, p.BonoDeGiros);
            Nivel n = Archivos.Tablero("N090");
            Assert.AreEqual(n.Limite + 4, new Partida(p, n).Intento.GirosRestantes);
        }

        [Test]
        public void LosTresBusesConEfectosVanJuntos()
        {
            Central c = Todo(new DiscoDePrueba());
            Assert.AreEqual(Eco.Elementos.Id, Eco.BuscarVehiculo("candela").Producto);
            Assert.AreEqual("$ 19.900", c.Caja.Precio(Eco.Elementos.Id));
            Assert.AreEqual(ResultadoCompraMonedas.NoSeVendeConMonedas, c.Progreso.Comprar("candela"));
            Assert.IsTrue(c.Caja.Comprar(Eco.Elementos.Id));
            foreach (string v in new[] { "candela", "aguacero", "centella" }) Assert.IsTrue(c.Progreso.Tiene(v) && c.Progreso.Equipar(v), v);
            Assert.IsTrue(c.Caja.DuoVisible && !c.Caja.SePuedeComprar(Eco.Elementos.Id));
        }

        /// <summary>Con el paquete de videos los premios se dan sin reproductor y sin red, con los mismos topes.</summary>
        [Test]
        public void ElPaqueteDeVideosDaLosPremiosSinVerNada()
        {
            Central c = Todo(new DiscoDePrueba());
            Progreso p = c.Progreso;
            c.AnunciosDePrueba.HayRed = false;
            c.AnunciosDePrueba.Descargar();
            Assert.IsFalse(c.Video.SePuede(Videos.Monedas));
            c.Caja.Comprar(Eco.VideosLibres.Id);
            Assert.IsTrue(c.Video.Libres && c.Video.SePuede(Videos.Monedas));
            int cierres = 0;
            c.Video.Cerrado += (_, bien) => { if (bien) cierres++; };
            for (int i = 0; i < 5; i++) { c.Video.Ver(Videos.Monedas); c.Video.Ver(Videos.Energia); }
            Assert.AreEqual((300 + 3 * 300, 30 + 3 * 15, 6), (p.Saldo, p.Energia, cierres));
            Llegada l = Ganar(p, 1);
            Assert.IsTrue(c.Video.Ofrecer(l) && c.Video.Ver("N001") && !c.Video.Ver("N001"));
            Assert.AreEqual(1200 + 280, p.Saldo);
        }

        // ---- Videos del día, bus gratis y regalo ----

        [Test]
        public void TresVideosDeEnergiaYTresDeMonedasAlDia()
        {
            var r = new RelojQuieto();
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d, r);
            var red = new AnunciosSimulados();
            var v = new Videos(p, red);
            void Ver(string que, bool bien = true) { red.Cargar(); Assert.AreEqual(bien, v.Ver(que), que); }
            red.Proximo = AnunciosSimulados.Final.CierreSinPremio;
            Ver(Videos.Energia);
            Assert.AreEqual(3, p.VideosQueQuedan(Videos.Energia), "cerrado antes de tiempo no gasta ninguno");
            red.Proximo = AnunciosSimulados.Final.ConPremio;
            for (int i = 1; i <= 3; i++)
            {
                Ver(Videos.Energia);
                Assert.AreEqual((30 + 15 * i, 3 - i), (p.Energia, p.VideosQueQuedan(Videos.Energia)));
            }
            Ver(Videos.Energia, false);
            Assert.AreEqual(3, p.VideosQueQuedan(Videos.Monedas), "cada uno lleva su cuenta");
            Ver(Videos.Monedas);
            Assert.AreEqual(600, p.Saldo);
            p = Abrir(d, r);
            Assert.AreEqual((0, 2), (p.VideosQueQuedan(Videos.Energia), p.VideosQueQuedan(Videos.Monedas)));
            r.Pasan(60 * 24);
            Assert.AreEqual((3, 3), (p.VideosQueQuedan(Videos.Energia), p.VideosQueQuedan(Videos.Monedas)), "al día siguiente vuelven");
        }

        /// <summary>Cada 25 videos, el bus de monedas más barato que falte; cuando ya están todos, monedas.</summary>
        [Test]
        public void CadaVeinticincoVideosUnBus()
        {
            var r = new RelojQuieto();
            Progreso p = Abrir(new DiscoDePrueba(), r);
            var red = new AnunciosSimulados();
            var v = new Videos(p, red);
            var buses = new List<string>();
            int extra = 0;
            v.Abonado += x => { if (x.Bus != null) buses.Add(x.Bus); extra += x.MonedasDeMas; };
            for (int i = 1; i <= 25 * 11; i++)
            {
                if (p.VideosQueQuedan(Videos.Monedas) == 0) r.Pasan(60 * 24);
                red.Cargar();
                Assert.IsTrue(v.Ver(Videos.Monedas));
                Assert.AreEqual(i % 25, p.VideosParaElBus);
                Assert.AreEqual(Math.Min(10, i / 25), buses.Count);
            }
            CollectionAssert.AreEqual(new[] { "mirador", "lucero", "manigua", "niebla", "paletero", "carnaval", "trasnocho", "greca", "batiscafo", "rugido" }, buses);
            Assert.AreEqual(2000, extra);
            Assert.AreEqual(300 + 275 * 300 + 2000, p.Saldo);
        }

        [Test]
        public void ElRegaloSeDaUnaVez()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            Assert.IsTrue(p.RegaloPendiente);
            Assert.AreEqual(1000, p.CobrarRegalo());
            Assert.AreEqual(0, p.CobrarRegalo());
            p = Abrir(d);
            Assert.IsFalse(p.RegaloPendiente);
            Assert.AreEqual((0, 1300), (p.CobrarRegalo(), p.Saldo));
        }

        // ---- Partidas de la 0.1 ----

        /// <summary>Un perfil escrito por la versión 0.1.0 (formato 1), con los tableros de entonces.</summary>
        static DiscoDePrueba DeLaPrimeraVersion(string datos)
        {
            var d = new DiscoDePrueba();
            new ArchivoAtomico(Ruta, 1, d).Guardar(Json.LeerObjeto(datos));
            return d;
        }

        /// <summary>Una partida de la 0.2 pasa a esta versión tal cual: lo ganado, las marcas, el nombre, el bus y lo que ya se oyó.</summary>
        static void ComprobarIgual(DiscoDePrueba d, Dictionary<string, object> o)
        {
            for (int vez = 0; vez < 2; vez++)
            {
                Central c = Todo(d);
                Progreso p = c.Progreso;
                Dictionary<string, object> marcas = Json.Objeto(o, "marcas");
                Assert.AreEqual(Json.Texto(o, "id"), p.Perfil.Id);
                Assert.AreEqual(Json.Entero(o, "saldo"), p.Saldo);
                Assert.AreEqual(Json.Texto(o, "nombre", null), p.Perfil.Nombre);
                Assert.AreEqual(o.ContainsKey("cambios_nombre") && Json.Entero(o, "cambios_nombre") > 0 ? 1000 : 0, p.CosteDelNombre, "el primer cambio sigue siendo gratis, y solo el primero");
                Assert.AreEqual(Json.Texto(o, "equipado"), p.Equipado);
                foreach (string v in Json.Lista(o, "vehiculos")) Assert.IsTrue(p.Tiene(v), v);
                foreach (KeyValuePair<string, object> x in marcas)
                {
                    Assert.IsTrue(p.Ganado(x.Key), x.Key);
                    var marca = (List<object>)x.Value; // sin firma: es de un tablero que ya no existe (la 0.1)
                    Assert.AreEqual(marca[2] == null ? 0 : Json.AEntero(marca[0]), p.MarcaDe(x.Key).Giros, x.Key);
                }
                Assert.AreEqual(marcas.Keys.Count(k => k[0] == 'N'), p.Superados(Viaje.Historia));
                foreach (KeyValuePair<string, object> x in Json.Objeto(o, "mensajes"))
                    if (c.Radio.Buscar(x.Key) is Mensaje m) Assert.AreEqual((EstadoMensaje)Json.AEntero(x.Value), c.Radio.Estado(m), x.Key);
                Assert.AreEqual(p.Ganado("N020"), p.FuturoAbierto, "Ruta 3013 se abre sola a quien ya pasó por ahí");
                Assert.IsFalse(c.Ranking.ConCuenta || c.Ranking.Listo, "el nombre se queda, pero falta la cuenta");
                Assert.IsTrue(p.Seleccionar("N005", 4 + vez)); // obliga a guardar en el formato nuevo
            }
        }

        static void ComprobarMigrado(DiscoDePrueba d, int ganados, int saldo, string[] vehiculos, string equipado, int oidos)
        {
            Progreso p = Abrir(d, "otro");
            Assert.AreNotEqual("otro", p.Perfil.Id, "es el mismo perfil, no uno nuevo");
            for (int vez = 0; vez < 2; vez++, p = Abrir(d, "otro")) // al abrir y después de guardado en el formato nuevo
            {
                Assert.AreEqual(Origen.Principal, p.Origen);
                Assert.AreEqual(saldo, p.Saldo);
                Assert.AreEqual(ganados, p.Superados(Viaje.Historia));
                Assert.AreEqual(Progreso.IdHistoria(ganados + 1), p.ProximoPendiente);
                foreach (string v in vehiculos) Assert.IsTrue(p.Tiene(v), v);
                Assert.AreEqual(equipado, p.Equipado);
                Radio radio = Todo(d).Radio;
                Assert.AreEqual(oidos, radio.MensajesDe(Viaje.Historia).Count(m => radio.Estado(m) == EstadoMensaje.Oido), "mensajes oídos");
                for (int c = 1; c <= 10; c++) Assert.AreEqual(0, p.Insignias(Viaje.Historia, c), "las marcas eran de otros tableros");
                for (int i = 1; i <= ganados; i++)
                {
                    string id = Progreso.IdHistoria(i);
                    Assert.IsTrue(p.Abierto(id) && p.Ganado(id));
                    Assert.AreEqual(0, p.MarcaDe(id).Giros, id);
                    Assert.IsTrue(p.MarcaDe(id).Victorias >= 1);
                    Assert.IsFalse(p.HayIntento(id));
                }
            }
            // Volver a ganar uno viejo estrena marca e insignia, y no paga otra vez.
            Nivel n = p.BuscarNivel("N010");
            var j = new Partida(p, n);
            Assert.IsFalse(j.Retomada);
            Llegada l = p.RegistrarVictoria(n, n.Minimo + 1);
            Assert.IsTrue(!l.Primera && l.Premio == 0 && !l.MejoroMarca && l.MejorMarca == n.Minimo + 1);
            l = p.RegistrarVictoria(n, n.Minimo);
            Assert.IsTrue(l.InsigniaNueva && l.MejoroMarca && p.Insignia("N010"));
            Assert.AreEqual(saldo, p.Saldo);
            Assert.AreEqual(140, Ganar(p, ganados + 1).Premio);
        }

        [Test]
        public void UnPerfilDeLaPrimeraVersionLoConservaTodo()
        {
            string marcas = string.Join(",", Enumerable.Range(1, 28).Select(i => "\"" + Progreso.IdHistoria(i) + "\":[" + (i == 10 ? 1 : 2) + ",1]"));
            string premios = string.Join(",", Enumerable.Range(1, 28).Select(i => "\"abc|" + Progreso.IdHistoria(i) + "|victoria\""));
            ComprobarMigrado(DeLaPrimeraVersion("{\"id\":\"abc\",\"creado\":\"2026-12-20T03:39:51.607Z\",\"cambiado\":\"2026-12-20T05:40:45.076Z\",\"copia\":null,\"camino\":null,\"saldo\":4220,\"ayudas\":[0,0,0]," +
                "\"equipado\":\"brisa\",\"seleccionado\":\"N029\",\"mapa\":42.5,\"marcas\":{" + marcas + "},\"premios\":[\"abc|inicio|kit\"," + premios + "],\"postales\":[],\"vehiculos\":[\"ruta13\",\"brisa\"]," +
                "\"mensajes\":{\"llamada\":2,\"c01\":2,\"n004\":3},\"transacciones\":[],\"videos\":{},\"intentos\":[[\"N027\",\"{\\\"formato\\\":1,\\\"nivel\\\":\\\"N027\\\",\\\"tablero\\\":\\\"21480bbd7a11e30c\\\",\\\"giros\\\":[21,21,21],\\\"extra\\\":3,\\\"toques\\\":3,\\\"errores\\\":0,\\\"pistas\\\":1,\\\"deshechos\\\":0,\\\"marca\\\":-1,\\\"suma\\\":\\\"e7f79250c31375e7\\\"}\"]],\"llegada\":null}"),
                28, 4220, new[] { "ruta13", "brisa" }, "brisa", 2);
        }

        /// <summary>La partida de verdad de quien probó la 0.1.0, si está en este Mac. Solo se lee: se trabaja con una copia en memoria.</summary>
        [Test]
        public void LaPartidaRealSeConserva()
        {
            string carpeta = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "UnityBuilds/ruta13-partida-usuario");
            string[] copias = Directory.Exists(carpeta) ? Directory.GetFiles(carpeta, "perfil.json", SearchOption.AllDirectories) : new string[0];
            foreach (string f in copias)
            {
                var d = new DiscoDePrueba();
                d.archivos[Ruta] = File.ReadAllBytes(f);
                Dictionary<string, object> o = Json.Objeto(Json.LeerObjeto(File.ReadAllText(f)), "datos");
                if (o.ContainsKey("temporadas")) { ComprobarIgual(d, o); continue; } // de la 0.2 en adelante: los mismos tableros
                ComprobarMigrado(d, Json.Objeto(o, "marcas").Keys.Count(k => k[0] == 'N'), Json.Entero(o, "saldo"), Json.Lista(o, "vehiculos").Cast<string>().ToArray(),
                    Json.Texto(o, "equipado"), Json.Objeto(o, "mensajes").Count(x => x.Key[0] != 't' && x.Key[0] != 'f' && Json.AEntero(x.Value) == (int)EstadoMensaje.Oido));
            }
            Console.WriteLine("        " + copias.Length + " partida(s) real(es) conservada(s)");
        }

        /// <summary>Si un tablero cambia en una versión futura, su marca y su intento se van; lo ganado se queda.</summary>
        [Test]
        public void CambiarUnTableroSoloQuitaSuMarca()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            GanarHasta(p, 5);
            new Partida(p, Archivos.Tablero("N006")).Girar(new Intento(Archivos.Tablero("N006")).Pista().Celda);
            Assert.IsTrue(p.HayIntento("N006") && p.Insignia("N003"));
            string[] lineas = Dato("tableros").Split('\n');
            string De(string id) => lineas.First(l => l.StartsWith(id, StringComparison.Ordinal));
            string otros = string.Join("\n", lineas.Select(l => l.StartsWith("N003", StringComparison.Ordinal) ? De("N090").Replace("N090", "N003") : l.StartsWith("N006", StringComparison.Ordinal) ? De("N091").Replace("N091", "N006") : l));
            p = new Progreso(Progreso.Archivo(Ruta, d), Eco, Catalogo.Leer(otros));
            Assert.IsTrue(p.Ganado("N003") && !p.Insignia("N003") && p.Insignia("N004"));
            Assert.AreEqual(0, p.MarcaDe("N003").Giros);
            Assert.IsFalse(p.HayIntento("N006"));
            Assert.IsFalse(new Partida(p, p.BuscarNivel("N006")).Retomada);
            Assert.AreEqual("N006", p.ProximoPendiente);
        }

        [Test]
        public void SeGuardanLasUltimasOchoPartidas()
        {
            Progreso p = Abrir(new DiscoDePrueba());
            for (int i = 5; i <= 16; i++)
            {
                Ganar(p, 1); // cada llegada devuelve la energía de un nivel
                var j = new Partida(p, Archivos.Tablero(Progreso.IdHistoria(i)));
                j.Girar(j.Nivel.Moviles[0]);
            }
            Assert.IsFalse(p.HayIntento("N008"));
            Assert.IsTrue(p.HayIntento("N009") && p.HayIntento("N016"));
        }

        // ---- Cuenta ----

        [Test]
        public void VincularNoSumaNiDuplicaElKit()
        {
            var nube = new CuentaSimulada();
            Progreso a = Abrir(new DiscoDePrueba(), "a");
            GanarHasta(a, 20);
            PasoDeVinculo paso = default;
            var va = new Vinculacion(a, nube);
            va.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual(PasoDeVinculo.Subida, paso);
            Ganar(a, 21);
            va.HayConflicto += () => Assert.Fail("al abrir otro día, la copia propia no es un conflicto");
            Assert.IsTrue(va.Reconciliar());
            Assert.AreEqual(21, Superados(nube));

            Progreso b = Abrir(new DiscoDePrueba(), "b");
            GanarHasta(b, 2);
            var vb = new Vinculacion(b, nube.OtroTelefono());
            string copia = nube.Nube;
            vb.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual(PasoDeVinculo.HayQueCambiar, paso);
            Assert.AreEqual(2, vb.Local.Superados);
            Assert.AreEqual("N022", vb.Remota.Nivel);
            Assert.AreEqual(300 + 21 * 140, vb.Remota.Saldo);
            Assert.IsFalse(vb.Reconciliar());
            Assert.AreEqual(copia, nube.Nube, "sin elegir no se toca la nube");
            Assert.AreEqual(580, b.Saldo, "sin elegir no se toca el teléfono");
            bool bien = true;
            vb.Elegir(true, x => bien = x);
            Assert.IsFalse(bien, "un invitado no puede pisar el viaje de la cuenta con el suyo");
            Assert.AreEqual(copia, nube.Nube);
            Cambiar(vb);
            Assert.AreEqual(300 + 21 * 140, b.Saldo);
            Assert.AreEqual("a", b.Perfil.Id);
            Assert.AreEqual(3, b.Guardadas(Ayuda.Pista));
            Assert.AreEqual(0, Ganar(b, 5).Premio, "los premios viajan con la copia");

            va.Reconciliar(); // b todavía no subió nada: en la cuenta sigue la copia de a
            Assert.IsFalse(va.Esperando);
        }

        /// <summary>Cuenta que se porta mal a propósito, como una de verdad con mala señal.</summary>
        sealed class CuentaConProblemas : ICuenta
        {
            readonly CuentaSimulada c;
            /// <summary>Lo que hace otro teléfono justo entre bajar y subir.</summary>
            public Action AntesDeSubir;
            /// <summary>La copia llega, pero la app se cierra sin enterarse.</summary>
            public bool PierdeLaRespuesta;
            /// <summary>Guarda las respuestas de Bajar para contestar tarde.</summary>
            public List<Action> Tarde;
            public int Subidas;

            public CuentaConProblemas(CuentaSimulada c) => this.c = c;
            public bool Vinculada => c.Vinculada;
            public Proveedor Proveedor => c.Proveedor;
            public string Nombre => c.Nombre;
            public bool Ofrece(Proveedor p) => c.Ofrece(p);
            public bool FaltaDirecta => false;
            public string Jugador => c.Jugador;
            public string Huerfano => c.Huerfano;
            public bool SinRegreso => c.SinRegreso;
            public void Confirmar() => c.Confirmar();
            /// <summary>La hoja de Google abierta: contesta cuando se llame.</summary>
            public List<Action> Hoja;
            public void Entrar(Proveedor p, Action<ResultadoEntrada> listo)
            {
                if (Hoja == null) c.Entrar(p, listo);
                else Hoja.Add(() => c.Entrar(p, listo));
            }
            public void Salir() => c.Salir();
            public void Eliminar(Action<bool> listo) => c.Eliminar(listo);

            public void Bajar(Action<bool, string> listo)
            {
                if (Tarde == null) c.Bajar(listo);
                else Tarde.Add(() => c.Bajar(listo));
            }

            public void Subir(string copia, string vista, Action<ResultadoDeSubida> listo)
            {
                Action antes = AntesDeSubir;
                AntesDeSubir = null;
                antes?.Invoke();
                c.Subir(copia, vista, r =>
                {
                    if (r == ResultadoDeSubida.Subida) Subidas++;
                    if (!PierdeLaRespuesta) listo(r);
                });
            }
        }

        static int Superados(CuentaSimulada nube) => Json.Objeto(Json.LeerObjeto(nube.Nube), "marcas").Count;

        static void Cambiar(Vinculacion v)
        {
            bool? r = null;
            v.Cambiar(x => r = x);
            Assert.AreEqual(true, r);
        }

        static void Elegir(Vinculacion v, bool laDeEsteTelefono)
        {
            bool? r = null;
            v.Elegir(laDeEsteTelefono, x => r = x);
            Assert.AreEqual(true, r);
        }

        /// <summary>Fallo 1 de la auditoría: con la misma cuenta, el segundo teléfono borraba el avance del primero al salir de la app.</summary>
        [Test]
        public void DosTelefonosConLaMismaCuentaNoSePisan()
        {
            var nube = new CuentaSimulada();
            Progreso a = Abrir(new DiscoDePrueba(), "a"), b = Abrir(new DiscoDePrueba(), "b");
            Vinculacion va = new Vinculacion(a, nube), vb = new Vinculacion(b, nube.OtroTelefono());
            int avisosA = 0, avisosB = 0, alDiaA = 0;
            va.Cambiada += () => alDiaA++;
            va.HayConflicto += () => avisosA++;
            vb.HayConflicto += () => avisosB++;
            GanarHasta(a, 5);
            va.Vincular(Proveedor.Google, _ => { });
            PasoDeVinculo paso = default;
            vb.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual((PasoDeVinculo.Cambiada, 5), (paso, b.Superados(Viaje.Historia)), "sin estrenar no se pregunta");

            for (int i = 6; i <= 40; i++) Ganar(a, i);
            va.Reconciliar();
            Assert.AreEqual(40, Superados(nube), "nadie más escribió: se pone al día sin preguntar");

            Ganar(b, 6);
            Assert.IsTrue(vb.Reconciliar()); // pasa a segundo plano
            Assert.AreEqual(40, Superados(nube), "no se pisa el avance del otro teléfono");
            Assert.AreEqual(1, avisosB);
            Assert.IsTrue(vb.Esperando);
            Assert.AreEqual(6, vb.Local.Superados);
            Assert.AreEqual(40, vb.Remota.Superados);
            Assert.IsFalse(vb.Reconciliar(), "con la elección pendiente no se pregunta otra vez");
            Assert.AreEqual(6, b.Superados(Viaje.Historia), "ni se toca este teléfono");

            Elegir(vb, false);
            Assert.AreEqual(40, b.Superados(Viaje.Historia));
            va.Reconciliar();
            Assert.AreEqual(0, avisosA, "los dos tienen la misma copia");
            Ganar(b, 41);
            vb.Reconciliar();
            Assert.AreEqual(41, Superados(nube));
            va.Reconciliar(); // el primero vuelve a abrir el juego, sin haber jugado nada desde entonces
            Assert.AreEqual((0, 1, 41), (avisosA, alDiaA, a.Superados(Viaje.Historia)), "no hay qué elegir: se pone al día");
            Ganar(a, 42);
            va.Reconciliar();
            Ganar(b, 42);
            Ganar(b, 43);
            vb.Reconciliar();
            Assert.AreEqual(2, avisosB, "jugaron los dos: ahí sí se pregunta");
            Elegir(vb, true);
            Assert.AreEqual(43, Superados(nube), "si la persona lo decide, sí");
        }

        [Test]
        public void SiOtroTelefonoSeAdelantaNoSeSubeEncima()
        {
            var nube = new CuentaSimulada();
            var cuenta = new CuentaConProblemas(nube);
            Progreso a = Abrir(new DiscoDePrueba(), "a"), b = Abrir(new DiscoDePrueba(), "b");
            var va = new Vinculacion(a, cuenta);
            int avisos = 0;
            va.HayConflicto += () => avisos++;
            va.Vincular(Proveedor.Google, _ => { });
            GanarHasta(b, 30);
            Ganar(a, 1);
            cuenta.AntesDeSubir = () => nube.Nube = b.Exportar(); // entre mirar y subir
            va.Reconciliar();
            Assert.AreEqual(30, Superados(nube));
            Assert.AreEqual(1, avisos);

            Ganar(b, 31);
            cuenta.AntesDeSubir = () => nube.Nube = b.Exportar(); // y otra vez, mientras la persona decide
            Elegir(va, true);
            Assert.AreEqual(31, Superados(nube));
            Assert.AreEqual(2, avisos);
            Assert.AreEqual(31, va.Remota.Superados);
            Elegir(va, true);
            Assert.AreEqual(1, Superados(nube));
        }

        [Test]
        public void LoElegidoSinRedNoSeVuelveAPreguntar()
        {
            var nube = new CuentaSimulada();
            Progreso a = Abrir(new DiscoDePrueba(), "a"), b = Abrir(new DiscoDePrueba(), "b");
            GanarHasta(b, 3);
            GanarHasta(a, 2);
            var v = new Vinculacion(a, nube);
            v.Vincular(Proveedor.Google, _ => { });
            nube.Nube = b.Exportar(); // el otro teléfono de la misma cuenta
            Ganar(a, 1);
            v.Reconciliar();
            Assert.IsTrue(v.Esperando);
            nube.HayRed = false;
            Elegir(v, true);
            Assert.IsTrue(v.Reconciliar());
            Assert.AreEqual(3, Superados(nube));
            nube.HayRed = true;
            v.HayConflicto += () => Assert.Fail("ya había elegido");
            Ganar(a, 3);
            v.Reconciliar();
            Assert.AreEqual("a", Json.Texto(Json.LeerObjeto(nube.Nube), "id"));
        }

        [Test]
        public void UnaSubidaSinRespuestaSeReconoceAlDiaSiguiente()
        {
            var nube = new CuentaSimulada();
            var cuenta = new CuentaConProblemas(nube);
            var d = new DiscoDePrueba();
            Progreso a = Abrir(d, "a");
            new Vinculacion(a, cuenta).Vincular(Proveedor.Google, _ => { });
            Ganar(a, 1);
            cuenta.PierdeLaRespuesta = true;
            new Vinculacion(a, cuenta).Reconciliar(); // el sistema cierra la app antes de que conteste
            Assert.AreEqual(1, Superados(nube));
            cuenta.PierdeLaRespuesta = false;
            a = Abrir(d, "a");
            Ganar(a, 2);
            var v = new Vinculacion(a, cuenta);
            v.HayConflicto += () => Assert.Fail("esa copia la subió este teléfono");
            v.Reconciliar();
            Assert.AreEqual(2, Superados(nube));
            int subidas = cuenta.Subidas;
            v.Reconciliar();
            Assert.AreEqual(subidas, cuenta.Subidas, "sin cambios no se vuelve a subir");
        }

        [Test]
        public void AhoraNoDejaTodoComoEstaba()
        {
            var nube = new CuentaSimulada();
            Progreso a = Abrir(new DiscoDePrueba(), "a"), b = Abrir(new DiscoDePrueba(), "b");
            GanarHasta(b, 3);
            string ajena = nube.Nube = b.Exportar();
            GanarHasta(a, 1);
            var v = new Vinculacion(a, nube);
            v.Vincular(Proveedor.Google, _ => { });
            v.Dejar();
            Assert.IsFalse(nube.Vinculada || v.Esperando, "al entrar, «Ahora no» sale de la cuenta");
            Assert.AreEqual((1, (string)null, ajena), (a.Superados(Viaje.Historia), a.Dueno, nube.Nube));

            nube.Nube = null;
            v.Vincular(Proveedor.Google, _ => { });
            Ganar(a, 2);
            Ganar(b, 4);
            ajena = nube.Nube = b.Exportar();
            int avisos = 0;
            v.HayConflicto += () => avisos++;
            v.Reconciliar();
            v.Dejar();
            Assert.IsTrue(nube.Vinculada, "una cuenta que ya era suya sigue vinculada");
            Ganar(a, 3);
            v.Reconciliar();
            Assert.AreEqual(1, avisos, "no insiste en la misma sesión");
            Assert.AreEqual(ajena, nube.Nube);
            var manana = new Vinculacion(a, nube);
            manana.HayConflicto += () => avisos++;
            manana.Reconciliar();
            Assert.AreEqual(2, avisos);
        }

        [Test]
        public void CerrarSesionReemplazaLaConsultaEnMarcha()
        {
            var nube = new CuentaSimulada();
            var cuenta = new CuentaConProblemas(nube);
            Progreso a = Abrir(new DiscoDePrueba(), "a");
            var v = new Vinculacion(a, cuenta);
            v.HayConflicto += () => Assert.Fail("nadie más jugó");
            v.Vincular(Proveedor.Google, _ => { });
            Ganar(a, 1);
            cuenta.Tarde = new List<Action>();
            Assert.IsTrue(v.Reconciliar());
            Assert.IsFalse(v.Reconciliar(), "una consulta a la vez");
            PasoDeSalida? salida = null;
            v.CerrarSesion(x => salida = x);
            PasoDeSalida? otra = null;
            v.CerrarSesion(x => otra = x);
            Assert.AreEqual(((PasoDeSalida?)null, (PasoDeSalida?)PasoDeSalida.Ocupada), (salida, otra), "dos toques cierran una vez");
            foreach (Action x in cuenta.Tarde.ToArray()) x();
            Assert.AreEqual(PasoDeSalida.Lista, salida);
            Assert.AreEqual(1, Superados(nube));
            Assert.AreEqual(0, a.Superados(Viaje.Historia));
            Assert.IsFalse(nube.Vinculada || v.Esperando || v.Reconciliar());
        }

        /// <summary>Al quedarse con la copia de la cuenta, el nivel que estaba abierto ya no escribe en el perfil nuevo.</summary>
        [Test]
        public void ElNivelAbiertoNoEscribeEnOtroPerfil()
        {
            var nube = new CuentaSimulada();
            Progreso a = Abrir(new DiscoDePrueba(), "a"), b = Abrir(new DiscoDePrueba(), "b");
            GanarHasta(b, 3);
            nube.Nube = b.Exportar();
            GanarHasta(a, 20);
            var j = new Partida(a, Archivos.Tablero("N021"));
            Assert.IsTrue(j.Vigente);
            var v = new Vinculacion(a, nube);
            v.Vincular(Proveedor.Google, _ => { });
            Cambiar(v);
            Assert.IsFalse(j.Vigente);
            int saldo = a.Saldo;
            foreach (int celda in j.Nivel.Moviles) Assert.AreEqual(TipoGiro.Invalida, j.Girar(celda).Tipo);
            Assert.AreEqual(ResultadoCobro.NoAplica, j.Pista(out _));
            Assert.AreEqual(ResultadoCobro.NoAplica, j.MasGiros());
            j.Reiniciar();
            Assert.IsFalse(a.Ganado("N021") || a.HayIntento("N021"));
            Assert.AreEqual(saldo, a.Saldo);
            Assert.AreEqual(3, a.Superados(Viaje.Historia));
        }

        [Test]
        public void LaCentralMiraLaCuentaAlSalirYAlVolver()
        {
            var d = new DiscoDePrueba();
            Central c = Todo(d);
            c.Cuenta.Vincular(Proveedor.Google, _ => { });
            Ganar(c.Progreso, 1);
            c.AlPausar();
            Assert.AreEqual(1, Superados(c.CuentaDePrueba));
            Progreso otro = Abrir(new DiscoDePrueba(), "otro");
            GanarHasta(otro, 9);
            c.CuentaDePrueba.Nube = otro.Exportar();
            int avisos = 0, alDia = 0;
            c.Cuenta.HayConflicto += () => avisos++;
            c.Cuenta.Cambiada += () => alDia++;
            c.AlVolver();
            Assert.AreEqual((0, 1, 9), (avisos, alDia, c.Progreso.Superados(Viaje.Historia)), "aquí no se jugó nada desde la última copia");
            Ganar(c.Progreso, 10);
            Ganar(otro, 10);
            Ganar(otro, 11);
            c.CuentaDePrueba.Nube = otro.Exportar();
            c.AlVolver();
            Assert.AreEqual(1, avisos);
            c.AlPausar();
            Assert.AreEqual(11, Superados(c.CuentaDePrueba));
        }

        [Test]
        public void LaCompraPagadaSobreviveALaEleccion()
        {
            var nube = new CuentaSimulada();
            Progreso a = Abrir(new DiscoDePrueba(), "a");
            new Vinculacion(a, nube).Vincular(Proveedor.Apple, _ => { });
            Progreso b = Abrir(new DiscoDePrueba(), "b");
            var caja = new Caja(b, new TiendaSimulada(Eco, "s"));
            caja.Comprar(Eco.Paquetes[0].Id);
            caja.Comprar(Eco.BuscarVehiculo("chiva").Producto);
            var v = new Vinculacion(b, nube.OtroTelefono());
            v.Vincular(Proveedor.Apple, _ => { });
            Cambiar(v);
            Assert.AreEqual("a", b.Perfil.Id);
            Assert.AreEqual(5800, b.Saldo);
            Assert.IsTrue(b.Tiene("chiva"));
        }

        [Test]
        public void FallosDeLaCuenta()
        {
            var nube = new CuentaSimulada { CancelaLaProxima = true };
            Progreso p = Abrir(new DiscoDePrueba(), "a");
            var v = new Vinculacion(p, nube);
            PasoDeVinculo paso = default;
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual(PasoDeVinculo.Cancelada, paso);
            nube.HayRed = false;
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual(PasoDeVinculo.SinConexion, paso);
            nube.HayRed = true;
            nube.Nube = "esto no es una partida";
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual(PasoDeVinculo.Error, paso);
            Assert.AreEqual("esto no es una partida", nube.Nube);
            nube.Nube = null;
            v.Vincular(Proveedor.Google, x => paso = x);
            Ganar(p, 1);
            v.CerrarSesion(_ => { });
            Assert.AreEqual(300, p.Saldo, "el viaje queda en la cuenta, no en el teléfono");
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual((PasoDeVinculo.Cambiada, 440), (paso, p.Saldo));
            bool bien = false;
            v.EliminarCuenta(x => bien = x);
            Assert.IsTrue(bien);
            Assert.IsNull(nube.Nube);
            Assert.IsFalse(p.Ganado("N001"));
            Assert.AreEqual(300, p.Saldo);
        }

        /// <summary>Los mismos casos que se probaron en Pixel Blox antes de publicar.</summary>
        [Test]
        public void CuandoSePideLaActualizacion()
        {
            var ahora = new DateTime(2026, 12, 24, 12, 0, 0, DateTimeKind.Utc);
            string E(string minima, string tienda, double haceHoras, bool auto = true, double espera = 6) =>
                Versiones.Exigida("1.1.0", minima, tienda, ahora.AddHours(-haceHoras).ToString("yyyy-MM-ddTHH:mm:ssZ"), auto, espera, ahora);
            Assert.IsNull(E("1.0.0", "1.2.0", 1), "recién publicada: espera");
            Assert.AreEqual("1.2.0", E("1.0.0", "1.2.0", 7));
            Assert.AreEqual("1.2.0", E("1.0.0", "1.2.0", 1, espera: 0));
            Assert.IsNull(E("1.0.0", "1.2.0", 100, auto: false));
            Assert.AreEqual("1.2.0", E("1.2.0", "1.0.0", 0, auto: false), "a mano exige ya");
            Assert.AreEqual("1.3.0", E("1.2.0", "1.3.0", 0));
            Assert.IsNull(E("1.0.0", "1.1.0", 100), "la misma");
            Assert.IsNull(E("1.0.0", "1.0.9", 100), "la de la tienda es más vieja: se está probando la siguiente");
            Assert.AreEqual("1.10.0", E("", "1.10.0", 100), "1.10 va después de 1.9");
            foreach (string rara in new[] { null, "", "próximamente", "1.x", "-2.0.0", "1.2.3.4" }) Assert.IsNull(E(rara, rara, 100), rara);
            Assert.AreEqual("1.2.0", Versiones.Exigida("1.1.0", "", "1.2.0", "no es fecha", true, 6, ahora));

            const string apple = "{\"resultCount\":1, \"results\":[{\"minimumOsVersion\":\"15.0\", \"releaseNotes\":\"Buses \\\"nuevos\\\"\", \"currentVersionReleaseDate\":\"2026-12-22T09:01:00Z\", \"version\":\"1.0.0\"}]}";
            Assert.AreEqual(("1.0.0", "2026-12-22T09:01:00Z"), (Versiones.Campo(apple, "version"), Versiones.Campo(apple, "currentVersionReleaseDate")));
            Assert.IsNull(Versiones.Campo("{\"resultCount\":0, \"results\":[]}", "version"));
        }

        // ---- Una cuenta, un viaje (las mismas pruebas que se hicieron en Pixel Blox) ----

        /// <summary>Cada viaje que se estrena lleva su propio número, como en el teléfono.</summary>
        const int NuevosIds = 0;
        static Progreso Abrir(IDisco d, int primero)
        {
            int n = primero;
            return new Progreso(Progreso.Archivo(Ruta, d), Eco, Archivos.Catalogo, new RelojDePrueba(), () => "v" + ++n);
        }

        /// <summary>
        /// Lo que encontró el dueño el 22 dic 2026: jugar de invitado, entrar con un correo, cerrar, entrar con otro… y la misma
        /// partida quedaba guardada en todos.
        /// </summary>
        [Test]
        public void UnViajeNoSeCopiaDeCuentaEnCuenta()
        {
            var nube = new NubeSimulada();
            var cuenta = new CuentaSimulada(nube: nube);
            Progreso p = Abrir(new DiscoDePrueba(), NuevosIds);
            var v = new Vinculacion(p, cuenta);
            GanarHasta(p, 10);
            int saldo = p.Saldo;
            PasoDeVinculo paso = default;
            foreach (string correo in new[] { "uno", "dos", "tres", "cuatro" })
            {
                cuenta.Elegida = correo;
                v.Vincular(Proveedor.Google, x => paso = x);
                Assert.AreEqual((PasoDeVinculo.Subida, true, "sim-" + correo), (paso, v.EsMia, p.Dueno));
                Assert.AreEqual(correo == "uno" ? 10 : 0, p.Superados(Viaje.Historia), correo);
                PasoDeSalida salida = default;
                v.CerrarSesion(x => salida = x);
                Assert.AreEqual((PasoDeSalida.Lista, 0, 300), (salida, p.Superados(Viaje.Historia), p.Saldo), "el teléfono queda en cero");
                Assert.IsTrue(p.Dueno == null && !cuenta.Vinculada);
            }
            Assert.AreEqual(4, nube.Copias.Count);
            Assert.AreEqual(1, nube.Copias.Values.Count(x => Json.Objeto(Json.LeerObjeto(x), "marcas").Count == 10), "una sola copia de la partida");
            Assert.AreEqual(4, nube.Copias.Values.Select(x => Json.Texto(Json.LeerObjeto(x), "id")).Distinct().Count(), "cada cuenta con su viaje");

            cuenta.Elegida = "uno";
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual((PasoDeVinculo.Cambiada, 10, saldo), (paso, p.Superados(Viaje.Historia), p.Saldo), "y al volver está todo");
        }

        [Test]
        public void ElInvitadoNoPisaElViajeDeLaCuenta()
        {
            var nube = new NubeSimulada();
            var otro = new CuentaSimulada(nube: nube);
            Progreso b = Abrir(new DiscoDePrueba(), "b");
            GanarHasta(b, 5);
            new Vinculacion(b, otro).Vincular(Proveedor.Google, _ => { });
            string suya = otro.Nube;

            var cuenta = new CuentaSimulada(nube: nube);
            Progreso a = Abrir(new DiscoDePrueba(), "a");
            GanarHasta(a, 30); // lleva más que la cuenta, y aun así manda la cuenta
            var v = new Vinculacion(a, cuenta);
            var r = new Ranking(a, new RankingSimulado(), cuenta);
            PasoDeVinculo paso = default;
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual((PasoDeVinculo.HayQueCambiar, 30, 5), (paso, v.Local.Superados, v.Remota.Superados));
            Assert.IsFalse(v.EsMia || r.ConCuenta, "mientras pregunta, ni sube ni sale en la fila de esa cuenta");
            v.Latido(1e6);
            v.Reconciliar();
            Assert.AreEqual(suya, cuenta.Nube);
            v.Dejar();
            Assert.AreEqual((30, false, suya), (a.Superados(Viaje.Historia), cuenta.Vinculada, cuenta.Nube), "cancelar deja al invitado con lo suyo");

            // Borrar el viaje con la pregunta abierta borra el de aquí, nunca el de la cuenta que no se aceptó.
            var c = Abrir(new DiscoDePrueba(), "c");
            GanarHasta(c, 2);
            var vc = new Vinculacion(c, new CuentaSimulada(nube: nube));
            vc.Vincular(Proveedor.Google, _ => { });
            vc.EliminarCuenta(_ => { });
            Assert.AreEqual((0, suya), (c.Superados(Viaje.Historia), cuenta.Nube));

            v.Vincular(Proveedor.Google, x => paso = x);
            Cambiar(v);
            Assert.AreEqual((5, "b", "sim-prueba", true), (a.Superados(Viaje.Historia), a.Perfil.Id, a.Dueno, r.ConCuenta));
            Assert.AreEqual(5, Superados(cuenta));
        }

        [Test]
        public void SinConexionNoSeCierraNiSeCambia()
        {
            var nube = new NubeSimulada();
            var cuenta = new CuentaSimulada(nube: nube);
            Progreso p = Abrir(new DiscoDePrueba(), "a");
            var v = new Vinculacion(p, cuenta);
            v.Vincular(Proveedor.Google, _ => { });
            GanarHasta(p, 7);
            cuenta.HayRed = false;
            PasoDeSalida salida = default;
            v.CerrarSesion(x => salida = x);
            Assert.AreEqual((PasoDeSalida.SinConexion, 7, true), (salida, p.Superados(Viaje.Historia), cuenta.Vinculada));
            cuenta.HayRed = true;
            v.CerrarSesion(x => salida = x);
            Assert.AreEqual((PasoDeSalida.Lista, 0), (salida, p.Superados(Viaje.Historia)));
            Assert.AreEqual(7, Json.Objeto(Json.LeerObjeto(nube.Copias["prueba"]), "marcas").Count, "se guardó antes de cerrar");

            // Entrar sin poder ver qué hay en la cuenta: ni se sube ni se queda a medias.
            GanarHasta(p, 2);
            var lenta = new CuentaConProblemas(cuenta) { Tarde = new List<Action>() };
            v = new Vinculacion(p, lenta);
            PasoDeVinculo paso = default;
            v.Vincular(Proveedor.Google, x => paso = x);
            cuenta.HayRed = false;
            lenta.Tarde[0]();
            Assert.AreEqual((PasoDeVinculo.SinConexion, false, 2, (string)null), (paso, cuenta.Vinculada, p.Superados(Viaje.Historia), p.Dueno));
        }

        /// <summary>La sesión se venció sola con un viaje que es de una cuenta: el siguiente correo no se lo queda.</summary>
        [Test]
        public void UnViajeAjenoNoSubeAOtraCuenta()
        {
            var nube = new NubeSimulada();
            var cuenta = new CuentaSimulada(nube: nube);
            Progreso p = Abrir(new DiscoDePrueba(), NuevosIds);
            var v = new Vinculacion(p, cuenta);
            GanarHasta(p, 6);
            v.Vincular(Proveedor.Google, _ => { });
            cuenta.PerderSesion();
            Assert.IsTrue(v.SesionPerdida);
            Ganar(p, 7); // sigue jugando sin sesión

            cuenta.Elegida = "otra";
            PasoDeVinculo paso = default;
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.IsTrue(paso == PasoDeVinculo.HayQueCambiar && v.Remota == null, "la otra cuenta está vacía, pero este viaje no es suyo");
            Assert.IsFalse(nube.Copias.ContainsKey("otra"));
            v.Dejar();
            Assert.AreEqual((7, true), (p.Superados(Viaje.Historia), v.SesionPerdida));

            cuenta.Elegida = "prueba";
            v.Vincular(Proveedor.Google, x => paso = x); // vuelve a la suya: lo que jugó en medio se guarda
            Assert.AreEqual((PasoDeVinculo.Subida, 7, false), (paso, Superados(cuenta), v.SesionPerdida));

            cuenta.PerderSesion();
            cuenta.Elegida = "otra";
            v.Vincular(Proveedor.Google, x => paso = x);
            Cambiar(v);
            Assert.AreEqual((0, "sim-otra", 0), (p.Superados(Viaje.Historia), p.Dueno, Superados(cuenta)), "en la otra empieza uno nuevo");
            Assert.AreEqual(7, Json.Objeto(Json.LeerObjeto(nube.Copias["prueba"]), "marcas").Count);
        }

        [Test]
        public void DosToquesAbrenUnaSolaEntrada()
        {
            var nube = new NubeSimulada();
            var simulada = new CuentaSimulada(nube: nube);
            var cuenta = new CuentaConProblemas(simulada) { Hoja = new List<Action>() };
            Progreso p = Abrir(new DiscoDePrueba(), "a");
            GanarHasta(p, 3);
            var v = new Vinculacion(p, cuenta);
            var pasos = new List<PasoDeVinculo>();
            v.Vincular(Proveedor.Google, pasos.Add);
            v.Vincular(Proveedor.Google, pasos.Add);
            v.Vincular(Proveedor.Apple, pasos.Add);
            Assert.AreEqual(1, cuenta.Hoja.Count);
            CollectionAssert.AreEqual(new[] { PasoDeVinculo.Ocupada, PasoDeVinculo.Ocupada }, pasos);
            cuenta.Hoja[0]();
            Assert.AreEqual(PasoDeVinculo.Subida, pasos[2]);
            Assert.AreEqual(1, nube.Copias.Count);

            // Se borra el viaje con la hoja abierta: lo que conteste después ya no entra.
            p = Abrir(new DiscoDePrueba(), "b");
            simulada = new CuentaSimulada(nube: nube) { Elegida = "nueva" };
            cuenta = new CuentaConProblemas(simulada) { Hoja = new List<Action>() };
            v = new Vinculacion(p, cuenta);
            v.Vincular(Proveedor.Google, pasos.Add);
            v.EliminarCuenta(_ => { });
            cuenta.Hoja[0]();
            Assert.AreEqual((PasoDeVinculo.Cancelada, false, 1), (pasos[3], simulada.Vinculada, nube.Copias.Count));
        }

        /// <summary>El juego se cierra justo después de entrar y antes de decidir: mañana sigue de invitado y no se subió nada.</summary>
        [Test]
        public void CerrarElJuegoAMediasNoMezclaNada()
        {
            var nube = new NubeSimulada();
            Progreso b = Abrir(new DiscoDePrueba(), "b");
            GanarHasta(b, 9);
            nube.Copias["prueba"] = b.Exportar();
            var d = new DiscoDePrueba();
            const string ruta = "/datos/cuenta.json";
            Progreso p = Abrir(d, "a");
            GanarHasta(p, 4);
            var v = new Vinculacion(p, new CuentaSimulada(ruta, d, nube));
            v.Vincular(Proveedor.Google, _ => { });
            Assert.IsTrue(v.Esperando);

            p = Abrir(d, "a");
            var cuenta = new CuentaSimulada(ruta, d, nube);
            v = new Vinculacion(p, cuenta);
            Assert.IsFalse(cuenta.Vinculada || v.Reconciliar());
            Assert.AreEqual((4, (string)null, 9), (p.Superados(Viaje.Historia), p.Dueno, Superados(cuenta)));

            v.Vincular(Proveedor.Google, _ => { });
            Cambiar(v);
            p = Abrir(d, "a");
            v = new Vinculacion(p, new CuentaSimulada(ruta, d, nube));
            Assert.IsTrue(v.EsMia, "después de aceptar sí queda");
            Assert.AreEqual(9, p.Superados(Viaje.Historia));
        }

        /// <summary>Quien ya tenía cuenta en la 1.0.0 la conserva, y quien entró por la página suma Google o Apple antes de poder salir.</summary>
        [Test]
        public void LasCuentasDeLaPrimeraVersion()
        {
            var nube = new NubeSimulada();
            var d = new DiscoDePrueba();
            const string ruta = "/datos/cuenta.json";
            Progreso p = Abrir(d, NuevosIds);
            GanarHasta(p, 8);
            var cuenta = new CuentaSimulada(ruta, d, nube);
            cuenta.Entrar(Proveedor.Google, _ => { });
            cuenta.Confirmar();
            cuenta.SinRegreso = true;
            Assert.IsNull(p.Dueno);
            var v = new Vinculacion(p, cuenta);
            Assert.AreEqual("sim-prueba", p.Dueno);
            v.Reconciliar();
            Assert.AreEqual(8, Superados(cuenta));

            PasoDeSalida salida = default;
            v.CerrarSesion(x => salida = x);
            Assert.AreEqual((PasoDeSalida.FaltaEntrada, true, 8), (salida, cuenta.Vinculada, p.Superados(Viaje.Historia)));

            nube.Copias["ocupada"] = Abrir(new DiscoDePrueba(), "z").Exportar();
            cuenta.Elegida = "ocupada";
            PasoDeVinculo paso = default;
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual((PasoDeVinculo.DeOtroJugador, "sim-prueba", 8), (paso, cuenta.Jugador, p.Superados(Viaje.Historia)), "no se cambia de cuenta por debajo");
            cuenta.Elegida = "prueba";
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual(PasoDeVinculo.Subida, paso);
            v.CerrarSesion(x => salida = x);
            Assert.AreEqual(PasoDeSalida.Lista, salida);

            // Si la sesión de la página se perdió sin sumar nada, a ese jugador ya no se entra: el viaje queda libre para una cuenta nueva.
            p = Abrir(new DiscoDePrueba(), "q");
            GanarHasta(p, 3);
            cuenta = new CuentaSimulada(nube: nube) { Elegida = "pagina" };
            v = new Vinculacion(p, cuenta);
            v.Vincular(Proveedor.Google, _ => { });
            cuenta.SinRegreso = true;
            cuenta.PerderSesion();
            cuenta.Elegida = "directa";
            v.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual((PasoDeVinculo.Subida, "sim-directa", 3), (paso, p.Dueno, p.Superados(Viaje.Historia)));
        }

        /// <summary>Cerrar la sesión (o borrar el viaje) y volver a pedir las compras no puede fabricar monedas.</summary>
        [Test]
        public void LasComprasNoSeCobranDosVecesCambiandoDeCuenta()
        {
            var cuenta = new CuentaSimulada();
            Progreso p = Abrir(new DiscoDePrueba(), NuevosIds);
            var v = new Vinculacion(p, cuenta);
            var t = new TiendaSimulada(Eco, "s");
            var caja = new Caja(p, t);
            v.Vincular(Proveedor.Google, _ => { });
            caja.Comprar(Eco.Mejoras.Id);
            caja.Comprar(Eco.Paquetes[0].Id);
            int saldo = p.Saldo;
            v.CerrarSesion(_ => { });
            Assert.AreEqual((300, false), (p.Saldo, p.TienePaquete(Producto.Mejoras)));
            t.RepetirUltima(); // la tienda repite un aviso
            Assert.AreEqual(300, p.Saldo, "esas monedas ya se dieron en el otro viaje");
            foreach (Producto x in Eco.Productos)
                if (x.Id == Eco.Mejoras.Id) Assert.IsTrue(caja.SePuedeComprar(x.Id));
            caja.Restaurar();
            Assert.AreEqual((300, true), (p.Saldo, p.TienePaquete(Producto.Mejoras)), "al restaurar vuelve el paquete, sin sus monedas");
            v.EliminarCuenta(_ => { });
            caja.Restaurar();
            Assert.AreEqual(300, p.Saldo);

            v.Vincular(Proveedor.Google, _ => { });
            Assert.AreEqual(300, p.Saldo);
            Assert.Greater(saldo, 15000);
        }

        /// <summary>Con la tienda de verdad, al abrir el juego llegan solas las compras del teléfono: no se reparten a cada cuenta que entra.</summary>
        [Test]
        public void LasComprasDeUnaCuentaNoPasanSolasAOtra()
        {
            var cuenta = new CuentaSimulada();
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d, NuevosIds);
            var v = new Vinculacion(p, cuenta);
            var t = new TiendaAMano();
            var caja = new Caja(p, t);
            v.Vincular(Proveedor.Google, _ => { });
            string bus = Eco.BuscarVehiculo("chiva").Producto;
            t.Avisa(new AvisoDeTienda { Tipo = TipoDeAviso.Comprada, Transaccion = "T1", Producto = bus, Recibo = "r" });
            Assert.IsTrue(p.Tiene("chiva"));
            v.CerrarSesion(_ => { });
            var alAbrir = new AvisoDeTienda { Tipo = TipoDeAviso.Comprada, Transaccion = "T1", Producto = bus, Restaurada = true, Recibo = "r" };
            t.Avisa(alAbrir);
            Assert.IsFalse(p.Tiene("chiva"), "la compró otra cuenta de este teléfono");
            caja.Restaurar();
            t.Avisa(alAbrir);
            Assert.IsTrue(p.Tiene("chiva"), "si la persona lo pide, la tienda manda");
            Progreso nuevo = Abrir(new DiscoDePrueba(), NuevosIds);
            t = new TiendaAMano();
            _ = new Caja(nuevo, t);
            t.Avisa(alAbrir);
            Assert.IsTrue(nuevo.Tiene("chiva"), "y en un teléfono nuevo vuelve sola, como siempre");
        }

        sealed class TiendaAMano : ITienda
        {
            public bool Disponible => true;
            public event Action<AvisoDeTienda> Aviso;
            public event Action<bool> RestauracionTerminada;
            public event Action CambioDisponible;
            public void Avisa(AvisoDeTienda a) => Aviso?.Invoke(a);
            public string Precio(string producto) => "$ 1";
            public void Comprar(string producto) => CambioDisponible?.Invoke();
            public void Restaurar() => RestauracionTerminada?.Invoke(true);
            public void ConfirmarEntrega(string transaccion) { }
        }

        [Test]
        public void SeGuardaSolaMientrasSeJuega()
        {
            var cuenta = new CuentaConProblemas(new CuentaSimulada());
            Progreso p = Abrir(new DiscoDePrueba(), "a");
            var v = new Vinculacion(p, cuenta);
            Ganar(p, 1);
            v.Latido(5);
            Assert.AreEqual(0, cuenta.Subidas, "de invitado no hay a dónde");
            v.Vincular(Proveedor.Google, _ => { });
            int antes = cuenta.Subidas;
            Ganar(p, 2);
            v.Latido(10);
            Assert.AreEqual(antes + 1, cuenta.Subidas);
            Ganar(p, 3);
            for (double t = 11; t < 10 + Vinculacion.CadaCuanto; t++) v.Latido(t);
            Assert.AreEqual(antes + 1, cuenta.Subidas, "no a cada rato");
            v.Latido(11 + Vinculacion.CadaCuanto);
            Assert.AreEqual(antes + 2, cuenta.Subidas);
            for (double t = 100; t < 900; t += 10) v.Latido(t);
            Assert.AreEqual(antes + 2, cuenta.Subidas, "sin cambios no hay nada que subir");

            var simulada = new CuentaSimulada();
            p = Abrir(new DiscoDePrueba(), "b");
            v = new Vinculacion(p, simulada);
            v.Vincular(Proveedor.Google, _ => { });
            simulada.HayRed = false;
            Ganar(p, 1);
            v.Latido(1000);
            simulada.HayRed = true;
            v.Latido(1100);
            Assert.AreEqual(1, Superados(simulada), "si no había conexión lo reintenta solo");
        }

        [Test]
        public void ElRankingEsDeLaCuentaDeSuViaje()
        {
            var cuenta = new CuentaSimulada();
            Progreso p = Abrir(new DiscoDePrueba(), "a");
            var servicio = new RankingLento();
            var v = new Vinculacion(p, cuenta);
            var r = new Ranking(p, servicio, cuenta);
            v.Vincular(Proveedor.Google, _ => { });
            r.PonerNombre("Ana");
            Ganar(p, 1);
            Assert.AreEqual(1, servicio.Envios.Count);
            servicio.Envios[0].listo(true);
            v.CerrarSesion(_ => { });
            Assert.IsFalse(r.ConCuenta || r.Listo);
            Ganar(p, 1);
            Ganar(p, 2);
            r.Sincronizar();
            Assert.AreEqual(1, servicio.Envios.Count, "el invitado nuevo no sale en la fila de nadie");
        }

        /// <summary>
        /// Dos teléfonos y cuatro correos haciendo de todo en cualquier orden: jugar, entrar, aceptar, cancelar, elegir, cerrar,
        /// quedarse sin red, perder la sesión y cerrar el juego. Pase lo que pase, cada partida vive en una sola cuenta.
        /// </summary>
        [Test]
        public void PaseLoQuePaseCadaViajeViveEnUnaSolaCuenta()
        {
            string[] correos = { "a", "b", "c", "d" };
            int entradas = 0, cambios = 0, salidas = 0, elecciones = 0;
            for (int semilla = 0; semilla < 60; semilla++)
            {
                var azar = new Random(semilla);
                var nube = new NubeSimulada();
                var discos = new[] { new DiscoDePrueba(), new DiscoDePrueba() };
                var p = new Progreso[2];
                var c = new CuentaSimulada[2];
                var v = new Vinculacion[2];
                int n = 0;
                var archivos = new[] { new DiscoDePrueba(), new DiscoDePrueba() };
                void Encender(int i)
                {
                    p[i] = new Progreso(Progreso.Archivo(Ruta, discos[i]), Eco, Archivos.Catalogo, new RelojDePrueba(), () => "v" + ++n);
                    c[i] = new CuentaSimulada("/datos/cuenta.json", archivos[i], nube);
                    v[i] = new Vinculacion(p[i], c[i]);
                }
                Encender(0);
                Encender(1);
                var hechos = new List<string>();
                for (int paso = 0; paso < 120; paso++)
                {
                    int i = azar.Next(2), que = azar.Next(12);
                    hechos.Add(i + ":" + que);
                    c[i].HayRed = azar.Next(6) != 0;
                    if (que <= 3) Ganar(p[i], p[i].Superados(Viaje.Historia) + 1);
                    else if (que <= 5 && !c[i].Vinculada) { c[i].Elegida = correos[azar.Next(4)]; v[i].Vincular(Proveedor.Google, _ => entradas++); }
                    else if (que == 6 && v[i].Esperando) v[i].Cambiar(x => cambios += x ? 1 : 0);
                    else if (que == 7 && v[i].Esperando) v[i].Elegir(azar.Next(2) == 0, x => elecciones += x ? 1 : 0);
                    else if (que == 8 && v[i].Esperando) v[i].Dejar();
                    else if (que == 9) v[i].CerrarSesion(x => salidas += x == PasoDeSalida.Lista ? 1 : 0);
                    else if (que == 10) { if (azar.Next(4) == 0) c[i].PerderSesion(); else v[i].Reconciliar(); }
                    else if (que == 11 && azar.Next(3) == 0) Encender(i);
                    else v[i].Reconciliar();

                    var duenos = new Dictionary<string, string>();
                    foreach (KeyValuePair<string, string> x in nube.Copias)
                    {
                        Dictionary<string, object> o = Json.LeerObjeto(x.Value);
                        string id = Json.Texto(o, "id"), donde = "semilla " + semilla + ", paso " + paso + ": " + string.Join(" ", hechos.Skip(Math.Max(0, hechos.Count - 12)));
                        Assert.IsFalse(duenos.ContainsKey(id), "la misma partida en dos cuentas. " + donde);
                        duenos[id] = x.Key;
                        Assert.AreEqual("sim-" + x.Key, Json.Texto(o, "dueno", null), donde);
                    }
                }
            }
            Assert.IsTrue(entradas > 300 && cambios > 50 && salidas > 100 && elecciones > 5, entradas + " entradas, " + cambios + " cambios, " + salidas + " salidas, " + elecciones + " elecciones");
        }

        // ---- Ranking ----

        [Test]
        public void LosNombresDelRanking()
        {
            foreach (string t in new[] { "Alejo", "  Ana   María ", "José 13", "Ñoño", "Vergara", "Maricarmen", "Cassandra", "La Disputa", "D'Angelo", "João-Pedro", "Diputado 7", "Conchita", "Hancock", "Bus 13", "Scunthorpe", "Titán", "El Canal", "Ricardo", "Analía", "Culiacán", "Pico y Pala", "Assis", "Cookie_90", "Sussex", "Penélope", "Porfirio" })
                Assert.AreEqual(ResultadoDeNombre.Listo, Nombres.Revisar(t, out _), t);
            Nombres.Revisar("  Ana \t  María\u200B ", out string limpio);
            Assert.AreEqual("Ana María", limpio);
            foreach (string t in new[] { "puta", "PUTA", "p u t a", "p.u.t.a", "Put0", "pu7a", "La Puta 13", "puuuta", "Hijueputa", "hp", "Malparido", "g0norrea", "caremonda", "M1erda", "fuck you", "FuCk", "f.u.c.k", "sh1t", "Shiiit", "b1tch", "nigga", "Nazi", "caralho", "Vai se foder", "arrombado", "Bosta", "merda", "hitler88", "puta2026", "cu", "la verga", "pendejo", "Cabrón" })
                Assert.AreNotEqual(ResultadoDeNombre.Listo, Nombres.Revisar(t, out _), t);
            foreach ((string t, ResultadoDeNombre r) in new[] { ("", ResultadoDeNombre.Corto), (null, ResultadoDeNombre.Corto), ("  a b  ", ResultadoDeNombre.Listo), ("ab", ResultadoDeNombre.Corto), ("Quince letras va", ResultadoDeNombre.Largo), ("<size=99>", ResultadoDeNombre.SignoRaro), ("Ana 🚌", ResultadoDeNombre.SignoRaro), ("Юрий", ResultadoDeNombre.SignoRaro), ("12345", ResultadoDeNombre.SignoRaro), ("Catorce letras", ResultadoDeNombre.Listo) })
                Assert.AreEqual(r, Nombres.Revisar(t, out _), t);
        }

        static void Vincular(Central c)
        {
            PasoDeVinculo? paso = null;
            c.Cuenta.Vincular(Proveedor.Google, x => paso = x);
            Assert.AreEqual(PasoDeVinculo.Subida, paso);
        }

        /// <summary>Lo que pidió el dueño: primero la cuenta, después el nombre y entonces la tabla. El primer cambio es gratis; los otros, mil monedas.</summary>
        [Test]
        public void ElRankingPideCuentaYNombre()
        {
            var d = new DiscoDePrueba();
            Central c = Todo(d);
            Ranking r = c.Ranking;
            TablaDeRanking t = null;
            GanarHasta(c.Progreso, 30);
            Assert.IsTrue(!r.ConCuenta && !r.Listo && !r.Pendiente(Viaje.Historia));
            r.Abrir(Viaje.Historia, x => t = x);
            Assert.IsTrue(t.Yo == null && t.Filas.Count == 0, "sin cuenta no se envía nada");
            Vincular(c);
            Assert.IsTrue(r.ConCuenta && !r.Listo, "con cuenta falta el nombre");
            r.Abrir(Viaje.Historia, x => t = x);
            Assert.IsNull(t.Yo, "sin nombre no se envía nada");

            int saldo = c.Progreso.Saldo;
            Assert.AreEqual(0, r.CosteDelNombre);
            Assert.AreEqual(ResultadoDeNombre.Listo, r.PonerNombre("Ana"));
            Assert.IsTrue(r.Listo && r.CosteDelNombre == 0, "ponerlo no cuenta como cambio");
            Assert.AreEqual(ResultadoDeNombre.Listo, r.PonerNombre("Ana"), "el mismo no es un cambio");
            Assert.AreEqual(0, r.CosteDelNombre);
            Assert.AreEqual(ResultadoDeNombre.Listo, r.PonerNombre("Ana R"));
            Assert.AreEqual(saldo, c.Progreso.Saldo, "el primer cambio es gratis");
            Assert.AreEqual(1000, r.CosteDelNombre);
            Assert.AreEqual(ResultadoDeNombre.NoPermitido, r.PonerNombre("puta"));
            Assert.AreEqual(ResultadoDeNombre.Listo, r.PonerNombre(" Ana R "), "con espacios de más sigue siendo el mismo");
            Assert.AreEqual(saldo, c.Progreso.Saldo);
            Assert.AreEqual(ResultadoDeNombre.Listo, r.PonerNombre("Ana 13"));
            Assert.AreEqual(saldo - 1000, c.Progreso.Saldo);
            Assert.AreEqual(1000, r.CosteDelNombre);

            // Sin con qué pagar no cambia nada, y si el disco falla tampoco se cobra.
            d.lleno = true;
            Assert.AreEqual(ResultadoDeNombre.NoGuardado, r.PonerNombre("Otra"));
            d.lleno = false;
            Assert.IsTrue(r.Nombre == "Ana 13" && c.Progreso.Saldo == saldo - 1000);
            while (c.Progreso.Saldo >= 1000) Assert.AreEqual(ResultadoDeNombre.Listo, r.PonerNombre(r.Nombre == "Ana 13" ? "Ana 14" : "Ana 13"));
            string quedo = r.Nombre;
            int resto = c.Progreso.Saldo;
            Assert.AreEqual(ResultadoDeNombre.SinSaldo, r.PonerNombre("Beto"));
            Assert.IsTrue(r.Nombre == quedo && c.Progreso.Saldo == resto);

            // Al volver a abrir el juego sigue todo: cuenta, nombre y lo que cuesta cambiarlo.
            c = Todo(d);
            Assert.IsTrue(c.Ranking.Listo && c.Ranking.Nombre == quedo && c.Ranking.CosteDelNombre == 1000);
            c.Ranking.Abrir(Viaje.Historia, x => t = x);
            Assert.AreEqual(31, t.Yo.Nivel, "el servicio de prueba olvida: se le vuelve a enviar");
            c.Cuenta.CerrarSesion(_ => { });
            Assert.IsFalse(Todo(d).Ranking.ConCuenta);
        }

        [Test]
        public void ElRankingSePoneAlDiaSolo()
        {
            var d = new DiscoDePrueba();
            Central c = Todo(d);
            Ranking r = c.Ranking;
            TablaDeRanking t = null;
            foreach (Viaje v in Viajes.Todos)
            {
                r.Abrir(v, x => t = x);
                Assert.IsTrue(t.DePrueba && t.Filas.Count == 0, v + ": empieza vacía, sin nombres de relleno");
                Assert.AreEqual(v, t.Viaje);
            }
            Assert.IsNull(t.Yo);
            // Otra persona, que va por delante.
            const int deBeto = 200;
            Central beto = Todo(new DiscoDePrueba());
            GanarHasta(beto.Progreso, 130);
            Assert.IsTrue(beto.Progreso.AbrirGratis(2));
            for (int i = 131; i <= deBeto; i++) Ganar(beto.Progreso, i);
            for (int i = 1; i <= 20; i++) { GanarTerror(beto.Progreso, i); Ganar(beto.Progreso, Viaje.Futuro, i); }
            Assert.AreEqual(ResultadoDeNombre.Listo, beto.Ranking.PonerNombre("Beto"));
            foreach (Viaje v in Viajes.Todos) c.RankingDePrueba.Enviar(v, "beto", beto.Ranking.Mia(v), _ => { });

            GanarHasta(c.Progreso, 30);
            Vincular(c);
            Assert.AreEqual(ResultadoDeNombre.Listo, r.PonerNombre(" Ana  R. "));
            Assert.AreEqual("Ana R.", r.Nombre);
            foreach (Viaje v in Viajes.Todos) Assert.IsFalse(r.Pendiente(v));
            r.Abrir(Viaje.Historia, x => t = x);
            Assert.AreEqual(2, t.Filas.Count);
            FilaDeRanking yo = t.Filas.Single(f => f.SoyYo);
            Assert.AreSame(yo, t.Yo);
            Assert.AreEqual(31, yo.Nivel);
            Assert.AreEqual("ruta13", yo.Vehiculo);
            Assert.AreEqual(2, yo.Puesto);

            // Sin red no se pierde nada y al volver se envía lo de ahora.
            c.RankingDePrueba.HayRed = false;
            for (int i = 31; i <= 35; i++) Ganar(c.Progreso, i);
            GanarTerror(c.Progreso, 1);
            Ganar(c.Progreso, Viaje.Futuro, 1);
            c.Progreso.Equipar("brisa");
            foreach (Viaje v in Viajes.Todos) Assert.IsTrue(r.Pendiente(v));
            r.Abrir(Viaje.Historia, x => t = x);
            Assert.IsTrue(t.SinRed && t.Filas.Count == 2, "enseña lo último que se vio");
            string guardado = c.Progreso.Exportar();
            Assert.AreEqual(guardado, Abrir(d).Exportar());
            c.RankingDePrueba.HayRed = true;
            c.AlVolver();
            foreach (Viaje v in Viajes.Todos) Assert.IsFalse(r.Pendiente(v));
            r.Abrir(Viaje.Historia, x => t = x);
            Assert.IsTrue(t.Yo.Ganados == 35 && t.Yo.Vehiculo == "brisa" && !t.SinRed);
            foreach (Viaje v in new[] { Viaje.Curva32, Viaje.Futuro })
            {
                r.Abrir(v, x => t = x);
                Assert.AreEqual(2, t.Yo.Nivel);
            }
            r.PonerNombre("Ana 13");
            r.Abrir(Viaje.Curva32, x => t = x);
            Assert.AreEqual("Ana 13", t.Yo.Nombre);

            // Quien pasa a Beto queda de primero.
            for (int i = 2; i <= 130; i++) if (!c.Progreso.Ganado(Progreso.IdHistoria(i))) Ganar(c.Progreso, i);
            Assert.IsTrue(c.Progreso.AbrirGratis(2));
            for (int i = 131; i <= deBeto + 1; i++) Ganar(c.Progreso, i);
            r.Abrir(Viaje.Historia, x => t = x);
            Assert.IsTrue(t.Yo.Puesto == 1 && t.Filas[1].Nombre == "Beto");

            // Borrar la partida la saca de todas las tablas, aunque en ese momento no haya red.
            c.RankingDePrueba.HayRed = false;
            c.Progreso.Eliminar();
            c.RankingDePrueba.HayRed = true;
            c.AlVolver();
            foreach (Viaje v in Viajes.Todos)
            {
                r.Abrir(v, x => t = x);
                Assert.AreEqual(1, t.Filas.Count);
            }
            Assert.IsNull(r.Nombre);
        }

        /// <summary>Un servicio que contesta tarde: no se envía dos veces a la vez y lo ganado mientras tanto sale después.</summary>
        sealed class RankingLento : IServicioRanking
        {
            public readonly List<(FilaDeRanking fila, Action<bool> listo)> Envios = new List<(FilaDeRanking, Action<bool>)>();
            public bool Recuerda => true;
            public void Enviar(Viaje viaje, string jugador, FilaDeRanking fila, Action<bool> listo) => Envios.Add((fila, listo));
            public void Pedir(Viaje viaje, string jugador, Action<TablaDeRanking> listo) => listo(null);
            public void Borrar(string jugador, Action<bool> listo) => listo(true);
        }

        [Test]
        public void ElRankingLentoNoRepiteEnvios()
        {
            var d = new DiscoDePrueba();
            Progreso p = Abrir(d);
            var lento = new RankingLento();
            var nube = new CuentaSimulada();
            new Vinculacion(p, nube).Vincular(Proveedor.Google, _ => { });
            var r = new Ranking(p, lento, nube);
            r.PonerNombre("Ana");
            Ganar(p, 1);
            Ganar(p, 2);
            Ganar(p, 3);
            Assert.AreEqual(1, lento.Envios.Count);
            lento.Envios[0].listo(true);
            Assert.AreEqual(2, lento.Envios.Count);
            Assert.AreEqual(3, lento.Envios[1].fila.Ganados);
            Assert.IsTrue(r.Pendiente(Viaje.Historia));
            d.lleno = true; // confirmado, pero sin sitio para apuntarlo: se queda pendiente y no se envía en bucle
            lento.Envios[1].listo(true);
            Assert.AreEqual(2, lento.Envios.Count);
            d.lleno = false;
            TablaDeRanking t = null;
            r.Abrir(Viaje.Historia, x => t = x);
            lento.Envios[2].listo(false);
            Assert.IsTrue(t.SinRed && t.Filas.Count == 0 && t.Yo.Ganados == 3);
        }

        // ---- Ajustes, textos y radio ----

        [Test]
        public void LosAjustesSeGuardanAparte()
        {
            var d = new DiscoDePrueba();
            var a = new Ajustes("/datos/ajustes.json", "pt-BR", d);
            Assert.AreEqual("pt", a.Idioma);
            int cambios = 0;
            a.Cambio += () => cambios++;
            a.Musica = 0.25f;
            a.Musica = 0.25f;
            a.Voz = 7;
            a.Vibracion = false;
            a.Idioma = "en";
            Assert.AreEqual(3, cambios, "el volumen de voz ya estaba en 1");
            a = new Ajustes("/datos/ajustes.json", "es", d);
            Assert.AreEqual("en", a.Idioma);
            Assert.AreEqual(0.25f, a.Musica);
            Assert.AreEqual(1f, a.Voz);
            Assert.IsFalse(a.Vibracion);
            Assert.AreEqual("en", new Ajustes("/otro.json", "fr", d).Idioma);
            Assert.AreEqual("es", new Ajustes("/otro.json", null, d).Idioma);
        }

        [Test]
        public void LosTextosEstanCompletosEnTresIdiomas()
        {
            Textos.Cargar(Archivos.Recurso("textos.json"));
            string antes = Textos.Idioma;
            var datos = new Regex(@"\{\d\}");
            try
            {
                foreach (string clave in Textos.Claves)
                {
                    string marcas = null;
                    foreach (string i in Ajustes.Idiomas)
                    {
                        Textos.Idioma = i;
                        string t = Textos.De(clave);
                        Assert.IsTrue(t.Trim() == t && t.Length > 0, clave + " " + i);
                        Assert.IsFalse(t.Contains("—") || t.Contains("  "), clave + " " + i);
                        string m = string.Concat(datos.Matches(t).Cast<Match>().Select(x => x.Value).Distinct().OrderBy(x => x));
                        Assert.AreEqual(marcas ?? (marcas = m), m, clave + " " + i);
                    }
                    if (clave.EndsWith(".uno")) Assert.IsTrue(Textos.Existe(clave.Substring(0, clave.Length - 4)), clave);
                }
                foreach (Vehiculo v in Eco.Vehiculos) Assert.IsTrue(Textos.Existe("vehiculo." + v.Id + ".descripcion"));
                // Van en sitios estrechos: más largos, la letra se encoge hasta no leerse en el teléfono.
                foreach ((string clave, int letras) in new[] { ("tienda.sin_red", 16), ("llegada.capitulo", 24), ("singiros.ya_usados", 26), ("tablero.saltar", 10), ("radio.sin_oir", 10), ("radio.nuevo", 10) })
                    foreach (string i in Ajustes.Idiomas)
                    {
                        Textos.Idioma = i;
                        Assert.LessOrEqual(Textos.De(clave, 10).Length, letras, clave + " " + i);
                    }
                for (int c = 1; c <= 10; c++)
                    foreach (string k in new[] { "capitulo." + c + ".nombre", "capitulo." + c + ".intro", "postal." + Progreso.IdExtra(c) + ".titulo", "postal." + Progreso.IdExtra(c) + ".texto" })
                        Assert.IsTrue(Textos.Existe(k), k);
                Textos.Idioma = "es";
                Assert.AreEqual("1 giro", Textos.De("tablero.giros", 1));
                Assert.AreEqual("18 giros", Textos.De("tablero.giros", 18));
                Assert.AreEqual("1.840 monedas", Textos.De("comun.monedas", 1840));
                int avisos = 0;
                Action a = () => avisos++;
                Textos.CambioDeIdioma += a;
                Textos.Idioma = "en";
                Textos.Idioma = "en";
                Textos.Idioma = "xx";
                Textos.CambioDeIdioma -= a;
                Assert.AreEqual(1, avisos);
                Assert.AreEqual("1,840 coins", Textos.De("comun.monedas", 1840));
                Assert.AreEqual("[no.existe]", Textos.De("no.existe"));
            }
            finally { Textos.Idioma = antes; }
        }

        [Test]
        public void LaRadioCuentaElViajeEnOrden()
        {
            var d = new DiscoDePrueba();
            Central c = Todo(d);
            Radio r = c.Radio;
            IReadOnlyList<Mensaje> historia = r.MensajesDe(Viaje.Historia), curva = r.MensajesDe(Viaje.Curva32), futuro = r.MensajesDe(Viaje.Futuro);
            Assert.AreEqual(60, historia.Count(m => !m.Suelta));
            Assert.AreEqual(267, historia.Count(m => m.Suelta));
            Assert.AreEqual(17, curva.Count(m => !m.Suelta));
            Assert.AreEqual(11, futuro.Count(m => !m.Suelta));
            Assert.GreaterOrEqual(futuro.Count(m => m.Suelta), 25, "casi una cada tres niveles");
            Mensaje[] todos = historia.Concat(curva).Concat(futuro).ToArray();
            Assert.AreEqual(todos.Length, todos.Select(m => m.Id).Distinct().Count());
            Assert.AreEqual(todos.Length, todos.Select(m => m.Nivel + m.Momento).Distinct().Count());
            foreach (Mensaje m in todos)
            {
                Assert.AreEqual(Archivos.Tablero(m.Nivel).Capitulo, m.Capitulo, m.Id);
                Assert.IsTrue(Textos.Existe(m.ClaveTitulo), m.ClaveTitulo);
                Assert.IsTrue(m.Frases.Count > 0 && (!m.Suelta || m.Frases.Count == 1), m.Id);
                foreach (Frase f in m.Frases) Assert.IsTrue(Textos.Existe(f.Clave) && Textos.Existe(f.ClaveVoz) && f.Segundos < 9, f.Clave);
            }
            // Cada capítulo, de los tres viajes, empieza con una llamada; y cada temporada se cierra con otra.
            for (int k = 1; k <= 55; k++) Assert.IsTrue(historia.Any(m => !m.Suelta && m.Capitulo == k && m.Momento == Momento.AlEntrar), "capítulo " + k);
            for (int k = 1; k <= 15; k++) Assert.IsTrue(curva.Any(m => !m.Suelta && m.Capitulo == k && m.Nivel == Progreso.IdTerror(k * 10 - 9)), "curva " + k);
            for (int k = 1; k <= 10; k++) Assert.IsTrue(futuro.Any(m => !m.Suelta && m.Capitulo == k && m.Nivel == Progreso.IdFuturo(k * 10 - 9)), "futuro " + k);
            foreach (string fin in new[] { "N130", "N300", "N700", "N1000", "T100", "T150", "F100" }) Assert.IsTrue(todos.Any(m => !m.Suelta && m.Nivel == fin && m.Momento == Momento.AlLlegar), fin);
            foreach (IReadOnlyList<Mensaje> viaje in new[] { historia, curva, futuro })
            {
                int[] orden = viaje.Select(m => Archivos.Tablero(m.Nivel).Numero).ToArray();
                CollectionAssert.AreEqual(orden.OrderBy(x => x), orden);
            }
            // Cada capítulo abre con la frase del documento, salvo el 10: la suya es la del regreso.
            for (int k = 1; k <= 9; k++) Assert.IsTrue(r.Buscar("c" + k.ToString("00")).Frases[0].DelDocumento);
            Assert.IsTrue(r.Buscar("regreso").Frases[0].DelDocumento && r.Buscar("llamada").Frases[0].DelDocumento);

            Mensaje a = r.Para("N001", Momento.AlEntrar);
            Assert.AreEqual("llamada", a.Id);
            Assert.AreEqual(EstadoMensaje.Nuevo, r.Estado(a));
            r.Omitido(a);
            Assert.AreEqual(1, r.SinOir(Viaje.Historia));
            Assert.IsNull(r.Para("N001", Momento.AlEntrar));
            c = Todo(d);
            a = c.Radio.Buscar("llamada");
            Assert.AreEqual(EstadoMensaje.Omitido, c.Radio.Estado(a));
            c.Radio.Oido(a);
            c.Radio.Omitido(a);
            Assert.AreEqual(EstadoMensaje.Oido, c.Radio.Estado(a));
            Assert.AreEqual(0, c.Radio.SinOir(Viaje.Historia));
            Assert.IsNull(c.Radio.Para("N016", Momento.AlEntrar));
            Assert.AreEqual("Nivel 4", r.Buscar("n004").Titulo);
            // Uno que llegó en una versión nueva a un nivel ya ganado: está en Radio, y suena si se repite el nivel.
            Assert.AreEqual(EstadoMensaje.Bloqueado, c.Radio.Estado(c.Radio.Buscar("n003")));
            GanarHasta(c.Progreso, 3);
            Assert.AreEqual(EstadoMensaje.Nuevo, c.Radio.Estado(c.Radio.Buscar("n003")));
            a = c.Radio.Para("N003", Momento.AlEntrar);
            c.Radio.Oido(a);
            Assert.AreEqual(EstadoMensaje.Oido, c.Radio.Estado(a));
            Assert.AreEqual("El radio de papá", r.Buscar("c01").Titulo);
        }

        [Test]
        public void LasHojasTienenLosTreceNombres()
        {
            Radio r = Todo(new DiscoDePrueba()).Radio;
            Textos.Cargar(Archivos.Recurso("textos.json"));
            string antes = Textos.Idioma;
            try
            {
                int[] hojas = { 11, 13, 15, 17, 17, 22, 24, 27, 32, 40, 45, 55, 100 };
                Assert.AreEqual(hojas.Length, Radio.Nombres.Count);
                foreach (string i in new[] { "es", "en", "pt" })
                {
                    Textos.Idioma = i;
                    foreach (Viaje v in new[] { Viaje.Curva32, Viaje.Futuro })
                    {
                        foreach (Hoja h in r.Hojas(v)) Assert.IsTrue(h.Texto.Length > 15 && h.Texto.Length <= 150 && h.Texto[0] != '[', h.Nivel + " " + i + " " + h.Texto.Length);
                        Assert.AreEqual(Viajes.Niveles(v), r.Hojas(v).Select(h => h.Texto).Distinct().Count());
                        foreach (Hoja h in r.Hojas(v)) Assert.IsTrue(v == Viaje.Futuro ? h.Fecha.Length > 2 && h.Fecha.Length <= 34 && h.Fecha[0] != '[' : h.Fecha == null, h.Nivel + " " + i + " " + h.Fecha);
                    }
                    for (int k = 0; k < hojas.Length; k++) StringAssert.Contains(Radio.Nombres[k], r.Hojas(Viaje.Curva32)[hojas[k] - 1].Texto, i);
                    // En la última llamada se dicen todos.
                    string todos = string.Join(" ", r.Buscar("t100").Frases.Select(f => f.Texto));
                    foreach (string n in Radio.Nombres) StringAssert.Contains(n, todos);
                    foreach (string p in Progreso.TodasLasPostales) Assert.IsTrue(Textos.Existe("postal." + p + ".titulo") && Textos.Existe("postal." + p + ".texto"), p);
                    for (int k = 1; k <= 55; k++) Assert.IsTrue(Textos.Existe("capitulo." + k + ".nombre") && Textos.Existe("capitulo." + k + ".intro"), "capítulo " + k);
                    for (int k = 1; k <= 15; k++) Assert.IsTrue(Textos.Existe("curva." + k + ".nombre") && Textos.Existe("curva." + k + ".intro"), "curva " + k);
                    for (int k = 1; k <= 10; k++) Assert.IsTrue(Textos.Existe("futuro." + k + ".nombre") && Textos.Existe("futuro." + k + ".intro"), "futuro " + k);
                }
                Assert.AreEqual(17, Progreso.TodasLasPostales.Count);
            }
            finally { Textos.Idioma = antes; }
        }

        [Test]
        public void LaHoraDelViaje()
        {
            Assert.AreEqual("23:57", HoraDelViaje.De(Archivos.Tablero("N001")));
            Assert.AreEqual("23:58", HoraDelViaje.De(Archivos.Tablero("N001"), true));
            Assert.AreEqual("00:00", HoraDelViaje.De(Archivos.Tablero("N004")));
            Assert.AreEqual("00:45", HoraDelViaje.De(Archivos.Tablero("N049")));
            Assert.AreEqual("02:07", HoraDelViaje.De(Archivos.Tablero("N130"), true));
            foreach (string id in new[] { "T001", "T150" }) Assert.AreEqual("03:32", HoraDelViaje.De(Archivos.Tablero(id)));
            foreach (string id in new[] { "F001", "F100" }) Assert.AreEqual("30:13", HoraDelViaje.De(Archivos.Tablero(id), true), "una hora que no existe");
        }
    }
}
