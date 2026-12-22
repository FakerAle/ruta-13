using System;
using Ruta13.Nucleo;

namespace Ruta13.Sonido
{
    public enum EstadoDeSonido
    {
        Silencio,
        /// <summary>Inicio, acceso, mapa y radio: la melodía completa.</summary>
        Terminal,
        Resolviendo,
        /// <summary>Quedan dos giros o menos y ya hubo un error. Lo decide <see cref="Mezcla.Jugada"/>.</summary>
        UltimosGiros,
        EnMarcha,
        /// <summary>Voz en primer plano.</summary>
        Mensaje,
        Pausa,
        /// <summary>Garaje y tienda.</summary>
        Garaje
    }

    /// <summary>
    /// Qué música suena: una por temporada, la de La curva 32 y la de Ruta 3013. Todas son las mismas cuatro capas sobre la misma
    /// partitura; en la curva, las capas son dron, viento, cajita de música y el arco con el corazón.
    /// </summary>
    public enum TemaMusical { Cordillera, Costa, Paramo, Desierto, Curva32, Futuro }

    /// <summary>Bucles de 8 s que no son ni lluvia ni motor. Los grillos son de La curva 32; los demás, de la radio.</summary>
    public enum BucleDeFondo { Rio, Mar, Viento, Cinta, Grillos }

    /// <summary>Un volumen que se mueve sin saltos hasta donde se le pida.</summary>
    public struct Fundido
    {
        public float Valor { get; private set; }
        public float Hasta { get; private set; }
        float desde, tiempo, dura;

        public void Ir(float hasta, float segundos)
        {
            if (hasta == Hasta && (tiempo < dura || Valor == hasta) && segundos > 0) return;
            desde = Valor;
            Hasta = hasta;
            dura = segundos;
            tiempo = 0;
            if (segundos <= 0) Valor = hasta;
        }

        public void Avanzar(float dt)
        {
            if (tiempo >= dura) return;
            tiempo += dt;
            float k = Math.Min(1, tiempo / dura);
            Valor = k >= 1 ? Hasta : desde + (Hasta - desde) * k * k * (3 - 2 * k);
        }
    }

    /// <summary>
    /// La mezcla adaptativa de la página 17, sin nada de Unity para poder probarla fuera. Da el volumen de cada
    /// capa; quien la usa llama a <see cref="Avanzar"/> en cada cuadro.
    /// </summary>
    public sealed class Mezcla
    {
        /// <summary>96 pulsos por minuto, cuatro por cuatro.</summary>
        public const double Compas = 2.5;
        public const int Cuerdas = 0, Pulso = 1, Llamada = 2, Tension = 3;
        public const int CompasesDeTension = 8, CompasesSinPulso = 8;
        /// <summary>Compás (desde 0) en que la armonía llega a sol y se queda: el 15, el 16 y, al repetir, el 1.</summary>
        public const int CompasDeSol = 14;
        /// <summary>Segundos sin tocar nada antes de quitar la percusión.</summary>
        public const float PensarMucho = 24;
        const float Margen = -6, No = float.NegativeInfinity;

        // dB de cuerdas, pulso, llamada y tensión; después, dB de la lluvia, segundos de fundido al entrar y dB de
        // salida (lo que sube el limitador la mezcla entera en ese estado). Las cuatro primeras son las de la pág. 17;
        // Garaje, la lluvia y la salida no están en el documento. Con la salida, la cama queda a la vista del oído en
        // todas las pantallas: unos −23 LUFS en la terminal, la radio y el tablero, y unos −17 en el viaje.
        static readonly float[][] Tabla =
        {
            new[] { No, No, No, No, No, 0.5f, 11.5f },     // Silencio
            new[] { -6, -15, -4, No, 0, 0.6f, 11.5f },     // Terminal
            new[] { -8, -13, No, No, -10, 0.45f, 16 },     // Resolviendo
            new[] { -10, -14, No, -9, -8, 0.5f, 16 },      // UltimosGiros
            new[] { -7, -10, -8, No, -9, 0.25f, 15 },      // EnMarcha
            new[] { -16, No, No, No, -10, 0.12f, 15.5f },  // Mensaje
            new[] { -21, No, No, No, -14, 0.3f, 14.5f },   // Pausa
            new[] { -6, -16, No, No, -14, 0.45f, 14.5f }   // Garaje
        };
        // La curva 32: dron, viento, cajita y tensión; lo demás, igual, y al final los dB de los grillos.
        static readonly float[][] TablaCurva =
        {
            new[] { No, No, No, No, No, 0.5f, 11.5f, No },      // Silencio
            new[] { -5, -8, -4, No, 0, 0.6f, 11.5f, -10 },      // Terminal: el mapa de la curva
            new[] { -9, -10, -10, No, -10, 0.45f, 16, -14 },    // Resolviendo
            new[] { -11, -14, No, -8, -12, 0.5f, 16, No },      // UltimosGiros: se callan los grillos
            new[] { -8, -8, No, No, -9, 0.25f, 15, No },        // EnMarcha
            new[] { -16, No, No, No, -10, 0.12f, 15.5f, No },   // Mensaje
            new[] { -21, -24, No, No, -14, 0.3f, 14.5f, No },   // Pausa
            new[] { -6, -12, No, No, -14, 0.45f, 14.5f, No }    // Garaje
        };
        float[][] Filas => tema == TemaMusical.Curva32 ? TablaCurva : Tabla;

