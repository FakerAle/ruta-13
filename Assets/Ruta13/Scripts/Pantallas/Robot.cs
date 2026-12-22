#if UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using UnityEngine;
using UnityEngine.EventSystems;

namespace Ruta13.Juego
{
    /// Jugador automatico, solo en el editor. Toca por donde tocaria un dedo: lanza el rayo de la interfaz
    /// y solo pulsa lo que de verdad esta debajo. Anota cada nivel en un CSV.
    public sealed class Robot : MonoBehaviour
    {
        public static Robot Uno; public static string Estado = "parado"; public static int Errores; static readonly List<string> fallos = new();
        /// Sin animaciones: solo la ultima jugada va con el dedo. Para repasar cientos de tableros.
        public static bool Rapido; public static float Pausa = 0.02f; public static bool Grabando; readonly List<RaycastResult> golpes = new();

        public static void Correr(string desde, string hasta, string csv, float velocidad)
        {
            if (Uno) Destroy(Uno.gameObject); Uno = new GameObject("Robot").AddComponent<Robot>(); Application.logMessageReceived -= Oye; Application.logMessageReceived += Oye; fallos.Clear(); Errores = 0; Candado(true); Time.timeScale = velocidad; Uno.StartCoroutine(Uno.Ruta(desde, hasta, csv));
        }
        static bool cerrado;
        /// Mientras juega, Unity no recompila aunque cambien archivos.
        static void Candado(bool si) { if (si == cerrado) return; cerrado = si; if (si) { UnityEditor.EditorApplication.LockReloadAssemblies(); UnityEditor.AssetDatabase.DisallowAutoRefresh(); } else { UnityEditor.AssetDatabase.AllowAutoRefresh(); UnityEditor.EditorApplication.UnlockReloadAssemblies(); } }
        static void Oye(string m, string s, LogType t) { if (t == LogType.Error || t == LogType.Exception || t == LogType.Assert) { Errores++; if (fallos.Count < 30) fallos.Add(m); } }
        void OnDestroy() { Application.logMessageReceived -= Oye; Candado(false); }

        static Navegador Nav => Navegador.Uno;
        /// Toca un punto de la pantalla. Devuelve lo que habia debajo.
        public GameObject Tocar(Vector2 p)
        {
            var es = EventSystem.current; var e = new PointerEventData(es) { position = p, pressPosition = p, button = PointerEventData.InputButton.Left }; golpes.Clear(); es.RaycastAll(e, golpes); if (golpes.Count == 0) return null; var g = golpes[0].gameObject; e.pointerCurrentRaycast = e.pointerPressRaycast = golpes[0];
            var d = ExecuteEvents.ExecuteHierarchy(g, e, ExecuteEvents.pointerDownHandler); var c = ExecuteEvents.GetEventHandler<IPointerClickHandler>(g); e.pointerPress = d ? d : c; if (d) ExecuteEvents.Execute(d, e, ExecuteEvents.pointerUpHandler); if (c) ExecuteEvents.Execute(c, e, ExecuteEvents.pointerClickHandler); return c ? c : d ? d : g;
        }
        /// Busca un boton por su rotulo y lo toca en el centro; falso si algo lo tapa.
        public bool Boton(string texto)
        {
            foreach (var b in FindObjectsByType<Boton>(FindObjectsSortMode.None))
            {
                if (!b.isActiveAndEnabled || !b.Activo || !b.Rotulo || b.Rotulo.text != texto) continue; var r = (RectTransform)b.transform; var v = new Vector3[4]; r.GetWorldCorners(v); var g = Tocar((v[0] + v[2]) * 0.5f); if (g && (g.transform.IsChildOf(b.transform) || b.transform.IsChildOf(g.transform))) return true;
            }
            return false;
        }

        /// Los niveles de un viaje, con cada ruta extra detras de su capitulo.
        static IEnumerable<Nivel> EnOrden(Viaje v)
        {
            var P = Datos.P; for (int i = 1; i <= Viajes.Niveles(v); i++) { var n = P.BuscarNivel(Viajes.Id(v, i)); yield return n; if (v == Viaje.Historia && n.Capitulo <= 10 && Viajes.Rango(v, n.Capitulo).hasta == i) yield return P.BuscarNivel(Progreso.IdExtra(n.Capitulo)); }
        }

