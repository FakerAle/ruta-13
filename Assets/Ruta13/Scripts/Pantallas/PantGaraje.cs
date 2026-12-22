using System.Collections.Generic;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Taller 3D: el bus en alta sobre una tarima, con la lamina del garaje detras. Vive lejos del tablero.
    public sealed class Taller : MonoBehaviour
    {
        const float Y = -300; Camera cam; Transform mesa, bus; static Material fondo; Transform tela; readonly List<Light> luces = new(); public float Giro = -32, Meta = -32; bool arrastra; readonly List<Transform> ruedas = new(); float entra = 1; Light sol; public bool Solo = true; float quieto; string puesto;
        public Camera Cam => cam; public Rect Vista = new(0, 0, 1, 1);

        public static Taller Crear()
        {
            var t = new GameObject("Taller").AddComponent<Taller>(); t.transform.position = new Vector3(0, Y, 0); t.Armar(); return t;
        }
        static Mesh cuadro;
        /// CreatePrimitive pide un MeshCollider que la compilacion del telefono no lleva: error en la consola.
        static Mesh Cuadro { get { if (!cuadro) { cuadro = new Mesh { name = "Cuadro", hideFlags = HideFlags.HideAndDontSave, vertices = new[] { new Vector3(-0.5f, -0.5f), new Vector3(0.5f, -0.5f), new Vector3(-0.5f, 0.5f), new Vector3(0.5f, 0.5f) }, uv = new[] { Vector2.zero, Vector2.right, Vector2.up, Vector2.one }, triangles = new[] { 0, 3, 1, 3, 0, 2 } }; cuadro.RecalculateNormals(); cuadro.RecalculateBounds(); } return cuadro; } }
        void Armar()
        {
            var c = new GameObject("Camara taller", typeof(Camera)); c.transform.SetParent(transform, false); cam = c.GetComponent<Camera>(); cam.fieldOfView = 24; cam.nearClipPlane = 0.1f; cam.farClipPlane = 60; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Paleta.MarinoHondo; var u = cam.GetUniversalAdditionalCameraData(); u.renderPostProcessing = true; u.renderShadows = false; u.antialiasing = AntialiasingMode.None; cam.depth = 5;
            mesa = new GameObject("Mesa").transform; mesa.SetParent(transform, false);
            var lam = CatalogoArte.Lamina("Garaje_Fondo"); if (lam) { if (!fondo) fondo = new Material(Shader.Find("Ruta13/Plano")) { hideFlags = HideFlags.HideAndDontSave, renderQueue = 1500 }; fondo.SetTexture("_BaseMap", lam); var q = new GameObject("Tela", typeof(MeshFilter), typeof(MeshRenderer)); q.GetComponent<MeshFilter>().sharedMesh = Cuadro; tela = q.transform; tela.SetParent(cam.transform, false); q.GetComponent<Renderer>().sharedMaterial = fondo; }
            void L(Vector3 p, Color k, float i, float r) { var g = new GameObject("Luz"); g.transform.SetParent(transform, false); g.transform.localPosition = p; var l = g.AddComponent<Light>(); l.type = LightType.Point; l.color = k; l.intensity = i; l.range = r; luces.Add(l); }
            L(new Vector3(-2.2f, 1.9f, -2.1f), Paleta.H("#FFC98A"), 9f, 7); L(new Vector3(2.3f, 1.5f, -1.6f), Paleta.H("#8FB4FF"), 5.5f, 6); L(new Vector3(0, 2.2f, 2.2f), Paleta.H("#6E9BFF"), 7f, 6);
        }
        /// Cambia el bus de la tarima.
        public void Poner(string vehiculo)
        {
            if (puesto == vehiculo) return; puesto = vehiculo; if (bus) Destroy(bus.gameObject); ruedas.Clear(); string m = "Bus_" + Datos.ModeloDe(vehiculo); if (CatalogoArte.Hay(m + "_Alta")) m += "_Alta"; else if (!CatalogoArte.Hay(m)) m = CatalogoArte.Hay("Bus_Ruta13_Alta") ? "Bus_Ruta13_Alta" : "Bus_Ruta13";
            bus = CatalogoArte.Crear(m, mesa, Vector3.zero, 180).transform; foreach (var t in bus.GetComponentsInChildren<Transform>(true)) if (t.name.StartsWith("Rueda_")) ruedas.Add(t); EfectosBus.Poner(bus, m, true, cam); entra = 0; Meta = Giro = -32;
        }
        public void Arrastrar(float dx) { Meta -= dx * 0.28f; quieto = 0; }
        void LateUpdate()
        {
            quieto += Time.unscaledDeltaTime; if (quieto > 3.5f && Solo && !Opciones.MovimientoReducido) Meta -= Time.unscaledDeltaTime * 9; Giro = Mathf.Lerp(Giro, Meta, 1 - Mathf.Exp(-Time.unscaledDeltaTime * 12)); entra = Mathf.MoveTowards(entra, 1, Time.unscaledDeltaTime / 0.5f);
            if (bus) { bus.localRotation = Quaternion.Euler(0, 180 + Giro, 0); float k = Anim.Sale(entra); bus.localPosition = new Vector3((1 - k) * -1.6f, 0, 0); foreach (var r in ruedas) r.localRotation = Quaternion.Euler((1 - k) * -700, 0, 0); }
            float asp = cam.aspect; float ancho = 1.36f, d = ancho / (2 * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * asp); cam.transform.localPosition = new Vector3(0, 0.30f + d * 0.20f, -d); cam.transform.LookAt(transform.position + new Vector3(0, AlturaMira, 0)); if (tela) { float z = 40, hh = 2 * z * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad), w = Mathf.Max(hh * asp, hh * 1290f / 2796f); tela.localPosition = new Vector3(0, 0, z); tela.localScale = new Vector3(w, w * 2796f / 1290f, 1); }
        }
        public static float AlturaMira = 0.02f;
    }

    /// Zona que convierte el arrastre horizontal en giro.
    public sealed class ZonaGiro : MonoBehaviour, IDragHandler, IPointerDownHandler { public Taller Taller; public void OnDrag(PointerEventData e) => Taller.Arrastrar(e.delta.x * 1080f / Screen.width); public void OnPointerDown(PointerEventData e) { } }

    public sealed class PantGaraje : Pantalla
    {
        /// Con que bus se entra, desde donde y con que giro.
        public sealed class D { public string id; public bool deTienda; public float giro = -32; }
        Taller taller; string elegido; TextMeshProUGUI nombre, desc; Boton accion, probar; RectTransform fila; ScrollRect lista; readonly Dictionary<string, Boton> fichas = new(); bool deTienda; Image monedita;
        public override bool Mundo3D => true;
        public override void Armar(object dato)
        {
            var d = dato as D; elegido = d?.id ?? Datos.P.Equipado; deTienda = d != null && d.deTienda; Arranque.Uno.VerTablero(false); taller = Taller.Crear(); taller.Poner(elegido); if (d != null) taller.Giro = taller.Meta = d.giro; var z = Kit.Caja(Raiz, "Giro").Llena(0, 700, 0, 300); z.gameObject.AddComponent<Image>().color = Color.clear; z.gameObject.AddComponent<ZonaGiro>().Taller = taller;
            Piezas.Velo(Raiz, 900, Paleta.A(Paleta.MarinoHondo, 0.9f)); Piezas.Velo(Raiz, 620, Paleta.A(Paleta.MarinoHondo, 0.92f), true);
            if (deTienda) Piezas.Atras(Segura, Atras); else Piezas.Escudo(Segura, 24, -12, 130, new Vector2(0, 1)); Piezas.Titulo(Segura, T.De("garaje.titulo"), -26, 380); Saldo.Crear(Segura, new Vector2(1, 1), -28, -30, () => Datos.P.Saldo, () => Nav.Ir<PantTienda>(PantTienda.DeMonedas, Paso.Derecha));
            nombre = Kit.Texto(Segura, "", 88, Paleta.Oro, 900); nombre.Banda(1, 1, -150, 110, 60); nombre.Encoge(50); desc = Kit.Texto(Segura, "", 38, Paleta.Blanco, 700); desc.Banda(1, 1, -262, 104, 110); desc.enableAutoSizing = true; desc.fontSizeMax = 38; desc.fontSizeMin = 26;
            float b = BarraNav.Alto + 40; var v = Datos.P.Economia.Vehiculos; const float w = 186; var marco = Kit.Caja(Segura, "Fichas").Banda(0, 0, b, 190, 0); marco.gameObject.AddComponent<RectMask2D>(); var fondoF = marco.gameObject.AddComponent<Image>(); fondoF.color = Color.clear; lista = marco.gameObject.AddComponent<ScrollRect>(); fila = Kit.Caja(marco, "Fila"); fila.anchorMin = new Vector2(0, 0); fila.anchorMax = new Vector2(0, 1); fila.pivot = new Vector2(0, 0.5f); fila.sizeDelta = new Vector2(v.Count * w + 40, 0); fila.anchoredPosition = Vector2.zero; lista.content = fila; lista.vertical = false; lista.horizontal = true; lista.movementType = ScrollRect.MovementType.Elastic; lista.elasticity = 0.1f; lista.scrollSensitivity = 30;
            for (int i = 0; i < v.Count; i++)
            {
                string id = v[i].Id; var f = Kit.Segundo(fila, "", () => Elegir(id), 24); var r = (RectTransform)f.transform; r.anchorMin = new Vector2(0, 0); r.anchorMax = new Vector2(0, 1); r.pivot = new Vector2(0, 0.5f); r.sizeDelta = new Vector2(w - 12, -4); r.anchoredPosition = new Vector2(20 + i * w, 0); f.Cuerpo.Radio(28); var im = Kit.Imagen(f.Cuerpo.transform, "Bus", Piezas.S("Bus_" + Datos.ModeloDe(id)), Color.white); im.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 14, w - 6, 130); fichas[id] = f;
            }
            accion = Kit.Principal(Segura, "", Accion, 54); accion.En(0.5f, 0, 0.5f, 0, 0, b + 216, 640, 140); monedita = Kit.Imagen(accion.Cuerpo.transform, "Moneda", Piezas.S("Moneda"), Color.white); monedita.En(0, 0.5f, 0.5f, 0.5f, 96, 2, 112, 112); probar = Kit.Segundo(Segura, T.De("garaje.probar"), () => Nav.Ir<PantPrueba>(new D { id = elegido, deTienda = deTienda, giro = taller.Meta }), 40); probar.En(0.5f, 0, 0.5f, 0, 0, b + 376, 350, 104); BarraNav.Crear(Segura, deTienda ? 4 : 1, Datos.PorOir); Refrescar(); Suena.Garaje(); Nav.Despues(0, () => { if (this) Centrar(true); });
        }
        void Elegir(string id) { if (elegido == id) return; elegido = id; taller.Poner(id); Suena.Vehiculo(); Refrescar(); Centrar(false); }
        /// Corre la fila para que el bus elegido quede a la vista.
        void Centrar(bool ya) { if (!fila) return; var f = (RectTransform)fichas[elegido].transform; float vista = ((RectTransform)fila.parent).rect.width, x = Mathf.Clamp(vista * 0.5f - f.anchoredPosition.x - f.rect.width * 0.5f, Mathf.Min(0, vista - fila.sizeDelta.x), 0), de = fila.anchoredPosition.x; lista.StopMovement(); if (ya) fila.anchoredPosition = new Vector2(x, 0); else this.Ir(0.25f, k => { if (fila) fila.anchoredPosition = new Vector2(Mathf.Lerp(de, x, Anim.Suave(k)), 0); }); }

        public void Refrescar()
        {
            if (!this) return; var P = Datos.P; var v = P.Economia.BuscarVehiculo(elegido); nombre.text = v.Nombre; desc.text = T.De("vehiculo." + elegido + ".descripcion"); bool mio = P.Tiene(elegido), puesto = P.Equipado == elegido; accion.Apagado = 0.42f; accion.Activo = true; accion.gameObject.SetActive(true);
            accion.Cuerpo.Fondo(Paleta.H("#FFD257"), Paleta.H("#F7A01C")).Filo(Paleta.H("#FFE9A6"), 4).Halo(Paleta.A(Paleta.Oro, 0.30f), 34); accion.Rotulo.color = Paleta.Tinta;
            if (puesto) { accion.Rotulo.text = T.De("garaje.equipado"); accion.Rotulo.color = Paleta.Blanco; accion.Cuerpo.Fondo(Paleta.MentaHonda, Paleta.H("#136B49")).Filo(Paleta.Menta, 4).Halo(Paleta.A(Paleta.Menta, 0.2f), 24); } else if (mio) accion.Rotulo.text = T.De("garaje.equipar"); else if (v.Forma == FormaDeObtener.Monedas) accion.Rotulo.text = Kit.Num(v.Monedas);
            else if (v.Forma is FormaDeObtener.Nivel or FormaDeObtener.Terror or FormaDeObtener.Futuro) { accion.Rotulo.text = T.De(v.Forma == FormaDeObtener.Terror ? "garaje.por_terror" : v.Forma == FormaDeObtener.Futuro ? "garaje.por_futuro" : "garaje.por_nivel", v.Nivel); accion.Rotulo.color = Paleta.Blanco; accion.Cuerpo.Fondo(Paleta.H("#1B2B5C"), Paleta.H("#0D1839")).Filo(Paleta.A(Paleta.Oro, 0.55f), 3).Halo(Color.clear, 0); accion.Apagado = 1; accion.Activo = false; } else { var pr = Datos.C.Caja.Precio(v.Producto); bool tr = Datos.C.Caja.Procesando(v.Producto); accion.Rotulo.text = tr ? T.De("tienda.procesando") : pr == null ? T.De("tienda.sin_red") : pr + "\n<size=52%>" + T.De("tienda.con_dinero") + "</size>"; accion.Activo = !tr && pr != null; if (pr != null) accion.Cuerpo.Fondo(Precios.Verde1, Precios.Verde2).Filo(Paleta.H("#D6FFE6"), 4).Halo(Paleta.A(Paleta.Menta, 0.3f), 34); }
            monedita.gameObject.SetActive(!mio && v.Forma == FormaDeObtener.Monedas); accion.Rotulo.lineSpacing = !mio && !string.IsNullOrEmpty(v.Producto) ? -22 : 0;
            if (!mio && v.Forma == FormaDeObtener.Monedas) { accion.Rotulo.text = Kit.Num(v.Monedas) + "\n<size=52%>" + T.De("tienda.con_monedas") + "</size>"; accion.Rotulo.lineSpacing = -22; } var grupo = v.Producto == null ? null : P.Economia.BuscarProducto(v.Producto); if (!mio && grupo != null && grupo.Vehiculos.Count > 2) { string otros = ""; foreach (string o in grupo.Vehiculos) if (o != elegido) otros += (otros.Length > 0 ? " · " : "") + P.Economia.BuscarVehiculo(o).Nombre; desc.text += "\n<color=#FFE08A>" + T.De("paquete.elementos.juntos", otros) + "</color>"; }
            foreach (var (id, f) in fichas)
            {
                bool yo = id == elegido; f.Cuerpo.Fondo(yo ? Paleta.H("#3A4A86") : Paleta.A(Paleta.MarinoClaro, 0.9f), yo ? Paleta.H("#1A2A5E") : Paleta.A(Paleta.Marino, 0.95f)).Filo(yo ? Paleta.Oro : Paleta.A(Paleta.Filo, 0.6f), yo ? 4.5f : 2.5f); var m = f.Cuerpo.transform.Find("Marca"); if (m) Destroy(m.gameObject); var ic = Kit.Caja(f.Cuerpo.transform, "Marca").En(0.5f, 0, 0.5f, 0, 0, 12, 40, 40);
                if (P.Equipado == id) { var p = Kit.Panel(ic, "Punto", 20).Llena(4, 4, 4, 4); p.Fondo(Paleta.Menta, Paleta.MentaHonda).Filo(Paleta.Blanco, 3); } else if (!P.Tiene(id)) { var c = Kit.Imagen(ic, "Candado", Piezas.S("Candado"), Color.white); c.Llena(-4, -4, -4, -4); }
            }
        }

        public override void Repintar() => Refrescar();
        void Accion()
        {
            var P = Datos.P; var v = P.Economia.BuscarVehiculo(elegido); if (P.Equipado == elegido) { Suena.Bocina(); return; } if (P.Tiene(elegido)) { P.Equipar(elegido); Suena.Bocina(); Refrescar(); return; }
            if (v.Forma == FormaDeObtener.Monedas) { if (P.Saldo < v.Monedas) { Suena.Error(); Nav.Aviso(T.De("garaje.faltan", v.Monedas - P.Saldo)); return; } Nav.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = v.Nombre, texto = T.De("garaje.confirmar", v.Nombre, v.Monedas), si = T.De("comun.si"), al = () => { if (P.Comprar(elegido) == ResultadoCompraMonedas.Comprado) Nav.Abrir<VentVehiculo>(elegido); else Nav.Aviso(T.De("error.guardar")); Refrescar(); } }); return; }
            if (v.Forma == FormaDeObtener.Compra) Compras.Comprar(v.Producto);
        }
        public override void AlSalir() { if (taller) Destroy(taller.gameObject); } public override void Lista() => Arranque.Uno.Mundo(false);
        void OnDestroy() { if (taller) Destroy(taller.gameObject); }
        public override void Atras() { if (deTienda) Nav.Ir<PantTienda>(PantTienda.Buses, Paso.Izquierda); else Nav.Ir<PantInicio>(); }
    }

    /// Compras de la tienda (hoy simuladas). El resultado lo cuenta siempre `Contar`, suscrito una sola vez en Arranque:
    /// asi un pago que se aprueba horas despues tambien se entrega y se dice.
    public static class Compras
    {
        public static void Comprar(string producto)
        {
            var caja = Datos.C.Caja; if (!caja.SePuedeComprar(producto)) { Navegador.Uno.Aviso(T.De(caja.Procesando(producto) ? "tienda.procesando_texto" : "tienda.sin_precio")); return; }
            var p = Datos.P.Economia.BuscarProducto(producto); string precio = caja.Precio(producto);
            // Aviso claro: en esta compilacion no se cobra.
            Navegador.Uno.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = p.Nombre, texto = precio + "\n" + T.De(Datos.C.TiendaDePrueba != null ? "tienda.simulada" : "tienda.paga_dinero"), si = T.De("comun.si"), al = () => { if (!caja.Comprar(producto)) Navegador.Uno.Aviso(T.De("tienda.fallida")); } });
        }
        public static void Contar(ResultadoTienda r, Producto p)
        {
            var n = Navegador.Uno; switch (r)
            {
                case ResultadoTienda.Restaurada: n.Aviso(T.De("tienda.entregada"), true); break;
                case ResultadoTienda.Entregada: Suena.Compra(); if (p.Tipo == TipoProducto.Monedas) n.Aviso(T.De("tienda.entregada_monedas", p.Monedas), true); else if (p.Tipo == TipoProducto.Ayudas) n.Aviso(T.De("tienda.entregada_morral"), true); else if (p.Tipo == TipoProducto.Temporada) { Abierta(p.Temporada); return; } else if (p.Tipo == TipoProducto.Paquete || p.Vehiculos.Count > 2) { if (n.Actual) n.Actual.Repintar(); VentPaquete.Abrir(p); return; } else if (p.Vehiculos.Count == 1) n.Abrir<VentVehiculo>(p.Vehiculos[0]); else n.Aviso(T.De("tienda.entregada"), true); break;
                case ResultadoTienda.Cancelada: n.Aviso(T.De("tienda.cancelada")); break; case ResultadoTienda.Procesando: n.Aviso(T.De("tienda.procesando_texto")); break; case ResultadoTienda.Anulada: n.Aviso(T.De("tienda.anulada")); break; case ResultadoTienda.Fallida: n.Aviso(T.De("tienda.fallida")); break;
                case ResultadoTienda.ReciboNoValido: n.Aviso(T.De("tienda.recibo")); break; case ResultadoTienda.EntregaAplazada: n.Aviso(T.De("tienda.aplazada")); break; case ResultadoTienda.Reembolsada: n.Aviso(T.De("tienda.reembolsada", p.Nombre)); break;
            }
            if (n.Actual) n.Actual.Repintar();
        }
        /// Se abrio una caseta (pagada o gratis): al mapa, a ver subir la talanquera.
        public static void Abierta(int temporada)
        {
            var n = Navegador.Uno; string d = Progreso.IdHistoria(Viajes.Temporadas[temporada - 1].Desde); if (n.Actual is PantFinal) Datos.P.CerrarLlegada(); if (n.Actual is PantMapa or PantFinal or PantTienda or PantInicio) { MapaMundo.SubePeaje = temporada; n.Ir<PantMapa>(d); } else Suena.Talanquera(); n.Aviso(T.De("peaje.abierto"), true);
        }
    }

    /// «Probar»: el bus da vueltas en una curva de muestra.
    public sealed class PantPrueba : Pantalla
    {
        public override bool Mundo3D => true; string id; PantGaraje.D origen; Recorrido r; BusVista bus; float d, v; Nivel n; Tablero t;
        // Un circuito cerrado de 4x5: solo se ve, no se juega.
        static readonly int[] Vuelta = { 0, 1, 2, 3, 7, 11, 10, 14, 18, 17, 16, 12, 8, 4 };
        public override void Armar(object dato)
        {
            origen = dato as PantGaraje.D ?? new PantGaraje.D { id = Datos.P.Equipado }; id = origen.id; var ms = new int[20]; ms[5] = 2; ms[6] = 8; /* salida y meta de mentira, se tapan despues */ for (int i = 0; i < Vuelta.Length; i++) { int c = Vuelta[i], a = Vuelta[(i + Vuelta.Length - 1) % Vuelta.Length], b = Vuelta[(i + 1) % Vuelta.Length]; ms[c] = Lado(c, a) | Lado(c, b); }
            n = Arranque.Uno.NivelDeMuestra(ms, 4, 5); t = Arranque.Uno.Tablero; Arranque.Uno.PrepararMuestra(n, id, 250, 330); var camino = new List<int>(Vuelta) { Vuelta[0], Vuelta[1] }; r = Recorrido.De(n, camino, n.Clases, ms, t.Centro, 0, 0); bus = t.Bus; bus.Motor(true); d = 1; bus.Desde(d); var ve = Datos.P.Economia.BuscarVehiculo(id);
            Piezas.Atras(Segura, Atras); Piezas.Titulo(Segura, ve.Nombre, -26, 520); var b2 = Kit.Principal(Segura, T.De("comun.volver"), Atras, 52); b2.En(0.5f, 0, 0.5f, 0, 0, 60, 560, 140); Suena.Marcha();
        }
        static int Lado(int a, int b) { int f = b / 4 - a / 4, c = b % 4 - a % 4; return f == -1 ? 1 : c == 1 ? 2 : f == 1 ? 4 : 8; }
        void Update() { if (r == null || !bus) return; float dt = Mathf.Min(Time.deltaTime, 0.04f); v = Mathf.MoveTowards(v, Opciones.MovimientoReducido ? 0.9f : 1.9f, dt * 1.5f); d += v * dt; float vuelta = r.Centro[Vuelta.Length] - r.Centro[0]; if (d > vuelta + 0.5f) { d -= vuelta; bus.Desde(d - v * dt); } bus.Poner(r, d, dt); }
        public override void Atras() => Nav.Ir<PantGaraje>(origen, Paso.Fundido); public override void AlSalir() { if (bus) bus.Motor(false); Suena.FinMarcha(); }
    }
}
