using System;
using System.Collections.Generic;
using System.Globalization;

namespace Ruta13.Nucleo
{
    public enum TipoGiro
    {
        /// <summary>La pieza se movió y costó un movimiento.</summary>
        Aceptado,
        /// <summary>Carretera fija: suena el tope y no cobra.</summary>
        Fija,
        /// <summary>Ya no quedan movimientos.</summary>
        SinGiros,
        /// <summary>El nivel ya está ganado: controles desactivados.</summary>
        YaGanado,
        /// <summary>Terreno sin carretera, fuera del tablero o algo que esa losa no sabe hacer: no pasa nada.</summary>
        Invalida,
        /// <summary>Losa agrietada que ya usó su único movimiento: solo la suelta Deshacer.</summary>
        Trabada
    }

    /// <summary>Cómo quedó una losa después de un movimiento.</summary>
    public readonly struct Cambio
    {
        /// <summary>Celda donde estaba y celda donde quedó: solo se diferencian en las losas que se deslizan.</summary>
        public readonly int De, A;
        /// <summary>Cuartos de vuelta: 1 a la derecha, -1 a la izquierda, 0 si se deslizó.</summary>
        public readonly int Cuartos;
        internal Cambio(int de, int a, int cuartos)
        {
            De = de;
            A = a;
            Cuartos = cuartos;
        }
    }

    /// <summary>Qué pasó al mover una losa.</summary>
    public readonly struct ResultadoGiro
    {
        public readonly TipoGiro Tipo;
        public readonly int Celda;
        public readonly Accion Accion;
        public readonly int GirosRestantes;
        /// <summary>Este movimiento completó la ruta (también si era el último).</summary>
        public readonly bool Gano;
        /// <summary>El tramo unido al bus creció: toca el sonido de conexión.</summary>
        public readonly bool EnlaceUtil;
        /// <summary>Alguna de las losas que se movieron quedó unida por todos sus lados, esté o no unida al bus.</summary>
        public readonly bool Encajo;
        /// <summary>Acercó a la solución más corta. Si es falso cuenta como error.</summary>
        public readonly bool Acerco;
        public bool Aceptado => Tipo == TipoGiro.Aceptado;

        internal ResultadoGiro(TipoGiro tipo, int celda, Accion accion, int restantes, bool gano = false, bool enlace = false, bool encajo = false, bool acerco = false)
        {
            Tipo = tipo;
            Celda = celda;
            Accion = accion;
            GirosRestantes = restantes;
            Gano = gano;
            EnlaceUtil = enlace;
            Encajo = encajo;
            Acerco = acerco;
        }
    }

    public enum MotivoPista
    {
        /// <summary>Hay pista: se puede cobrar y marcar <see cref="EstadoPista.Celda"/>.</summary>
        Disponible,
        /// <summary>Hay solución, pero pide más movimientos de los que quedan. Avisar antes de cobrar.</summary>
        NoAlcanzanLosGiros,
        /// <summary>Una losa agrietada se gastó mal: hay que deshacer o reiniciar.</summary>
        SinSolucion,
        YaGanado
    }

    /// <summary>Respuesta de la pista. No cambia nada del intento ni cobra.</summary>
    public readonly struct EstadoPista
    {
        public readonly MotivoPista Motivo;
        /// <summary>Próxima losa que conviene mover, o -1.</summary>
        public readonly int Celda;
        /// <summary>Qué hacerle.</summary>
        public readonly Accion Accion;
        /// <summary>Cuántas veces seguidas.</summary>
        public readonly int Veces;
        /// <summary>Movimientos que pide la solución más corta desde aquí, o -1.</summary>
        public readonly int Necesarios;
        public readonly int Restantes;
        public bool Disponible => Motivo == MotivoPista.Disponible;
        /// <summary>Cuántos movimientos faltan para que la solución quepa (0 si cabe).</summary>
        public int Faltan => Necesarios > Restantes ? Necesarios - Restantes : 0;

        internal EstadoPista(MotivoPista motivo, Paso paso, int necesarios, int restantes)
        {
            Motivo = motivo;
            Celda = motivo == MotivoPista.Disponible ? paso.Celda : -1;
            Accion = paso.Accion;
            Veces = paso.Veces;
            Necesarios = necesarios;
            Restantes = restantes;
        }
    }