        IEnumerator Ruta(string desde, string hasta, string csv)
        {
            yield return null;
            var sb = new StringBuilder("nivel;capitulo;tamano;minimo;limite;giros;restantes;marca_min;insignia;premio;saldo;postal;vehiculo;hora;celda_px;segundos;errores;resultado\n"); if (desde == "N001" || !File.Exists(csv)) File.WriteAllText(csv, sb.ToString());
            var lista = new List<Nivel>(); bool dentro = false; foreach (var n in EnOrden(Viajes.De(desde))) { if (n.Id == desde) dentro = true; if (dentro) lista.Add(n); if (n.Id == hasta) break; }
            // Las extra se juegan al abrirse, despues de cerrar su capitulo, si estan en la lista.
            foreach (var n in lista)
            {
                Estado = n.Id; int err = Errores; float t0 = Time.unscaledTime; string mal = null; yield return Jugar(n, m => mal = m); var i = ultimo; var ll = llegada;
                float px = Arranque.Uno.Camara.Cam.pixelHeight / (2 * Arranque.Uno.Camara.MedioAlto) * 1080f / Screen.width;
                string fila = $"{n.Id};{n.Capitulo};{n.Ancho}x{n.Alto};{n.Minimo};{n.Limite};{ll?.Giros};{i?.GirosRestantes};{(ll != null && ll.ConMinimo ? 1 : 0)};{(Datos.P.Insignia(n.Id) ? 1 : 0)};{ll?.Premio};{Datos.P.Saldo};{ll?.PostalNueva};{ll?.VehiculoNuevo};{Historia.Hora(n, true)};{px:0};{Time.unscaledTime - t0:0.0};{Errores - err};{mal ?? "ok"}\n";
                File.AppendAllText(csv, fila); if (mal != null) { Estado = "FALLO " + n.Id + ": " + mal; File.AppendAllText(csv, "# " + mal + "\n" + string.Join("\n", fallos)); Time.timeScale = 1; Candado(false); yield break; }
            }
            Candado(false); Time.timeScale = 1; Estado = "fin, errores " + Errores; if (fallos.Count > 0) File.AppendAllText(csv, "# " + string.Join("\n# ", fallos));
        }

        /// En la radio toca el dialogo (como quien lee rapido) hasta que salga el boton de seguir.
        void PasarRadio() { if (!Boton(T.De("llamada.ver_mapa")) && !Boton(T.De("comun.continuar"))) Tocar(new Vector2(Screen.width * 0.5f, Screen.height * 0.22f)); }
        Intento ultimo; Llegada llegada;
        IEnumerator Hasta(Func<bool> f, float max, Action<bool> r) { if (Rapido && max >= 3) max *= 6; /* la Mac puede ir cargada */ float t = 0; while (!f() && t < max) { t += Time.unscaledDeltaTime; yield return null; } r(f()); }