        public static TemaMusical TemaDe(Nivel n) => n == null || n.EsExtra ? TemaMusical.Cordillera : n.Viaje == Viaje.Curva32 ? TemaMusical.Curva32 : n.Viaje == Viaje.Futuro ? TemaMusical.Futuro : (TemaMusical)(Viajes.TemporadaDe(n.Numero).Numero - 1);

        public EstadoDeSonido Estado { get; private set; } = EstadoDeSonido.Silencio;
        /// <summary>Volumen lineal de cada capa, con el margen incluido (0..1).</summary>
        public float Capa(int i) => capas[i].Valor * aparte[i].Valor;
        /// <summary>Por cuánto se multiplica la lluvia.</summary>
        public float Lluvia => lluvia.Valor;
        /// <summary>Volumen de cada bucle de fondo: el del mensaje que lo lleva, o los grillos de La curva 32.</summary>
        public float Fondo(BucleDeFondo b) => fondos[(int)b].Valor;
        /// <summary>Por cuánto se multiplica el motor: se queda detrás de la voz y baja en pausa.</summary>
        public float Motor => motor.Valor;
        /// <summary>Por cuánto debe subir el limitador todo lo que sale: <see cref="Limitador.Ganancia"/>.</summary>
        public float Salida => salida.Valor;
        /// <summary>Señal del capítulo mientras dura su conversación, o null.</summary>
        public SenalDeRadio Senal { get; private set; }
        public bool Hablando { get; private set; }
        /// <summary>La tensión está sonando (o entrando).</summary>
        public bool HayTension => Estado == EstadoDeSonido.UltimosGiros && !tensionGastada;
        public bool SinPulso => sinPulso > 0;

        readonly Fundido[] capas = new Fundido[4], aparte = new Fundido[4];
        readonly Fundido[] fondos = new Fundido[5];
        Fundido lluvia, motor, salida;
        TemaMusical tema;
        bool sinGrillos;
        EstadoDeSonido antesDePausa;
        bool tensionGastada, quitarPulso;
        double tension, sinPulso, sinTocar, apartado, espera;
        long compas = -1;

        public Mezcla()
        {
            for (int i = 0; i < 4; i++) aparte[i].Ir(1, 0);
            motor.Ir(1, 0);
            salida.Ir(Lineal(Tabla[0][6]), 0);
        }

        public static float Lineal(float db) => float.IsNegativeInfinity(db) ? 0 : (float)Math.Pow(10, db / 20);

        /// <summary>Cambiarlo no toca los audios: eso lo hace <see cref="SonidoRuta"/>, con las capas calladas.</summary>
        public TemaMusical Tema
        {
            get => tema;
            set
            {
                if (tema == value) return;
                tema = value;
                Aplicar(Fila()[5]);
            }
        }

