using System;
using System.Collections.Generic;

namespace Ruta13.Nucleo
{
    /// <summary>Un movimiento repetido: qué losa, qué hacerle y cuántas veces.</summary>
    public readonly struct Paso
    {
        public readonly int Celda, Veces;
        public readonly Accion Accion;
        public Paso(int celda, Accion accion, int veces)
        {
            Celda = celda;
            Accion = accion;
            Veces = veces;
        }
        public override string ToString() => Celda + " " + Accion + " x" + Veces;
    }

    /// <summary>La forma más corta de terminar el nivel desde un estado dado.</summary>
    public sealed class Solucion
    {
        public static readonly Solucion Ninguna = new Solucion(-1, Array.Empty<Paso>());

        public bool Existe => Minimo >= 0;
        /// <summary>Movimientos que faltan. 0 si ya está resuelto, -1 si ya no hay forma sin deshacer.</summary>
        public int Minimo { get; }
        /// <summary>Losas por mover, en el orden en que pasa el bus.</summary>
        public IReadOnlyList<Paso> Pasos { get; }

        internal Solucion(int minimo, IReadOnlyList<Paso> pasos)
        {
            Minimo = minimo;
            Pasos = pasos;
        }
    }

    /// <summary>
    /// Movimientos que faltan desde el estado actual. Cada tablero tiene una sola solución (lo comprueba el
    /// generador y, por su lado, las pruebas), así que basta con medir a qué distancia está cada losa de su sitio.
    /// Las amarradas se miran en grupo.
    /// </summary>
    public static class Solucionador
    {
        /// <param name="gastadas">Losas agrietadas que ya usaron su movimiento, o null.</param>
        public static Solucion Resolver(Nivel n, IReadOnlyList<Clase> clases, IReadOnlyList<int> mascaras, bool[] gastadas = null)
        {
            Trazador.Comprobar(n, clases, mascaras);
            var pasos = new List<Paso>();
            int total = 0;
            var hecha = new bool[n.Cadenas.Count];
            foreach (int celda in Orden(n))
            {
                int g = n.CadenaDe(celda);
                if (g >= 0)
                {
                    if (hecha[g]) continue;
                    hecha[g] = true;
                    total += Cadena(n, n.Cadenas[g], mascaras, pasos);
                    continue;
                }
                int desde = celda;
                if (n.clasesFin[celda] == Clase.Suelta)
                {
                    total += Deslizar(n, clases, celda, pasos, out desde);
                    if (desde < 0) return Solucion.Ninguna;
                }
                int fin = n.mascarasFin[celda], giros = Giros(n, n.clasesFin[celda], mascaras[desde], fin, out Accion a);
                if (giros == 0) continue;
                if (n.clasesFin[celda] == Clase.Fragil && (giros > 1 || gastadas != null && gastadas[celda])) return Solucion.Ninguna;
                pasos.Add(new Paso(celda, a, giros));
                total += giros;
            }
            return new Solucion(total, pasos);
        }

        /// <summary>Movimientos que faltan, o -1.</summary>
        public static int Minimo(Nivel n, IReadOnlyList<Clase> clases, IReadOnlyList<int> mascaras, bool[] gastadas = null) => Resolver(n, clases, mascaras, gastadas).Minimo;

        /// <summary>
        /// Losas que no están como en la solución. No es lo mismo que los pasos: dos amarradas mal puestas se
        /// arreglan con un solo toque, y una suelta pide varios.
        /// </summary>
        public static int MalPuestas(Nivel n, IReadOnlyList<Clase> clases, IReadOnlyList<int> mascaras)
        {
            int mal = 0;
            foreach (int c in Orden(n))
            {
                bool bien = clases[c] == n.clasesFin[c] && (mascaras[c] == n.mascarasFin[c] || clases[c] == Clase.Doble && mascaras[c] == (15 ^ n.mascarasFin[c]));
                if (!bien) mal++;
            }
            return mal;
        }

        /// <summary>Las losas de la solución en el orden en que pasa el bus.</summary>
        static IEnumerable<int> Orden(Nivel n)
        {
            if (n.orden != null) return n.orden;
            var visto = new bool[n.Celdas];
            var l = new List<int>();
            foreach (int c in Trazador.Seguir(n, n.clasesFin, n.mascarasFin).Camino)
                if (Nivel.SeMueve(n.clasesFin[c]) && !visto[c])
                {
                    visto[c] = true;
                    l.Add(c);
                }
            return n.orden = l.ToArray();
        }