    /// <summary>Una partida de un nivel: dónde y cómo está cada losa, movimientos, ayudas e historial.</summary>
    public sealed class Intento
    {
        const int Formato = 2;
        /// <summary>Lo que suma cada «+1 giro».</summary>
        public const int GirosDeAyuda = 1;

        public Nivel Nivel { get; }
        /// <summary>Qué hay ahora en cada celda: las losas sueltas cambian de sitio.</summary>
        public IReadOnlyList<Clase> Clases { get; }
        public IReadOnlyList<int> Mascaras { get; }
        /// <summary>Con cuántos movimientos se juega: los del nivel, los de los paquetes y los que se hayan sumado.</summary>
        public int Limite => Nivel.Limite + Bono + GirosExtra;
        public int GirosRestantes => Limite - historial.Count;
        /// <summary>Los que cuentan para la marca: los deshechos no suman.</summary>
        public int GirosUsados => historial.Count;
        public int GirosExtra { get; private set; }
        /// <summary>Movimientos de más que dan los paquetes comprados. Siguen al volver a empezar.</summary>
        public int Bono { get; private set; }
        public bool Ganado => Trazo.Completa;
        public bool ExtraUsado => GirosExtra > 0;
        public bool PuedeDeshacer => historial.Count > 0 && !Ganado;
        /// <summary>Sin movimientos y sin llegar: ofrecer reiniciar, deshacer o +1.</summary>
        public bool Agotado => GirosRestantes <= 0 && !Ganado;
        /// <summary>Todos los movimientos aceptados en el intento, incluidos los que se deshicieron.</summary>
        public int Toques { get; private set; }
        /// <summary>Movimientos que no acercaron a la solución más corta (deshacerlos no los borra).</summary>
        public int Errores { get; private set; }
        public int PistasUsadas { get; private set; }
        public int DeshacerUsados { get; private set; }
        /// <summary>
        /// Celda que sigue señalada por la última pista cobrada, o -1. Dura mientras a esa losa le falten movimientos
        /// para la solución, aunque se toquen otras o se deshaga. Se guarda con el intento: leerla al montar el
        /// tablero, después de cada movimiento y después de deshacer basta para pintarla siempre bien.
        /// </summary>
        public int PistaMarcada { get; private set; } = -1;
        /// <summary>Hacia dónde pide moverla la pista señalada.</summary>
        public Accion PistaAccion => PistaMarcada >= 0 && PasoDe(PistaMarcada, out Paso p) ? p.Accion : Accion.Derecha;
        public Trazo Trazo { get; private set; }
        /// <summary>Movimientos hechos, del primero al último. La celda es la que tenía la losa antes de moverse.</summary>
        public IReadOnlyList<(int celda, Accion accion)> Historial { get; }
        /// <summary>Losas que cambiaron con el último movimiento (o con el último Deshacer).</summary>
        public IReadOnlyList<Cambio> Cambios { get; }
        /// <summary>Resuelto con el mínimo del nivel: insignia.</summary>
        public bool ConMinimo => Ganado && GirosUsados <= Nivel.Minimo;
        /// <summary>La losa agrietada de esa celda ya usó su movimiento.</summary>
        public bool Gastada(int celda) => Nivel.Dentro(celda) && gastadas[celda];
        /// <summary>Movimientos de la solución más corta desde aquí, o -1 si ya no la hay sin deshacer.</summary>
        public int Minimo => solucion.Minimo;
        /// <summary>Cuántas losas no están como las pide la ruta. Es para decir cuántas: cuáles solo lo dice la pista.</summary>
        public int MalPuestas => Ganado ? 0 : Solucionador.MalPuestas(Nivel, clases, mascaras);

        readonly Clase[] clases;
        readonly int[] mascaras;
        readonly bool[] gastadas;
        readonly List<(int celda, Accion accion)> historial = new List<(int, Accion)>();
        readonly List<Cambio> cambios = new List<Cambio>();
        Solucion solucion;

        /// <param name="bono">Movimientos de más que dan los paquetes.</param>
        public Intento(Nivel nivel, int bono = 0)
        {
            Nivel = nivel ?? throw new ArgumentNullException(nameof(nivel));
            Bono = Math.Max(0, bono);
            clases = new Clase[nivel.Celdas];
            mascaras = new int[nivel.Celdas];
            gastadas = new bool[nivel.Celdas];
            Clases = Array.AsReadOnly(clases);
            Mascaras = Array.AsReadOnly(mascaras);
            Historial = historial.AsReadOnly();
            Cambios = cambios.AsReadOnly();
            Colocar();
        }

