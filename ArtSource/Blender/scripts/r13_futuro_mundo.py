# -*- coding: utf-8 -*-
"""Ruta 3013, segunda tanda: paradero, islas, alrededores y la terminal 13 del ano 3013. Uso: Blender -b -P r13_futuro_mundo.py -- [pieza...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_futuro import *
from r13_futuro import F3, Fut, de, racimo_cristal, cristal, islote, anillo_t, disco, Cf
from r13_tablero2 import ventanita, portal, balcon, cuerpo_casa, mini_palma
from r13_fase2 import tejado, cumbrera, palma
import r13_fase2 as F2, r13_deco as D
F3.update({'M_Teja': 'M_TejaFuturo', 'M_Pared': 'M_ParedFuturo', 'M_ZocaloRojo': 'M_ZocaloFuturo', 'M_AzulColonial': 'M_PintaTurquesa', 'M_Ladrillo': 'M_LosaFuturo', 'M_TroncoPalma': 'M_TroncoLuz', 'M_HojaPalma': 'M_PalmaLuz', 'M_Follaje': 'M_SurcoFuturo', 'M_Cascada': 'M_CascadaFuturo',
           'M_PintaVerde': 'M_PintaTurquesa', 'M_PintaAzul': 'M_PintaMagenta', 'M_PintaBlanca': 'M_PerlaFuturo', 'M_ParedAmarilla': 'M_ParedFuturo', 'M_ParedCoral': 'M_ParedFuturo', 'M_ChivaAmarillo': 'M_PintaSol', 'M_BordeParada': 'M_AmbarFuturo', 'M_HojaCafe': 'M_HojaCafeFuturo'})
ORIG = {'fin': F2.fin, 'base': T2.base_isla}
def con(func, nombre, extra=None, mapa={}, sube=0, obj=None):
    """pieza de siempre con materiales del futuro; mapa = cambios de material de esta pieza; extra(p) anade lo propio antes de cerrar; sube = la casa flota a esa altura sobre su plataforma"""
    antes = dict(F3); F3.update(mapa)
    def fin_(p, *a, **k):
        q = p[0] if isinstance(p, (list, tuple)) else p; q.sube = 0
        if extra: extra(q)
        return ORIG['fin'](p, *a, **k)
    def base_(p, r=.17, mat='M_Hierba', alto=.036, n=32, s_=.008, sube_=None, **k): plataforma(p, r); p.sube = sube
    for m in (T2, F2): m.fin = fin_
    if sube: T2.base_isla = base_
    de(func, '---'); 
    for m in (T2, F2): m.fin = ORIG['fin']
    T2.base_isla = ORIG['base']; F3.clear(); F3.update(antes); ob = [o for o in bpy.context.scene.objects if o.type == 'MESH']; ob[0].name = nombre; ob[0].data.name = nombre; return ob
_pon = Fut.pon
def pon_(s, bm, mat, M=None, *a, **k):
    q = getattr(s, 'sube', 0)
    if mat == 'M_HojaPalma' and getattr(s, 'raquis', False) and bm.loops.layers.uv.active is None and len(bm.verts) > 40: mat = '=M_LuzVia'
    return _pon(s, bm, mat, (T(0, 0, q) @ (M or Matrix())) if q else M, *a, **k)
Fut.pon = pon_

def plataforma(p, r, quilla=True):
    """plato en el suelo con aro de luz y, encima, la quilla de la casa que flota"""
    n = 32; s = p.sube if hasattr(p, 'sube') else 0; p.sube = 0
    p.pon(bm_torno([(r, .004), (r - .001, .020), (r - .006, .026), (r - .022, .026), (r - .026, .020)], n), 'M_PerlaFuturo', uv=2); p.pon(bm_torno([(r - .025, .021), (r * .72, .022), (0, .022)], n), '=M_LosaFuturoBase', uv=2, ao=lambda c: .55 + 1.8 * max(0, math.hypot(c.x, c.y) - r * .7)); anillo_t(p, r * .80, .0235, .0075, '=M_LuzVia', 32, lados=5, plano_=.6)
    if quilla: p.pon(bm_torno([(0, .040), (r * .40, .043), (r * .66, .056), (r * .86, .074), (r * .93, .082), (r * .93, .090), (r * .90, .094), (0, .094)], n), lambda f: '=M_LosaFuturoBase' if f.calc_center_median().z < .080 else 'M_PerlaFuturo', uv=2); anillo_t(p, r * .90, .078, .0060, '=M_LuzVia', 32, lados=5)
    p.sube = s
def antena(p, x, y, z, h, k=1, mat='=M_AmbarFuturo'):
    p.pon(bm_tubo([(x, y, z), (x, y, z + h)], .0052 * k, 5), 'M_PerlaFuturo'); anillo = bm_tubo([(x + .020 * k * math.cos(6.2832 * i / 14), y + .020 * k * math.sin(6.2832 * i / 14), z + h * .72) for i in range(14)], .0034 * k, 4, cerrado=True); p.pon(anillo, '=M_LuzVia'); bolita(p, (x, y, z + h + .006 * k), .0115 * k, mat, 2)

# ------------------------------------------------------------------ paradas y lo de adentro del tablero
SUB = .058
def casita_a():
    def extra(p):
        p.sube = SUB; antena(p, .076, .050, .545, .085); anillo_t(p, .0, 0, 0, '=M_LuzVia', 3) if False else None
        for s in (-1, 1): p.pon(bm_tubo([(s * .136, -.100, .05), (s * .136, -.100, .37)], .0042, 4), '=M_LuzVia')
    return con(T2.isla_casita_a, 'Isla_Casita_F', extra, sube=SUB)
def casita_b():
    return con(T2.isla_casita_b, 'Isla_Casita_B_F', lambda p: (setattr(p, 'sube', SUB), antena(p, -.064, .046, .530, .085)), {'M_PintaVerde': 'M_PintaMagenta', 'M_ParedAmarilla': 'M_ParedFuturo'}, SUB)
def casita_c():
    return con(T2.isla_casita_c, 'Isla_Casita_C_F', lambda p: (setattr(p, 'sube', SUB), antena(p, .0, .004, .420, .10)), {'M_PintaAzul': 'M_PintaSol', 'M_ParedCoral': 'M_ParedFuturo', 'M_Piedra': 'M_RocaFuturo'}, SUB)
def isla_palma():
    """palma de cera hecha de luz en su platito"""
    p = Fut('Isla_Palma_F'); base_isla(p); mini_palma(p, -.005, .02, .03, .66, .215, 5, 13, .021)
    for k, t in enumerate((.16, .34, .52, .70, .88)): x, y, z = -.005 + .03 * math.sin(t * 2), .02 + .018 * t * t, .03 + .66 * t; p.pon(bm_tubo([(x + .026 * math.cos(6.2832 * i / 10), y + .026 * math.sin(6.2832 * i / 10), z) for i in range(10)], .0050, 4, cerrado=True), '=M_LuzVia')
    for x, y, r, s in ((-.085, .045, .034, 5), (.080, .060, .028, 7)): p.pon(bm_roca(r, s, .8, 1), 'M_Piedra', T(x, y, .045), uv=2)
    racimo_cristal(p, -.072, -.058, .036, .50, 3, 'M_CristalMagenta', 4); mata(p, (.050, -.080, .036), .062, 6, 4, .7); mata(p, (.10, .02, .036), .050, 5, 6, .5); return fin(p, .12, .7, .45)
def isla_holo():
    """recuerdo del pasado: una ruana y un sombrero en su vitrina de vidrio, con la luz calida de antes, sobre un proyector"""
    p = Fut('Isla_Holo_F'); v = Fut('Vidrio'); base_isla(p, mat='M_Adoquin'); n = 28
    p.pon(bm_torno([(.128, .034), (.132, .046), (.124, .054), (.116, .062), (.116, .092), (.122, .100), (.122, .110), (.112, .116), (0, .116)], n), 'M_PerlaFuturo', uv=2); anillo_t(p, .1165, .077, .0070, '=M_LuzVia', n, lados=5); p.pon(disco(.104, .1175, 24), '=M_LosaFuturoBase'); anillo_t(p, .094, .119, .0065, '=M_AmbarFuturo', 24, lados=4)
    # ruana puesta en su palo: cuatro caidas que se abren hacia abajo
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); z0, z1 = .165, .372; m = 24; fi = []
    for k in range(6):
        t = k / 5; z = mezcla(z1, z0, t); r = .022 + .058 * ss(0, .5, t) + .020 * t; fl = []
        for i in range(m + 1): a = 2 * math.pi * i / m; q = r * (1 + (.13 * t) * math.cos(4 * a) + .03 * t * math.cos(11 * a)); pi_ = .022 * t * abs(math.cos(a)) - .022 * t * abs(math.sin(a)) * .9; fl.append((bm.verts.new((q * 1.08 * math.cos(a), q * .82 * math.sin(a), z - pi_)), i / m * 2, t * .95))
        fi.append(fl)
    for a, b in zip(fi, fi[1:]):
        for i in range(m):
            q = (b[i], b[i + 1], a[i + 1], a[i]); f = bm.faces.new([w[0] for w in q])
            for l, w in zip(f.loops, q): l[luv].uv = (w[1], w[2])
    p.pon(bm, '=M_RuanaF', uv=None); p.pon(bm_tubo([(0, 0, .116), (0, 0, .39)], .008, 6), 'M_PerlaFuturo')
    p.pon(bm_torno([(0, .392), (.060, .398), (.064, .402), (.060, .406), (.034, .408), (.031, .440), (.025, .448), (.010, .444), (0, .442)], 20), '=M_PintaBlanca', uv=3); p.pon(bm_torno([(.0335, .408), (.0355, .411), (.0350, .421), (.0320, .422)], 20), '=M_Cuero')      # sombrero aguadeno de cinta negra
    # campana de vidrio y anillos de luz que la recorren
    v.pon(bm_torno([(.112, .116), (.112, .400), (.104, .450), (.082, .490), (.048, .512), (0, .520)], n), '=M_VidrioFuturo')
    p.pon(bm_torno([(.014, .516), (.016, .524), (.010, .534), (0, .537)], 10), '=M_LuzVia')
    for i in range(3): a = math.radians(120 * i + 30); bugambilia(p, (.146 * math.cos(a), .146 * math.sin(a), .034), .022, 4, 20 + i, 4)
    O = fin([p], .10, .7, .50); w = v.objeto(60); hornear_ao([w]); return O + [w]
def paradero():
    """marquesina del ano 3013 sobre la misma planta: techo de vidrio que flota, banca y un mapa de la ruta hecho de luz"""
    p = Fut('Paradero_F'); v = Fut('Vidrio'); W, D_ = .33, .21; p.pon(bm_caja(W, D_, .022, .005, 1, 3), '=M_LosaFuturo', T(0, 0, .011), uv=lambda co, n: (co.x * 1.5, (co.y if abs(n.z) > .5 else co.z) * 1.5)); p.pon(bm_anillo(contorno_redondo(W + .012, D_ + .012, .016, 2), [(0, 0), (.001, .022), (.004, .027), (.016, .027), (.019, .022)]), 'M_PerlaFuturo', uv=2)
    p.pon(bm_tubo([(-W / 2 + .004, -D_ / 2 - .002, .0265), (W / 2 - .004, -D_ / 2 - .002, .0265)], .0050, 5), '=M_LuzVia'); yb = .076
    for s in (-1, 1):                                     # dos costillas curvas que nacen atras y se asoman sobre la banca
        P = [(s * .140, yb, .02), (s * .140, yb + .010, .14), (s * .140, yb + .004, .25), (s * .140, yb - .030, .315), (s * .140, yb - .085, .338)]; p.pon(bm_tubo(P, .0115, 6, escala=[1.3, 1.1, 1, .9, .7]), 'M_PerlaFuturo'); p.pon(bm_tubo([(a * .955, b - .0105, c) for a, b, c in P], .0040, 4), '=M_LuzVia')
    v.pon(bm_caja(.270, .008, .200, .002, 1), '=M_VidrioFuturo', T(0, yb + .004, .140))
    # techo: ala de vidrio violeta con filo de perla, despegada de las costillas
    pts = [(-.018 - .055, .330), (-.018, .352), (.040, .366), (.090, .366), (.122, .352)]
    bm = bmesh.new(); A = [[bm.verts.new((x, y, z - .012 * (abs(x) / .18) ** 2)) for x in (-.180, -.09, 0, .09, .180)] for y, z in pts]
    for a, b in zip(A, A[1:]):
        for i in range(4): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    g = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:]); [setattr(q, 'co', q.co + Vector((0, 0, -.012))) for q in g['geom'] if isinstance(q, bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); p.pon(bm, '=M_TejaFuturo', uv=2.2)
    p.pon(bm_tubo([(x, pts[0][0], pts[0][1] - .006 - .012 * (abs(x) / .18) ** 2) for x in (-.180, -.09, 0, .09, .180)], .0062, 5), '=M_LuzVia')
    for s in (-1, 1): p.pon(bm_tubo([(s * .181, y, z - .018) for y, z in pts], .0075, 5), 'M_PerlaFuturo')
    # banca de madera de antes, que todavia sirve, y farolito
    for i in range(3): p.pon(bm_caja(.190, .014, .010, .002, 1), '=M_Madera', T(.030, .012 + .019 * i, .078), uv=2, desfase=(i * .3, 0))
    for s in (-1, 1): p.pon(bm_tubo([(.030 + s * .072, .030, .024), (.030 + s * .072, .030, .072)], .0065, 5), 'M_PerlaFuturo')
    Cf(p, .100, -.050, .208, .80); p.pon(bm_tubo([(.100, -.050, .292), (.100, -.050, .326)], .0035, 4), 'M_PerlaFuturo')
    M = T(-.104, -.030, .150) @ R('X', 60); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((a * .052, b * .052, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for l, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[luv].uv = q
    v.pon(bm, '=M_MapaHolo', M, uv=None); p.pon(bm_torno([(.026, .022), (.026, .030), (.018, .038), (.010, .044), (0, .046)], 12), 'M_PerlaFuturo', T(-.104, -.040, 0)); p.pon(disco(.012, .0465, 10), '=M_LuzVia', T(-.104, -.040, 0)); maceta(p, .136, -.074, .020, 7, .020)
    O = fin([p], .09, .7, .50); w = v.objeto(60); hornear_ao([w]); return O + [w]

# ------------------------------------------------------------------ bajos
def cupula():
    """cafeto bajo su campana de vidrio, con su propio clima"""
    p = Fut('Deco_Cupula_F'); v = Fut('Vidrio'); n = 32; r = .325
    p.pon(bm_torno([(r + .030, 0), (r + .030, .018), (r + .022, .030), (r + .004, .034), (r + .002, .052), (r - .012, .056), (r - .020, .040)], n), 'M_PerlaFuturo', uv=2); anillo_t(p, r + .016, .0335, .0062, '=M_LuzVia', n, lados=5); p.pon(bm_torno([(r - .018, .042), (r * .5, .060), (0, .066)], n), '=M_LosaFuturoBase', uv=1.2); anillo_t(p, r - .034, .050, .0085, '=M_AmbarFuturo', n, lados=4)
    D.cafeto(p, (0, .03, .050), .225, .235, 4, 10, 2, 8, .56); mata(p, (-.170, -.130, .050), .090, 6, 9, .8); mata(p, (.175, -.110, .050), .085, 6, 12, .8)
    H = .325; per = [(r - .006, .052)] + [((r - .006) * math.cos(a), .052 + H * math.sin(a)) for a in [math.radians(q) for q in (15, 30, 45, 60, 75, 90)]]; per[-1] = (0, per[-1][1]); v.pon(bm_torno(per, n), '=M_VidrioFuturo')
    for k in range(3): a = math.radians(60 * k + 30); v.pon(bm_tubo([((r - .004) * math.cos(t) * math.cos(a), (r - .004) * math.cos(t) * math.sin(a), .052 + (H + .002) * math.sin(t)) for t in [math.radians(15 * j) for j in range(13)]], .0046, 4), 'M_PerlaFuturo')
    v.pon(bm_torno([(.034, .052 + H - .006), (.036, .052 + H + .006), (.024, .052 + H + .014), (0, .052 + H + .016)], 14), '=M_LuzVia'); mata(p, (.385, .10, 0), .085, 6, 5); racimo_cristal(p, -.375, -.135, 0, .50, 8, 'M_CristalMagenta', 3)
    O = fin([p], .12, .7, .45); w = v.objeto(60); hornear_ao([w]); return O + [w]
def deco_cristal():
    p = Fut('Deco_Cristal_F'); g = random.Random(6)
    for x, y, r, s in ((-.05, .03, .150, 1), (.16, -.06, .105, 2), (-.20, -.10, .085, 3), (.24, .16, .060, 4), (-.28, .14, .050, 5)): p.pon(bm_roca(r, 40 + s, .62, 2 if r > .08 else 1), 'M_Piedra', T(x, y, .02) @ rz(s * 50), uv=1.6)
    for i, (x, y, z, h, r, inc, m) in enumerate(((-.04, .04, .03, .44, .066, 6, 0), (.07, .00, .03, .30, .050, 18, 0), (-.13, .00, .03, .27, .046, 20, 0), (.00, -.09, .02, .19, .038, 24, 0), (.17, -.07, .02, .22, .038, 16, 1), (.23, -.02, .01, .13, .028, 28, 1), (-.22, -.10, .01, .16, .030, 22, 1))): cristal(p, x, y, z, h, r, 60 + i, ('M_CristalTurquesa', 'M_CristalMagenta')[m], inc)
    mata(p, (.12, -.22, 0), .11, 7, 4); mata(p, (-.30, -.02, 0), .10, 6, 7); bugambilia(p, (-.12, -.22, .01), .050, 10, 3, 8); return fin(p, .12, .7, .45)
def deco_antena():
    """antena que busca la senal del pasado: plato de perla sobre tripode, aro de luz y baliza"""
    p = Fut('Deco_Antena_F'); p.pon(bm_torno([(.170, 0), (.170, .018), (.160, .028), (.120, .032), (0, .034)], 24), 'M_PerlaFuturo', uv=2); anillo_t(p, .140, .031, .0060, '=M_LuzVia', 28, lados=5)
    for i in range(3): a = math.radians(120 * i + 90); p.pon(bm_tubo([(.115 * math.cos(a), .115 * math.sin(a), .03), (.045 * math.cos(a), .045 * math.sin(a), .26), (0, 0, .40)], .013, 6, escala=[1.2, 1, .9]), 'M_PerlaFuturo')
    p.pon(bm_torno([(0, .37), (.034, .385), (.040, .41), (.030, .435), (0, .445)], 14), '=M_LosaFuturoBase'); M = T(0, -.01, .47) @ R('Z', 24) @ R('X', 34)
    pl = [(0, 0), (.06, .006), (.12, .026), (.168, .060), (.190, .088)]; p.pon(bm_torno(pl, 28), 'M_PerlaFuturo', M, uv=2); p.pon(bm_torno([(a - .004, b + .012) for a, b in pl[1:]][::-1] + [(0, .010)], 28), '=M_LosaFuturo', M, uv=2, invertir=True) 
    p.pon(bm_tubo([M @ Vector((.190 * math.cos(6.2832 * i / 28), .190 * math.sin(6.2832 * i / 28), .090)) for i in range(28)], .0075, 5, cerrado=True), '=M_LuzVia')
    for i in range(3): a = math.radians(120 * i); p.pon(bm_tubo([M @ Vector((.15 * math.cos(a), .15 * math.sin(a), .052)), M @ Vector((0, 0, .19))], .0045, 4), 'M_PerlaFuturo')
    bolita(p, M @ Vector((0, 0, .195)), .024, '=M_AmbarFuturo', 2); p.pon(bm_caja(.10, .07, .11, .010, 1), '=M_LosaFuturoBase', T(.20, -.15, .055) @ rz(18), uv=2); p.pon(bm_caja(.070, .006, .050, .002, 1), '=M_LuzVia', T(.20, -.15, .065) @ rz(18) @ T(0, -.037, 0)); p.pon(bm_tubo([(.18, -.12, .02), (.12, -.07, .008), (.06, -.04, .030)], .006, 4), '=M_LosaFuturoBase')
    mata(p, (-.24, -.12, 0), .11, 7, 4); mata(p, (.26, .10, 0), .10, 6, 5); p.pon(bm_roca(.05, 6, .7, 1), 'M_Piedra', T(-.20, .16, .01), uv=2); return fin(p, .12, .7, .45)
def deco_cafeto():
    """dos surcos cortos de cafeto azul con cerezas que alumbran y su manguera de riego"""
    p = Fut('Deco_Cafeto_F')
    for i, (x, y, r, h, s) in enumerate(((-.20, .15, .205, .25, 4), (.20, .17, .190, .23, 7), (-.02, -.17, .200, .23, 11))): D.cafeto(p, (x, y, 0), r, h, s, 7, 2, 5, .62)
    p.pon(bm_tubo([(-.40, .02, .018), (-.20, .00, .020), (.05, .035, .020), (.28, -.02, .020), (.40, -.08, .018)], .011, 5), 'M_PerlaFuturo')
    for x, y in ((-.22, .002), (.08, .034), (.30, -.028)): p.pon(bm_tubo([(x, y, .02), (x, y, .075)], .0065, 5), 'M_PerlaFuturo'); bolita(p, (x, y, .082), .014, '=M_LuzVia', 2)
    return fin(p, .12, .7, .42)
def deco_dron():
    """jeep de carga que vuela: lleva sus costales de cafe sobre la pista de aterrizaje"""
    p = Fut('Deco_Dron_F'); w = Fut('Dron', (0, 0, .34)); n = 28
    p.pon(bm_torno([(.250, 0), (.250, .012), (.240, .020), (.205, .021), (0, .022)], n), '=M_LosaFuturoBase', uv=2); anillo_t(p, .225, .0215, .0070, '=M_LuzVia', n, lados=5, plano_=.6); anillo_t(p, .120, .0225, .0040, '=M_LuzVia', 24, lados=4, plano_=.6)
    import r13_bus as Bu
    for x, y, g, s in ((.285, .07, 40, 1),): Bu.costal(p, T(x, y, .035) @ rz(g), .045, .072, .040, s)
    # cuerpo de jeep antiguo: capo con parrilla de barras, parabrisas, platon y carpa; en vez de llantas, aros que sostienen
    z = .30; q = PM(w, T(0, 0, z) @ rz(24)); B = lambda a, b, c, x, y, zz, m, bi=.010: q.pon(bm_caja(a, b, c, bi, 2), m, T(x, y, zz), uv=2)
    B(.150, .300, .048, 0, .010, .012, 'M_PintaMagenta'); B(.118, .095, .046, 0, -.112, .052, 'M_PintaMagenta', .014); B(.142, .020, .058, 0, -.158, .034, 'M_PerlaFuturo', .006); B(.164, .016, .018, 0, -.176, .006, 'M_PerlaFuturo', .005)
    for i in range(5): B(.006, .006, .032, -.028 + .014 * i, -.170, .040, '=M_LosaFuturoBase', .001)
    for s in (-1, 1): q.pon(bm_torno([(.015, 0), (.015, .008), (.010, .012), (0, .013)], 12), '=M_AmbarFuturo', T(s * .052, -.167, .046) @ R('X', 90)); B(.008, .012, .075, s * .066, -.058, .098, 'M_PerlaFuturo', .002); B(.016, .155, .040, s * .071, .085, .056, 'M_PintaMagenta', .005)
    B(.140, .010, .010, 0, -.058, .134, 'M_PerlaFuturo', .003); B(.128, .004, .060, 0, -.058, .100, '=M_CristalTurquesa', .001); B(.142, .014, .040, 0, .160, .056, 'M_PintaMagenta', .005); B(.110, .050, .022, 0, -.018, .052, '=M_Cuero', .008); B(.110, .014, .050, 0, .010, .074, '=M_Cuero', .006)
    for x, y, g, s, zz in ((-.028, .080, 6, 3, .064), (.032, .084, -8, 4, .064)): Bu.costal(q, T(x, y, zz) @ rz(g), .038, .084, .044, s)
    for x in (-1, 1):
        for y in (-.105, .105): M = T(x * .118, y, .000); q.pon(bm_torno([(.046, -.010), (.053, -.004), (.053, .010), (.046, .016), (.039, .010), (.039, -.004)], 18), 'M_PerlaFuturo', M); q.pon(disco(.040, .000, 16), '=M_LosaFuturoBase', M); q.pon(bm_tubo([M @ Vector((.0465 * math.cos(6.2832 * i / 18), .0465 * math.sin(6.2832 * i / 18), -.012)) for i in range(18)], .0056, 4, cerrado=True), '=M_LuzVia'); q.pon(bm_caja(.045, .020, .012, .003, 1), 'M_PerlaFuturo', T(x * .085, y, .004))
    mata(p, (-.27, -.10, 0), .10, 6, 4); O = fin([p], .10, .7, .50); o = w.objeto(35); hornear_ao([o], dist=.08, fuerza=.7, minimo=.5); return O + [o]

# ------------------------------------------------------------------ altos, fondo, esquina y lado
def palma_luz(nombre, alto, sem, frondas, curva):
    def extra(p):
        rnd = random.Random(sem); dx, dy = rnd.uniform(-curva, curva), rnd.uniform(-curva, curva); eje = lambda t: Vector((dx * math.sin(t * 2.2) * alto * .5, dy * t * t * alto * .5, alto * t)); rr = lambda t: .052 * (1 - .42 * t + .16 * math.exp(-((t - .34) / .20) ** 2)) + .028 * math.exp(-t * 26); m = int(alto / .26)
        for k in range(1, m): t = k / m; c = eje(t); r = rr(t) + .003; p.pon(bm_tubo([c + Vector((r * math.cos(6.2832 * i / 12), r * math.sin(6.2832 * i / 12), 0)) for i in range(12)], .0085, 4, cerrado=True), '=M_LuzVia')
        for i in range(5): a = math.radians(72 * i + 20); c = eje(1); bolita(p, c + Vector((.052 * math.cos(a), .052 * math.sin(a), -.075 - .02 * (i % 2))), .020, '=M_AmbarFuturo', 1)
    Fut.raquis = True; ob = con(lambda: palma(nombre[:-2], alto, sem, frondas, curva), nombre, extra); Fut.raquis = False; return ob
def casa_torre(p, M, w, d, h, balc, sem, t=.105, n=6):
    """casa chica de la torre: muros claros, balcon de color, ventanas encendidas y techo a cuatro aguas"""
    q = q_(p, M); x = w / 2; y0, y1 = -d / 2, d / 2; cuerpo_casa(q, x, y0, y1, h, 0, 'M_Pared', balc, None, .0)
    e = .035; za = h - .006; zr = h + .12 * (w / .36); xr = x * .45; A = [(-x - e, y0 - e, za), (x + e, y0 - e, za), (x + e, y1 + e, za), (-x - e, y1 + e, za)]; r0, r1 = (-xr, 0, zr), (xr, 0, zr)
    tejado(q, A[0], A[1], r0, r1, t * .85, t, sem, t0=.80); tejado(q, A[1], A[2], r1, (xr, .001, zr), t, t, sem + 1, t0=.80); tejado(q, A[3], A[0], (-xr, .001, zr), r0, t, t, sem + 2, t0=.80); tejado(q, A[2], A[3], r1, r0, .12, .16, sem + 3, True); cumbrera(q, r0, r1, .028, .12)
    balcon(q, -x + .015, x - .015, y0, h * .44, .046, balc, n, .048, 2, sem); ventanita(q, 0, y0 - .004, h * .47, w * .24, h * .40, balc, arco=True)
    for s in (-1, 1): ventanita(q, s * w * .30, y0 - .004, h * .50, w * .17, h * .30, balc); ventanita(q, s * w * .24, y0 - .004, h * .12, w * .18, h * .22, 'M_PintaBlanca')
def torre():
    """torre de casas: tres casas de bahareque que flotan una sobre otra alrededor de un hilo de luz"""
    p = Fut('Torre_F'); v = Fut('Haz'); plataforma(p, .40, False); n = 28
    p.pon(bm_torno([(.150, .022), (.140, .050), (.085, .080), (.060, .12), (.050, .16)], 20), 'M_PerlaFuturo', uv=2); p.pon(bm_tubo([(0, .03, .10), (0, .03, 2.46)], .020, 8), '=M_LuzVia')
    for k, (x, y, z, w, d, h, balc, g) in enumerate(((.02, .0, .30, .50, .34, .36, 'M_PintaTurquesa', 0), (-.05, .02, .98, .42, .30, .34, 'M_PintaMagenta', 0), (.04, .01, 1.60, .35, .26, .31, 'M_PintaSol', 0))):
        r = w * .74; M = T(x, y, z) @ rz(g); p.pon(bm_torno([(0, -.15), (r * .30, -.13), (r * .72, -.065), (r * .98, -.022), (r, -.010), (r, .004), (r - .012, .010), (0, .010)], n), lambda f: '=M_LosaFuturoBase' if f.calc_center_median().z < -.02 else ('M_PerlaFuturo' if f.calc_center_median().z < .006 else '=M_LosaFuturo'), M @ S(1, .80, 1), uv=2)
        q = PM(p, M @ S(1, .80, 1)); anillo_t(q, r * .985, -.026, .0090, '=M_LuzVia', 32, lados=5); casa_torre(p, M @ T(0, .02, .01), w, d, h, balc, 10 * k + 3)
        for s in (-1, 1): mata(p, M @ Vector((s * r * .80, -.10, .008)), .070, 5, k * 7 + s + 3, .6); bugambilia(p, M @ Vector((s * r * .58, -r * .62, .012)), .030, 6, k * 5 + s + 9, 4)
        Cf(p, x + r * .40, y - r * .66, z + .012, 1.1)
    antena(p, 0, .03, 2.40, .34, 2.6)
    for z, r in ((2.20, .115), (2.30, .080)): anillo_t(PM(p, T(0, .03, 0)), r, z, .0080, '=M_LuzVia', 28, lados=5)
    return fin(p, .14, .7, .45)
def casa_loma(p, M, w, d, h, balc):
    """casa lejana: muros, techo de cuatro faldones lisos con alero, balcon y tres ventanas encendidas"""
    q = PM(p, M); x, y = w / 2, d / 2; e = .040; zr = h + .15; q.pon(bm_caja(w, d, h), 'M_Pared', T(0, 0, h / 2), uv=1.6); q.pon(bm_caja(w + .012, d + .012, .060), balc, T(0, 0, .030)); bm = bmesh.new(); A = [bm.verts.new(v) for v in ((-x - e, -y - e, h - .010), (x + e, -y - e, h - .010), (x + e, y + e, h - .010), (-x - e, y + e, h - .010))]; B = [bm.verts.new(v) for v in ((-x * .5, 0, zr), (x * .5, 0, zr))]
    for f in ((A[0], A[1], B[1], B[0]), (A[1], A[2], B[1]), (A[2], A[3], B[0], B[1]), (A[3], A[0], B[0])): bm.faces.new(f)
    q.pon(bm, 'M_Teja', uv=1.6, liso=False); q.pon(bm_tubo([(-x * .5, 0, zr + .004), (x * .5, 0, zr + .004)], .020, 5), 'M_Teja', uv=2); q.pon(bm_caja(w + .03, .060, .016), balc, T(0, -y - .030, h * .44)); q.pon(bm_caja(w + .03, .012, .014), balc, T(0, -y - .060, h * .60)); [q.pon(bm_caja(.012, .012, h * .16), balc, T(-x + w * i / 5, -y - .060, h * .52)) for i in range(6)]
    for s in (-1, 0, 1):
        bm = bmesh.new(); a, z0, z1 = w * .095, h * .50, h * .90; f = bm.faces.new([bm.verts.new((s * w * .30 + a * i, -y - .004, z)) for i, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))]); q.pon(bm, 'M_VentanaLuz', uv=lambda co, n: (co.x * 8 + .5, co.z * 4))
def loma():
    def domo(p, x, y, r, sem, calido=False):
        z = F2.alto_loma(x, y); M = T(x, y, z - .02); p.pon(bm_torno([(r * 1.10, -.06), (r * 1.10, .020), (r * 1.02, .036), (r * .96, .030)], 20), 'M_PerlaFuturo', M); p.pon(bm_torno([(r * cos_(a), .025 + r * .88 * math.sin(math.radians(a))) for a in (0, 18, 36, 54, 72)] + [(0, .025 + r * .88)], 18), '=M_AmbarFuturo' if calido else '=M_DomoFuturo', M, uv=2)
        for k in range(3): a = math.radians(60 * k + 30); p.pon(bm_tubo([M @ Vector((r * 1.004 * math.cos(t) * math.cos(a), r * 1.004 * math.cos(t) * math.sin(a), .025 + r * .885 * math.sin(t))) for t in [math.radians(20 * j) for j in range(10)]], r * .030, 4), 'M_PerlaFuturo')
        p.pon(bm_tubo([M @ Vector((r * 1.08 * math.cos(6.2832 * i / 20), r * 1.08 * math.sin(6.2832 * i / 20), .026)) for i in range(20)], r * .045, 4, cerrado=True), '=M_LuzVia')
    cos_ = lambda a: math.cos(math.radians(a))
    def extra(p):
        for q in ((-.62, -.30, .20, 1), (.30, -.46, .17, 2), (.86, -.12, .15, 3)): domo(p, *q)
        for x, y, z, k, b, s in ((-.10, -.08, .30, .62, 'M_PintaMagenta', 3), (.62, .16, .42, .52, 'M_PintaTurquesa', 7)):      # casas que flotan sobre la loma
            M = T(x, y, F2.alto_loma(x, y) + z) @ S(k); p.pon(bm_torno([(0, -.16), (.14, -.12), (.26, -.04), (.28, -.01), (.28, .008), (0, .010)], 20), '=M_LosaFuturoBase', M @ S(1, .8, 1), uv=2); p.pon(bm_tubo([M @ Vector((.275 * math.cos(6.2832 * i / 22), .22 * math.sin(6.2832 * i / 22), -.016)) for i in range(22)], .010, 4, cerrado=True), '=M_LuzVia'); casa_loma(p, M @ T(0, .01, .01), .40, .28, .32, b)
    return con(F2.loma, 'Loma_F', extra, {'M_Rama': 'M_LosaFuturoBase'})
def cascada():
    """el risco de siempre, pero el agua sube: la textura corre hacia arriba y en la cima sigue hacia el cielo hasta volverse gotas"""
    def mas():
        return F2.risco()
    ob = con(mas, 'Cascada_F'); w = Fut('Sube'); X = Vector((1, 0, 0)); P = [(Vector((-.02 + .10 * math.sin(t * 3.0), .66 + .10 * math.sin(t * 2.2), 2.16 + .95 * t)), mezcla(.150, .022, t ** .8), Vector((math.cos(t * 1.2), math.sin(t * 1.2), 0))) for t in (i / 12 for i in range(13))]; F2.cinta(w, P)
    g = random.Random(5)
    for i in range(16): t = g.uniform(.15, 1.15); r = g.uniform(.014, .034) * (1.2 - t * .5); w.pon(bm_torno([(0, -r), (r * .72, -r * .62), (r, 0), (r * .72, r * .75), (0, r * 1.5)], 7), '=M_CristalTurquesa', T(-.02 + .10 * math.sin(t * 3) + g.uniform(-.20, .20), .66 + g.uniform(-.06, .10), 2.16 + t * .95))
    for i, (x, y, z, k, m) in enumerate(((-.50, -.60, .16, 1.3, 'M_CristalTurquesa'), (.52, -.30, .42, 1.6, 'M_CristalMagenta'), (-.60, .36, 1.46, 1.5, 'M_CristalMagenta'), (.40, .42, 1.46, 1.3, 'M_CristalTurquesa'), (-.36, .78, 2.12, 1.5, 'M_CristalTurquesa'), (.46, .74, 2.02, 1.2, 'M_CristalMagenta'))): racimo_cristal(w, x, y, z, k, 70 + i, m, 4)
    o = w.objeto(40); hornear_ao([o], dist=.06, fuerza=.4, minimo=.6); return ob + [o]
def cafeto_grande(): return con(F2.cafeto_grande, 'Cafeto_Grande_F')

# ------------------------------------------------------------------ terminal 13, ano 3013
def terminal():
    """la misma terminal de bahareque, cuidada mil anos: plataforma de luz, tejas de vidrio, balcones pintados y el letrero 13 hecho de luz; dos naves de perla la sostienen"""
    v = Fut('Letrero')
    def extra(p):
        for s in (-1, 1):                                 # arcos de perla que abrazan la casa de lado a lado, con su hilo de luz
            x = s * 1.135; A = [(x, -.40 + .62 * (1 - math.cos(math.pi * t / 10)) / 2, .05 + 1.02 * math.sin(math.pi * t / 10) ** .8) for t in range(11)]; p.pon(bm_tubo(A, .026, 7, escala=[1.5] + [1] * 9 + [1.5]), 'M_PerlaFuturo'); p.pon(bm_tubo([(a + s * .020, b - .012, c + .006) for a, b, c in A], .0085, 4), '=M_LuzVia')
            antena(p, s * .62, -.105, 1.03, .30, 2.4); racimo_cristal(p, s * 1.12, -.47, .03, 1.0, 12 + s, 'M_CristalTurquesa' if s > 0 else 'M_CristalMagenta', 5)
        p.pon(bm_tubo([(a, b, .047) for a, b in contorno_redondo(2.315, .875, .05, 3)], .0085, 5, cerrado=True), '=M_LuzVia', T(0, -.13, 0))
        p.pon(bm_tubo([(-.295, -.652, .030), (.295, -.652, .030)], .009, 5), '=M_LuzVia')
        for s in (-1, 1): p.pon(bm_torno([(.034, 0), (.036, .020), (.022, .034), (0, .038)], 12), 'M_PerlaFuturo', T(s * .34, -.06, 1.045)); p.pon(disco(.018, .0385, 10), '=M_LuzVia', T(s * .34, -.06, 1.045))
    ob = con(F2.terminal, 'Terminal_F', extra, {'M_MaderaOscura': 'M_PintaTurquesa', 'M_Hierro': 'M_LosaFuturoBase', 'M_Madera': '=M_Madera' if False else 'M_PerlaFuturo'})
    M = T(0, -.075, 1.335) @ R('X', 66); L = (.46, .23); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((a * L[0], b * L[1], 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for l, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[luv].uv = q
    v.pon(bm, '=M_LetreroHolo', M, uv=None)
    for s in (-1, 1):                                     # hilos de luz que suben del proyector al letrero
        a, b, c = Vector((s * .34, -.06, 1.085)), M @ Vector((s * L[0] * .86, -L[1] * .96, 0)), M @ Vector((s * L[0] * .52, -L[1] * .96, 0)); bm = bmesh.new(); la = bm.loops.layers.float.new('alfaV'); f = bm.faces.new([bm.verts.new(q) for q in (a, b, c)])
        for l, k in zip(f.loops, (1, .15, .15)): l[la] = k
        v.pon(bm, '=M_HazFuturo')
    o = v.objeto(60); hornear_ao([o]); return ob + [o]

PIEZAS2 = {'Paradero_F': paradero, 'Isla_Casita_F': casita_a, 'Isla_Casita_B_F': casita_b, 'Isla_Casita_C_F': casita_c, 'Isla_Palma_F': isla_palma, 'Isla_Holo_F': isla_holo, 'Deco_Cupula_F': cupula, 'Deco_Cristal_F': deco_cristal, 'Deco_Antena_F': deco_antena, 'Deco_Cafeto_F': deco_cafeto, 'Deco_Dron_F': deco_dron,
           'Palma_Luz_A_F': lambda: palma_luz('Palma_Luz_A_F', 2.9, 3, 15, .06), 'Palma_Luz_B_F': lambda: palma_luz('Palma_Luz_B_F', 2.4, 8, 13, .12), 'Torre_F': torre, 'Loma_F': loma, 'Cafeto_Grande_F': cafeto_grande, 'Cascada_F': cascada, 'Terminal_F': terminal}
if __name__ == '__main__': hacer(PIEZAS2)