        /// Entra al nivel (desde la pantalla que haya), lo resuelve con los toques minimos y espera la hoja de llegada.
        IEnumerator Jugar(Nivel n, Action<string> mal)
        {
            bool ok = false; llegada = null; if (Nav.ModalActual is VentRegalo) { Boton(T.De("regalo.recibir")); yield return Esperar(1f); Boton(T.De("comun.continuar")); yield return Hasta(() => !Nav.HayModal, 3, _ => { }); }
            // 1. Llegar a la pantalla del nivel por los botones; si no se puede, por el mapa.
            if (!(Nav.Actual is PantNivel q && q.Partida.Nivel.Id == n.Id && q.Partida.Llegada == null))
            {
                if (!n.EsExtra && FindFirstObjectByType<HojaLlegada>() && !Nav.HayModal) { Boton(T.De("comun.siguiente")); yield return Hasta(() => Nav.Actual is PantNivel a && a.Partida.Nivel.Id == n.Id || Nav.Actual is PantLlamada, 2, b => ok = b); }
                if (Nav.Actual is PantLlamada) { yield return Hasta(() => !Nav.Moviendo, 3, _ => { }); yield return Esperar(0.3f); for (int k = 0; k < 40 && Nav.Actual is PantLlamada; k++) { PasarRadio(); yield return Esperar(0.25f); } }
                if (!(Nav.Actual is PantNivel c && c.Partida.Nivel.Id == n.Id)) { if (Datos.P.PorQueCerrado(n.Id).Motivo == MotivoCierre.Peaje) yield return Peaje(Datos.P.PorQueCerrado(n.Id).Temporada); if (!Datos.P.Abierto(n.Id)) { mal("esta cerrado: " + Datos.P.PorQueCerrado(n.Id).Motivo); yield break; } PantInicio.Jugar(n); yield return Esperar(0.2f); if (Nav.Actual is PantLlamada) for (int k = 0; k < 40 && Nav.Actual is PantLlamada; k++) { PasarRadio(); yield return Esperar(0.25f); } }
                yield return Hasta(() => Nav.Actual is PantNivel a && a.Partida.Nivel.Id == n.Id && !Nav.Moviendo, 6, b => ok = b); if (!ok) { mal("no abrio la pantalla (" + (Nav.Actual ? Nav.Actual.GetType().Name : "nada") + ")"); yield break; }
            }
            var p = (PantNivel)Nav.Actual; var cam = Arranque.Uno.Camara; var tab = Arranque.Uno.Tablero; yield return Hasta(() => !Nav.Moviendo && !Nav.HayModal, 4, b => ok = b); if (!ok) { mal("quedo una ventana encima"); yield break; } yield return null; yield return null; // la pantalla vieja se destruye al acabar el cuadro
            // 2. Cada celda movil debe estar a la vista y sin nada encima.
            foreach (int c in n.Moviles) { var e = cam.EnPantalla(tab.Centro(c)); if (e.x < 0 || e.y < 0 || e.x > Screen.width || e.y > Screen.height) { mal("celda fuera de pantalla " + c); yield break; } var d = new PointerEventData(EventSystem.current) { position = e }; golpes.Clear(); EventSystem.current.RaycastAll(d, golpes); if (golpes.Count == 0 || !golpes[0].gameObject.GetComponentInParent<Toque>()) { mal("celda tapada " + c + " por " + (golpes.Count > 0 ? Ruta_(golpes[0].gameObject.transform) : "nada")); yield break; } }
            // 2b. Tarjetas que explican lo nuevo: tapan el tablero hasta tocar «Entendido».
            if (p.ConGuia) yield return Esperar(0.95f); for (int k = 0; k < 4 && p.ConGuia; k++) { bool si = false; for (float t = 0; t < 8 && !(si = Boton(T.De("comun.entendido"))); t += Time.unscaledDeltaTime) yield return null; if (!si) { mal("no se pudo cerrar la explicacion"); yield break; } yield return Esperar(0.1f); }
            // 3. Resolver.
            for (int v = 0; v < 200 && !p.Partida.Intento.Ganado; v++)
            {
                var e = p.Partida.Intento.Pista(); if (Rapido && e.Necesarios > 1) { p.Partida.Mover(e.Celda, e.Accion); if (p.Partida.Intento.Pista().Necesarios <= 1) { tab.Refrescar(true); yield return null; } continue; } if (e.Celda < 0) { mal("el nivel no tiene salida: " + e.Motivo); yield break; } int antes = p.Partida.Intento.GirosRestantes; Tocar(cam.EnPantalla(tab.Centro(e.Celda)));
                if (n.SeElige) { yield return null; if (!Icono_("Lado " + e.Accion)) { mal("no salio el lado " + e.Accion + " en la celda " + e.Celda); yield break; } } if (p.Partida.Intento.GirosRestantes != antes - 1) { mal("el toque no movio la celda " + e.Celda); yield break; } yield return Hasta(() => !tab.Ocupado, 3, b => ok = b); if (Pausa > 0) yield return Esperar(Pausa);
            }
            ultimo = p.Partida.Intento; if (!ultimo.Ganado) { mal("no gano con los toques de referencia"); yield break; } llegada = p.Partida.Llegada;
            // 4. Viaje y hoja (o final).
            if (Rapido) { yield return Esperar(0.25f); tab.Saltar = true; }
            if (llegada != null && (llegada.FinDeTemporada > 0 || llegada.Final != null)) { yield return Hasta(() => Nav.Actual is PantFinal, 40, b => ok = b); if (!ok) mal("no salio el final"); yield break; }
            yield return Hasta(() => FindFirstObjectByType<HojaLlegada>(), 40, b => ok = b); if (!ok) { mal("no salio la hoja de llegada"); yield break; } llegada = p.Partida.Llegada; yield return Esperar(Rapido && llegada.VehiculoNuevo == null && llegada.PostalNueva == null ? 0.1f : 0.8f);
            if (llegada.VehiculoNuevo != null || llegada.PostalNueva != null)
            {
                // Con prisa: «Siguiente» antes de que salga el premio. Tiene que verse igual y despues seguir.
                bool prisa = n.Numero % 2 == 1; if (prisa && !Boton(T.De("comun.siguiente")) && !Boton(T.De("llegada.mapa"))) { mal("no se pudo tocar Siguiente"); yield break; } yield return Hasta(() => Nav.HayModal, 6, b => ok = b); if (!ok) { mal("no salio el premio"); yield break; } yield return Esperar(0.5f); if (!Cierra()) { mal("no se pudo cerrar el premio"); yield break; }
                yield return Hasta(() => !Nav.HayModal, 3, b => ok = b); if (!ok) { mal("el premio no se cerro"); yield break; } yield return Esperar(0.4f); if (prisa && Nav.Actual == p) { mal("despues del premio no siguio"); yield break; }
            }
            else if (!Rapido && n.Numero % 10 == 4 && !n.EsExtra && Datos.P.Proximo(n.Viaje) != null && Datos.P.Abierto(Datos.P.Proximo(n.Viaje))) yield return PorElMapa(mal, n.Viaje);
        }
        /// Paga el peaje (tienda simulada) con los mismos botones que una persona.
        IEnumerator Peaje(int temporada)
        {
            yield return Hasta(() => !Nav.Moviendo, 5, _ => { }); Nav.CerrarModales(); Nav.Abrir<VentPeaje>(temporada); yield return Esperar(0.5f); if (Datos.P.Economia.EsGratis(temporada)) { if (!Boton(T.De("peaje.abrir_gratis"))) { Debug.LogError("No se pudo tocar el peaje gratis"); yield break; } yield return Hasta(() => Datos.P.TieneTemporada(temporada), 4, _ => { }); yield return Esperar(1.2f); yield break; } string precio = Datos.C.Caja.Precio(Datos.P.Economia.Peaje(temporada).Id); if (!Boton(T.De("peaje.pagar", precio))) { Debug.LogError("No se pudo tocar el peaje"); yield break; } yield return Hasta(() => Nav.ModalActual is VentConfirmar, 4, _ => { }); yield return Esperar(0.4f); Boton(T.De("comun.si")); yield return Hasta(() => Datos.P.TieneTemporada(temporada), 8, _ => { }); yield return Esperar(1.2f);
        }
        bool Cierra() { if (Boton(T.De("comun.ahora_no"))) return true; foreach (var b in FindObjectsByType<Boton>(FindObjectsSortMode.None)) if (b.name == "Icono Cerrar") { var r = (RectTransform)b.transform; var v = new Vector3[4]; r.GetWorldCorners(v); Tocar((v[0] + v[2]) * 0.5f); return true; } return false; }

