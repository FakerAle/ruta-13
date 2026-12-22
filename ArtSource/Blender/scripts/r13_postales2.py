# -*- coding: utf-8 -*-
"""Segunda entrega: lamina de terror (Terror_Fondo, Terror_Frente, 1290x2796) (las cuatro postales de 1440x1052 estan en r13_postales3.py).
Uso: Blender -b -P r13_postales2.py -- [prueba] [revela] [guarda] [Terror_Fondo Terror_Frente]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r13_postales as P
from r13_postales import *
from r13_postales import _copia
import r13_terror as Te
VERDE = dict(bajo='#6FB09A', medio='#2F7470', alto='#12424C', cenit='#061A26', nub=('#0A2A30', '#2E6C64', '#A2D8B4'), orla='#A8DCB8')
ES = {}
def escena(f): ES[f.__name__] = f; return f
_hijo = P.hijo; OSCURO = False
def hijo_(nombre):
    """los mismos arboles y pastos, apagados y frios cuando la escena es de la curva 32"""
    if not OSCURO: return _hijo(nombre)
    if nombre[:-1] in ('copa', 'suave'): k = int(nombre[-1]); return L.copa((4, 14, 24, 31)[k], L.m_bosque('copa %d' % k, *(('#0B2224', '#2C5A4E'), ('#0E282A', '#3A6650'), ('#102C2A', '#456E54'), ('#0C2426', '#325F52'))[k]), 4, 3, .24)
    if nombre == 'pasto': q = _hijo('pastoseco'); q.data.materials[0] = L.m_bosque('pasto frio', '#1E3A30', '#7E9A68', .7); return q
    return _hijo(nombre)
P.hijo = hijo_
MA = {}
def pieza(n, M, pref='R13_T2_'):
    """trae una pieza una sola vez y la repite enlazada"""
    if n not in MA:
        with bpy.data.libraries.load(f'{BLEND}/{pref}{n}.blend') as (a, b): b.objects = [q for q in a.objects if 'Contacto' not in q]
        MA[n] = [(o.data, o.matrix_basis.copy()) for o in b.objects if o and o.type == 'MESH']
    r = []
    for d, m in MA[n]: o = une(bpy.data.objects.new(n, d)); o.matrix_world = M @ m; r.append(o)
    return r
def emite(mat, color, f):
    for m in bpy.data.materials:
        if m.name.split('.')[0] == mat and m.use_nodes:
            p = m.node_tree.nodes.get('Principled BSDF')
            if p:
                for s in ('Emission Color',):
                    for l in list(p.inputs[s].links): m.node_tree.links.remove(l)
                p.inputs['Emission Color'].default_value = (*hl(color), 1); p.inputs['Emission Strength'].default_value = f
def senal(M, k=1.0):
    """la senal de la curva: un rombo oxidado con el 32 pintado a mano"""
    ox = im('poste oxido', '#FFFFFF', .2, .7, 0, tex='Oxido_C.png', escala=3); am = im('rombo', '#FFF0A0', 0, .55, .2, '#E8B83A', .16, tex='BusViejo_C.png', escala=1.1); ne = im('letra negra', '#15181A', 0, .6, 0)
    M = M @ S(k); tubo([(0, 0, -.1), (.004, 0, .34), (.012, 0, .74)], .013, ox, M, 10); Mr = M @ T(.012, -.018, .62) @ R('Y', 45) ; caja(.235, .010, .235, .014, ne, Mr); caja(.215, .012, .215, .012, am, Mr @ T(0, -.002, 0)); t = I.texto('32', .115, .004, .001, ne, M @ T(.012, -.027, .62) @ R('X', 90)); return t

# ------------------------------------------------------------------ la curva 32
def f_curva(x, y, s=33):
    x, y = np.asarray(x, float), np.asarray(y, float); z = .05 * fr(x * 1.3, y * 1.3, 2) + 1.05 * S_(.6, 4.4, y) + 1.75 * S_(3.8, 8.4, y + .12 * x); z = z + (1.5 + .7 * fr(x * .7, y * .5, 6)) * S_(1.25, 3.4, x - .05 * y) * S_(-3.0, 1.0, y) * S_(10, 6, y); z = z - 1.5 * S_(-1.0, -3.0, x + .12 * np.maximum(0, y - 2)) * S_(6.5, 2.5, y); return z + lejanias(x, y, s, .92) * S_(10, 16, y)
@escena
def Terror_Fondo():
    global OSCURO; OSCURO = True; cam((0, -4.7, 1.32), fov=50, hor=.535); su = Suelo(f_curva)
    V = camino([(-.62, -6.4), (-.40, -4.0), (.02, -2.3), (.60, -.75), (.92, .60), (.55, 1.75), (-.45, 2.45), (-1.15, 3.25), (-1.05, 4.2), (-.15, 4.9), (.75, 5.5), (.95, 6.4), (.60, 7.2), (.2, 7.9)], cota=su); su.camino(V, .36, .42); terreno(su, -5.4, 7, sem=12, c=('#16302C', '#4A6A50'), fino=.08); t, l = carretera(V, .29, vieja=1.2, charcos=.9, sem=5)
    noche('#0E2E30', '#4FA08E', .42, 1.7, (-.52, -.50, -.60), '#B4F5D2')
    # la casona arriba, con su unica ventana
    Mc = T(.30, 8.35, su.h(.30, 8.0) - .02) @ rz(-7) @ S(1.22); pieza('Casona', Mc); emite('M_VentanaSola', '#FFA03C', 9); emite('M_FarolRojo', '#FF3010', 12); luz('POINT', Mc @ Vector((.235, -.55, .80)), 16, '#FF9A40', .05); [luz('POINT', Mc @ Vector((s * .36, -.62, .36)), 5, '#FF3818', .04) for s in (-1, 1)]
    # el bus viejo al fondo, con las luces encendidas, saliendo de la curva
    k = min(range(len(V)), key=lambda i: (V[i].x + .62) ** 2 + (V[i].y - 2.55) ** 2); d = -t[k]; inc = math.degrees(math.asin(max(-1, min(1, d.z)))); MBu = T(V[k].x, V[k].y, V[k].z + .012) @ rz(rumbo(d.x, d.y)) @ R('X', inc * .6); pieza('Bus_Abandonado', MBu @ R('Y', -4)); emite('M_VidrioSucio', '#8FE0A8', .55)
    lu = im('faro viejo', '#FFE9B0', 0, .3, 0, '#FFDF9A', 26, 0)
    for s in (-1, 1): q = MBu @ Vector((s * .1185, .535, .180)); malla(I.esfera(.030, 16), lu, T(*q), ang=180); luz('SPOT', q + (MBu.to_3x3() @ Vector((0, .03, 0))), 30, '#FFE0A0', .03, mira=MBu @ Vector((s * .25, 2.2, -.05)), cono=58)
    luz('AREA', MBu @ Vector((.7, .6, .9)), 5, '#A8F0CC', .8, mira=MBu @ Vector((0, 0, .2)))
    # arboles secos: marco cercano a los lados y siluetas en la loma
    for n, x, y, e, g in (('Arbol_Seco_A', -1.06, -1.45, 1.40, 300), ('Arbol_Seco_A', 1.34, -1.20, 1.25, 30), ('Arbol_Seco_B', -1.30, .30, 1.45, 0), ('Arbol_Seco_A', 1.75, 1.2, 1.5, 120), ('Arbol_Seco_C', .25, 3.45, 1.15, 60), ('Arbol_Seco_B', 1.05, 3.6, 1.2, 160), ('Arbol_Seco_A', -2.0, 3.0, 1.4, 250), ('Arbol_Seco_C', -1.75, 5.4, 1.5, 20), ('Arbol_Seco_B', -.95, 6.6, 1.3, 90), ('Arbol_Seco_A', 2.0, 5.2, 1.5, 300), ('Arbol_Seco_C', 2.15, 7.6, 1.6, 140), ('Arbol_Seco_A', -1.55, 8.4, 1.7, 45), ('Arbol_Seco_B', 2.6, 9.2, 1.7, 200)): pieza(n, T(x, y, su.h(x, y) - .03) @ rz(g) @ S(e))
    for x, y, g, e in ((-.62, -2.35, 62, .9), (1.06, -1.05, 78, 1), (1.36, .15, 95, 1), (-1.62, 2.6, 60, 1), (-.75, 4.35, 35, 1.0), (1.30, 5.9, 80, 1)): pieza('Valla_Rota', T(x, y, su.h(x, y) - .01) @ rz(g) @ S(e))
    for x, y, g, e, w in ((1.42, 1.15, 10, 1.1, 10), (-1.62, 3.9, 200, 1.1, 10), (1.28, 6.7, 0, 1.1, 12)): Ml = T(x, y, su.h(x, y) - .02) @ rz(g) @ S(e); pieza('Lampara_Vieja', Ml); luz('POINT', Ml @ Vector((-.165, -.10, .60)), w, '#FF4A1E', .04)
    for x, y, e, g in ((-.75, -.65, .9, 30), (.35, 1.05, .6, 100), (-1.7, 1.5, 1.1, 10), (.42, -2.35, .55, 60)): pieza('Piedra_Musgo', T(x, y, su.h(x, y) - .05) @ rz(g) @ S(e))
    senal(T(.30, .30, su.h(.30, .30)) @ rz(-6), 1.25); luz('SPOT', (.1, -1.6, 1.9), 9, '#E8FFE0', .2, mira=(.30, .30, su.h(.3, .3) + .75), cono=22)
    for i in range(16, len(V) - 60, 10):
        cu = t[i - 5].x * t[i + 5].y - t[i - 5].y * t[i + 5].x
        if abs(cu) > .13 and V[i].y > -2.5: q = V[i] - l[i] * math.copysign(.40, cu); mojon(q.x, q.y, su.h(q.x, q.y) - .02, math.degrees(math.atan2(t[i].y, t[i].x)), .9)
    siembra(su, 'pasto', 5200, (-2.4, 2.6, -4.2, 4.5), (.09, .20), 4, None, .36); siembra(su, 'piedra', 420, (-2, 2, -4, 4), (.02, .07), 3, lambda x, y, z: su.dist(x, y) < .60, .34, .25); arboleda(su, 900, (-7, 7, 4.5, 11), (.35, .75), 6, lambda x, y, z: (np.abs(x) > 1.9) & ((np.abs(x - .3) > 2.4) | (y > 9.6)), .6); bosque_lejos(su, 7000, 11.5, 52)
    c, z = dibuja('Terror_Fondo', mu=40 if PR() else 96); lun = (.70, .872, .050); ce = cielo(.535, 133, VERDE, luna=lun, estrellas=70, cubre=.05, orla=1.2); h, w = z.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((x / w - lun[0]) * w / h, 1 - y / h - lun[1]); dl = sm(lun[2] * 1.03, lun[2] * .99, r); cr = L.fbm(h, w, 19, 5.5, 5, ax=1); nu = sm(.46, .70, L.nube(h, w, 21, 2.4, 3.4)) * .75; ce = ce * (1 - dl[..., None] * (1 - hl('#E9F7C6') * (1 - .50 * sm(.47, .60, cr) - .25 * sm(.6, 1, r / lun[2]))[..., None] * 1.9)); ce = ce * (1 - (dl * nu)[..., None]) + hl('#3C8076') * (dl * nu)[..., None]
    rgb, so = compon(c, z, ce, (6.0, 17, .90, '#3F8C7E'), [(-.25, .42, .62, '#8CCBB0', 3.4, 6.5, 5, 3.0), (.95, .36, .75, '#9AD6BA', 6.2, 8.5, 9, 3.2), (2.6, .55, .72, '#9AD8BC', 10, 14, 13, 3.0), (3.6, 1.6, .60, '#7FC4AC', 16, 24, 17, 2.6)])
    for s in (-1, 1): q = MBu @ Vector((s * .1185, .54, .18)); rgb = haz(rgb, tuple(q), tuple(MBu @ Vector((s * .34, 2.3, -.04))), .006, .060, '#FFE2A4', .50, 1.1, 3 + s); rgb = halo(rgb, tuple(q), .016, '#FFE6B0', .9, .35)
    q = tuple(Mc @ Vector((.235, -.3, .78))); rgb = halo(rgb, q, .022, '#FFA040', .34); rgb = halo(rgb, q, .085, '#FF9040', .10); rgb = halo(rgb, lun[:2], .20, '#A8E8BC', .16); acaba_l('Terror_Fondo', rgb, so, 1.0, 1.0, sat=1.12, con=1.12, vi=.10)
def PR(): return P.PRUEBA
def acaba_l(nombre, *a, **k):
    """como acaba, pero la lamina se llama como la pantalla, sin «Postal_»"""
    g = P.guardar_png; P.guardar_png = lambda r, j: g(r.replace('Postal_' + nombre, nombre), j)
    try: return acaba(nombre, *a, **k)
    finally: P.guardar_png = g
@escena
def Terror_Frente():
    """ramas secas con barba de viejo en las orillas, muy cerca de la camara, sobre transparente"""
    L.camara((0, -3.47, .42), 46, .5, foco=1.05, f=12); cielo_luz('#123A38', '#5FAE98', .75); luz('AREA', (.5, -2.0, 1.4), 22, '#C6FFDF', .8, mira=(0, -2.45, .4)); luz('AREA', (0, -3.9, .5), 2.2, '#9FE0C4', 1.0, mira=(0, -2.45, .3)); luz('AREA', (-.2, -1.9, -.1), 4, '#FF7A40', .4, mira=(0, -2.45, .1)); p = Te.Vieja('Ramas'); rnd = random.Random(3)
    def ra(O, d, L_, r, sem, n=7, nivel=0):
        Q = Te.tuerce(O, d, L_, n, sem, .26, 0); Te.rama_(p, suave(Q, 4), r, r * .16, 12 if nivel < 2 else 7)
        if nivel < 3:
            for i in range((8, 5, 3)[nivel]):
                u = rnd.uniform(.22, .95); j = min(n - 1, int(u * n)); B = Q[j].lerp(Q[j + 1], u * n - j); e = (Q[j + 1] - Q[j]).normalized(); s = 1 if i % 2 else -1; ra(B, Vector((e.x * .6 - s * e.z * .8, rnd.uniform(-.35, .35), e.z * .6 + s * e.x * .8)), L_ * rnd.uniform(.28, .46), r * (1 - .7 * u) * .62, sem * 7 + i + 3, (5, 4, 3)[nivel], nivel + 1)
        for i in range((3, 1, 0, 0)[nivel]): u = rnd.uniform(.25, .95); j = min(n - 1, int(u * n)); Te.barba(p, Q[j].lerp(Q[j + 1], u * n - j) - Vector((0, 0, .002)), rnd.uniform(.035, .085), sem * 11 + i, 8, .0015, [k / 9 for k in range(9)], .006)
    for O, d, L_, r, sem in (((.26, -2.40, .95), (-.80, .05, -.30), .34, .0125, 5), ((.25, -2.50, .74), (-.60, 0, .28), .20, .0090, 12), ((-.27, -2.42, .90), (.80, 0, -.10), .24, .0105, 21), ((-.26, -2.46, -.06), (.55, 0, .62), .20, .0110, 33), ((.26, -2.42, -.10), (-.50, 0, .70), .23, .0115, 44), ((-.25, -2.55, .60), (.45, 0, -.40), .12, .0065, 52)): ra(O, d, L_ * 1.12, r, sem)
    o = p.objeto(60); hornear_ao([o], dist=.05, fuerza=.8, minimo=.35, suelo=None, rayos=24); c, _ = L.pase('frente_t', 40 if PR() else 128); rgb, a = L.separa(c); j = L.grado(rgb * hl('#EFE6EA')[None, None], .80, gan=.95); guardar_png(f'{TMP}/Terror_Frente.png' if PR() else f'{L.LAM}/Terror_Frente.png', np.dstack([j, a]))

def hace2(n):
    global OSCURO
    t = time.time(); limpiar(); CAM.clear(); MA.clear(); OSCURO = False; F2.DET = 1; v = n.startswith('Terror'); L.W, L.H = (1290, 2796) if v else (1440, 1052); L.ASP = L.W / L.H; L.ESC = (430 if v else int(os.environ.get('R13_ANCHO', 640))) / L.W if PR() else 1.0; L.PRUEBA = PR(); P.MU = 40 if PR() else 112; ES[n]()
    if P.GUARDA: guardar_blend('R13_P_' + n)
    print('R13 hecha', n, f'{time.time() - t:.0f} s', flush=True)
if __name__ == '__main__':
    import traceback
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; P.PRUEBA, P.REVELA, P.GUARDA = 'prueba' in a, 'revela' in a, 'guarda' in a
    for n in [q for q in ES if q in a] or list(ES):
        try: hace2(n)
        except Exception: traceback.print_exc(); print('R13 MAL', n, flush=True)
