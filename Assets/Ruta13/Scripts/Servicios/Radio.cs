using System;
using System.Collections.Generic;
using System.Linq;
using Ruta13.Nucleo;

namespace Ruta13.Servicios
{
    public enum QuienHabla
    {
        Hermana,
        /// <summary>Quien juega, desde la terminal.</summary>
        Tu,
        /// <summary>No es una voz: lo que se oye por el canal («se corta la señal»).</summary>
        Canal,
        Efrain, Nubia, Anselmo, Alma, Papa, Ines,
        /// <summary>El robot que cuida la terminal en el año 3013.</summary>
        Tuerca,
        /// <summary>Alguien que no se sabe quién es.</summary>
        Voz,
        /// <summary>No es una voz: algo escrito que se lee.</summary>
        Diario
    }

    public enum Momento { AlEntrar, AlLlegar }

    public sealed class Frase
    {
        public QuienHabla Quien { get; internal set; }
        /// <summary>Nombre de quien habla, en textos.json.</summary>
        public string ClaveVoz => "radio.voz." + Quien.ToString().ToLowerInvariant();
        /// <summary>Clave en textos.json.</summary>
        public string Clave { get; internal set; }
        /// <summary>Es texto del documento maestro; si no, es una propuesta.</summary>
        public bool DelDocumento { get; internal set; }
        public string Texto => Textos.De(Clave);
        /// <summary>Segundos que conviene dejar el subtítulo si no hay voz grabada.</summary>
        public float Segundos => Math.Max(1.8f, 0.9f + Texto.Length * 0.055f);
    }

    /// <summary>Una conversación de capítulo o una línea suelta.</summary>
    public sealed class Mensaje
    {
        public string Id { get; internal set; }
        public Viaje Viaje => Viajes.De(Nivel);
        /// <summary>Capítulo dentro de su viaje.</summary>
        public int Capitulo { get; internal set; }
        public string Nivel { get; internal set; }
        public Momento Momento { get; internal set; }
        /// <summary>Línea suelta de un nivel intermedio: no detiene el juego, se enseña sobre el tablero.</summary>
        public bool Suelta { get; internal set; }
        /// <summary>Señal sonora de la pág. 9 (para elegir el ambiente).</summary>
        public string Senal { get; internal set; }
        public IReadOnlyList<Frase> Frases { get; internal set; }
        public string ClaveTitulo => Suelta ? "radio.suelta" : "radio." + Id + ".titulo";
        public string Titulo => Suelta ? Textos.De(ClaveTitulo, int.Parse(Nivel.Substring(1), System.Globalization.CultureInfo.InvariantCulture)) : Textos.De(ClaveTitulo);
    }

    /// <summary>Una hoja de La curva 32 o un registro de Ruta 3013: lo deja un nivel ganado y se lee cuando se quiera.</summary>
    public sealed class Hoja
    {
        public string Nivel { get; internal set; }
        public int Numero { get; internal set; }
        public Viaje Viaje => Viajes.De(Nivel);
        /// <summary>De qué año es el registro («Año 2987»). Las hojas del cuaderno no llevan fecha: null.</summary>
        public string Fecha => Viaje == Viaje.Futuro ? Textos.De("hoja." + Nivel + ".fecha") : null;
        public string Texto => Textos.De("hoja." + Nivel + ".texto");
    }

    /// <summary>
    /// Guion de radio.json y qué se ha oído. La pantalla Radio enseña cada viaje por su lado con
    /// <see cref="MensajesDe"/>, en orden, y lo que se lee de cada uno con <see cref="Hojas"/>.
    /// </summary>
    public sealed class Radio
    {
        readonly Progreso progreso;
        readonly List<Mensaje>[] mensajes = new List<Mensaje>[Viajes.Todos.Count];
        readonly IReadOnlyList<Hoja>[] hojas = new IReadOnlyList<Hoja>[Viajes.Todos.Count];
        readonly Dictionary<string, Mensaje> porId = new Dictionary<string, Mensaje>(), porMomento = new Dictionary<string, Mensaje>();

