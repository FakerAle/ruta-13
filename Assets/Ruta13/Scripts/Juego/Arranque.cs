using System;
using System.Collections.Generic;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Unico objeto de la escena: crea servicios, camaras, mundo e interfaz.
    public sealed class Arranque : MonoBehaviour
    {
        public static Arranque Uno { get; private set; }
        public CamaraOblicua Camara { get; private set; } public Ambiente Ambiente { get; private set; } public Tablero Tablero { get; private set; } public Navegador Nav { get; private set; }
        public RectTransform Lienzo { get; private set; } public Canvas Canvas { get; private set; }
        /// Solo para pruebas: otra carpeta de guardado.
        public static string CarpetaDePrueba
        {
#if UNITY_EDITOR
            get { var c = UnityEditor.SessionState.GetString("r13.carpeta", ""); return c.Length > 0 ? c : null; } set => UnityEditor.SessionState.SetString("r13.carpeta", value ?? "");
#else
            get => null;
#endif
        }

        /// <summary>
        /// Cuenta y ranking de verdad (Unity). Las partidas de prueba del editor (<see cref="CarpetaDePrueba"/>) siguen con los
        /// simulados: nunca entran a la nube ni salen en el ranking de nadie.
        /// </summary>
        static void Servicios(string idioma)
        {
            string carpeta = CarpetaDePrueba ?? Application.persistentDataPath; bool apple = Application.platform != RuntimePlatform.Android;
            Ruta13.Nube.CuentaUnity cuenta = CarpetaDePrueba == null ? new Ruta13.Nube.CuentaUnity(System.IO.Path.Combine(carpeta, "cuenta.json")) { ConApple = apple } : null;
            System.Func<string, string> dato = n => Resources.Load<TextAsset>("Datos/" + n).text;
            // Con los servicios de verdad se cobra en la tienda del teléfono (App Store / Google Play); en las pruebas, la simulada.
            ITienda tienda = cuenta != null ? new Ruta13.Nube.TiendaUnity(Economia.Leer(dato("economia"))) : null;
            Datos.AnunciosDeVerdad = cuenta != null && Ruta13.Nube.AnunciosLevelPlay.Configurados; IAnuncios anuncios = Datos.AnunciosDeVerdad ? new Ruta13.Nube.AnunciosLevelPlay(() => Central.Actual != null && Central.Actual.Progreso.VideosLibres) : cuenta != null ? new AnunciosApagados() : null;
            Central.Crear(carpeta, dato, idioma, tienda: tienda, anuncios: anuncios, cuenta: cuenta, ranking: cuenta != null ? new Ruta13.Nube.RankingUnity(cuenta) : null);
            if (Datos.C.CuentaDePrueba != null) Datos.C.CuentaDePrueba.ConApple = apple;
        }

        void Awake()
        {
            Uno = this; Debug.developerConsoleEnabled = false; Application.targetFrameRate = 60; Input.multiTouchEnabled = false; string idioma = Application.systemLanguage switch { SystemLanguage.Spanish => "es", SystemLanguage.Portuguese => "pt", _ => "en" };
            Servicios(idioma);
            Textos.CambioDeIdioma += () => Kit.Idioma = Textos.Idioma; Kit.Idioma = Textos.Idioma;
            var c = new GameObject("Camara tablero", typeof(Camera), typeof(CamaraOblicua)) { tag = "MainCamera" }; Camara = c.GetComponent<CamaraOblicua>(); var cam = Camara.Cam; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Paleta.Noche; cam.allowHDR = true; var u = cam.GetUniversalAdditionalCameraData(); u.renderPostProcessing = true; u.renderShadows = false; c.AddComponent<AudioListener>();
#if R13_PRUEBA && !UNITY_EDITOR
            Application.logMessageReceived += Anota;
#endif
            Ambiente = new GameObject("Ambiente").AddComponent<Ambiente>(); Ambiente.Luces(); Tablero = new GameObject("Tablero").AddComponent<Tablero>();
            var l = new GameObject("Interfaz", typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster)); Canvas = l.GetComponent<Canvas>(); Canvas.renderMode = RenderMode.ScreenSpaceOverlay; medida = new Vector2Int(Screen.width, Screen.height); Lienzo = (RectTransform)l.transform; Canvas.additionalShaderChannels = (AdditionalCanvasShaderChannels)~0;
            var s = l.GetComponent<CanvasScaler>(); s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; s.referenceResolution = new Vector2(1080, 1920); s.screenMatchMode = CanvasScaler.ScreenMatchMode.MatchWidthOrHeight; escala = s; Escalar();
            new GameObject("Eventos", typeof(EventSystem), typeof(InputSystemUIInputModule)); Suena.Crear(CatalogoArte.Sonidos, Datos.C.Ajustes);
#if R13_PRUEBA && !UNITY_EDITOR
            GrabaSonido.SiSePide(c); // despues del limitador: graba lo que de verdad sale
#endif
            Nav = l.AddComponent<Navegador>(); Nav.Iniciar(Lienzo); Nav.Mundo = Mundo; Boton.Sonido = Suena.Toque; gameObject.AddComponent<Actualizar>();
            Datos.C.Video.Abonado += Premio;
        }

        /// Todo premio de video pasa por aqui: el del nivel lo cuenta su hoja (si sigue abierta) y los demas se dicen arriba. El bus gratis, en grande.
        void Premio(PremioDeVideo x)
        {
            if (x.Para == Videos.Energia) { Suena.Conexion(); if (Nav.ModalActual is not VentEnergia) Nav.Aviso(T.De("energia.sumaste", x.Cantidad), true); } else if (x.Para == Videos.Monedas) { Suena.Monedas(); Nav.Aviso("+" + T.De("comun.monedas", x.Cantidad), true); }
            else if (Nav.Actual is not PantNivel p || p.Partida.Nivel.Id != x.Para) Nav.Aviso(T.De("llegada.video_tarde", Datos.P.BuscarNivel(x.Para).Numero, x.Cantidad), true);
            if (x.Bus != null) this.Despues(0.6f, () => Nav.Abrir<VentVehiculo>(x.Bus)); else if (x.MonedasDeMas > 0) this.Despues(0.6f, () => Nav.Aviso(T.De("videos.sin_bus", x.MonedasDeMas), true));
        }