        public void Poner(EstadoDeSonido e)
        {
            if (e == Estado) return;
            if (e != EstadoDeSonido.Pausa && Estado != EstadoDeSonido.Pausa) sinGrillos = false;
            if (e != EstadoDeSonido.Mensaje && e != EstadoDeSonido.Pausa) Senal = null;
            if (e == EstadoDeSonido.Pausa) antesDePausa = Estado;
            if (e == EstadoDeSonido.UltimosGiros && Estado != EstadoDeSonido.Pausa)
            {
                tensionGastada = false;
                tension = 0;
            }
            bool deVuelta = Estado == EstadoDeSonido.Pausa;
            Estado = e;
            if (!deVuelta || e != antesDePausa)
            {
                sinTocar = 0;
                sinPulso = 0;
                quitarPulso = false;
            }
            Aplicar(Fila()[5]);
        }

        /// <summary>Entra en una conversación con la señal de su capítulo (null = sin señal).</summary>
        public void Mensaje(SenalDeRadio senal)
        {
            Senal = senal;
            espera = senal != null ? senal.Espera : 0;
            if (Estado == EstadoDeSonido.Mensaje) Aplicar(0.45f);
            else Poner(EstadoDeSonido.Mensaje);
        }

        /// <summary>No suena ninguna capa: se puede mover la música de sitio sin que se note.</summary>
        public bool Callada
        {
            get
            {
                for (int i = 0; i < 4; i++)
                    if (Capa(i) > 0) return false;
                return true;
            }
        }

        /// <summary>Sale de la pausa al estado en que estaba.</summary>
        public void Reanudar()
        {
            if (Estado == EstadoDeSonido.Pausa) Poner(antesDePausa);
        }

        /// <summary>Después de cada toque, deshacer, +3 o reinicio: decide entre Resolviendo y UltimosGiros.</summary>
        public void Jugada(int girosRestantes, int errores)
        {
            sinTocar = 0;
            quitarPulso = false;
            if (sinGrillos)
            {
                sinGrillos = false;
                Aplicar(0.5f);
            }
            if (Estado != EstadoDeSonido.Resolviendo && Estado != EstadoDeSonido.UltimosGiros) return;
            Poner(girosRestantes <= 2 && errores > 0 ? EstadoDeSonido.UltimosGiros : EstadoDeSonido.Resolviendo);
        }

        /// <summary>Alguien habla: la música se aparta en 120 ms y vuelve en 450 ms.</summary>
        public void Voz(bool hablando)
        {
            if (Hablando == hablando) return;
            Hablando = hablando;
            Aplicar(hablando ? 0.12f : 0.45f);
        }

        /// <summary>Deja sitio a la campana de llegada: calla la melodía y baja lo demás.</summary>
        public void Apartar(float segundos)
        {
            apartado = segundos;
            aparte[Cuerdas].Ir(0.5f, 0.12f);
            aparte[Pulso].Ir(0.25f, 0.12f);
            aparte[Llamada].Ir(0, 0.12f);
            aparte[Tension].Ir(0, 0.12f);
        }

        /// <summary>Se perdió en la curva: calla la cajita mientras suena el golpe, y los grillos hasta la próxima jugada.</summary>
        public void Perder(float segundos)
        {
            sinGrillos = true;
            Apartar(segundos);
            Aplicar(0.5f);
        }

        /// <param name="dt">Segundos reales, también con el juego en pausa.</param>
        /// <param name="posicion">Segundo de la música por el que va, para cambiar en el compás.</param>
        public void Avanzar(float dt, double posicion)
        {
            long ahora = (long)Math.Floor(posicion / Compas);
            bool compasNuevo = ahora != compas;
            compas = ahora;

            if (Estado == EstadoDeSonido.Resolviendo || Estado == EstadoDeSonido.UltimosGiros)
            {
                if (HayTension && (tension += dt) >= CompasesDeTension * Compas)
                {
                    tensionGastada = true;
                    Aplicar(0.5f);
                }
                if (sinPulso > 0)
                {
                    sinPulso -= dt;
                    if (sinPulso <= 0)
                    {
                        sinTocar = 0;
                        Aplicar(0.5f);
                    }
                }
                else if (!HayTension && (sinTocar += dt) >= PensarMucho) quitarPulso = true;
                if (quitarPulso && compasNuevo)
                {
                    quitarPulso = false;
                    sinPulso = CompasesSinPulso * Compas;
                    Aplicar(0.5f);
                }
            }
            if (espera > 0 && (espera -= dt) <= 0 && Estado == EstadoDeSonido.Mensaje && Senal != null) Aplicar(Senal.Entrada);
            if (apartado > 0 && (apartado -= dt) <= 0)
                for (int i = 0; i < 4; i++) aparte[i].Ir(1, 0.45f);

            for (int i = 0; i < 4; i++)
            {
                capas[i].Avanzar(dt);
                aparte[i].Avanzar(dt);
            }
            lluvia.Avanzar(dt);
            for (int i = 0; i < fondos.Length; i++) fondos[i].Avanzar(dt);
            motor.Avanzar(dt);
            salida.Avanzar(dt);
        }