        /// <summary>Lo que se le puede pedir a la losa de esa celda. Vacío si no se mueve (o si ya se trabó).</summary>
        public void Opciones(int celda, List<Accion> donde)
        {
            donde.Clear();
            if (Ganado || !Nivel.Dentro(celda) || !Nivel.SeMueve(clases[celda]) || gastadas[celda]) return;
            if (Nivel.SeElige) donde.Add(Accion.Izquierda);
            donde.Add(Accion.Derecha);
            if (clases[celda] != Clase.Suelta) return;
            for (Accion a = Accion.Norte; a <= Accion.Oeste; a++)
                if (Hueco(celda, a) >= 0) donde.Add(a);
        }

        /// <summary>Gira 90° a la derecha la losa tocada.</summary>
        public ResultadoGiro Girar(int celda) => Mover(celda, Accion.Derecha);

        /// <summary>Mueve una losa. Primero mira la conexión: completar la ruta con el último movimiento gana.</summary>
        public ResultadoGiro Mover(int celda, Accion accion)
        {
            ResultadoGiro No(TipoGiro t) => new ResultadoGiro(t, celda, accion, GirosRestantes);
            if (Ganado) return No(TipoGiro.YaGanado);
            if (!Nivel.Dentro(celda) || !Nivel.TieneVia(clases[celda])) return No(TipoGiro.Invalida);
            if (!Nivel.SeMueve(clases[celda])) return No(TipoGiro.Fija);
            if (accion != Accion.Derecha && !Nivel.SeElige || accion >= Accion.Norte && Hueco(celda, accion) < 0) return No(TipoGiro.Invalida);
            if (gastadas[celda]) return No(TipoGiro.Trabada);
            if (GirosRestantes <= 0) return No(TipoGiro.SinGiros);

            int unidas = Trazo.Camino.Count, antes = solucion.Minimo;
            Aplicar(celda, accion, 1);
            if (clases[celda] == Clase.Fragil) gastadas[celda] = true;
            historial.Add((celda, accion));
            Toques++;
            Recalcular();
            RevisarMarca();
            bool acerco = solucion.Existe && (antes < 0 || solucion.Minimo < antes), encajo = false;
            foreach (Cambio c in cambios) encajo |= Trazador.Encajada(Nivel, clases, mascaras, c.A);
            if (!acerco) Errores++;
            return new ResultadoGiro(TipoGiro.Aceptado, celda, accion, GirosRestantes, Ganado, Trazo.Camino.Count > unidas, encajo, acerco);
        }

        /// <summary>Devuelve el último movimiento y lo recupera.</summary>
        public bool Deshacer(out int celda)
        {
            celda = -1;
            if (!PuedeDeshacer) return false;
            Accion accion;
            (celda, accion) = historial[historial.Count - 1];
            historial.RemoveAt(historial.Count - 1);
            if (accion >= Accion.Norte) Aplicar(Mascara.Vecina(Nivel, celda, accion - Accion.Norte), Accion.Norte + Mascara.Opuesta(accion - Accion.Norte), 1);
            else Aplicar(celda, accion, -1);
            gastadas[celda] = false;
            DeshacerUsados++;
            Recalcular();
            RevisarMarca();
            return true;
        }

        void Aplicar(int celda, Accion accion, int sentido)
        {
            cambios.Clear();
            if (accion >= Accion.Norte)
            {
                int a = Mascara.Vecina(Nivel, celda, accion - Accion.Norte);
                (clases[a], clases[celda]) = (clases[celda], clases[a]);
                (mascaras[a], mascaras[celda]) = (mascaras[celda], 0);
                cambios.Add(new Cambio(celda, a, 0));
                return;
            }
            int giro = (accion == Accion.Derecha ? 1 : -1) * sentido, g = Nivel.CadenaDe(celda);
            Voltear(celda, giro);
            if (g < 0) return;
            IReadOnlyList<int> l = Nivel.Cadenas[g];
            int vecina = Nivel.SeElige ? -giro : giro; // en el terror las amarradas giran al revés
            for (int i = 0; i < l.Count; i++)
                if (i > 0 && l[i - 1] == celda || i + 1 < l.Count && l[i + 1] == celda) Voltear(l[i], vecina);
        }