#if R13_PRUEBA && !UNITY_EDITOR
        /// En las compilaciones de prueba los errores quedan escritos junto a la partida.
        static void Anota(string m, string p, LogType t) { if (t != LogType.Log) System.IO.File.AppendAllText(System.IO.Path.Combine(Application.persistentDataPath, "errores.txt"), DateTime.Now.ToString("HH:mm:ss ") + t + " " + m + "\n" + p + "\n"); }
#endif

        void Start()
        {
            if (PlayerPrefs.GetInt("r13.entro", 0) == 1) Nav.Ir<PantInicio>(null, Paso.Corte); else Nav.Ir<PantAcceso>(null, Paso.Corte);
            if (Datos.P.Origen == Origen.Respaldo) Nav.Aviso(T.De("error.respaldo")); else if (Datos.P.Origen == Origen.Perdido) Nav.Aviso(T.De("error.perdido"));
            Datos.C.Caja.Resultado += Compras.Contar; Datos.C.Cuenta.HayConflicto += () => hayQueElegir = true; Datos.C.Cuenta.Cambiada += () => alDia = true; Datos.C.AlVolver();
#if R13_PRUEBA && !UNITY_EDITOR
            Demo.Empezar(System.IO.Path.Combine(Application.persistentDataPath, "demo.txt"));
#endif
        }

        public void CambiarIdioma() { var a = Nav.Actual; if (a is PantNivel p) { var n = p.Partida.Nivel; Nav.Ir<PantNivel>(n, Paso.Corte); } else if (a is PantInicio) Nav.Ir<PantInicio>(null, Paso.Corte); else Nav.Ir<PantAcceso>(null, Paso.Corte); Nav.Abrir<VentAjustes>(); }
        CanvasScaler escala; Vector2Int medida; bool hayQueElegir, alDia, red = true; float miraRed;
        void Escalar()
        {
            bool alto = (float)Screen.height / Screen.width >= 1.75f; escala.matchWidthOrHeight = alto ? 0 : 1; if (Application.isEditor || Screen.dpi <= 0) return;
            // Pixeles por punto: Android los da por la densidad; en iPhone son 2 o 3.
            float punto = Screen.dpi / 160f; if (Application.platform == RuntimePlatform.IPhonePlayer) punto = Mathf.Max(2, Mathf.Round(punto)); float pixel = alto ? Screen.width / 1080f : Screen.height / 1920f;
            Boton.Minimo = Mathf.Clamp(44 * punto / pixel, 127, 170);
        }
        /// Plegables y pantalla partida: el telefono puede cambiar de tamano a mitad de un nivel.
        void Update()
        {
            if (Screen.width > 0 && (Screen.width != medida.x || Screen.height != medida.y)) { medida = new Vector2Int(Screen.width, Screen.height); Escalar(); if (Nav.Actual) Nav.Actual.Medir(); }
            if (Time.unscaledTime > miraRed) { miraRed = Time.unscaledTime + 5; bool hay = Application.internetReachability != NetworkReachability.NotReachable; if (hay && !red) Datos.C.AlVolver(); red = hay; }
            // La eleccion entre dos viajes espera a un momento tranquilo: nunca con el bus en marcha ni sobre otra ventana.
            if (hayQueElegir && Nav.Actual && !Nav.Moviendo && !Nav.HayModal && Nav.Actual is not (PantLlamada or PantFinal) && !(Nav.Actual is PantNivel n && n.Partida.Intento.Ganado)) { hayQueElegir = false; if (Datos.C.Cuenta.Esperando) VentCuenta.Preguntar(); }
            // Otro telefono con la misma cuenta jugo mas: lo que hay abierto ya no es el viaje de la cuenta. Aqui no se espera.
            if (alDia && Nav.Actual && !Nav.Moviendo && !telon) { alDia = false; Nav.Abrir<VentReinicio>(new VentReinicio.D { titulo = T.De("cuenta.al_dia.titulo"), texto = T.De("cuenta.al_dia") }); }
            Datos.C.Cuenta.Latido(Time.unscaledTime); Calificar.Mirar(this);
        }

        RectTransform telon; public bool Reiniciando => telon;
        /// <summary>
        /// El juego vuelve a empezar con el viaje que haya ahora en el telefono: baja un telon, se tira todo lo que estaba abierto
        /// (incluido un nivel a medias, que ya no es de nadie) y se entra de nuevo.
        /// </summary>
        /// <param name="nuevo">Se cerro la sesion o se borro el viaje: se vuelve a la entrada, donde se elige cuenta.</param>
        public void Reiniciar(Action destino = null, bool nuevo = false)
        {
            if (telon) return; hayQueElegir = alDia = false; Nav.CallarRadio(); Suena.Pausa(false); telon = Kit.Caja(Lienzo, "Telon").Llena(); var f = telon.gameObject.AddComponent<Image>(); f.color = Paleta.Noche; f.raycastTarget = true; var g = telon.gameObject.Grupo(); g.alpha = 0; Piezas.Escudo(telon, 0, 60, 420, new Vector2(0.5f, 0.5f)); var t = Kit.Texto(telon, T.De("comun.cargando"), 44, Paleta.Gris, 700); t.En(0.5f, 0.5f, 0.5f, 0.5f, 0, -260, 800, 80);
            if (nuevo) { PlayerPrefs.DeleteKey("r13.entro"); Opciones.OlvidarGuias(); Calificar.Segundos = 0; } else PlayerPrefs.SetInt("r13.entro", 1); PlayerPrefs.Save();
            this.Ir(0.25f, k => g.alpha = k, () =>
            {
                Nav.CerrarModales(); if (nuevo) Nav.Ir<PantAcceso>(null, Paso.Corte); else if (destino != null) destino(); else PantAcceso.Entrar();
                this.Ir(0.35f, k => { if (g) g.alpha = 1 - k; }, () => { if (telon) Destroy(telon.gameObject); telon = null; }, 0.7f);
            });
        }
        /// Momento tranquilo para poner algo encima: fuera de un nivel o con la hoja de llegada ya puesta. Nunca sobre el tablero.
        public bool Tranquilo()
        {
            if (!Nav.Actual || Nav.Moviendo || Nav.HayModal || hayQueElegir || alDia || telon) return false; if (Nav.Actual is PantNivel n) { var h = n.Segura.GetComponentInChildren<HojaLlegada>(); return h && h.Quieta; } return Nav.Actual is PantInicio or PantMapa or PantTienda or PantRadio or PantRanking;
        }
        void OnApplicationPause(bool p) { Calificar.Guardar(); if (p) Central.Actual?.AlPausar(); else if (Nav && Nav.Actual) Central.Actual?.AlVolver(); }

        // ---------------------------------------------------------------- mundo

        public void Mundo(bool si) { var c = Camara.Cam; c.cullingMask = si ? ~0 : 0; c.allowMSAA = si; c.allowHDR = si; c.GetUniversalAdditionalCameraData().renderPostProcessing = si; if (!si) VerTablero(false); }
        public void VerTablero(bool si) { Tablero.gameObject.SetActive(si); if (!si) { Tablero.Limpiar(); Ambiente.Quitar(); } }

        public void PrepararNivel(Intento i, float arriba, float abajo)
        {
            VerTablero(true); Mundo(true); Encuadrar(i.Nivel, arriba, abajo); Tablero.Montar(i, Datos.ModeloDe(Datos.P.Equipado)); float m = Camara.MedioAlto; Ambiente.Montar(i.Nivel, m * Camara.Cam.aspect, Camara.Centro.y + m, Camara.Centro.y - m);
        }
        public void PrepararMuestra(Nivel n, string vehiculo, float arriba, float abajo)
        {
            VerTablero(true); Mundo(true); Encuadrar(n, arriba, abajo); Tablero.Muestra = true; Tablero.Montar(new Intento(n), Datos.ModeloDe(vehiculo)); Tablero.Muestra = false; float m = Camara.MedioAlto; Ambiente.Montar(n, m * Camara.Cam.aspect, Camara.Centro.y + m, Camara.Centro.y - m, false);
        }
        /// Vuelve a encajar el tablero que ya esta montado.
        public void Reencuadrar(Nivel n, float arriba, float abajo) { Encuadrar(n, arriba, abajo); float m = Camara.MedioAlto; Ambiente.Montar(n, m * Camara.Cam.aspect, Camara.Centro.y + m, Camara.Centro.y - m); }
        /// Tablero de adorno para «Probar»; no pertenece a la campana.
        public Nivel NivelDeMuestra(int[] mascaras, int ancho, int alto)
        {
            var t = new System.Text.StringBuilder(); for (int c = 0; c < mascaras.Length; c++) { int m = mascaras[c]; t.Append(m == 0 ? '.' : Mascara.Salidas(m) == 1 ? 's' : 'f').Append(m.ToString("x")).Append(m.ToString("x")); } return new Nivel($"X01|{ancho}|{alto}|5|6|0|0|{t}||||0");
        }

        /// Cuanto queda libre entre el borde del area segura y la ultima fila, en medidas del lienzo.
        public float BajoElTablero(Nivel n) { float alto = 1080f * Screen.height / Screen.width; return (-n.Alto * 0.5f - (Camara.Centro.y - Camara.MedioAlto)) / (2 * Camara.MedioAlto) * alto - Screen.safeArea.yMin * 1080f / Screen.width; }

        /// Encaja el tablero entre la barra de arriba y las ayudas de abajo (medidas del lienzo, mas el area segura).
        public void Encuadrar(Nivel n, float arriba, float abajo)
        {
            float alto = 1080f * Screen.height / Screen.width, e = 1080f / Screen.width; arriba += (Screen.height - Screen.safeArea.yMax) * e; abajo += Screen.safeArea.yMin * e; float libre = alto - arriba - abajo; const float casa = 0.95f, pie = 0.12f;
            float u = Mathf.Max(20, Mathf.Min((1080 - 40) / (float)n.Ancho, libre / (n.Alto + casa + pie), 290)); Camara.MedioAlto = alto * 0.5f / u; float sobra = Mathf.Max(0, libre / u - (n.Alto + casa + pie)); float norte = n.Alto * 0.5f + casa + sobra * 0.5f; Camara.Centro = new Vector2(0, norte + arriba / u - Camara.MedioAlto); Camara.Aplicar();
        }
    }
}
