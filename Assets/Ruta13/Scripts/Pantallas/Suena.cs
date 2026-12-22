using Ruta13.Nucleo;
using Ruta13.Servicios;
using Ruta13.Sonido;
using UnityEngine;

namespace Ruta13.Juego
{
    /// Puerta unica hacia el sonido: las pantallas dicen que paso y aqui se decide que suena.
    public static class Suena
    {
        static SonidoRuta S => SonidoRuta.Uno; static EstadoDeSonido antes; static bool enPausa;
        public static void Crear(BancoDeSonido b, Ajustes a) { enPausa = false; if (b) SonidoRuta.Crear(b, a); }
        static void Estado(EstadoDeSonido e) { enPausa = false; if (S) S.Estado(e); }

        // Interfaz
        public static void Toque() { if (S) S.Clic(); Vibra.Toque(); }
        public static void Error() { if (S) S.Error(); } public static void Monedas() { if (S) S.Monedas(); } public static void Insignia() { if (S) S.Desbloqueo(); } public static void Desbloqueo() { if (S) S.Desbloqueo(); } public static void Compra() { if (S) S.Compra(); } public static void Papel() { if (S) S.Panel(); } public static void Vehiculo() { if (S) S.Giro(0.5f); } public static void Perilla() { if (S) S.Perilla(); } public static void Bocina() { if (S) S.Bocina(); } public static void Puerta() { if (S) S.Puerta(); }
        // Tablero
        public static void Giro() { if (S) S.Giro(); Vibra.Suave(); } public static void Conexion() { if (S) S.Conexion(); } public static void Tope() { if (S) S.Tope(); }
        static int parada; public static void Parada(int suben) { parada++; if (S) { if (suben > 0) S.Suben(suben); else S.Parada(parada); } Vibra.Suave(); } public static void Hoja(int cual) { if (S) S.Hoja(cual); Vibra.Suave(); }
        /// Lo que suena ademas del giro, segun la losa.
        public static void Losa(bool amarrada, bool fragil, bool corre) { if (!S) return; if (corre) S.Desliza(); if (amarrada) S.Cadena(); if (fragil) S.Agrieta(); }
        public static void Talanquera() { if (S) S.Talanquera(); Vibra.Fuerte(); } public static void Hoyo() { if (S) S.Hoyo(); Vibra.Suave(); } public static void PierdeCurva() { if (S) S.PerderTerror(); Vibra.Fuerte(); }
        public static void Llegada() { if (S) { S.Llegada(); S.Estado(EstadoDeSonido.Terminal); } Vibra.Fuerte(); }
        public static void Tablero(Nivel n) { if (S) S.Tema(SonidoRuta.TemaDe(n)); Estado(EstadoDeSonido.Resolviendo); if (S) { S.Motor(false); S.Lluvia(Ambiente.ClimaDe(n.Viaje, n.EsExtra ? 2 : n.Capitulo).lluvia); } }
        public static void Quedan(Intento i) { if (S) S.Jugada(i.GirosRestantes, i.Errores); }
        public static void Marcha() { parada = 0; Estado(EstadoDeSonido.EnMarcha); if (S) { S.Motor(true); S.Velocidad(0.7f); } } public static void Velocidad(float v) { if (S) S.Velocidad(v); } public static void FinMarcha() { if (S) S.Motor(false); }
        // Radio
        public static void Radio() { if (S) S.Radio(); } /// Sin voces grabadas no hay a quien abrirle paso: una frase escrita no baja la musica.
        public static void Voz(bool si) { if (S && (Opciones.HayVoz || !si)) S.Voz(si); }
        /// Musica de mensaje y la senal del capitulo. Devuelve los segundos hasta la primera frase.
        public static float Mensaje(string senal) { enPausa = false; return S ? S.Mensaje(senal) : 0; }
        // Lugares
        /// Musica del lugar: la de la carretera que sigue en ese viaje.
        public static void Terminal(Viaje v = Viaje.Historia) { if (S) S.Tema(SonidoRuta.TemaDe(Datos.P.BuscarNivel(Datos.P.Proximo(v) ?? Viajes.Id(v, Viajes.Niveles(v))))); Estado(EstadoDeSonido.Terminal); if (S) { S.Motor(false); S.Lluvia(0.25f); } }
        public static void Garaje() { if (S) S.Tema(TemaMusical.Cordillera); Estado(EstadoDeSonido.Garaje); if (S) { S.Motor(false); S.Lluvia(0); } }
        public static void Silencio() { Estado(EstadoDeSonido.Silencio); if (S) { S.Motor(false); S.Lluvia(0); } }
        public static void Pausa(bool si) { if (!S) return; if (si && !enPausa) { antes = S.EstadoActual; S.Estado(EstadoDeSonido.Pausa); enPausa = true; } else if (!si && enPausa) { enPausa = false; S.Estado(antes); } }
        public static void Anuncio(bool si) { if (S) S.Interrumpir(si); }
    }
}