        /// <summary>Todos los de ese viaje, en orden.</summary>
        public IReadOnlyList<Mensaje> MensajesDe(Viaje v) => mensajes[(int)v];
        /// <summary>Las hojas de La curva 32 o los registros de Ruta 3013, en orden. Las que faltan por ganar salen con <see cref="EstadoMensaje.Bloqueado"/>. La historia no tiene.</summary>
        public IReadOnlyList<Hoja> Hojas(Viaje v) => hojas[(int)v];

        public Radio(string json, Progreso progreso)
        {
            this.progreso = progreso;
            foreach (Viaje v in Viajes.Todos)
            {
                mensajes[(int)v] = new List<Mensaje>();
                var h = new Hoja[v == Viaje.Historia ? 0 : Viajes.Niveles(v)];
                for (int i = 0; i < h.Length; i++) h[i] = new Hoja { Numero = i + 1, Nivel = Viajes.Id(v, i + 1) };
                hojas[(int)v] = Array.AsReadOnly(h);
            }
            foreach (Mensaje m in Leer(json))
            {
                mensajes[(int)m.Viaje].Add(m);
                if (!porId.TryAdd(m.Id, m) || !porMomento.TryAdd(m.Nivel + m.Momento, m)) throw new FormatException("radio.json: " + m.Id + " está dos veces");
            }
        }

        /// <summary>Nueva al ganar su nivel; leída después de <see cref="Leida"/>.</summary>
        public EstadoMensaje Estado(Hoja h) => progreso.EstadoDelMensaje(Progreso.ClaveDeHoja(h.Nivel));

        /// <summary>Se abrió la hoja. Si todavía no se ha ganado no hace nada.</summary>
        public void Leida(Hoja h)
        {
            if (Estado(h) != EstadoMensaje.Bloqueado) progreso.PonerMensaje(Progreso.ClaveDeHoja(h.Nivel), EstadoMensaje.Oido);
        }

        /// <summary>Los trece de la lista, en el orden de los asientos. Son nombres propios: no se traducen.</summary>
        public static readonly IReadOnlyList<string> Nombres = Array.AsReadOnly(new[]
        {
            "Casimiro", "Rosalba", "Eusebio", "Tránsito", "Visitación", "Olmedo", "Críspulo", "Benilda", "Arcadio", "Jairo", "Marlén", "Plutarco", "Rubén"
        });
        /// <summary>Hoja en la que aparece cada uno.</summary>
        static readonly int[] HojaDelNombre = { 11, 13, 15, 17, 17, 22, 24, 27, 32, 40, 45, 55, 100 };

        /// <summary>Cuántos se conocen ya: los primeros de <see cref="Nombres"/>.</summary>
        public int NombresHallados
        {
            get
            {
                int n = 0;
                foreach (int h in HojaDelNombre)
                    if (Estado(hojas[(int)Viaje.Curva32][h - 1]) != EstadoMensaje.Bloqueado) n++;
                return n;
            }
        }

        public int HojasGanadas(Viaje v) => progreso.Superados(v);

        public int HojasSinLeer(Viaje v)
        {
            int n = 0;
            foreach (Hoja h in hojas[(int)v])
                if (Estado(h) == EstadoMensaje.Nuevo) n++;
            return n;
        }

        /// <summary>Hojas en las que cada uno de los trece vuelve a su casa, en la segunda parte de La curva 32.</summary>
        static readonly int[] HojaDeLaCasa = { 106, 110, 110, 118, 120, 123, 126, 129, 134, 136, 140, 143, 150 };
        /// <summary>Cuántos de los trece ya están en su casa.</summary>
        public int EnSuCasa => HojaDeLaCasa.Count(h => progreso.Superados(Viaje.Curva32) >= h);