        /// Hoja -> Mapa -> lanzar el mapa con el dedo -> tocar el paradero siguiente -> Jugar.
        IEnumerator PorElMapa(Action<string> mal, Viaje via)
        {
            bool ok = false; if (!Boton(T.De("barra.mapa"))) { mal("no se pudo tocar Mapa"); yield break; } yield return Hasta(() => Nav.Actual is PantMapa && !Nav.Moviendo, 5, b => ok = b); if (!ok) { mal("no abrio el mapa"); yield break; } var cam = Arranque.Uno.Camara; float z0 = cam.Centro.y;
            var es = EventSystem.current; var z = FindFirstObjectByType<ZonaMapa>().gameObject; var p = new Vector2(Screen.width * 0.5f, Screen.height * 0.6f); var e = new PointerEventData(es) { position = p }; ExecuteEvents.Execute(z, e, ExecuteEvents.pointerDownHandler); for (int i = 0; i < 8; i++) { e.delta = new Vector2(0, -Screen.height * 0.022f); e.position += e.delta; ExecuteEvents.Execute(z, e, ExecuteEvents.dragHandler); yield return null; } float z1 = cam.Centro.y; ExecuteEvents.Execute(z, e, ExecuteEvents.pointerUpHandler); yield return Esperar(0.6f); float z2 = cam.Centro.y;
            if (z1 - z0 < 0.2f) { mal("el mapa no se arrastro"); yield break; } if (z2 - z1 < 0.1f) { mal("el mapa no siguio con impulso"); yield break; }
            string id = Datos.P.Proximo(via); foreach (var b in FindObjectsByType<Boton>(FindObjectsSortMode.None)) if (b.name == "Icono Aqui") { var r = (RectTransform)b.transform; var v = new Vector3[4]; r.GetWorldCorners(v); Tocar((v[0] + v[2]) * 0.5f); break; }
            yield return Esperar(1.4f); Tocar(cam.EnPantalla(MapaMundo.PosicionDe(id))); yield return Esperar(0.6f); if (!Boton(T.De("inicio.jugar"))) { mal("no salio la ficha de " + id); yield break; } yield return Esperar(0.3f);
        }
        // ---------------------------------------------------------------- maltrato: dedos rapidos y salidas a destiempo

