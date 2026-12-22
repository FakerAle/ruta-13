using System;
using System.Collections.Generic;

namespace Ruta13.Nucleo
{
    /// <summary>Por qué se detiene el recorrido.</summary>
    public enum MotivoCorte
    {
        /// <summary>La ruta está completa: el bus puede salir.</summary>
        Ninguno,
        /// <summary>La carretera apunta fuera del tablero.</summary>
        FueraDelTablero,
        /// <summary>La carretera da contra terreno sin vía.</summary>
        Terreno,
        /// <summary>La celda vecina tiene carretera, pero no mira hacia aquí.</summary>
        SinConexion,
        /// <summary>El recorrido vuelve a una carretera por la que ya pasó.</summary>
        CeldaRepetida,
        /// <summary>Tramo con una sola salida que no es la meta.</summary>
        SinSalida,
        /// <summary>A la vía redonda le llegan más de dos carreteras: el bus no sabe por dónde seguir.</summary>
        MuchasSalidas,
        /// <summary>Llega a la meta, pero quedó carretera sin recorrer.</summary>
        FaltanLosas,
        /// <summary>Recorre todo, pero tomó las paradas en otro orden.</summary>
        ParadasFueraDeOrden
    }

    /// <summary>Lo que recorrería el bus con el tablero tal como está.</summary>
    public sealed class Trazo
    {
        public bool Completa { get; }
        /// <summary>
        /// Celdas unidas al bus, desde la salida hasta el corte (o hasta la meta). Un cruce o una losa doble puede
        /// salir dos veces.
        /// </summary>
        public IReadOnlyList<int> Camino { get; }
        /// <summary>Cuántas paradas se visitan en su orden, contando desde la primera.</summary>
        public int ParadasVisitadas { get; }
        public MotivoCorte Motivo { get; }
        /// <summary>Se llega del bus a la casa, pero esa no es la ruta: sobró carretera o las paradas van en otro orden.</summary>
        public bool LlegaMal => Motivo == MotivoCorte.FaltanLosas || Motivo == MotivoCorte.ParadasFueraDeOrden;
        /// <summary>Celda donde falla: la vecina que no conecta o, si se sale del tablero, la última del camino. -1 si está completa.</summary>
        public int CeldaCorte { get; }
        /// <summary>Carretera que todavía no recorre (cada losa doble o cruce cuenta por sus dos pasadas).</summary>
        public int Faltan { get; }

        internal Trazo(List<int> camino, int paradas, MotivoCorte motivo, int corte, int faltan)
        {
            Camino = camino.AsReadOnly();
            ParadasVisitadas = paradas;
            Motivo = motivo;
            CeldaCorte = corte;
            Faltan = faltan;
            Completa = motivo == MotivoCorte.Ninguno;
        }
    }

    public static class Trazador
    {
        /// <summary>
        /// Sigue la carretera desde el bus. Cada salida exige la entrada opuesta en la celda vecina; en un cruce se
        /// sigue de frente, en una losa doble por la misma curva, en una redonda por la otra carretera que llega y en un
        /// hoyo negro por su pareja.
        /// Gana quien llega a la meta después de recorrer toda la carretera del tablero con las paradas en orden.
        /// </summary>
        public static Trazo Seguir(Nivel n, IReadOnlyList<Clase> clases, IReadOnlyList<int> mascaras)
        {
            Comprobar(n, clases, mascaras);
            var camino = new List<int>(n.Tramos);
            MotivoCorte motivo = Recorrer(n, clases, mascaras, n.Salida, n.Meta, camino, out int corte);
            int paradas = 0;
            bool enOrden = true;
            foreach (int c in camino)
            {
                int p = n.IndiceParada(c);
                if (p < 0) continue;
                if (enOrden && p == paradas) paradas++;
                else enOrden = false;
            }
            int faltan = n.Tramos - camino.Count;
            if (motivo == MotivoCorte.Ninguno && faltan > 0) (motivo, corte) = (MotivoCorte.FaltanLosas, n.Meta);
            else if (motivo == MotivoCorte.Ninguno && (!enOrden || paradas < n.Paradas.Count)) (motivo, corte) = (MotivoCorte.ParadasFueraDeOrden, n.Meta);
            return new Trazo(camino, paradas, motivo, corte, faltan);
        }

        /// <summary>«Dirección» de quien se mete en un hoyo negro o sale de él. No es ninguna de las cuatro.</summary>
        public const int Salto = 4;

