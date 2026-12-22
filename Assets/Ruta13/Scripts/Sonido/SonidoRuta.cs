using System;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using UnityEngine;

namespace Ruta13.Sonido
{
    /// <summary>
    /// Todo el sonido del juego. Se crea una vez (<see cref="Crear"/>) y sobrevive a los cambios de escena.
    /// Cada pantalla solo dice en qué estado está y qué acaba de pasar; las reglas de la pág. 16 y la mezcla de
    /// la pág. 17 viven aquí. Todas las llamadas son seguras aunque falte un audio.
    /// </summary>
    [DisallowMultipleComponent]
    public sealed class SonidoRuta : MonoBehaviour
    {
        public static SonidoRuta Uno { get; private set; }

        const double MargenInicial = 0.2;
        const float Inaudible = 0.0001f; // a cero, Unity puede dormir la capa y perder la sincronía
        const int Voces = 12;

        BancoDeSonido banco;
        Ajustes ajustes;
        readonly Mezcla mezcla = new Mezcla();
        readonly Turnos turnos = new Turnos();
        readonly MotorDeBus motorDeBus = new MotorDeBus();
        readonly AudioSource[] capas = new AudioSource[4];
        readonly AudioSource[] voces = new AudioSource[Voces];
        readonly AudioSource[] fondos = new AudioSource[5];
        AudioSource lluvia, motor, habla, notas;
        TechoDeSalida techo;
        Fundido nivelLluvia, entrada;
        bool cargada, programada;
        TemaMusical tema;
        double posicion, programadaPara;
        float revision;
        int sospechas, reprogramarEn = -1, siguiente;
        Action alTerminarDeHablar;
        double finDeHabla;

        // ---- Punto de entrada ----

        /// <param name="ajustes">Volúmenes de la persona. Sin ellos suena todo a tope.</param>
        public static SonidoRuta Crear(BancoDeSonido banco, Ajustes ajustes = null)
        {
            if (Uno == null)
            {
                var g = new GameObject("Sonido");
                DontDestroyOnLoad(g);
                Uno = g.AddComponent<SonidoRuta>();
            }
            Uno.Preparar(banco, ajustes);
            return Uno;
        }

        void Preparar(BancoDeSonido b, Ajustes a)
        {
            banco = b != null ? b : ScriptableObject.CreateInstance<BancoDeSonido>();
            ajustes = a;
            for (int i = 0; i < 4; i++)
                if (capas[i] == null) capas[i] = Fuente("Capa " + (i + 1), 0, true);
            PonerTema();
            if (lluvia == null) lluvia = Fuente("Lluvia", 8, true);
            lluvia.clip = banco.lluvia;
            if (motor == null) motor = Fuente("Motor", 8, true);
            motor.clip = banco.motor;
            AudioClip[] bucles = { banco.rio, banco.mar, banco.viento, banco.cinta, banco.grillos };
            for (int i = 0; i < fondos.Length; i++)
            {
                if (fondos[i] == null) fondos[i] = Fuente(((BucleDeFondo)i).ToString(), 8, true);
                fondos[i].clip = bucles[i];
            }
            if (habla == null) habla = Fuente("Voz", 4, false);
            if (notas == null) notas = Fuente("Cuatro notas", 8, false);
            for (int i = 0; i < Voces; i++)
                if (voces[i] == null) voces[i] = Fuente("Efecto " + (i + 1), 64, false);
            foreach (AudioClip c in new[] { banco.giro, banco.conexion, banco.tope, banco.parada, banco.clic })
                if (c != null && c.loadState == AudioDataLoadState.Unloaded) c.LoadAudioData(); // el primer giro no puede llegar tarde
            AsegurarOido();
        }

        /// <summary>Cambia los audios de las cuatro capas. Se llama cuando no suena ninguna; la música sigue por donde iba.</summary>
        void PonerTema()
        {
            AudioClip[] clips = banco.Capas(tema);
            for (int i = 0; i < 4; i++)
            {
                capas[i].Stop();
                capas[i].clip = clips[i];
                if (clips[i] != null && clips[i].loadState == AudioDataLoadState.Unloaded) clips[i].LoadAudioData();
            }
            mezcla.Tema = tema;
            cargada = programada = false;
        }

        AudioSource Fuente(string nombre, int prioridad, bool bucle)
        {
            var g = new GameObject(nombre);
            g.transform.SetParent(transform, false);
            AudioSource s = g.AddComponent<AudioSource>();
            s.playOnAwake = false;
            s.spatialBlend = 0;
            s.dopplerLevel = 0;
            s.loop = bucle;
            s.priority = prioridad;
            s.volume = bucle ? Inaudible : 1;
            return s;
        }

