using System;
using System.Collections.Generic;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    public enum Proveedor { Google, Apple }

    public enum ResultadoEntrada
    {
        Listo,
        Cancelada,
        SinConexion,
        /// <summary>El teléfono no tiene ninguna cuenta de ese proveedor.</summary>
        SinCuentas,
        /// <summary>Se quería sumar a la cuenta de aquí, pero esa entrada ya es de otro jugador. No se cambió nada.</summary>
        DeOtroJugador,
        Error
    }

    public enum ResultadoDeSubida
    {
        Subida,
        /// <summary>La copia de la cuenta ya no es la que se había visto: no se tocó nada.</summary>
        Cambio,
        SinConexion
    }

    /// <summary>Acceso y copia en la nube. Hoy solo existe la cuenta simulada: nada sale del teléfono.</summary>
    public interface ICuenta
    {
        bool Vinculada { get; }
        Proveedor Proveedor { get; }
        /// <summary>Cómo mostrar a la persona (correo o nombre).</summary>
        string Nombre { get; }
        /// <summary>El jugador de la cuenta: el dueño de su viaje. Null si no hay cuenta, o si todavía no se sabe cuál es.</summary>
        string Jugador { get; }
        /// <summary>Jugador al que ya no se puede volver a entrar (perdió la sesión y su entrada era la página de la 1.0.0), o null. Su viaje queda libre.</summary>
        string Huerfano { get; }
        /// <summary>Si se cierra la sesión ahora no hay cómo volver: antes hay que sumar la entrada directa (<see cref="FaltaDirecta"/>).</summary>
        bool SinRegreso { get; }
        /// <summary>Apple solo se ofrece donde existe.</summary>
        bool Ofrece(Proveedor p);
        /// <summary>
        /// Vinculada con la página de la 1.0.0: sigue sirviendo, pero falta sumarle la entrada directa de Google o de Apple para
        /// poder volver desde otro teléfono. Se hace con <see cref="Entrar"/>, sin cambiar de jugador.
        /// </summary>
        bool FaltaDirecta { get; }
        /// <summary>
        /// Abre la hoja de Google o de Apple. Al volver bien ya se puede bajar y subir, pero la cuenta no se recuerda hasta
        /// <see cref="Confirmar"/>: si el juego se cierra antes, mañana todo está como antes de tocar el botón.
        /// </summary>
        void Entrar(Proveedor p, Action<ResultadoEntrada> listo);
        /// <summary>El viaje de este teléfono ya es el de la cuenta: desde aquí se recuerda.</summary>
        void Confirmar();
        /// <summary>Copia guardada en la cuenta. Primero si se pudo consultar; después el texto, o null si está vacía.</summary>
        void Bajar(Action<bool, string> listo);
        /// <summary>
        /// Cambia la copia de la cuenta, pero solo si sigue siendo <paramref name="vista"/> (null = vacía). Lo tiene que
        /// comprobar el servidor en la misma operación: entre bajar y subir puede haber escrito otro teléfono.
        /// </summary>
        void Subir(string copia, string vista, Action<ResultadoDeSubida> listo);
        void Salir();
        void Eliminar(Action<bool> listo);
    }

    /// <summary>Lo que se enseña de cada copia para elegir: fecha, nivel y saldo.</summary>
    public sealed class ResumenDeCopia
    {
        public DateTime Fecha { get; internal set; }
        /// <summary>Próximo nivel por jugar, o null si ya se terminó la historia.</summary>
        public string Nivel { get; internal set; }
        /// <summary>Niveles de historia ganados.</summary>
        public int Superados { get; internal set; }
        /// <summary>Niveles de La curva 32 ganados.</summary>
        public int SuperadosTerror { get; internal set; }
        /// <summary>Niveles de Ruta 3013 ganados.</summary>
        public int SuperadosFuturo { get; internal set; }
        public int Saldo { get; internal set; }
        public int Vehiculos { get; internal set; }
        /// <summary>No se ha ganado ni comprado nada: se puede sugerir la otra.</summary>
        public bool SinEstrenar { get; internal set; }

        internal static ResumenDeCopia De(Perfil p)
        {
            var r = new ResumenDeCopia { Fecha = p.Cambiado, Saldo = p.Saldo, Vehiculos = p.vehiculos.Count };
            foreach (string id in p.marcas.Keys)
                if (id[0] == 'N') r.Superados++;
                else if (id[0] == 'T') r.SuperadosTerror++;
                else if (id[0] == 'F') r.SuperadosFuturo++;
            for (int i = 1; i <= Viajes.NivelesHistoria && r.Nivel == null; i++)
                if (!p.marcas.ContainsKey(Progreso.IdHistoria(i))) r.Nivel = Progreso.IdHistoria(i);
            r.SinEstrenar = p.marcas.Count == 0 && p.transacciones.Count == 0;
            return r;
        }
    }

    public enum PasoDeVinculo
    {
        /// <summary>El viaje de este teléfono está en la cuenta: se acaba de subir o ya era el mismo.</summary>
        Subida,
        /// <summary>Entró, pero no alcanzó a subir: se sube sola cuando vuelva la conexión.</summary>
        EnEspera,
        /// <summary>En su cuenta hay una copia que este teléfono no conocía (jugó otro teléfono): mostrar las dos y pedir que elija con <see cref="Vinculacion.Elegir"/>.</summary>
        HayQueElegir,
        /// <summary>
        /// Para entrar hay que dejar el viaje de este teléfono: la cuenta ya tiene el suyo, o el de aquí es de otra cuenta.
        /// Mostrar los dos y pedir que confirme con <see cref="Vinculacion.Cambiar"/> o que lo deje con <see cref="Vinculacion.Dejar"/>.
        /// </summary>
        HayQueCambiar,
        /// <summary>Ahora está aquí el viaje de la cuenta: hay que reiniciar el juego.</summary>
        Cambiada,
        Cancelada,
        SinConexion,
        SinCuentas,
        /// <summary>Esa cuenta de Google o de Apple ya tiene su propio viaje: para usarla hay que cerrar antes la sesión de esta.</summary>
        DeOtroJugador,
        /// <summary>Ya se está entrando (segundo toque): no se hizo nada y no hay nada que decir.</summary>
        Ocupada,
        Error
    }

    public enum PasoDeSalida
    {
        /// <summary>El viaje quedó guardado en la cuenta y este teléfono empezó de cero: hay que reiniciar el juego.</summary>
        Lista,
        /// <summary>No se pudo guardar en la cuenta, así que no se cerró nada.</summary>
        SinConexion,
        /// <summary>Otro teléfono guardó algo que este no conocía: primero elegir. Lo avisa <see cref="Vinculacion.HayConflicto"/>.</summary>
        HayQueElegir,
        /// <summary>Antes hay que sumar Google o Apple, o no habría cómo volver a este viaje.</summary>
        FaltaEntrada,
        Ocupada
    }

    /// <summary>
    /// Una cuenta, un viaje; y un viaje, una sola cuenta. Son las reglas que salieron de Pixel Blox (diciembre de 2026):
    /// <list type="bullet">
    /// <item>El viaje del teléfono tiene dueño (<see cref="Progreso.Dueno"/>) y solo se sube a su cuenta.</item>
    /// <item>Solo el invitado que entra a una cuenta vacía conserva lo suyo: pasa a ser el viaje de esa cuenta.</item>
    /// <item>Si la cuenta ya tiene viaje, manda el de la cuenta, y se pregunta antes de dejar el de aquí. Nunca se pisa.</item>
    /// <item>Cerrar la sesión guarda primero (sin conexión no se cierra) y deja el teléfono en cero.</item>
    /// <item>Dos teléfonos con la misma cuenta no se pisan: el que se quedó atrás se pone al día o elige.</item>
    /// </list>
    /// </summary>
    public sealed class Vinculacion
    {
        readonly Progreso progreso;
        readonly ICuenta cuenta;
        string remota, pospuesta;
        bool ocupada, vinculando, cambiando, saliendo, sucio;
        int turno;
        double ultima = double.NegativeInfinity;

        public ResumenDeCopia Local { get; private set; }
        /// <summary>El viaje de la cuenta. Null si está vacía.</summary>
        public ResumenDeCopia Remota { get; private set; }
        /// <summary>Hay una pregunta pendiente (elegir o cambiar). Mientras tanto no se sube nada.</summary>
        public bool Esperando => remota != null || cambiando;
        public ICuenta Cuenta => cuenta;
        /// <summary>Hay sesión y el viaje de este teléfono es el de esa cuenta. Sin esto no se sube nada, nunca.</summary>
        public bool EsMia => cuenta.Vinculada && cuenta.Jugador != null && progreso.Dueno == cuenta.Jugador;
        /// <summary>El viaje de aquí es de una cuenta que perdió la sesión: sigue en el teléfono, pero no se está guardando.</summary>
        public bool SesionPerdida => !cuenta.Vinculada && progreso.Dueno != null && progreso.Dueno != cuenta.Huerfano;
        /// <summary>
        /// La cuenta tiene una copia que este teléfono no conocía: abrir la ventana de elección. Solo avisa de lo que
        /// encuentran <see cref="Reconciliar"/> y <see cref="Elegir"/>; <see cref="Vincular"/> contesta por su propio aviso.
        /// </summary>
        public event Action HayConflicto;
        /// <summary>El viaje de este teléfono se puso al día con lo que guardó otro. Lo que estaba abierto ya no vale: reiniciar.</summary>
        public event Action Cambiada;

        public Vinculacion(Progreso progreso, ICuenta cuenta)
        {
            this.progreso = progreso;
            this.cuenta = cuenta;
            progreso.Cambio += () => sucio = true;
            Reclamar();
        }

        /// <summary>Quien ya tenía cuenta en la 1.0.0, que no apuntaba de quién era el viaje.</summary>
        void Reclamar()
        {
            if (cuenta.Vinculada && progreso.Dueno == null && cuenta.Jugador != null) progreso.PonerDueno(cuenta.Jugador);
        }

        /// <summary>Entra con Google o con Apple. Si ya hay cuenta y le falta la entrada directa, se la suma al mismo jugador.</summary>
        public void Vincular(Proveedor p, Action<PasoDeVinculo> listo)
        {
            if (vinculando || saliendo) { listo(PasoDeVinculo.Ocupada); return; }
            Olvidar();
            bool suma = cuenta.Vinculada;
            int mio = Empezar();
            vinculando = true;
            cuenta.Entrar(p, r =>
            {
                if (mio != turno)
                {
                    if (!suma) cuenta.Salir(); // mientras la hoja estaba abierta se borró el viaje
                    listo(PasoDeVinculo.Cancelada);
                    return;
                }
                if (r != ResultadoEntrada.Listo) { Acabar(mio, Paso(r), listo); return; }
                if (suma && EsMia)
                {
                    cuenta.Confirmar();
                    Comparar(mio, listo);
                }
                else Entrada(mio, listo);
            });
        }

        static PasoDeVinculo Paso(ResultadoEntrada r) => r switch
        {
            ResultadoEntrada.Cancelada => PasoDeVinculo.Cancelada,
            ResultadoEntrada.SinConexion => PasoDeVinculo.SinConexion,
            ResultadoEntrada.SinCuentas => PasoDeVinculo.SinCuentas,
            ResultadoEntrada.DeOtroJugador => PasoDeVinculo.DeOtroJugador,
            _ => PasoDeVinculo.Error
        };

        /// <summary>Recién entró: mirar qué hay en esa cuenta antes de decidir de quién es cada viaje. Hasta entonces no se toca nada.</summary>
        void Entrada(int mio, Action<PasoDeVinculo> listo)
        {
            cuenta.Bajar((bien, copia) =>
            {
                if (mio != turno) { cuenta.Salir(); listo(PasoDeVinculo.Cancelada); return; }
                Perfil otro = string.IsNullOrEmpty(copia) ? null : Progreso.LeerCopia(copia);
                if (!bien || cuenta.Jugador == null || otro == null && !string.IsNullOrEmpty(copia)) // sin saber qué hay (o sin entenderlo) no se entra
                {
                    cuenta.Salir();
                    Acabar(mio, bien ? PasoDeVinculo.Error : PasoDeVinculo.SinConexion, listo);
                    return;
                }
                bool libre = progreso.Dueno == null || progreso.Dueno == cuenta.Huerfano;
                if (progreso.Dueno == cuenta.Jugador || libre && (otro == null || progreso.EsConocida(otro)))
                {
                    // Vuelve a su cuenta, o es un invitado que estrena una: el viaje de aquí es el de la cuenta.
                    if (!progreso.PonerDueno(cuenta.Jugador)) { cuenta.Salir(); Acabar(mio, PasoDeVinculo.Error, listo); return; }
                    cuenta.Confirmar();
                    Seguir(mio, copia, otro, listo);
                    return;
                }
                remota = copia ?? "";
                cambiando = true;
                Local = ResumenDeCopia.De(progreso.Perfil);
                Remota = otro == null ? null : ResumenDeCopia.De(otro);
                if (!progreso.SinEstrenar) { Acabar(mio, PasoDeVinculo.HayQueCambiar, listo); return; }
                ocupada = false;
                Cambiar(hecho => listo(hecho ? PasoDeVinculo.Cambiada : PasoDeVinculo.Error)); // no hay nada que perder: no se pregunta
            });
        }

        /// <summary>
        /// La persona acepta dejar el viaje de este teléfono y seguir con el de la cuenta (o empezar uno, si está vacía). Falso si
        /// no se pudo guardar aquí: todo sigue como estaba y la pregunta sigue pendiente.
        /// </summary>
        public void Cambiar(Action<bool> listo)
        {
            if (!cambiando || ocupada || remota == null) { listo(false); return; }
            string copia = remota.Length == 0 ? null : remota;
            // Lo que pagó un invitado se va con él a su cuenta. Lo de otra cuenta se queda en la suya.
            bool libre = progreso.Dueno == null || progreso.Dueno == cuenta.Huerfano;
            if (copia == null) progreso.EmpezarDeNuevo(cuenta.Jugador);
            else if (!progreso.Reemplazar(copia, cuenta.Jugador, libre)) { listo(false); return; }
            remota = pospuesta = null;
            cambiando = vinculando = false;
            cuenta.Confirmar();
            Subir(Empezar(), copia, paso =>
            {
                listo(true);
                if (paso == PasoDeVinculo.HayQueElegir) HayConflicto?.Invoke();
            });
        }

        /// <summary>
        /// Pone la cuenta al día, o avisa con <see cref="HayConflicto"/> si otro teléfono guardó algo que este no conoce.
        /// Llamar al arrancar, al volver de segundo plano, al volver la conexión y al salir de la app.
        /// </summary>
        /// <returns>Falso si no había nada que hacer: sin cuenta, con una elección pendiente o con otra consulta en marcha.</returns>
        public bool Reconciliar()
        {
            if (!cuenta.Vinculada || Esperando || ocupada) return false;
            if (cuenta.Jugador != null && progreso.Dueno != null && !EsMia)
            {
                cuenta.Salir(); // la sesión es de una cuenta y el viaje de otra (una copia de seguridad del teléfono a medias): ni subir ni bajar
                return false;
            }
            int mio = Empezar();
            sucio = false;
            Comparar(mio, paso =>
            {
                if (paso == PasoDeVinculo.Cambiada) Cambiada?.Invoke();
                if (paso == PasoDeVinculo.SinConexion || paso == PasoDeVinculo.EnEspera) sucio = true; // que el próximo latido lo reintente
                if (paso != PasoDeVinculo.HayQueElegir) return;
                if (remota == pospuesta) remota = null; // «Ahora no» vale hasta cerrar el juego, salvo que la cuenta vuelva a cambiar
                else HayConflicto?.Invoke();
            });
            return true;
        }

        /// <summary>Cada cuánto se guarda sola en la cuenta mientras se juega, si algo cambió.</summary>
        public const double CadaCuanto = 60;

        /// <summary>
        /// Llamar seguido con los segundos que lleva abierto el juego. Guarda lo que cambió sin esperar a que la app pase a segundo
        /// plano (donde el teléfono puede cortarla) y de paso se entera pronto si la cuenta se abrió en otro teléfono.
        /// </summary>
        public void Latido(double ahora)
        {
            if (!sucio || ahora - ultima < CadaCuanto || !EsMia) return;
            if (Reconciliar()) ultima = ahora;
        }

        /// <summary>
        /// Los dos viajes son de la misma cuenta: se queda con el de este teléfono o con el que guardó el otro. Falso si no se pudo
        /// guardar aquí (la elección sigue pendiente). Si lo que falla es la subida contesta verdadero: se reintenta sola, sin
        /// volver a preguntar.
        /// </summary>
        public void Elegir(bool laDeEsteTelefono, Action<bool> listo)
        {
            if (remota == null || cambiando || ocupada || !EsMia) { listo(false); return; }
            string copia = remota;
            if (!(laDeEsteTelefono ? progreso.Descartar(copia) : progreso.Reemplazar(copia, cuenta.Jugador))) { listo(false); return; } // sin guardar no se da por elegida
            remota = pospuesta = null;
            vinculando = false;
            Subir(Empezar(), copia, paso =>
            {
                listo(true);
                if (paso == PasoDeVinculo.HayQueElegir) HayConflicto?.Invoke(); // otro teléfono escribió mientras se decidía
            });
        }

        /// <summary>
        /// «Ahora no». Si estaba entrando a otra cuenta sale de ella y todo queda como estaba. Si es la suya sigue vinculada, sin
        /// subir nada, y se vuelve a preguntar la próxima vez que se abra el juego.
        /// </summary>
        public void Dejar()
        {
            if (cambiando)
            {
                Olvidar();
                cuenta.Salir();
                return;
            }
            pospuesta = remota;
            remota = null;
            vinculando = false;
        }

        /// <summary>
        /// Cierra la sesión, que también es cómo se cambia de cuenta: primero guarda el viaje en la suya (hace falta conexión) y
        /// después este teléfono empieza de cero. Si el viaje se quedara aquí, entrar con otro correo lo copiaría a esa cuenta.
        /// </summary>
        public void CerrarSesion(Action<PasoDeSalida> listo)
        {
            if (vinculando || saliendo || !cuenta.Vinculada) { listo(PasoDeSalida.Ocupada); return; }
            if (cuenta.SinRegreso) { listo(PasoDeSalida.FaltaEntrada); return; }
            if (Esperando) { listo(PasoDeSalida.HayQueElegir); HayConflicto?.Invoke(); return; }
            Olvidar(); // si había una consulta en marcha, esta la reemplaza
            saliendo = true;
            Guardar(Empezar(), 3, listo);
        }

        void Guardar(int mio, int veces, Action<PasoDeSalida> listo) => Comparar(mio, paso =>
        {
            if (paso == PasoDeVinculo.Subida && !progreso.TodoGuardado && veces > 1) { Guardar(Empezar(), veces - 1, listo); return; } // cambió algo mientras subía
            saliendo = false;
            switch (paso)
            {
                case PasoDeVinculo.Cambiada:
                case PasoDeVinculo.Subida when progreso.TodoGuardado:
                    Olvidar();
                    cuenta.Salir(); // primero la sesión: si el juego se cierra aquí, queda un viaje con dueño y nadie lo puede copiar
                    progreso.EmpezarDeNuevo();
                    listo(PasoDeSalida.Lista);
                    break;
                case PasoDeVinculo.HayQueElegir:
                    listo(PasoDeSalida.HayQueElegir);
                    HayConflicto?.Invoke();
                    break;
                default:
                    listo(PasoDeSalida.SinConexion);
                    break;
            }
        });

        /// <summary>Borra la cuenta, su copia y la partida del teléfono. Pedir confirmación antes.</summary>
        public void EliminarCuenta(Action<bool> listo)
        {
            if (cambiando) Dejar(); // la cuenta abierta todavía no es la de este viaje: esa no se borra
            if (!cuenta.Vinculada)
            {
                Olvidar();
                progreso.Eliminar();
                listo(true);
                return;
            }
            Olvidar();
            cuenta.Eliminar(bien =>
            {
                if (bien) progreso.Eliminar();
                listo(bien);
            });
        }

        // Una consulta a la vez. Cerrar la sesión o volver a vincular deja sin efecto la que estuviera en marcha.

        int Empezar()
        {
            ocupada = true;
            return ++turno;
        }

        void Olvidar()
        {
            turno++;
            ocupada = vinculando = cambiando = saliendo = false;
            remota = pospuesta = null;
        }

        void Acabar(int mio, PasoDeVinculo paso, Action<PasoDeVinculo> listo)
        {
            if (mio != turno) paso = PasoDeVinculo.Cancelada;
            else
            {
                ocupada = false;
                if (paso != PasoDeVinculo.HayQueElegir && paso != PasoDeVinculo.HayQueCambiar) vinculando = false;
            }
            listo(paso);
        }

        void Comparar(int mio, Action<PasoDeVinculo> listo)
        {
            cuenta.Bajar((bien, copia) =>
            {
                if (mio != turno || !bien) { Acabar(mio, PasoDeVinculo.SinConexion, listo); return; }
                Reclamar(); // la 1.0.0 podía no saber quién era el jugador hasta abrir la sesión
                Perfil otro = string.IsNullOrEmpty(copia) ? null : Progreso.LeerCopia(copia);
                if (otro == null && !string.IsNullOrEmpty(copia)) { Acabar(mio, PasoDeVinculo.Error, listo); return; } // no pisar una copia que no se entiende
                Seguir(mio, copia, otro, listo);
            });
        }

        /// <summary>El viaje de aquí ya es de esta cuenta: subirlo, ponerlo al día o preguntar.</summary>
        void Seguir(int mio, string copia, Perfil otro, Action<PasoDeVinculo> listo)
        {
            if (otro == null || progreso.EsConocida(otro)) { Subir(mio, string.IsNullOrEmpty(copia) ? null : copia, listo); return; }
            if (progreso.TodoGuardado && EsMia)
            {
                // Aquí no se jugó nada desde la última vez: no hay qué elegir, sigue lo que guardó el otro teléfono.
                Acabar(mio, progreso.Reemplazar(copia, cuenta.Jugador) ? PasoDeVinculo.Cambiada : PasoDeVinculo.Error, listo);
                return;
            }
            Local = ResumenDeCopia.De(progreso.Perfil);
            Remota = ResumenDeCopia.De(otro);
            remota = copia;
            Acabar(mio, PasoDeVinculo.HayQueElegir, listo);
        }

        /// <param name="vista">Lo que había en la cuenta, ya conocido por este teléfono. Es lo único que se puede pisar.</param>
        void Subir(int mio, string vista, Action<PasoDeVinculo> listo)
        {
            if (!EsMia) { Acabar(mio, PasoDeVinculo.Error, listo); return; } // la última puerta: un viaje jamás sube a una cuenta que no es la suya
            string sello = progreso.Perfil.Sello, id = progreso.Perfil.Id;
            if (vista != null && Progreso.LeerCopia(vista).Sello == sello) // ya es la misma
            {
                progreso.ConocerCopia(sello);
                Acabar(mio, PasoDeVinculo.Subida, listo);
                return;
            }
            progreso.AnunciarCopia(sello); // si la app se cierra antes de la respuesta, mañana se reconoce como propia
            cuenta.Subir(progreso.Exportar(), vista, r =>
            {
                if (r == ResultadoDeSubida.Subida && progreso.Perfil.Id == id) progreso.ConocerCopia(sello);
                if (mio == turno && r == ResultadoDeSubida.Cambio) Comparar(mio, listo); // otro teléfono se adelantó: mirar qué dejó
                else Acabar(mio, r == ResultadoDeSubida.Subida ? PasoDeVinculo.Subida : PasoDeVinculo.EnEspera, listo);
            });
        }
    }

    /// <summary>Las cuentas de mentira que comparten varios teléfonos: qué viaje guarda cada una.</summary>
    public sealed class NubeSimulada
    {
        public readonly Dictionary<string, string> Copias = new Dictionary<string, string>();
    }

    /// <summary>
    /// Cuenta de mentira: la «nube» es una variable, o un archivo del teléfono para que siga vinculada al volver a abrir. Con
    /// <see cref="Elegida"/> se cambia de correo, y con <see cref="OtroTelefono"/> se tiene la misma nube en otro teléfono.
    /// </summary>
    public sealed class CuentaSimulada : ICuenta
    {
        readonly ArchivoAtomico archivo;
        readonly NubeSimulada nube;

        /// <param name="ruta">Dónde se guarda. Null: solo en memoria.</param>
        public CuentaSimulada(string ruta = null, IDisco disco = null, NubeSimulada nube = null)
        {
            this.nube = nube ?? new NubeSimulada();
            if (ruta == null) return;
            archivo = new ArchivoAtomico(ruta, 1, disco);
            Dictionary<string, object> o = archivo.Abrir(out _);
            if (o == null) return;
            Elegida = Json.Texto(o, "quien", null) ?? Elegida;
            Vinculada = Json.Booleano(o, "vinculada", false);
            quien = Vinculada ? Elegida : null;
            Proveedor = Json.Texto(o, "proveedor", null) == "apple" ? Proveedor.Apple : Proveedor.Google;
            Nube = Json.Texto(o, "nube", null);
        }

        public CuentaSimulada OtroTelefono() => new CuentaSimulada(nube: nube) { Elegida = Elegida };

        void Guardar()
        {
            if (Vinculada && !confirmada) return;
            archivo?.Guardar(new Dictionary<string, object> { ["vinculada"] = Vinculada, ["quien"] = quien ?? Elegida, ["proveedor"] = Proveedor == Proveedor.Apple ? "apple" : "google", ["nube"] = Nube }, false);
        }

        public bool HayRed = true;
        public bool CancelaLaProxima;
        /// <summary>El correo que la persona tocará en la hoja.</summary>
        public string Elegida = "prueba";
        /// <summary>Lo que hay en la cuenta abierta (o en la que se va a elegir). Se puede llenar a mano para probar un conflicto.</summary>
        public string Nube
        {
            get => nube.Copias.TryGetValue(quien ?? Elegida, out string x) ? x : null;
            set
            {
                if (value == null) nube.Copias.Remove(quien ?? Elegida);
                else nube.Copias[quien ?? Elegida] = value;
            }
        }
        public bool ConApple = true;
        string quien;
        bool confirmada = true;

        public bool Vinculada { get; private set; }
        public Proveedor Proveedor { get; private set; }
        public string Nombre => Vinculada ? quien + (Proveedor == Proveedor.Google ? "@gmail.com" : "@icloud.com") : null;
        public string Jugador => Vinculada ? "sim-" + quien : null;
        public string Huerfano { get; set; }
        public bool SinRegreso { get; set; }

        public bool Ofrece(Proveedor p) => p != Proveedor.Apple || ConApple;
        public bool FaltaDirecta => SinRegreso;

        public void Entrar(Proveedor p, Action<ResultadoEntrada> listo)
        {
            if (CancelaLaProxima)
            {
                CancelaLaProxima = false;
                listo(ResultadoEntrada.Cancelada);
                return;
            }
            if (!HayRed) { listo(ResultadoEntrada.SinConexion); return; }
            if (Vinculada)
            {
                // Sumar la entrada directa: solo si ese correo no tiene ya su propio jugador.
                if (Elegida != quien && nube.Copias.ContainsKey(Elegida)) { listo(ResultadoEntrada.DeOtroJugador); return; }
                SinRegreso = false;
                listo(ResultadoEntrada.Listo);
                return;
            }
            quien = Elegida;
            Vinculada = true;
            confirmada = false;
            Proveedor = p;
            listo(ResultadoEntrada.Listo);
        }

        public void Confirmar()
        {
            confirmada = true;
            Guardar();
        }

        /// <summary>La sesión venció sola, como puede pasar con la de verdad.</summary>
        public void PerderSesion()
        {
            if (SinRegreso) Huerfano = Jugador;
            Salir();
        }

        public void Bajar(Action<bool, string> listo) => listo(HayRed && Vinculada, HayRed && Vinculada ? Nube : null);

        public void Subir(string copia, string vista, Action<ResultadoDeSubida> listo)
        {
            if (!HayRed || !Vinculada) { listo(ResultadoDeSubida.SinConexion); return; }
            if ((Nube ?? "") != (vista ?? "")) { listo(ResultadoDeSubida.Cambio); return; }
            Nube = copia;
            Guardar();
            listo(ResultadoDeSubida.Subida);
        }

        public void Salir()
        {
            Vinculada = SinRegreso = false;
            quien = null;
            confirmada = true;
            Guardar();
        }

        public void Eliminar(Action<bool> listo)
        {
            if (HayRed)
            {
                Nube = null;
                Vinculada = false;
                quien = null;
                Guardar();
            }
            listo(HayRed);
        }
    }
}
