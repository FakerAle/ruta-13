using System;
using System.Collections.Generic;
using Ruta13.Nucleo;
using Ruta13.Servicios;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Ruta13.Juego
{
    /// Recibe los toques del tablero en cuanto se apoya el dedo.
    public sealed class Toque : MonoBehaviour, IPointerDownHandler { public Action<Vector2> Al; public void OnPointerDown(PointerEventData e) => Al?.Invoke(e.position); }

    /// El nivel: tablero 3D, marcador arriba y ayudas abajo.
    public sealed class PantNivel : Pantalla
    {
        public override bool Mundo3D => true; public override float BajaAviso => 58; public override float BajaFrase => 58;
        public const float Arriba = 182, Abajo = 226;
        public Partida Partida { get; private set; } Nivel n; Tablero tablero; TextMeshProUGUI giros; PanelR13 giroPanel; RectTransform pie, cartel; TextMeshProUGUI cartelTexto; Boton saltar, pausa; readonly Boton[] ayudas = new Boton[3]; readonly TextMeshProUGUI[] cuenta = new TextMeshProUGUI[3]; readonly GameObject[] precio = new GameObject[3]; readonly TextMeshProUGUI[] precioT = new TextMeshProUGUI[3];
        /// Queda por leer alguna explicacion.
        public bool ConGuia { get; private set; } RectTransform mano, guia; bool terminado; static bool confirmado; RuedaLosa rueda; TextMeshProUGUI chipGente, chipVia; MotivoCorte ultimoCorte; bool Terror => n.SeElige; Mundo M => Mundo.De(n);

        public override void Armar(object dato)
        {
            n = dato as Nivel ?? Datos.P.BuscarNivel((string)dato); Partida = new Partida(Datos.P, n); var a = Arranque.Uno; tablero = a.Tablero; Datos.P.Seleccionar(n.Id, MapaMundo.PosicionDe(n.Id).z + 0.5f); ultimoCorte = Partida.Intento.Trazo.Motivo;
            var zona = Kit.Caja(Raiz, "Toque").Llena(); zona.gameObject.AddComponent<Image>().color = Color.clear; zona.gameObject.AddComponent<Toque>().Al = Tocar; zona.SetAsFirstSibling();
            a.PrepararNivel(Partida.Intento, Arriba, Pie); Marcador(); if (Tutorial) Cartel(T.De("tutorial.toca"), Paleta.Oro); else Ayudas(); Pintar();
            tablero.AlPasarParada = Sube; tablero.AlLlegar = Llego; tablero.AlSaltar = Suena.Hoyo; Suena.Tablero(n);
            if (n.Id == "N001") Mano(); else { var l = Guias(); ConGuia = l.Count > 0; if (ConGuia) this.Despues(0.75f, () => Guia(l, 0)); else if (n.Id == "N004" && !Datos.P.Ganado(n.Id)) this.Despues(0.7f, () => Nav.Aviso(T.De("tutorial.giros"))); }
            Suelta(Momento.AlEntrar, 1.3f); if (Partida.Intento.Trazo.LlegaMal) Nav.Despues(0.7f, () => { if (this) Alerta(); });
            if (Partida.Intento.Agotado) Nav.Despues(0.5f, () => { if (this) SinGiros(); });
            // Se entro sin energia (nunca desde un boton: todos preguntan antes): se vuelve a la terminal con la explicacion.
            if (Partida.Entrada == CobroDeEnergia.SinEnergia) { terminado = true; Nav.Despues(0.6f, () => { if (!this) return; Nav.Ir<PantInicio>(); Nav.Despues(0.8f, () => { if (Nav.Actual is PantInicio && !Nav.HayModal) VentEnergia.Abrir(() => PantInicio.Jugar(n)); }); }); }
        }

        /// Frase suelta de radio de este nivel, si toca y no se ha oido.
        void Suelta(Momento cuando, float espera) { var m = Datos.C.Radio.Para(n.Id, cuando); if (m == null || !m.Suelta) return; Nav.Despues(espera, () => { if (this && Nav.Actual == this && !Nav.HayModal) Nav.FraseDeRadio(m); }); }
        bool Tutorial => n.Id == "N001"; float Pie => Tutorial ? 250 : Abajo;
        public override void Medir() => Arranque.Uno.Reencuadrar(n, Arriba, Pie);

        /// Lo que aparece por primera vez en este nivel: se explica una vez, senalando las losas de las que habla.
        List<(string clave, List<int> celdas)> Guias()
        {
            var l = new List<(string, List<int>)>(); if (Datos.P.Ganado(n.Id)) return l; List<int> De(Func<int, bool> f) { var r = new List<int>(); for (int c = 0; c < n.Celdas; c++) if (f(c)) r.Add(c); return r; } List<int> Clase_(Clase k) => De(c => n.Clases[c] == k);
            void Si(string clave, List<int> celdas) { if (celdas.Count > 0 && l.Count < 2 && !Opciones.Visto(clave)) l.Add((clave, celdas)); }
            if (Terror)
            {
                Si("lado", new List<int> { n.Moviles[0] }); Si("hoja", new List<int>(n.Paradas)); Si("agrietada", Clase_(Clase.Fragil)); Si("suelta", De(c => n.Clases[c] is Clase.Suelta or Clase.Hueco)); if (n.Cadenas.Count > 0) Si("espejo", new List<int>(n.Cadenas[0]));
            }
            else if (n.Viaje == Viaje.Futuro)
            {
                Si("agujero", Clase_(Clase.Agujero)); Si("pieza", new List<int>(n.Paradas)); Si("puente", Clase_(Clase.Puente)); Si("cruce", Clase_(Clase.Cruce)); Si("glorieta", De(c => n.Clases[c] is Clase.Glorieta or Clase.Casita)); Si("doble", Clase_(Clase.Doble)); foreach (var k in n.Cadenas) Si(k.Count > 2 ? "cadena3" : "cadena", new List<int>(k));
            }
            else
            {
                if (n.Numero > 1) Si("todas", new List<int>(n.Moviles)); Si("parada", De(c => n.IndiceParada(c) >= 0 && n.Clases[c] != Clase.Casita)); Si("casita", Clase_(Clase.Casita)); Si("puente", Clase_(Clase.Puente)); if (n.Paradas.Count > 1) Si("paradas", new List<int>(n.Paradas)); Si("cruce", Clase_(Clase.Cruce)); Si("glorieta", Clase_(Clase.Glorieta)); Si("doble", Clase_(Clase.Doble));
                foreach (var k in n.Cadenas) Si(k.Count > 2 ? "cadena3" : "cadena", new List<int>(k));
            }
            return l;
        }

        void Guia(List<(string clave, List<int> celdas)> l, int i)
        {
            if (!this || terminado) return; if (guia) Destroy(guia.gameObject); if (i >= l.Count) { guia = null; ConGuia = false; tablero.Senalar(null); Alerta(); return; } var (clave, celdas) = l[i]; Opciones.Primera(clave); tablero.Senalar(celdas); Suelta();
            guia = Kit.Caja(Segura, "Guia").Banda(0, 0, 18, 400, 18); var p = Kit.PanelOro(guia, "Fondo", 52).Llena(); p.raycastTarget = true; p.Fondo(Paleta.H("#24376F"), Paleta.H("#101C42")).Filo(Paleta.Oro, 5); if (n.Viaje != Viaje.Historia) p.Fondo(M.Panel1, M.Panel2).Filo(M.Filo, 5); var t = Kit.Texto(p.transform, T.De("tutorial." + clave + ".titulo"), 54, Paleta.OroClaro, 900); t.Banda(1, 1, -26, 70, 50); t.Encoge(32); var x = Kit.Texto(p.transform, T.De("tutorial." + clave), 42, Paleta.Blanco, 700); x.Llena(54, 158, 54, 100); x.enableAutoSizing = true; x.fontSizeMax = 42; x.fontSizeMin = 26;
            var b = Kit.Principal(p.transform, T.De("comun.entendido"), () => { Suena.Toque(); Guia(l, i + 1); }, 46); b.En(0.5f, 0, 0.5f, 0, 0, 26, 560, 116); var g = guia; this.Ir(0.28f, k => { if (g) g.anchoredPosition = new Vector2(0, 18 - (1 - Anim.Sale(k)) * 420); });
        }

        void Marcador()
        {
            var c = Kit.Caja(Segura, "Marcador").Banda(1, 1, 0, 170); Piezas.Escudo(c, 24, -10, 158, new Vector2(0, 1));
            Piezas.Titulo(c, Historia.Nombre(n), -26, 360, 92, 46);
            pausa = Kit.Icono(c, "Pausa", null, Pausar); pausa.En(1, 1, 1, 1, -24, -24, 96, 96); Piezas.Pausa(pausa.Cuerpo.transform, Paleta.OroClaro);
            giroPanel = Kit.PanelOro(c, "Giros", 48); giroPanel.En(1, 1, 1, 1, -134, -24, 168, 96); giroPanel.Filo(Paleta.FiloOro, 3.5f); var f = Kit.Imagen(giroPanel.transform, "Flecha", Piezas.S("Giros"), Color.white); f.En(0, 0.5f, 0.5f, 0.5f, 48, 0, 64, 64);
            giros = Kit.Texto(giroPanel.transform, "", 52, Paleta.Blanco, 900); giros.Llena(74, 4, 16, 8); giros.Encoge(28);
            if (n.Viaje != Viaje.Historia) giroPanel.Filo(M.Filo, 3.5f);
            // Debajo del nombre: a cuanta gente ya pasa a buscar la carretera y cuanta carretera falta por unir.
            if (Tutorial) return; bool hay = n.Paradas.Count > 0; Chip(c, hay ? 92 : 0, "Ruta", Terror, out chipVia); if (hay) Chip(c, -92, M.Cosa, Terror, out chipGente);
        }

        static PanelR13 Chip(RectTransform c, float x, string icono, bool terror, out TextMeshProUGUI t)
        {
            var p = Kit.Panel(c, "Chip " + icono, 25); p.En(0.5f, 1, 0.5f, 1, x, -124, 172, 50); p.Fondo(Paleta.A(Paleta.Marino, 0.94f), Paleta.A(Paleta.MarinoHondo, 0.96f)).Filo(Paleta.Filo, 2.5f); var s = Piezas.S(icono); if (s) { var i = Kit.Imagen(p.transform, "Icono", s, Color.white); i.En(0, 0.5f, 0.5f, 0.5f, 34, 2, 58, 58); } else { var d = Kit.Panel(p.transform, "Losa", 10); d.En(0, 0.5f, 0.5f, 0.5f, 34, 1, 42, 42); d.Fondo(Paleta.H("#7BC24A"), Paleta.H("#3F8A2B")).Filo(Paleta.Blanco, 2.5f).Lustre(0); var v = Kit.Lamina(d.transform, "Via", Formas.GlifoCodo); v.Llena(2, 2, 2, 2); v.color = Paleta.Tinta; if (terror) d.Fondo(Paleta.H("#7C98A3"), Paleta.H("#3E5762")); } t = Kit.Texto(p.transform, "", 34, Paleta.Blanco, 900); t.Llena(60, 0, 12, 3); t.Encoge(20); return p;
        }

        void Cartel(string t, Color c)
        {
            if (!cartel)
            {
                cartel = Kit.Caja(Segura, "Cartel").Banda(0, 0, 26, 188, 26); var p = Kit.PanelOro(cartel, "Fondo", 40).Llena(); cartelTexto = Kit.Texto(p.transform, "", 78, c, 900); cartelTexto.Llena(120, 8, 120, 14); cartelTexto.Encoge(34);
                for (int k = -1; k <= 1; k += 2) { var r = Kit.Imagen(p.transform, "Ramita", Piezas.S("Ramita"), Color.white); r.En(k < 0 ? 0 : 1, 0, 0.5f, 0, -k * 66, 10, 150, 150); r.transform.localScale = new Vector3(-k, 1, 1); }
            }
            cartelTexto.text = t; cartelTexto.color = c; cartel.SetAsLastSibling(); var cc = cartel; this.Ir(0.3f, k => { if (cc) cc.localScale = Vector3.one * Mathf.LerpUnclamped(0.92f, 1, Anim.Rebote(k)); });
        }

        void Ayudas()
        {
            pie = Kit.Caja(Segura, "Ayudas").Banda(0, 0, 18, 190, 18); var p = Kit.PanelOro(pie, "Fondo", 48).Llena(); p.raycastTarget = true; string[] iconos = { "Pista", "Deshacer", "MasGiros" }; string[] claves = { "tablero.pista", "tablero.deshacer", "tablero.mas_giros" };
            for (int i = 0; i < 3; i++)
            {
                int k = i; var b = ayudas[i] = Kit.Segundo(p.transform, T.De(claves[i]), () => Usar((Ayuda)k), 42); var r = (RectTransform)b.transform; r.anchorMin = new Vector2(i / 3f, 0); r.anchorMax = new Vector2((i + 1) / 3f, 1); r.offsetMin = new Vector2(i == 0 ? 26 : 12, 26); r.offsetMax = new Vector2(i == 2 ? -26 : -12, -26);
                b.Cuerpo.Filo(Paleta.FiloOro, 3.5f).Radio(44); b.Rotulo.color = Paleta.Menta; b.Rotulo.Llena(126, 4, 14, 8); b.Rotulo.fontSizeMax = 40; var ic = Kit.Imagen(b.Cuerpo.transform, "Icono", Piezas.S(iconos[i]), Color.white); ic.En(0, 0.5f, 0.5f, 0.5f, 62, 4, 116, 116);
                cuenta[i] = Piezas.Burbuja(b.Cuerpo.transform, "", Paleta.MentaHonda, -22, -10, 50, new Vector2(1, 1));
                var pr = Kit.Caja(b.Cuerpo.transform, "Precio"); pr.En(0.5f, 0, 0.5f, 0.5f, 0, -2, 136, 46); var pf = Kit.Panel(pr, "Fondo", 23).Llena(); pf.Fondo(Paleta.MarinoHondo).Filo(Paleta.FiloOro, 2.5f); var mo = Kit.Imagen(pf.transform, "Moneda", Piezas.S("Moneda"), Color.white); mo.En(0, 0.5f, 0.5f, 0.5f, 26, 0, 42, 42); precioT[i] = Kit.Texto(pf.transform, "", 30, Paleta.OroClaro, 900); precioT[i].Llena(46, 0, 10, 3); precio[i] = pr.gameObject;
            }
        }

        void Pintar()
        {
            var i = Partida.Intento; int g = i.GirosRestantes; giros.text = g.ToString(); bool pocos = g <= 2 && !Tutorial && !i.Ganado; giros.color = pocos ? Paleta.H("#FFB08A") : Paleta.Blanco; giroPanel.Filo(pocos ? Paleta.Teja : Paleta.FiloOro, 3.5f); 
            var tr = i.Trazo; if (chipGente) { chipGente.text = tr.ParadasVisitadas + "/" + n.Paradas.Count; chipGente.color = tr.ParadasVisitadas == n.Paradas.Count ? Paleta.Menta : Paleta.Blanco; } if (chipVia) { int todos = n.Tramos; chipVia.text = (todos - tr.Faltan) + "/" + todos; chipVia.color = tr.Faltan == 0 ? Paleta.Menta : Paleta.Blanco; }
            if (!pie) return;
            for (int k = 0; k < 3; k++)
            {
                var a = (Ayuda)k; int gratis = Partida.Gratis(a); cuenta[k].transform.parent.gameObject.SetActive(gratis > 0); cuenta[k].text = gratis.ToString(); precio[k].SetActive(gratis == 0); precioT[k].text = Datos.P.Economia.Coste(a).ToString();
                ayudas[k].Activo = !terminado && (a != Ayuda.Deshacer || i.PuedeDeshacer);
            }
        }

        // ---------------------------------------------------------------- jugar

        readonly Queue<int> fila = new(); float ultimoToque; // toques que llegan mientras una losa gira: se cumplen en orden (menos de 0,09 s es un rebote del dedo)
        void Sigue() { if (fila.Count == 0) return; if (terminado || guia || Nav.HayModal || Partida.Intento.Agotado) { fila.Clear(); return; } if (Girar(fila.Dequeue()) != TipoGiro.Aceptado) Sigue(); }

        void Tocar(Vector2 p)
        {
            if (terminado || guia || Nav.HayModal || Nav.Moviendo) return; int c = tablero.CeldaEn(Arranque.Uno.Camara.Suelo(p));
            float ya = Time.unscaledTime, hace = ya - ultimoToque; if (tablero.Ocupado) { if (!Terror && c >= 0 && hace > 0.09f && fila.Count < 4) { fila.Enqueue(c); ultimoToque = ya; } return; } ultimoToque = ya;
            if (c < 0) { Suelta(); return; } if (Terror) Elegir(c); else Girar(c);
        }

        /// Un toque en una celda (tambien lo usa el piloto de pruebas).
        public TipoGiro Girar(int c) => Mover(c, Accion.Derecha);

        static readonly List<Accion> opciones = new();
        /// La curva 32: primero la losa, despues el lado.
        public void Elegir(int c)
        {
            bool misma = rueda && rueda.Celda == c; Suelta(); if (misma) return; Partida.Intento.Opciones(c, opciones); if (opciones.Count == 0) { if (Partida.Intento.Gastada(c)) Nav.Aviso(T.De("nivel.trabada")); if (Nivel.TieneVia(Partida.Intento.Clases[c])) { tablero.Negar(c); Suena.Tope(); } return; }
            if (Partida.Intento.Agotado) { SinGiros(); return; } if (mano) Destroy(mano.gameObject); Suena.Perilla(); tablero.Elegir(c); rueda = RuedaLosa.Crear(Segura, Partida.Intento, c, tablero, opciones, a => { Suelta(); Mover(c, a); });
        }
        void Suelta() { if (rueda) { rueda.gameObject.SetActive(false); Destroy(rueda.gameObject); rueda = null; } tablero.Elegir(-1); }

        public TipoGiro Mover(int c, Accion a)
        {
            var r = Terror ? Partida.Mover(c, a) : Partida.Girar(c);
            switch (r.Tipo)
            {
                case TipoGiro.Aceptado:
                    Suena.Giro(); Suena.Losa(n.CadenaDe(c) >= 0, n.Clases[c] == Clase.Fragil, a >= Accion.Norte); if (mano) Destroy(mano.gameObject); Pintar(); if (r.Gano) terminado = true;
                    tablero.Animar(() => { if (!this) return; if (r.EnlaceUtil || r.Gano) { Suena.Conexion(); if (r.Encajo || r.Gano) tablero.Encajar(c); } if (r.Gano) Gano(); else { Alerta(); Explica(); if (Partida.Intento.Agotado) SinGiros(); else Suena.Quedan(Partida.Intento); } Sigue(); }); break;
                case TipoGiro.Fija: tablero.Negar(c); Suena.Tope(); break;
                case TipoGiro.Trabada: tablero.Negar(c); Suena.Tope(); Nav.Aviso(T.De("nivel.trabada")); break;
                case TipoGiro.SinGiros: SinGiros(); break;
            }
            return r.Tipo;
        }

        AvisoMal mal;
        /// El camino llega a la casa y aun asi no es: se dice cuantas fichas estan mal puestas (nunca cuales) y se queda dicho hasta que cambie.
        void Alerta()
        {
            var i = Partida.Intento; if (terminado || ConGuia || i.Agotado || !i.Trazo.LlegaMal) { if (mal) mal.Quitar(); mal = null; return; }
            bool nuevo = !mal; if (nuevo) { mal = AvisoMal.Crear(Raiz, Segura, Terror, Arranque.Uno.BajoElTablero(n) > AvisoMal.Tope); tablero.Amagar(); } mal.Poner(i.MalPuestas, Porque(i.Trazo));
        }
        string Porque(Trazo t)
        {
            if (t.ParadasVisitadas == n.Paradas.Count) return "nivel.mal.sobra"; foreach (int p in n.Paradas) { bool pasa = false; foreach (int c in t.Camino) pasa |= c == p; if (!pasa) return M.Faltaron; } return "nivel.mal.orden";
        }

        /// Otras razones por las que el camino se corta y no se ven a simple vista.
        bool dijoGlorieta; // una vez por partida y solo con media ruta hecha: antes estorba
        void Explica()
        {
            var t = Partida.Intento.Trazo; if (t.Motivo == ultimoCorte) return; ultimoCorte = t.Motivo; if (Partida.Intento.Agotado) return;
            if (t.Motivo == MotivoCorte.MuchasSalidas && !dijoGlorieta && t.Camino.Count * 2 > n.Moviles.Count && (dijoGlorieta = true)) Nav.Aviso(T.De("nivel.muchas_salidas"));
        }

        void Usar(Ayuda a)
        {
            if (terminado || guia || tablero.Ocupado) return; fila.Clear(); Suelta();
            if (a == Ayuda.Pista) { var e = Partida.Intento.Pista(); if (e.Motivo == MotivoPista.SinSolucion) { Nav.Aviso(T.De("nivel.sin_solucion")); Suena.Error(); return; } if (!e.Disponible) { Nav.Aviso(T.De("pista.no_cabe", e.Faltan)); Suena.Error(); return; } if (Partida.Intento.PistaMarcada == e.Celda) { Nav.Aviso(T.De("pista.marcada_veces", e.Veces)); return; } }
            int cuesta = Partida.Precio(a); if (!Partida.Alcanza(a)) { SinSaldo(a); return; }
            if (cuesta > 0 && !confirmado) { Nav.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = T.De(a == Ayuda.Pista ? "tablero.pista" : a == Ayuda.Deshacer ? "tablero.deshacer" : "tablero.mas_giros"), texto = T.De("ayuda.cobro", cuesta), si = T.De("comun.si"), moneda = cuesta, al = () => { confirmado = true; Aplicar(a); } }); return; }
            Aplicar(a);
        }

        void Aplicar(Ayuda a)
        {
            ResultadoCobro r;
            switch (a)
            {
                case Ayuda.Pista: r = Partida.Pista(out var e); if (Bien(r)) { tablero.MarcarPista(e.Celda); Suena.Radio(); } break;
                case Ayuda.Deshacer: r = Partida.Deshacer(out int c); if (Bien(r)) { Suena.Giro(); ultimoCorte = Partida.Intento.Trazo.Motivo; tablero.Animar(Alerta); } break;
                default: r = Partida.MasGiros(); if (Bien(r)) { Suena.Monedas(); Saltito(giroPanel.rectTransform); Alerta(); } break;
            }
            if (r == ResultadoCobro.SinSaldo) SinSaldo(a); else if (r == ResultadoCobro.NoGuardado) Nav.Aviso(T.De("error.guardar")); else if (r == ResultadoCobro.NoAplica) Suena.Error(); Pintar(); if (Bien(r)) Suena.Quedan(Partida.Intento);
        }
        static bool Bien(ResultadoCobro r) => r == ResultadoCobro.Gratis || r == ResultadoCobro.Pagada;
        void Saltito(RectTransform r) => this.Ir(0.35f, k => { if (r) r.localScale = Vector3.one * (1 + 0.25f * Mathf.Sin(k * Mathf.PI)); });

        void SinSaldo(Ayuda a) { Suena.Error(); Nav.Abrir<VentConfirmar>(new VentConfirmar.D { titulo = T.De("ayuda.sin_saldo.titulo"), texto = T.De("ayuda.sin_saldo", Datos.P.Economia.Coste(a), Datos.P.Saldo), si = T.De("ayuda.ver_monedas"), al = () => Nav.Ir<PantTienda>(PantTienda.DeMonedas), no = T.De("comun.ahora_no") }); }
        void SinGiros() { if (terminado) return; if (Terror && !Nav.HayModal) Suena.PierdeCurva(); Suelta(); Nav.Abrir<VentSinGiros>(this); }

        internal void Deshacer() { Usar(Ayuda.Deshacer); } internal void Mas() { Usar(Ayuda.Extra); }
        internal bool PuedeDeshacer => Partida.Intento.PuedeDeshacer; /// Lo que gasta de energia volver a empezar ahora mismo.
        internal int CuestaReiniciar => Partida.EnergiaDeReiniciar;
        public void Reiniciar()
        {
            Suelta(); fila.Clear(); if (Partida.Reiniciar() == CobroDeEnergia.SinEnergia) { Suena.Error(); VentEnergia.Abrir(Reiniciar); return; }
            ultimoCorte = Partida.Intento.Trazo.Motivo; terminado = false; tablero.Montar(Partida.Intento, Datos.ModeloDe(Datos.P.Equipado)); Pintar(); Alerta(); Suena.Tablero(n); Suena.Giro();
        }
        /// Nada empezado todavia: se puede poner algo encima sin cortar una jugada.
        public bool SinEmpezar => !terminado && !ConGuia && !Tutorial && Partida.Intento.GirosUsados == 0;
        void Pausar() { if (!terminado && !Nav.HayModal) Nav.Abrir<VentPausa>(this); }
        public override void Atras() { var h = Segura.GetComponentInChildren<HojaLlegada>(); if (h) h.AlMapa(); else if (rueda) Suelta(); else Pausar(); }

        // ---------------------------------------------------------------- llegada

        void Gano()
        {
            Suelta(); Alerta(); if (guia) Destroy(guia.gameObject); tablero.Senalar(null); if (pie) { var abajo = pie.gameObject; var g = pie.gameObject.Grupo(); g.blocksRaycasts = false; this.Ir(0.2f, k => g.alpha = 1 - k, () => Destroy(abajo)); pie = null; }
            pausa.Activo = false; Cartel(T.De("tutorial.conectada"), Paleta.Menta); Vibra.Fuerte(); Suena.Marcha(); tablero.Viajar();
            saltar = Kit.Segundo(Segura, T.De("tablero.saltar"), () => { tablero.Saltar = true; if (saltar) saltar.Activo = false; }, 34); saltar.En(1, 0, 1, 0, -30, 236, 250, 108); var gr = saltar.gameObject.Grupo(); gr.alpha = 0; this.Ir(0.3f, k => { if (gr) gr.alpha = k; }, null, 0.8f);
        }

        /// Cuenta en el cartel a la gente que va subiendo (o las hojas, o las piezas).
        void Sube(int i, int cuantos)
        {
            if (n.Viaje != Viaje.Historia) { Suena.Hoja(i + 1); Cartel(T.De(M.Recogidos, i + 1, n.Paradas.Count), M.Letra); } else { Suena.Parada(cuantos); if (cuantos > 0) Cartel(T.De("nivel.gente", tablero.Abordo, tablero.Pasajeros), Paleta.Menta); }
        }

        void Llego()
        {
            if (!this) return; if (saltar) Destroy(saltar.gameObject); Arranque.Uno.Ambiente.Encender();
            if (!Partida.AsegurarLlegada()) Nav.Aviso(T.De("error.guardar"));
            // Al cerrar una temporada no suena la campana: el motor se apaga y habla la radio (PantFinal).
            foreach (var ch in GetComponentsInChildren<PanelR13>()) if (ch.name.StartsWith("Chip ")) ch.gameObject.SetActive(false);
            var l = Partida.Llegada; bool final = l.FinDeTemporada > 0 || l.Final != null; if (final) Suena.Silencio(); else Suena.Llegada();
            if (final) { Nav.Despues(0.1f, () => { if (this) Nav.Ir<PantFinal>(l); }); return; }
            Suelta(Momento.AlLlegar, 0.2f); this.Despues(0.75f, () => { if (cartel) Destroy(cartel.gameObject); HojaLlegada.Crear(this, Partida.Llegada); });
        }

        void Mano()
        {
            int c = n.Moviles[0]; mano = Kit.Caja(Segura, "Mano"); var i = Kit.Imagen(mano, "Dibujo", Piezas.S("Mano"), Color.white); i.Llena(); mano.sizeDelta = new Vector2(170, 170); mano.pivot = new Vector2(0.3f, 0.95f); mano.anchorMin = mano.anchorMax = Vector2.zero;
            var m = mano.gameObject.AddComponent<ManoGuia>(); m.Celda = tablero.Centro(c) + new Vector3(0.12f, 0, -0.12f);
        }

        public override void AlSalir() { Suelta(); tablero.AlLlegar = null; tablero.AlPasarParada = null; tablero.AlSaltar = null; }
        void OnApplicationPause(bool p) { if (p && this && !terminado && !Nav.HayModal && Nav.Actual == this) Pausar(); }
    }

    /// Mano que toca la pieza del tutorial.
    sealed class ManoGuia : MonoBehaviour
    {
        public Vector3 Celda; void Update()
        {
            var p = Arranque.Uno.Camara.EnPantalla(Celda); var r = (RectTransform)transform; RectTransformUtility.ScreenPointToLocalPointInRectangle((RectTransform)r.parent, p, null, out var l); var pr = ((RectTransform)r.parent).rect; float k = Mathf.Repeat(Time.unscaledTime, 1.5f) / 1.5f; float baja = k < 0.35f ? Mathf.Sin(k / 0.35f * Mathf.PI) : 0;
            r.anchoredPosition = l - pr.min + new Vector2(14, -14) * (1 - baja); r.localScale = Vector3.one * (1 - 0.12f * baja);
        }
    }

    /// Botones alrededor de una losa: hacia donde moverla y como quedaria la carretera.
    public sealed class RuedaLosa : MonoBehaviour
    {
        public int Celda { get; private set; } readonly Dictionary<Accion, Boton> botones = new();
        public static RuedaLosa Crear(RectTransform padre, Intento i, int celda, Tablero t, List<Accion> que, Action<Accion> al)
        {
            var r = Kit.Caja(padre, "Rueda"); r.anchorMin = r.anchorMax = Vector2.zero; r.pivot = new Vector2(0.5f, 0.5f); r.sizeDelta = Vector2.zero; var w = r.gameObject.AddComponent<RuedaLosa>(); w.Celda = celda;
            var cam = Arranque.Uno.Camara; float u = cam.Cam.pixelHeight / (2 * cam.MedioAlto) * padre.rect.width / Mathf.Max(1, Pixeles(padre)), d = Mathf.Max(136, Boton.Minimo); bool suelta = que.Exists(a => a >= Accion.Norte); float lejos = Mathf.Max(u * 0.5f + d * 0.5f + 2, d * 0.5f + 70);
            foreach (var a in que)
            {
                var aa = a; Vector2 p = a switch { Accion.Izquierda => suelta ? new Vector2(-lejos, lejos * 0.92f) : new Vector2(-lejos, 0), Accion.Derecha => suelta ? new Vector2(lejos, lejos * 0.92f) : new Vector2(lejos, 0), Accion.Norte => new Vector2(0, lejos), Accion.Este => new Vector2(lejos, suelta ? -lejos * 0.12f : 0), Accion.Sur => new Vector2(0, -lejos), _ => new Vector2(-lejos, suelta ? -lejos * 0.12f : 0) };
                var b = Kit.Icono(r, "Lado " + a, null, () => al(aa)); b.En(0.5f, 0.5f, 0.5f, 0.5f, p.x, p.y, d, d); b.Cuerpo.Radio(d * 0.5f).Fondo(Paleta.H("#FFF6DC"), Paleta.H("#E8CF93")).Filo(Paleta.Oro, 5); bool pide = i.PistaMarcada == celda && i.PistaAccion == a; if (pide) b.Cuerpo.Filo(Paleta.Menta, 8).Halo(Paleta.A(Paleta.Menta, 0.6f), 30);
                int m = i.Mascaras[celda], q = a == Accion.Derecha ? Mascara.Girar(m) : a == Accion.Izquierda ? Mascara.Girar(m, 3) : m; bool recta = Mascara.EsRecta(m); int giro = 0; while (giro < 4 && Mascara.Girar(recta ? 5 : 3, giro) != q) giro++;
                if (a < Accion.Norte)
                {
                    var f = Kit.Lamina(b.Cuerpo.transform, "Flecha", Formas.Flecha); f.Llena(4, 4, 4, 4); f.color = Paleta.H("#C2571B"); f.transform.localScale = new Vector3(a == Accion.Derecha ? 1 : -1, 1, 1);
                    var via = Kit.Lamina(b.Cuerpo.transform, "Via", i.Clases[celda] == Clase.Doble ? Formas.GlifoDoble : recta ? Formas.GlifoRecta : Formas.GlifoCodo); via.En(0.5f, 0.5f, 0.5f, 0.5f, 0, 0, d * 0.36f, d * 0.36f); via.color = Paleta.Tinta; via.transform.localRotation = Quaternion.Euler(0, 0, -90 * giro);
                }
                else { var pu = Piezas.Punta(b.Cuerpo.transform, d * 0.5f, 15, Paleta.H("#1F6D8C")); pu.localRotation = Quaternion.Euler(0, 0, a switch { Accion.Norte => 90, Accion.Este => 0, Accion.Sur => -90, _ => 180 }); }
                w.botones[a] = b;
            }
            // Cerca del borde la rueda se corre para que todo se pueda tocar.
            var c = cam.EnPantalla(t.Centro(celda)); RectTransformUtility.ScreenPointToLocalPointInRectangle(padre, c, null, out var l); l -= padre.rect.min; float mx = lejos + d * 0.5f + 6; float x = Mathf.Clamp(l.x, mx, padre.rect.width - mx); r.anchoredPosition = new Vector2(x, l.y); if (Mathf.Abs(x - l.x) > 1) foreach (var (a, b) in w.botones) if (a is Accion.Norte or Accion.Sur) ((RectTransform)b.transform).anchoredPosition += new Vector2(l.x - x, 0); else if (!suelta) ((RectTransform)b.transform).anchoredPosition += new Vector2(0, (a == Accion.Izquierda) == (l.x < x) ? lejos * 0.55f : 0);
            w.Ir(0.16f, k => { if (r) r.localScale = Vector3.one * Mathf.LerpUnclamped(0.7f, 1, Anim.Rebote(k)); }); return w;
        }
        static float Pixeles(RectTransform r) { var v = new Vector3[4]; r.GetWorldCorners(v); return v[2].x - v[0].x; }
        public bool Toca(Accion a) { if (!botones.TryGetValue(a, out var b)) return false; b.Al(); return true; }
    }
}