        void Voltear(int celda, int cuartos)
        {
            mascaras[celda] = Mascara.Girar(mascaras[celda], cuartos);
            cambios.Add(new Cambio(celda, celda, cuartos));
        }

        int Hueco(int celda, Accion a)
        {
            int v = a < Accion.Norte || clases[celda] != Clase.Suelta ? -1 : Mascara.Vecina(Nivel, celda, a - Accion.Norte);
            return v >= 0 && clases[v] == Clase.Hueco ? v : -1;
        }

        /// <summary>Suma movimientos al intento, las veces que haga falta. Nunca después de ganar.</summary>
        public bool AgregarGiros(int cuantos = GirosDeAyuda)
        {
            if (cuantos <= 0 || Ganado) return false;
            GirosExtra += cuantos;
            return true;
        }

        /// <summary>Compró un paquete con el nivel a medias: el giro de más vale ya. Nunca quita.</summary>
        public bool SubirBono(int bono)
        {
            if (bono <= Bono || Ganado) return false;
            Bono = bono;
            return true;
        }

        /// <summary>Tablero original con su límite y el bono de los paquetes. Se pierden los movimientos extra; empieza otro intento.</summary>
        public void Reiniciar()
        {
            historial.Clear();
            cambios.Clear();
            GirosExtra = Toques = Errores = PistasUsadas = DeshacerUsados = 0;
            PistaMarcada = -1;
            Colocar();
        }

        /// <summary>
        /// Dice qué losa mover, sin moverla ni cobrar. Si la solución ya no cabe en los movimientos restantes lo dice
        /// aquí, antes de gastar la ayuda. Es la primera del trayecto, o la que ya está marcada si todavía le falta.
        /// </summary>
        public EstadoPista Pista()
        {
            if (Ganado) return new EstadoPista(MotivoPista.YaGanado, default, 0, GirosRestantes);
            if (!solucion.Existe) return new EstadoPista(MotivoPista.SinSolucion, default, -1, GirosRestantes);
            if (PistaMarcada < 0 || !PasoDe(PistaMarcada, out Paso p)) p = solucion.Pasos[0]; // repetir una pista no se paga dos veces
            return new EstadoPista(solucion.Minimo > GirosRestantes ? MotivoPista.NoAlcanzanLosGiros : MotivoPista.Disponible, p, solucion.Minimo, GirosRestantes);
        }

        /// <summary>Llamar cuando la pista ya se cobró: la deja señalada (y guardada) hasta que la losa quede en su sitio.</summary>
        public int MarcarPista()
        {
            EstadoPista p = Pista();
            if (!p.Disponible) return -1;
            if (PistaMarcada != p.Celda) PistasUsadas++;
            return PistaMarcada = p.Celda;
        }

        /// <summary>Lo pagado sigue valiendo: la marca solo se quita cuando esa losa ya no pide más, y si se desliza va con ella.</summary>
        void RevisarMarca()
        {
            if (PistaMarcada < 0) return;
            foreach (Cambio c in cambios)
                if (c.De == PistaMarcada && c.A != c.De)
                {
                    PistaMarcada = c.A;
                    break;
                }
            if (solucion.Existe && !PasoDe(PistaMarcada, out _)) PistaMarcada = -1;
        }

        bool PasoDe(int celda, out Paso paso)
        {
            foreach (Paso p in solucion.Pasos)
                if (p.Celda == celda)
                {
                    paso = p;
                    return true;
                }
            paso = default;
            return false;
        }

        // ---- Guardado ----

        /// <summary>Texto corto con todo el intento. Va firmado con una suma: un dato tocado o cortado no se carga.</summary>
        public string Guardar()
        {
            var giros = new int[historial.Count];
            for (int i = 0; i < giros.Length; i++) giros[i] = historial[i].celda * 8 + (int)historial[i].accion;
            var datos = new Dictionary<string, object>
            {
                ["formato"] = Formato,
                ["nivel"] = Nivel.Id,
                ["tablero"] = Huella(),
                ["giros"] = giros,
                ["extra"] = GirosExtra,
                ["bono"] = Bono,
                ["toques"] = Toques,
                ["errores"] = Errores,
                ["pistas"] = PistasUsadas,
                ["deshechos"] = DeshacerUsados,
                ["marca"] = PistaMarcada
            };
            datos["suma"] = Firma(Json.Escribir(datos));
            return Json.Escribir(datos);
        }