        /// <summary>Cuartos de vuelta para dejarla igual: una recta o una doble solo tienen dos posiciones distintas.</summary>
        static int Giros(Nivel n, Clase c, int desde, int hasta, out Accion a)
        {
            a = Accion.Derecha;
            int k = Mascara.ToquesEntre(desde, hasta);
            if (c == Clase.Doble || Mascara.EsRecta(desde)) k &= 1;
            if (k != 3 || !n.SeElige) return k;
            a = Accion.Izquierda;
            return 1;
        }

        /// <summary>Camino más corto por los huecos desde donde está la losa suelta hasta su sitio.</summary>
        static int Deslizar(Nivel n, IReadOnlyList<Clase> clases, int sitio, List<Paso> pasos, out int losa)
        {
            losa = sitio;
            if (clases[sitio] == Clase.Suelta) return 0;
            var hacia = new Dictionary<int, Accion> { [sitio] = Accion.Derecha };
            var cola = new Queue<int>();
            cola.Enqueue(sitio);
            while (cola.Count > 0)
            {
                int c = cola.Dequeue();
                for (int d = 0; d < 4; d++)
                {
                    int v = Mascara.Vecina(n, c, d);
                    if (v < 0 || hacia.ContainsKey(v) || clases[v] != Clase.Hueco && clases[v] != Clase.Suelta) continue;
                    hacia[v] = Accion.Norte + Mascara.Opuesta(d);
                    if (clases[v] == Clase.Suelta)
                    {
                        losa = v;
                        int cuantos = 0;
                        for (int x = v; x != sitio; cuantos++)
                        {
                            pasos.Add(new Paso(x, hacia[x], 1));
                            x = Mascara.Vecina(n, x, hacia[x] - Accion.Norte);
                        }
                        return cuantos;
                    }
                    cola.Enqueue(v);
                }
            }
            losa = -1;
            return 0;
        }

        /// <summary>
        /// Losas amarradas: cada giro mueve también a las de al lado. Se prueban todos los repartos de toques (son
        /// pocos: el orden no importa, solo cuántos lleva cada una).
        /// </summary>
        static int Cadena(Nivel n, IReadOnlyList<int> l, IReadOnlyList<int> mascaras, List<Paso> pasos)
        {
            int largo = l.Count, casos = 1 << (2 * largo), mejor = int.MaxValue, cual = 0;
            var falta = new int[largo];
            var dos = new bool[largo];
            for (int i = 0; i < largo; i++)
            {
                falta[i] = Mascara.ToquesEntre(mascaras[l[i]], n.mascarasFin[l[i]]);
                dos[i] = n.clasesFin[l[i]] == Clase.Doble || Mascara.EsRecta(mascaras[l[i]]);
            }
            int lado = n.SeElige ? -1 : 1; // en el terror las vecinas giran al revés
            for (int s = 0; s < casos; s++)
            {
                int coste = 0;
                for (int i = 0; i < largo; i++) coste += Cuesta(n, s >> (2 * i) & 3);
                if (coste >= mejor) continue;
                bool bien = true;
                for (int i = 0; i < largo && bien; i++)
                {
                    int v = s >> (2 * i) & 3;
                    if (i > 0) v += lado * (s >> (2 * i - 2) & 3);
                    if (i + 1 < largo) v += lado * (s >> (2 * i + 2) & 3);
                    bien = ((v - falta[i]) & (dos[i] ? 1 : 3)) == 0;
                }
                if (bien) (mejor, cual) = (coste, s);
            }
            if (mejor == int.MaxValue) throw new FormatException(n.Id + ": cadena sin solución");
            for (int i = 0; i < largo; i++)
            {
                int v = cual >> (2 * i) & 3;
                if (v > 0) pasos.Add(new Paso(l[i], v == 3 && n.SeElige ? Accion.Izquierda : Accion.Derecha, Cuesta(n, v)));
            }
            return mejor;
        }

        static int Cuesta(Nivel n, int cuartos) => n.SeElige && cuartos == 3 ? 1 : cuartos;
    }
}