        float[] Fila()
        {
            if (Estado == EstadoDeSonido.Mensaje && Senal != null)
                return espera > 0 ? new[] { No, No, No, No, -10, 0.25f } : Hablando // la voz en primer plano; si la señal quitó las cuerdas, no vuelven para la frase
                    ? new[] { float.IsNegativeInfinity(Senal.Cuerdas) ? No : Math.Min(Senal.Cuerdas, Filas[(int)EstadoDeSonido.Mensaje][0]), No, No, No, -10, 0.12f }
                    : new[] { Senal.Cuerdas, Senal.Pulso, Senal.Llamada, No, Senal.Lluvia > 0 ? -6 : -10, Senal.Entrada };
            if (Hablando && Estado != EstadoDeSonido.Pausa && Estado != EstadoDeSonido.Silencio) return Filas[(int)EstadoDeSonido.Mensaje];
            if (Estado == EstadoDeSonido.UltimosGiros && tensionGastada) return Filas[(int)EstadoDeSonido.Resolviendo];
            return Filas[(int)Estado];
        }

        void Aplicar(float segundos)
        {
            float[] f = Fila();
            for (int i = 0; i < 4; i++) capas[i].Ir(i == Pulso && sinPulso > 0 ? 0 : Lineal(f[i] + Margen), segundos);
            float largo = Math.Max(segundos, 0.5f);
            lluvia.Ir(Lineal(f[4]), largo);
            bool conSenal = Estado == EstadoDeSonido.Mensaje && Senal != null;
            for (int i = 0; i < fondos.Length; i++)
                if (i != (int)BucleDeFondo.Grillos) fondos[i].Ir(conSenal && (int)Senal.Bucle == i ? Senal.Fondo * Lineal(Hablando ? -5 : 0) : 0, Math.Max(largo, 0.8f));
            // Los grillos se callan de golpe y tardan en confiarse otra vez.
            float canto = f.Length > 7 && !sinGrillos ? Lineal(f[7]) : 0;
            fondos[(int)BucleDeFondo.Grillos].Ir(canto, canto > 0 ? 3 : Estado == EstadoDeSonido.UltimosGiros || sinGrillos ? 0.08f : 0.6f);
            motor.Ir(Estado == EstadoDeSonido.Pausa ? Lineal(-14) : Estado == EstadoDeSonido.Mensaje ? Lineal(Hablando ? -9 : -4) : 1, largo);
            salida.Ir(Lineal(Filas[(int)Estado][6]), largo);
        }
    }

    /// <summary>
    /// Volumen de cada sonido que no es música, en lineal. Los WAV vienen muy disparejos: con esto todos quedan entre
    /// 6 y 12 dB por encima de la cama y casi ninguno obliga a frenar al limitador.
    /// </summary>
    public static class Niveles
    {
        public static readonly float Motor = Mezcla.Lineal(-10),
            Giro = 1, Tope = 1, Parada = 1, Clic = 1, Panel = 1, Perilla = 1, Error = 1,
            Conexion = Mezcla.Lineal(-6), Radio = Mezcla.Lineal(-2), Llegada = Mezcla.Lineal(-4), Monedas = Mezcla.Lineal(-2),
            Desbloqueo = Mezcla.Lineal(-4), Compra = Mezcla.Lineal(-4), Bocina = Mezcla.Lineal(-9), Puerta = Mezcla.Lineal(-3),
            CuatroNotas = Mezcla.Lineal(-4),
            Suben = 1, Cadena = Mezcla.Lineal(-2), Desliza = Mezcla.Lineal(-2), Agrieta = 1, Rompe = Mezcla.Lineal(-4), Hoja = 1, Nota = Mezcla.Lineal(-4),
            Talanquera = 1, Casete = 1, Pierde = Mezcla.Lineal(-7), Hoyo = Mezcla.Lineal(-3),
            /// <summary>Para las voces grabadas cuando existan: la salida sube 15,5 dB en la radio. Se afina al tenerlas.</summary>
            Voz = Mezcla.Lineal(-9);
    }