        void AsegurarOido()
        {
            AudioListener o = FindAnyObjectByType<AudioListener>();
            if (o == null) o = gameObject.AddComponent<AudioListener>();
            if (!o.TryGetComponent(out techo)) techo = o.gameObject.AddComponent<TechoDeSalida>();
        }

        void Awake() => AudioSettings.OnAudioConfigurationChanged += AlCambiarDeSalida;

        void OnDestroy()
        {
            AudioSettings.OnAudioConfigurationChanged -= AlCambiarDeSalida;
            if (Uno == this) Uno = null;
        }

        // ---- Estados ----

        public EstadoDeSonido EstadoActual => mezcla.Estado;

        /// <summary>
        /// Qué música toca: la de la temporada o la de La curva 32. Si es otra, la que suena se va en medio segundo y la
        /// nueva entra en el mismo compás. Se puede llamar las veces que haga falta.
        /// </summary>
        public void Tema(TemaMusical t) => tema = t;

        public static TemaMusical TemaDe(Nivel n) => Mezcla.TemaDe(n);

        /// <summary>Al entrar a cada pantalla. <c>Estado(EstadoDeSonido.Pausa)</c> recuerda el anterior para <see cref="Reanudar"/>.</summary>
        public void Estado(EstadoDeSonido e)
        {
            bool conSenal = mezcla.Senal != null;
            mezcla.Poner(e);
            if (!conSenal || mezcla.Senal != null) return;
            if (motorDeSenal) motorDeBus.Encender(false);
            motorDeSenal = false;
            CallarSenal();
        }

        public void Reanudar() => mezcla.Reanudar();

        /// <summary>
        /// Abre una conversación de la radio: chasquido, música detrás de la voz y la señal sonora de su capítulo
        /// («senal» de radio.json; null o desconocida = ninguna). Todo se quita solo al pasar a otro estado.
        /// Devuelve los segundos que hay que esperar antes de la primera frase.
        /// </summary>
        public float Mensaje(string senal)
        {
            CallarSenal();
            SenalDeRadio s = SenalDeRadio.De(senal) ?? SenalDeRadio.Ninguna;
            if (s.Tema.HasValue) Tema(s.Tema.Value);
            mezcla.Mensaje(s);
            motorDeSenal = s.Motor;
            motorDeBus.Encender(motorDeSenal);
            if (motorDeSenal) motorDeBus.Velocidad(0);
            if (s.Lluvia.HasValue) Lluvia(s.Lluvia.Value);
            float chasquido = Radio();
            double desde = AudioSettings.dspTime + chasquido;
            foreach ((float en, ToqueDeSenal que, float volumen, float tono) in s.Toques)
                if (que == ToqueDeSenal.CuatroNotas) CuatroNotas(banco.llamada, 1, desde + en, volumen);
                else if (que == ToqueDeSenal.Cajita) CuatroNotas(banco.llamadaCurva, 3, desde + en, volumen);
                else deSenal.Add(que == ToqueDeSenal.Campana ? Sonar(banco.parada, volumen * Niveles.Parada, tono, desde + en)
                    : que == ToqueDeSenal.Hoyo ? Sonar(banco.hoyo, volumen * Niveles.Hoyo, tono, desde + en) : que == ToqueDeSenal.Casete ? Sonar(banco.casete, volumen * Niveles.Casete, tono, desde + en) : Sonar(banco.conexion, volumen * Niveles.Conexion, tono, desde + en));
            return chasquido;
        }

        /// <summary>Re, si, la y sol: el principio de la capa de la llamada, solo. En la cajita van más despacio y en menor.</summary>
        void CuatroNotas(AudioClip llamada, int compases, double cuando, float volumen)
        {
            if (llamada == null || efectos <= 0) return;
            notas.Stop();
            notas.clip = llamada;
            notas.timeSamples = 0;
            notas.volume = volumen * Niveles.CuatroNotas * efectos;
            notas.PlayScheduled(cuando);
            notas.SetScheduledEndTime(cuando + compases * Mezcla.Compas - 0.02);
        }

        /// <summary>Al omitir la conversación no deben quedar campanas en camino.</summary>
        void CallarSenal()
        {
            if (notas.isPlaying) notas.Stop();
            foreach (AudioSource a in deSenal)
                if (a != null && a.isPlaying && (a.clip == banco.parada || a.clip == banco.conexion || a.clip == banco.casete)) a.Stop();
            deSenal.Clear();
        }

        readonly System.Collections.Generic.List<AudioSource> deSenal = new System.Collections.Generic.List<AudioSource>();
        bool motorDeSenal;

