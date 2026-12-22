using Ruta13.Nucleo;
using Ruta13.Servicios;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Como se ve y como se llama cada historia: la de la noche, La curva 32 y Ruta 3013.
    public sealed class Mundo
    {
        /// Claves de texto: nombre del viaje, de un nivel, de sus capitulos y de lo que se recoge en el camino.
        public string Nombre, Nivel, Capitulos, Recogidos, Faltaron, Llegada, Cerrado, Ultimo;
        /// Iconos: el del viaje, el de lo que se recoge y el de lo que se lee.
        public string Icono, Cosa, Papel;
        public Color Letra, Panel1, Panel2, Filo, Tab1, Tab2, Num1, Num2, NumFilo, Gano1, Gano2, Chapa, Noche, Luz;

        static Color H(string h) => Paleta.H(h);
        static readonly Mundo[] todos =
        {
            new() { Nombre = "viaje.historia", Nivel = "nivel.titulo", Capitulos = "capitulo.", Recogidos = "nivel.gente", Faltaron = "nivel.mal.gente", Llegada = "llegada.titulo", Ultimo = "ranking.sin_puesto", Icono = "Mapa", Cosa = "Gente", Papel = "Radio",
                Letra = Paleta.OroClaro, Panel1 = H("#1B2C5E"), Panel2 = H("#0B1533"), Filo = Paleta.Oro, Tab1 = H("#3A4A86"), Tab2 = H("#1A2A5E"), Num1 = H("#FFD257"), Num2 = H("#F7A01C"), NumFilo = Paleta.OroClaro, Gano1 = H("#5BE3A0"), Gano2 = H("#1E8F62"), Chapa = Paleta.MentaHonda, Noche = Paleta.MarinoHondo, Luz = Paleta.Farol },
            new() { Nombre = "viaje.curva32", Nivel = "curva32.nivel", Capitulos = "curva.", Recogidos = "nivel.hojas", Faltaron = "nivel.mal.hojas", Llegada = "terror.llegada", Cerrado = "terror.cerrado", Ultimo = "ranking.sin_nivel", Icono = "Curva32", Cosa = "Hoja", Papel = "Hoja",
                Letra = H("#BFE8E4"), Panel1 = H("#17363C"), Panel2 = H("#081519"), Filo = H("#8FD0CF"), Tab1 = H("#1F5660"), Tab2 = H("#0C2A31"), Num1 = H("#8FD0CF"), Num2 = H("#3F7F88"), NumFilo = H("#D8F4F0"), Gano1 = H("#9FE0DC"), Gano2 = H("#2F7680"), Chapa = H("#2F7680"), Noche = H("#02090C"), Luz = H("#5FD0C8") },
            new() { Nombre = "viaje.futuro", Nivel = "futuro.nivel", Capitulos = "futuro.", Recogidos = "nivel.piezas", Faltaron = "nivel.mal.piezas", Llegada = "futuro.llegada", Cerrado = "futuro.cerrado", Ultimo = "ranking.sin_futuro", Icono = "Ruta3013", Cosa = "Pieza", Papel = "Registro",
                Letra = H("#F1CCFF"), Panel1 = H("#3D2378"), Panel2 = H("#150A36"), Filo = H("#C78BFF"), Tab1 = H("#5B32A4"), Tab2 = H("#281354"), Num1 = H("#E79FFF"), Num2 = H("#8C42DA"), NumFilo = H("#FBE6FF"), Gano1 = H("#8AF0FF"), Gano2 = H("#2583B4"), Chapa = H("#8A35D0"), Noche = H("#0B0524"), Luz = H("#FF6FD8") }
        };
        public static Mundo De(Viaje v) => todos[(int)v];
        public static Mundo De(Nivel n) => todos[(int)n.Viaje];

        /// El dibujo del viaje, o el del mapa si aun no esta.
        public Sprite Dibujo => Piezas.S(Icono) ?? Piezas.S("Mapa");
        /// Lo que falta por oir o leer de un viaje ya abierto.
        public static int PorOir(Viaje v) => Datos.P.Empezado(v) ? Datos.C.Radio.SinOir(v) + (v == Viaje.Historia ? 0 : Datos.C.Radio.HojasSinLeer(v)) : 0;
        /// Portada de un viaje: el Inicio para la historia.
        public static void Portada(Viaje v, object dato = null) { var n = Navegador.Uno; if (v == Viaje.Curva32) n.Ir<PantCurva>(dato); else if (v == Viaje.Futuro) n.Ir<PantFuturo>(dato); else n.Ir<PantInicio>(dato); }
    }
}