        /// <summary>Reconstruye el intento repitiendo los movimientos guardados. Devuelve null si los datos están rotos o son de otro tablero.</summary>
        public static Intento Cargar(Nivel n, string datos)
        {
            if (n == null || string.IsNullOrEmpty(datos)) return null;
            try
            {
                Dictionary<string, object> o = Json.LeerObjeto(datos);
                string suma = Json.Texto(o, "suma");
                o.Remove("suma");
                if (suma != Firma(Json.Escribir(o))) return null;
                if (Json.Entero(o, "formato") != Formato || Json.Texto(o, "nivel") != n.Id) return null;
                int bono = Json.Entero(o, "bono", 0); // hasta la 1.0.0 no había paquetes
                if (bono < 0) return null;
                var i = new Intento(n, bono);
                if (Json.Texto(o, "tablero") != i.Huella()) return null;
                int[] giros = Json.Enteros(o, "giros");
                int extra = Json.Entero(o, "extra"), toques = Json.Entero(o, "toques"), errores = Json.Entero(o, "errores");
                int pistas = Json.Entero(o, "pistas"), deshechos = Json.Entero(o, "deshechos"), marca = Json.Entero(o, "marca");
                if (extra < 0 || pistas < 0 || deshechos < 0 || errores < 0 || errores > toques || toques != giros.Length + deshechos) return null;
                i.GirosExtra = extra;
                foreach (int g in giros)
                    if (g < 0 || (g & 7) > (int)Accion.Oeste || !i.Mover(g >> 3, (Accion)(g & 7)).Aceptado) return null; // ni piezas fijas, ni más de los que había, ni seguir tras ganar
                if (errores < i.Errores) return null;
                i.Toques = toques;
                i.Errores = errores;
                i.PistasUsadas = pistas;
                i.DeshacerUsados = deshechos;
                if (marca >= 0)
                {
                    if (i.solucion.Existe && !i.PasoDe(marca, out _)) return null;
                    i.PistaMarcada = marca;
                }
                return i;
            }
            catch (FormatException)
            {
                return null;
            }
        }

        string Huella()
        {
            var b = new System.Text.StringBuilder();
            b.Append(Nivel.Ancho).Append('x').Append(Nivel.Alto).Append(':').Append(Nivel.Limite).Append(':');
            for (int c = 0; c < Nivel.Celdas; c++) b.Append((char)('a' + (int)Nivel.Clases[c])).Append(Nivel.Mascaras[c].ToString("x"));
            foreach (int p in Nivel.Paradas) b.Append('.').Append(p);
            foreach (IReadOnlyList<int> l in Nivel.Cadenas)
            {
                b.Append(',');
                foreach (int c in l) b.Append('-').Append(c);
            }
            foreach ((int x, int y) in Nivel.Agujeros) b.Append(';').Append(x).Append('-').Append(y);
            return Firma(b.ToString());
        }

        /// <summary>FNV-1a de 64 bits: detecta daños, no protege de quien quiera hacer trampa.</summary>
        static string Firma(string t)
        {
            ulong h = 14695981039346656037UL;
            unchecked
            {
                foreach (char c in t)
                {
                    h = (h ^ (byte)c) * 1099511628211UL;
                    h = (h ^ (byte)(c >> 8)) * 1099511628211UL;
                }
            }
            return h.ToString("x16", CultureInfo.InvariantCulture);
        }

        void Colocar()
        {
            for (int i = 0; i < mascaras.Length; i++)
            {
                clases[i] = Nivel.Clases[i];
                mascaras[i] = Nivel.Mascaras[i];
                gastadas[i] = false;
            }
            Recalcular();
        }

        void Recalcular()
        {
            Trazo = Trazador.Seguir(Nivel, clases, mascaras);
            solucion = Trazo.Completa ? Resuelto : Solucionador.Resolver(Nivel, clases, mascaras, gastadas);
        }

        static readonly Solucion Resuelto = new Solucion(0, Array.Empty<Paso>());
    }
}