        /// <summary>Tras cada jugada (toque, deshacer, +3, reiniciar): decide si entra la tensión.</summary>
        public void Jugada(int girosRestantes, int errores) => mezcla.Jugada(girosRestantes, errores);

        /// <summary>Alguien habla, o hay un mensaje en pantalla: la música se aparta.</summary>
        public void Voz(bool hablando) => mezcla.Voz(hablando);

        /// <summary>Lluvia de 0 a 1. Se aparta sola al resolver.</summary>
        public void Lluvia(float nivel) => nivelLluvia.Ir(Mathf.Clamp01(nivel), 0.8f);

        /// <summary>Motor del bus durante la marcha. Apagarlo al entrar al garaje.</summary>
        public void Motor(bool encendido) => motorDeBus.Encender(encendido);

        /// <summary>Opcional: 0 en las curvas, 1 en las rectas.</summary>
        public void Velocidad(float v) => motorDeBus.Velocidad(v);

        // ---- Tablero ----

        /// <summary>Al aceptar el giro, en el mismo cuadro en que empieza la animación. En el garaje, con fuerza 0.4.</summary>
        public void Giro(float fuerza = 1) => Sonar(banco.giro, fuerza * Niveles.Giro, UnityEngine.Random.Range(0.975f, 1.025f));

        /// <summary>Enlace útil. Si hay dos muy seguidos, el segundo espera a los 250 ms.</summary>
        public void Conexion()
        {
            double? cuando = turnos.Conexion(AudioSettings.dspTime);
            if (cuando.HasValue) Sonar(banco.conexion, Niveles.Conexion, 1, cuando.Value);
        }

        /// <summary>Pieza fija: como mucho una vez por segundo.</summary>
        public void Tope()
        {
            if (turnos.Tope(Time.unscaledTimeAsDouble)) Sonar(banco.tope, Niveles.Tope);
        }

        /// <summary>Pasa por una parada. La segunda y la tercera suenan un escalón más arriba.</summary>
        public void Parada(int numero = 1) => Sonar(banco.parada, Niveles.Parada, numero >= 3 ? 1.25f : numero == 2 ? 1.125f : 1);

        /// <summary>Suben de una a tres personas: sus pasos y un toque de timbre. Va en lugar de <see cref="Parada"/>.</summary>
        public void Suben(int cuantos) => Sonar(cuantos >= 3 ? banco.suben3 : cuantos == 2 ? banco.suben2 : banco.suben1, Niveles.Suben);

        /// <summary>Giran las losas amarradas. Va además de <see cref="Giro"/>.</summary>
        public void Cadena() => Sonar(banco.cadena, Niveles.Cadena, UnityEngine.Random.Range(0.97f, 1.03f));

        /// <summary>La losa se corre a otra celda.</summary>
        public void Desliza() => Sonar(banco.desliza, Niveles.Desliza, UnityEngine.Random.Range(0.96f, 1.04f));

        /// <summary>La losa agrietada aguanta esta vez.</summary>
        public void Agrieta() => Sonar(banco.agrieta, Niveles.Agrieta, UnityEngine.Random.Range(0.96f, 1.04f));

        /// <summary>La losa agrietada se parte y ya no se mueve.</summary>
        public void Rompe() => Sonar(banco.rompe, Niveles.Rompe);

        /// <summary>
        /// Recoge una hoja en La curva 32. La primera trae re; la segunda, si bemol; la tercera, la. La campana de
        /// llegada termina la frase en sol.
        /// </summary>
        public void Hoja(int numero = 1)
        {
            Sonar(banco.hoja, Niveles.Hoja, UnityEngine.Random.Range(0.96f, 1.04f));
            Sonar(banco.nota, Niveles.Nota, numero >= 3 ? 0.7492f : numero == 2 ? 0.7937f : 1, AudioSettings.dspTime + 0.12);
        }

        /// <summary>Se levanta la talanquera de un peaje.</summary>
        /// <summary>El bus entra por un hoyo negro y sale por el otro.</summary>
        public void Hoyo() => Sonar(banco.hoyo, Niveles.Hoyo, UnityEngine.Random.Range(0.97f, 1.03f));

        public void Talanquera() => Sonar(banco.talanquera, Niveles.Talanquera);

        /// <summary>Se acabaron los movimientos en La curva 32: los grillos se callan hasta la próxima jugada.</summary>
        public void PerderTerror()
        {
            mezcla.Perder(banco.pierde != null ? banco.pierde.length : 0.5f);
            Sonar(banco.pierde, Niveles.Pierde);
        }