    /// <summary>Cuándo puede sonar cada efecto con límite.</summary>
    public sealed class Turnos
    {
        public const double EntreConexiones = 0.25, EntreTopes = 1;
        double conexion = double.NegativeInfinity, tope = double.NegativeInfinity;

        /// <summary>Momento en que debe sonar la conexión, o null si ya hay otra esperando.</summary>
        public double? Conexion(double ahora)
        {
            if (conexion > ahora) return null;
            return conexion = Math.Max(ahora, conexion + EntreConexiones);
        }

        public bool Tope(double ahora)
        {
            if (ahora - tope < EntreTopes) return false;
            tope = ahora;
            return true;
        }

        /// <summary>El reloj del audio pudo volver a cero.</summary>
        public void Olvidar() => conexion = tope = double.NegativeInfinity;
    }

    /// <summary>Volumen y tono del motor: arranca, sube hasta un 6 % y baja al frenar.</summary>
    public sealed class MotorDeBus
    {
        public const float TonoExtra = 0.06f;
        public bool Encendido { get; private set; }
        public float Volumen => volumen.Valor;
        public float Tono => 0.92f + 0.08f * volumen.Valor + TonoExtra * velocidad.Valor;
        Fundido volumen, velocidad;

        public void Encender(bool si)
        {
            if (si == Encendido) return;
            Encendido = si;
            volumen.Ir(si ? 1 : 0, si ? 0.35f : 0.6f);
            velocidad.Ir(si ? 1 : 0, si ? 1.4f : 0.5f);
        }

        /// <summary>0 = en marcha lenta, 1 = a toda. Para acompañar las curvas.</summary>
        public void Velocidad(float v)
        {
            if (Encendido) velocidad.Ir(Math.Min(1, Math.Max(0, v)), 0.4f);
        }

        public void Avanzar(float dt)
        {
            volumen.Avanzar(dt);
            velocidad.Avanzar(dt);
        }
    }

    /// <summary>
    /// Última etapa: sube la mezcla y no deja pasar ningún pico del techo. Los WAV del paquete vienen bajos
    /// (picos de 0,10 a 0,30) y sin esto el juego suena mucho más flojo que los demás del teléfono.
    /// </summary>
    public sealed class Limitador
    {
        /// <summary>Se puede cambiar en cualquier momento (<see cref="Mezcla.Salida"/>): llega en unos 30 ms, sin escalones.</summary>
        public volatile float Ganancia = 4.2f;
        float ganancia;
        /// <summary>−1,5 dBFS por muestra: deja sitio para quedar bajo −1 dBTP.</summary>
        public float Techo = 0.841f;
        float freno = 1;
        /// <summary>Cuánto frena ahora mismo (1 = nada), para las pruebas.</summary>
        public float Freno => freno;
        /// <summary>Lo más que ha tenido que frenar (1 = nada), para las pruebas.</summary>
        public float FrenoMinimo { get; private set; } = 1;

        public void Procesar(float[] datos, int canales, int frecuencia)
        {
            float soltar = 1 - (float)Math.Exp(-1.0 / (0.09 * frecuencia)), llegar = 1 - (float)Math.Exp(-1.0 / (0.01 * frecuencia));
            float meta = Ganancia, g = ganancia > 0 ? ganancia : meta, t = Techo, f = freno;
            for (int i = 0; i + canales <= datos.Length; i += canales)
            {
                float pico = 0;
                g += (meta - g) * llegar;
                for (int c = 0; c < canales; c++)
                {
                    float x = datos[i + c] * g;
                    if (x < 0) x = -x;
                    if (x > pico) pico = x;
                }
                f += (1 - f) * soltar;
                if (pico * f > t) f = t / pico;
                if (f < FrenoMinimo) FrenoMinimo = f;
                float k = g * f;
                for (int c = 0; c < canales; c++) datos[i + c] *= k;
            }
            freno = float.IsNaN(f) ? 1 : f;
            ganancia = float.IsNaN(g) ? meta : g;
        }
    }
}