        /// Toca todo dos o mas veces en el mismo cuadro, sale a mitad de giro y manda la app al fondo. Deja el resultado en Estado.
        public static void Maltratar(string nivel) { if (Uno) Destroy(Uno.gameObject); Uno = new GameObject("Robot").AddComponent<Robot>(); Application.logMessageReceived -= Oye; Application.logMessageReceived += Oye; fallos.Clear(); Errores = 0; Time.timeScale = 1; Estado = "maltrato"; Uno.StartCoroutine(Uno.Maltrato(Datos.P.BuscarNivel(nivel))); }
        bool Icono_(string nombre) { foreach (var b in FindObjectsByType<Boton>(FindObjectsSortMode.None)) if (b.name == "Icono " + nombre && b.isActiveAndEnabled) { var r = (RectTransform)b.transform; var v = new Vector3[4]; r.GetWorldCorners(v); Tocar((v[0] + v[2]) * 0.5f); return true; } return false; }
        IEnumerator Maltrato(Nivel n)
        {
            var sb = new StringBuilder(); int malos = 0; void Dice(string que, bool bien, object dato = null) { if (!bien) malos++; sb.Append((bien ? "bien  " : "MAL   ") + que + (dato != null ? " (" + dato + ")" : "") + "\n"); Estado = "maltrato " + que; }
            var cam = Arranque.Uno.Camara; var tab = Arranque.Uno.Tablero; PantNivel p = null; Intento I() => p.Partida.Intento; void Dedo(int c) => Tocar(cam.EnPantalla(tab.Centro(c)));
            IEnumerator Entra() { Nav.Ir<PantNivel>(n); yield return Hasta(() => Nav.Actual is PantNivel && !Nav.Moviendo, 4, _ => { }); p = (PantNivel)Nav.Actual; yield return Esperar(p.ConGuia ? 1.2f : 0.4f); for (int k = 0; k < 4 && p.ConGuia; k++) { Boton(T.De("comun.entendido")); yield return Esperar(0.4f); } }
            IEnumerator Quieto() { yield return Hasta(() => !tab.Ocupado, 3, _ => { }); yield return null; }
            yield return Entra(); p.Reiniciar(); yield return null; int a = n.Moviles[0], b = n.Moviles[1];

            int g = I().GirosRestantes; for (int k = 0; k < 6; k++) Dedo(a); yield return Quieto(); Dice("seis toques a la misma pieza en un cuadro: un solo giro", I().GirosRestantes == g - 1, g - I().GirosRestantes);
            g = I().GirosRestantes; Dedo(a); Dedo(b); yield return Quieto(); Dice("dos dedos en dos piezas: un solo giro", I().GirosRestantes == g - 1, g - I().GirosRestantes);
            g = I().GirosRestantes; for (int k = 0; k < 3; k++) { Dedo(a); yield return Esperar(0.12f); } yield return Quieto(); Dice("tres toques rapidos de verdad: tres giros", I().GirosRestantes == g - 3, g - I().GirosRestantes);
            g = I().GirosRestantes; Dedo(a); yield return Esperar(0.12f); Dedo(b); yield return Quieto(); Dice("dos piezas seguidas sin esperar: dos giros", I().GirosRestantes == g - 2, g - I().GirosRestantes);
            int kit = p.Partida.Gratis(Ayuda.Deshacer), saldo = Datos.P.Saldo; g = I().GirosRestantes; Boton(T.De("tablero.deshacer")); Boton(T.De("tablero.deshacer")); yield return Quieto(); Dice("Deshacer dos veces: devuelve y cobra una", I().GirosRestantes == g + 1 && kit - p.Partida.Gratis(Ayuda.Deshacer) + (saldo - Datos.P.Saldo) / 60 == 1, $"{g}->{I().GirosRestantes}, kit {kit}->{p.Partida.Gratis(Ayuda.Deshacer)}, saldo {saldo}->{Datos.P.Saldo}");
            kit = p.Partida.Gratis(Ayuda.Pista); saldo = Datos.P.Saldo; Boton(T.De("tablero.pista")); Boton(T.De("tablero.pista")); Boton(T.De("tablero.pista")); yield return Esperar(0.4f); Dice("Pista tres veces: cobra una", kit - p.Partida.Gratis(Ayuda.Pista) + (saldo - Datos.P.Saldo) / 100 == 1, $"kit {kit}->{p.Partida.Gratis(Ayuda.Pista)}, saldo {saldo}->{Datos.P.Saldo}");
            kit = p.Partida.Gratis(Ayuda.Extra); saldo = Datos.P.Saldo; g = I().GirosRestantes; Boton(T.De("tablero.mas_giros")); Boton(T.De("tablero.mas_giros")); yield return Esperar(0.5f); bool uno = I().GirosRestantes == g + 1 && kit - p.Partida.Gratis(Ayuda.Extra) + (saldo - Datos.P.Saldo) / 100 == 1; Boton(T.De("tablero.mas_giros")); yield return Esperar(0.5f); Dice("+1 giro: un doble toque suma y cobra una; otro toque, otra", uno && I().GirosRestantes == g + 2 && kit - p.Partida.Gratis(Ayuda.Extra) + (saldo - Datos.P.Saldo) / 100 == 2, $"{g}->{I().GirosRestantes}, kit {kit}->{p.Partida.Gratis(Ayuda.Extra)}, saldo {saldo}->{Datos.P.Saldo}");

            Icono_("Pausa"); Icono_("Pausa"); yield return Esperar(0.5f); int vent = FindObjectsByType<VentPausa>(FindObjectsSortMode.None).Length; Dice("Pausa dos veces: una ventana", vent == 1, vent); g = I().GirosRestantes; Dedo(a); yield return Esperar(0.3f); Dice("con la pausa abierta el tablero no se mueve", I().GirosRestantes == g);
            Boton(T.De("comun.continuar")); Boton(T.De("comun.continuar")); yield return Hasta(() => !Nav.HayModal, 2, _ => { }); yield return Esperar(0.3f); Dice("Continuar dos veces: vuelve al nivel", !Nav.HayModal && Nav.Actual == p);

            g = I().GirosRestantes; Dedo(a); int queda = I().Mascaras[a]; Icono_("Pausa"); yield return Esperar(0.05f); Nav.Ir<PantMapa>(n.Id); yield return Hasta(() => Nav.Actual is PantMapa && !Nav.Moviendo, 4, _ => { }); yield return Esperar(0.6f); yield return Entra(); Dice("salir al mapa a mitad de giro: al volver el giro esta hecho", I().GirosRestantes == g - 1 && I().Mascaras[a] == queda, $"{g}->{I().GirosRestantes}");
            g = I().GirosRestantes; Dedo(b); p.SendMessage("OnApplicationPause", true); Arranque.Uno.SendMessage("OnApplicationPause", true, SendMessageOptions.DontRequireReceiver); yield return null; Arranque.Uno.SendMessage("OnApplicationPause", false, SendMessageOptions.DontRequireReceiver); yield return Esperar(0.5f); Dice("app al fondo a mitad de giro: giro guardado y pausa abierta", I().GirosRestantes == g - 1 && FindObjectsByType<VentPausa>(FindObjectsSortMode.None).Length == 1); Boton(T.De("comun.continuar")); yield return Hasta(() => !Nav.HayModal, 2, _ => { }); yield return Esperar(0.3f);
            Dedo(a); p.Reiniciar(); yield return Esperar(0.5f); Dice("reiniciar a mitad de giro: limite completo", I().GirosRestantes == n.Limite + Datos.P.BonoDeGiros && !tab.Ocupado, I().GirosRestantes);

            saldo = Datos.P.Saldo; bool nueva = !Datos.P.Ganado(n.Id); for (int v = 0; v < 99 && !I().Ganado; v++) { int celda = I().Pista().Celda; Dedo(celda); Dedo(celda); yield return Quieto(); } Dice("resolver con dobles toques", I().Ganado, I().GirosRestantes);
            g = I().GirosRestantes; Dedo(a); Dedo(b); Icono_("Pausa"); Nav.Actual.Atras(); p.SendMessage("OnApplicationPause", true); yield return Esperar(0.2f); Dice("durante el viaje no se puede girar ni pausar", I().GirosRestantes == g && !Nav.HayModal); yield return Esperar(1.0f); Boton(T.De("tablero.saltar")); Boton(T.De("tablero.saltar")); bool ok = false; yield return Hasta(() => FindFirstObjectByType<HojaLlegada>(), 25, x => ok = x); Dice("Saltar dos veces: sale una hoja", ok && FindObjectsByType<HojaLlegada>(FindObjectsSortMode.None).Length == 1);
            yield return Esperar(0.9f); Dice("el premio se paga una sola vez", Datos.P.Saldo - saldo == (nueva && !n.EsExtra ? Datos.P.Economia.PremioDe(n.Viaje) : 0), $"{saldo}->{Datos.P.Saldo}, nuevo {nueva}");
            if (Boton(T.De("comun.siguiente"))) { Boton(T.De("comun.siguiente")); Boton(T.De("barra.mapa")); yield return Esperar(2.2f); while (Nav.HayModal && Cierra()) yield return Esperar(0.8f); yield return Hasta(() => Nav.Actual is PantNivel || Nav.Actual is PantLlamada || Nav.Actual is PantMapa, 4, _ => { }); var sig = Nav.Actual is PantNivel q ? q.Partida.Nivel.Id : Nav.Actual.GetType().Name; Dice("Siguiente dos veces y Mapa: un solo destino", Nav.Actual is PantNivel q2 ? q2.Partida.Nivel.Numero == n.Numero + 1 : Nav.Actual is PantLlamada, sig); }

            // Barra: todas las pestanas en el mismo cuadro.
            Nav.Ir<PantInicio>(); yield return Hasta(() => Nav.Actual is PantInicio && !Nav.Moviendo, 4, _ => { }); yield return Esperar(0.3f); foreach (var k in new[] { "mapa", "garaje", "radio", "tienda" }) Boton(T.De("barra." + k)); yield return Esperar(1.5f); Dice("cuatro pestanas en un cuadro: queda una pantalla entera", !Nav.Moviendo && FindObjectsByType<Pantalla>(FindObjectsSortMode.None).Length == 1, Nav.Actual.GetType().Name + ", " + FindObjectsByType<Pantalla>(FindObjectsSortMode.None).Length);
            Nav.Ir<PantInicio>(); yield return Hasta(() => Nav.Actual is PantInicio && !Nav.Moviendo, 4, _ => { }); yield return Esperar(0.3f); for (int k = 0; k < 4; k++) Icono_("Ajustes"); yield return Esperar(0.6f); vent = FindObjectsByType<VentAjustes>(FindObjectsSortMode.None).Length; Dice("Ajustes cuatro veces: una ventana", vent == 1, vent);
            Dice("sin errores en consola", Errores == 0, Errores); Estado = "fin " + (malos == 0 ? "todo bien" : malos + " MAL") + "\n" + sb + string.Join("\n", fallos);
        }
        static string Ruta_(Transform t) { string r = t.name; while (t.parent) { t = t.parent; r = t.name + "/" + r; } return r; }
        static IEnumerator Esperar(float s) { float t = 0; while (t < s) { t += Time.unscaledDeltaTime; yield return null; } }
    }
}
#endif