        /// <summary>Abre el canal. Devuelve los segundos que hay que esperar antes de la frase.</summary>
        public float Radio()
        {
            Sonar(banco.radio, Niveles.Radio);
            return banco.radio != null ? banco.radio.length : 0;
        }

        /// <summary>
        /// Al frenar en la meta: cuatro notas con la melodía apartada. Si se viene del silencio (los finales de temporada), la
        /// música vuelve a entrar en los tres compases de sol, para que todo resuelva en el mismo acorde.
        /// </summary>
        public void Llegada()
        {
            motorDeBus.Encender(false);
            double cuando = 0;
            if (programada && (mezcla.Estado == EstadoDeSonido.Silencio || mezcla.Estado == EstadoDeSonido.Mensaje) && mezcla.Callada)
            {
                posicion = Mezcla.CompasDeSol * Mezcla.Compas;
                Programar();
                cuando = programadaPara;
            }
            mezcla.Apartar((banco.llegada != null ? banco.llegada.length : 0) + 0.1f + (cuando > 0 ? (float)MargenInicial : 0));
            Sonar(banco.llegada, Niveles.Llegada, 1, cuando);
        }

        // ---- Interfaz ----

        public void Clic() => Sonar(banco.clic, Niveles.Clic, UnityEngine.Random.Range(0.98f, 1.02f));
        public void Monedas() => Sonar(banco.monedas, Niveles.Monedas);
        public void Panel() => Sonar(banco.panel, Niveles.Panel);
        public void Desbloqueo() => Sonar(banco.desbloqueo, Niveles.Desbloqueo);
        /// <summary>Solo al recibir el producto, nunca con el pago en trámite.</summary>
        public void Compra() => Sonar(banco.compra, Niveles.Compra);
        public void Error() => Sonar(banco.error, Niveles.Error);
        public void Perilla() => Sonar(banco.perilla, Niveles.Perilla, UnityEngine.Random.Range(0.96f, 1.04f));
        public void Bocina() => Sonar(banco.bocina, Niveles.Bocina);
        public void Puerta() => Sonar(banco.puerta, Niveles.Puerta);

        // ---- Voces grabadas (cuando existan) ----

        /// <summary>Abre el canal, espera el chasquido y dice la frase con la música apartada.</summary>
        public void Hablar(AudioClip frase, bool conChasquido = true, Action alTerminar = null)
        {
            Callar();
            if (frase == null)
            {
                alTerminar?.Invoke();
                return;
            }
            double desde = AudioSettings.dspTime + (conChasquido ? Radio() : 0.02);
            habla.clip = frase;
            habla.PlayScheduled(desde);
            finDeHabla = desde + frase.length;
            alTerminarDeHablar = alTerminar ?? (() => { });
            mezcla.Voz(true);
        }

        /// <summary>Corta la frase que esté sonando, sin avisar de que terminó.</summary>
        public void Callar()
        {
            if (alTerminarDeHablar == null) return;
            habla.Stop();
            alTerminarDeHablar = null;
            mezcla.Voz(false);
        }

        // ---- Interrupciones ----

        /// <summary>Llamar con verdadero antes de mostrar un anuncio y con falso al volver.</summary>
        public void Interrumpir(bool si)
        {
            AudioListener.pause = si;
            if (!si) revision = 0.25f;
        }

        void OnApplicationPause(bool pausa)
        {
            if (!pausa) revision = 0.25f;
        }

        // Auriculares, bluetooth o una llamada: Unity para todas las fuentes y el reloj puede volver a cero.
        void AlCambiarDeSalida(bool cambioElAparato) => reprogramarEn = 2;

        // ---- Cada cuadro ----

        void Update()
        {
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.1f);
            if (AudioListener.pause) return;
            Musica();
            mezcla.Avanzar(dt, posicion);
            motorDeBus.Avanzar(dt);
            nivelLluvia.Avanzar(dt);

            if (techo != null) techo.limitador.Ganancia = mezcla.Salida;
            float vMusica = Volumen(ajustes?.Musica), vAmbiente = Volumen(ajustes?.Ambiente);
            for (int i = 0; i < 4; i++) capas[i].volume = Mathf.Max(Inaudible, mezcla.Capa(i) * entrada.Valor * vMusica);
            Bucle(lluvia, nivelLluvia.Valor * mezcla.Lluvia * vAmbiente, 1, nivelLluvia.Hasta > 0);
            Bucle(motor, motorDeBus.Volumen * mezcla.Motor * Niveles.Motor * vAmbiente, motorDeBus.Tono, motorDeBus.Encendido);
            for (int i = 0; i < fondos.Length; i++)
            {
                float v = mezcla.Fondo((BucleDeFondo)i);
                Bucle(fondos[i], v * vAmbiente, 1, v > Inaudible);
            }
            habla.volume = Volumen(ajustes?.Voz) * Niveles.Voz;
            efectos = Volumen(ajustes?.Efectos);