        /// <summary>Los de un nivel ya ganado están siempre, aunque no hubieran sonado: pasa con los que trae una versión nueva.</summary>
        public EstadoMensaje Estado(Mensaje m)
        {
            EstadoMensaje e = progreso.EstadoDelMensaje(m.Id);
            return e == EstadoMensaje.Bloqueado && progreso.Ganado(m.Nivel) ? EstadoMensaje.Nuevo : e;
        }

        public Mensaje Buscar(string id) => id != null && porId.TryGetValue(id, out Mensaje m) ? m : null;

        /// <summary>Lo que hay que poner al entrar o al llegar, o null si no hay o ya sonó. Lo deja desbloqueado.</summary>
        public Mensaje Para(string nivel, Momento momento)
        {
            if (!porMomento.TryGetValue(nivel + momento, out Mensaje m)) return null;
            EstadoMensaje e = Estado(m);
            if (e == EstadoMensaje.Oido || e == EstadoMensaje.Omitido) return null;
            progreso.PonerMensaje(m.Id, EstadoMensaje.Nuevo);
            return m;
        }

        public void Oido(Mensaje m) => progreso.PonerMensaje(m.Id, EstadoMensaje.Oido);
        /// <summary>Lo saltó: queda en Radio para cuando quiera.</summary>
        public void Omitido(Mensaje m) => progreso.PonerMensaje(m.Id, EstadoMensaje.Omitido);

        /// <summary>Mensajes desbloqueados sin oír de ese viaje: el número de la insignia de su lado de Radio. Las hojas van aparte.</summary>
        public int SinOir(Viaje v)
        {
            int n = 0;
            foreach (Mensaje m in mensajes[(int)v])
            {
                EstadoMensaje e = Estado(m);
                if (e == EstadoMensaje.Nuevo || e == EstadoMensaje.Omitido) n++;
            }
            return n;
        }

        static List<Mensaje> Leer(string json)
        {
            var r = new List<Mensaje>();
            foreach (object x in Json.Lista(Json.LeerObjeto(json), "mensajes"))
            {
                var o = x as Dictionary<string, object> ?? throw new FormatException("radio.json: mensaje");
                var frases = new List<Frase>();
                foreach (object y in Json.Lista(o, "frases"))
                {
                    var f = y as Dictionary<string, object> ?? throw new FormatException("radio.json: frase");
                    frases.Add(new Frase { Quien = Voz(Json.Texto(f, "voz")), Clave = Json.Texto(f, "clave"), DelDocumento = Json.Texto(f, "origen") == "documento" });
                }
                r.Add(new Mensaje
                {
                    Id = Json.Texto(o, "id"), Capitulo = Json.Entero(o, "capitulo"), Nivel = Json.Texto(o, "nivel"),
                    Momento = Json.Texto(o, "momento") == "llegada" ? Momento.AlLlegar : Momento.AlEntrar,
                    Suelta = Json.Booleano(o, "suelta", false), Senal = Json.Texto(o, "senal", null), Frases = frases.AsReadOnly()
                });
            }
            return r;
        }

        static QuienHabla Voz(string t)
        {
            switch (t)
            {
                case "hermana": return QuienHabla.Hermana;
                case "tu": return QuienHabla.Tu;
                case "canal": return QuienHabla.Canal;
                case "efrain": return QuienHabla.Efrain;
                case "nubia": return QuienHabla.Nubia;
                case "anselmo": return QuienHabla.Anselmo;
                case "alma": return QuienHabla.Alma;
                case "papa": return QuienHabla.Papa;
                case "ines": return QuienHabla.Ines;
                case "tuerca": return QuienHabla.Tuerca;
                case "voz": return QuienHabla.Voz;
                case "diario": return QuienHabla.Diario;
                default: throw new FormatException("radio.json: voz «" + t + "»");
            }
        }
    }
}