        static MotivoCorte Recorrer(Nivel n, IReadOnlyList<Clase> clases, IReadOnlyList<int> m, int desde, int hasta, List<int> camino, out int corte)
        {
            var visto = new bool[n.Celdas * 2]; // dos carreteras por celda
            int celda = desde, entrada = -1;
            corte = -1;
            while (true)
            {
                visto[celda * 2 + Carretera(clases[celda], m[celda], entrada)] = true;
                camino.Add(celda);
                if (celda == hasta) return MotivoCorte.Ninguno;
                int dir = SalidaDe(n, clases, m, celda, entrada, out MotivoCorte motivo);
                corte = celda;
                if (dir < 0) return motivo;
                int v = dir == Salto ? n.ParejaDe(celda) : Mascara.Vecina(n, celda, dir), llega = dir == Salto ? Salto : Mascara.Opuesta(dir);
                if (v < 0) return MotivoCorte.FueraDelTablero;
                corte = v;
                if (!Nivel.TieneVia(clases[v])) return MotivoCorte.Terreno;
                if (llega != Salto && !Abre(clases[v], m[v], llega)) return MotivoCorte.SinConexion;
                if (visto[v * 2 + Carretera(clases[v], m[v], llega)]) return MotivoCorte.CeldaRepetida;
                corte = -1;
                celda = v;
                entrada = llega;
            }
        }

        /// <summary>Cuál de las dos carreteras de un cruce o de una losa doble se toma entrando por ahí.</summary>
        static int Carretera(Clase c, int m, int entrada) =>
            entrada < 0 ? 0 : c == Clase.Cruce ? entrada & 1 : c == Clase.Doble ? (Mascara.Tiene(m, entrada) ? 0 : 1) : 0;

        /// <summary>La celda recibe carretera por ese lado.</summary>
        public static bool Abre(Clase c, int m, int dir) => c == Clase.Doble || Nivel.EsRedonda(c) || Mascara.Tiene(m, dir);

        /// <summary>Dirección por la que se sale de la celda entrando por <paramref name="entrada"/> (-1 al arrancar), o -1 si no hay o hay varias.</summary>
        public static int SalidaDe(Nivel n, IReadOnlyList<Clase> clases, IReadOnlyList<int> m, int celda, int entrada, out MotivoCorte motivo)
        {
            motivo = MotivoCorte.SinSalida;
            Clase c = clases[celda];
            int k = m[celda], salida = -1;
            if (c == Clase.Cruce) return entrada < 0 ? -1 : Mascara.Opuesta(entrada);
            if (c == Clase.Agujero && entrada >= 0 && entrada != Salto) return Salto;
            if (c == Clase.Doble && entrada >= 0 && !Mascara.Tiene(k, entrada)) k = 15 ^ k;
            bool redonda = Nivel.EsRedonda(c);
            for (int d = 0; d < 4; d++)
            {
                if (d == entrada) continue;
                if (redonda)
                {
                    int v = Mascara.Vecina(n, celda, d);
                    if (v < 0 || !Nivel.TieneVia(clases[v]) || !Abre(clases[v], m[v], Mascara.Opuesta(d))) continue;
                }
                else if (!Mascara.Tiene(k, d)) continue;
                if (salida >= 0)
                {
                    motivo = MotivoCorte.MuchasSalidas;
                    return -1;
                }
                salida = d;
            }
            return salida;
        }

        /// <summary>Celdas unidas a la meta, de la meta hacia atrás, para iluminar el otro extremo.</summary>
        public static IReadOnlyList<int> UnidasALaMeta(Nivel n, IReadOnlyList<Clase> clases, IReadOnlyList<int> mascaras)
        {
            Comprobar(n, clases, mascaras);
            var camino = new List<int>();
            Recorrer(n, clases, mascaras, n.Meta, n.Salida, camino, out _);
            return camino.AsReadOnly();
        }

        /// <summary>Verdadero si todas las salidas de la pieza dan contra una vecina que también mira hacia ella.</summary>
        public static bool Encajada(Nivel n, IReadOnlyList<Clase> clases, IReadOnlyList<int> mascaras, int celda)
        {
            Clase c = clases[celda];
            if (!Nivel.TieneVia(c)) return false;
            bool redonda = Nivel.EsRedonda(c);
            int unidas = 0;
            for (int d = 0; d < 4; d++)
            {
                if (!Abre(c, mascaras[celda], d)) continue;
                int v = Mascara.Vecina(n, celda, d);
                bool une = v >= 0 && Nivel.TieneVia(clases[v]) && Abre(clases[v], mascaras[v], Mascara.Opuesta(d));
                if (une) unidas++;
                else if (!redonda) return false;
            }
            return !redonda || unidas == 2;
        }

        internal static void Comprobar(Nivel n, IReadOnlyList<Clase> clases, IReadOnlyList<int> mascaras)
        {
            if (n == null) throw new ArgumentNullException(nameof(n));
            if (clases == null) throw new ArgumentNullException(nameof(clases));
            if (mascaras == null) throw new ArgumentNullException(nameof(mascaras));
            if (mascaras.Count != n.Celdas || clases.Count != n.Celdas) throw new ArgumentException(n.Id + ": se esperaban " + n.Celdas + " celdas");
        }
    }
}