            if (alTerminarDeHablar != null && AudioSettings.dspTime >= finDeHabla)
            {
                Action fin = alTerminarDeHablar;
                alTerminarDeHablar = null;
                mezcla.Voz(false);
                fin();
            }
        }

        float efectos = 1;

        /// <summary>Al cuadrado: la mitad de la barra se oye como la mitad.</summary>
        static float Volumen(float? v) => v.HasValue ? v.Value * v.Value : 1;

        static void Bucle(AudioSource s, float volumen, float tono, bool encendido)
        {
            if (s.clip == null) return;
            s.volume = volumen;
            s.pitch = tono;
            if (encendido && !s.isPlaying) s.Play();
            else if (!encendido && volumen <= Inaudible && s.isPlaying) s.Stop();
        }

        void Musica()
        {
            if (reprogramarEn >= 0)
            {
                if (reprogramarEn-- > 0) return;
                turnos.Olvidar();
                programada = false;
                finDeHabla = 0; // la frase se cortó con el cambio: no dejar a nadie esperando
            }
            if (mezcla.Tema != tema)
            {
                if (programada && entrada.Valor > 0 && !mezcla.Callada)
                {
                    entrada.Ir(0, 0.5f);
                    entrada.Avanzar(Mathf.Min(Time.unscaledDeltaTime, 0.1f));
                    return;
                }
                PonerTema();
            }
            if (!cargada)
            {
                foreach (AudioSource s in capas)
                {
                    if (s.clip == null || s.clip.loadState == AudioDataLoadState.Failed) return; // sin las cuatro capas no hay música
                    if (s.clip.loadState == AudioDataLoadState.Unloaded) s.clip.LoadAudioData();
                    if (s.clip.loadState != AudioDataLoadState.Loaded) return;
                }
                cargada = true;
            }
            if (!programada)
            {
                Programar();
                return;
            }
            if (AudioSettings.dspTime < programadaPara) return;
            entrada.Ir(1, posicion > 0 ? 0.3f : 0.6f);
            entrada.Avanzar(Mathf.Min(Time.unscaledDeltaTime, 0.1f));
            if (AudioSettings.dspTime < programadaPara + 0.05) return;

            AudioClip c = capas[0].clip;
            if (capas[0].isPlaying) posicion = (double)capas[0].timeSamples / c.frequency;
            if ((revision -= Time.unscaledDeltaTime) > 0) return;
            revision = 1;
            AudioSettings.GetDSPBufferSize(out int trozo, out _);
            bool mal = false;
            int referencia = capas[0].timeSamples;
            foreach (AudioSource s in capas)
            {
                int d = Mathf.Abs(s.timeSamples - referencia);
                mal |= !s.isPlaying || Mathf.Min(d, c.samples - d) > 3 * trozo; // entre dos lecturas puede pasar un trozo
            }
            sospechas = mal ? sospechas + 1 : 0;
            if (mal) revision = 0.1f;
            if (sospechas < 2) return;
            sospechas = 0;
            programada = false;
        }

        /// <summary>Las cuatro capas desde la misma muestra y en el mismo instante del reloj del audio.</summary>
        void Programar()
        {
            programadaPara = AudioSettings.dspTime + MargenInicial;
            int muestra = (int)(posicion * capas[0].clip.frequency) % capas[0].clip.samples;
            foreach (AudioSource s in capas)
            {
                s.Stop();
                s.timeSamples = muestra;
            }
            foreach (AudioSource s in capas) s.PlayScheduled(programadaPara);
            entrada.Ir(0, 0);
            programada = true;
            revision = 1;
        }

        AudioSource Sonar(AudioClip clip, float volumen = 1, float tono = 1, double cuando = 0)
        {
            if (clip == null || efectos <= 0 || AudioListener.pause) return null;
            AudioSource s = null;
            for (int i = 0; i < Voces && s == null; i++)
            {
                siguiente = (siguiente + 1) % Voces;
                if (!voces[siguiente].isPlaying) s = voces[siguiente];
            }
            if (s == null) s = voces[siguiente = (siguiente + 1) % Voces];
            s.Stop();
            s.clip = clip;
            s.volume = volumen * efectos;
            s.pitch = tono;
            if (cuando > AudioSettings.dspTime) s.PlayScheduled(cuando);
            else s.Play();
            return s;
        }
    }
}
