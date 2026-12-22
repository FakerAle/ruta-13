# -*- coding: utf-8 -*-
"""Manigua: el bus de la selva. Cara y techo de jaguar, sellos de animales en el costado, miquitos en las ventanas y tucan en la parrilla."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota3 import *
FL.INTERIOR['Manigua'] = ('#1F8A52', '#FF6A3A', '#FFD04A', '#C08A4A', '#FBEFD2')

def miquito(o, p, M, pose='saluda'):
    """mico de medio cuerpo: M pone la cintura en el filo de la ventana, +Y hacia afuera (mira a +Y), +Z arriba"""
    PE, CA = 'M_MnMono', 'M_MnCara'; D = o.D; P = lambda *q: M @ Vector(q); g = M.to_3x3().to_4x4(); k = .036
    b = lambda mat, q, r, e=(1, 1, 1), gi=None, n=(6, 12, 26): bola(o, p, mat, P(*q), r, e, g @ (gi or Matrix()), n)
    b(PE, (0, .004, .020), .030, (1, .80, 1.15)); D and b(CA, (0, .019, .020), .021, (.95, .62, 1.15))
    h = Vector((0, .026, .078)); gi = R('X', -6) @ (R('Y', 10) if pose == 'saluda' else R('Y', -9)); H = T(*h) @ gi; q = lambda *v: tuple(H @ Vector(v)); hb = lambda mat, v, r, e=(1, 1, 1), n=(6, 12, 26): b(mat, q(*v), r, e, gi, n)
    hb(PE, (0, 0, 0), k, (1.04, .94, .98), (8, 16, 32))
    for s in (-1, 1): hb(PE, (s * .0365, -.002, .003), .0165, (.95, .42, 1), (4, 10, 22)); hb(CA, (s * .0375, .0035, .003), .0110, (.95, .42, 1), (4, 8, 18)); D and hb(CA, (s * .0125, .0255, .0085), .0150, (1, .55, 1.15))
    hb(CA, (0, .0235, -.0105), .0205, (1.12, .82, .78), (7, 14, 28))
    if D: hb('M_MnTinta', (0, .0405, -.0035), .0046, (1.25, .6, .8), (4, 8, 14)); p.pon(bm_tubo([P(*q(.0155 * math.cos(a), .0335 + .0068 * math.sin(a), -.0110 - .0085 * math.sin(a))) for a in (math.pi * i / 10 for i in range(11))], .0016, 5), 'M_MnTinta', sin_filo=True)
    for s in (-1, 1): c = P(*q(s * .0130, .0300, .0110)); n = (M.to_3x3() @ gi.to_3x3() @ Vector((s * .22, 1, .10))); ojo(o, p, c, n, .0098, None, mira=(0, 4), ap=50, plano=.75, n=(5, 12, 20))
    D and [p.pon(bm_tubo([P(*q(x * .4, .004, .034)), P(*q(x, .006, .043)), P(*q(x * 1.9, .002, .047))], .0030, 4, escala=[1, .8, .2]), PE, sin_filo=True) for x in (-.005, .001, .006)]
    if pose == 'saluda':
        L = brazo(o, p, PE, [P(.024, .010, .038), P(.056, .022, .050), P(.066, .022, .086), P(.058, .020, .112)], [.0098, .0086, .0078], (4, 7, 14), (1, 4, 8)); mano(o, p, Matrix.Translation(L[-1]) @ g @ R('Y', -10) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ T(0, .006, 0), .0185, CA, 4, .42, .10, 1)
        L = brazo(o, p, PE, [P(-.024, .010, .034), P(-.044, .022, .020), P(-.034, .031, .002)], [.0098, .0086, .0078], (4, 7, 14), (1, 4, 8)); bola(o, p, CA, L[-1], .0105, (1.2, 1, .8), g)
    else:
        for s in (-1, 1): L = brazo(o, p, PE, [P(s * .024, .010, .036), P(s * .043, .032, .022), P(s * .020, .048, .036)], [.0098, .0086, .0078], (4, 7, 14), (1, 4, 8)); bola(o, p, CA, L[-1], .0102, (1, 1, 1), g)
        banano(o, p, M @ T(.002, .052, .040) @ R('Y', 18), .030)
def banano(o, p, M, L):
    P = [M @ Vector((L * math.sin(a) * 1.0, 0, L * (1 - math.cos(a)) - L * .2)) for a in (-.95 + 1.9 * i / o.n(2, 6, 14) for i in range(o.n(3, 7, 15)))]; n = len(P); p.pon(bm_tubo(P, 1, o.n(3, 6, 9), escala=[L * .24 * max(.28, math.sin(math.pi * (.08 + .84 * i / (n - 1))) ** .6) for i in range(n)]), 'M_CvAmarillo', sin_filo=True)
    if o.D: [p.pon(bm_caja(L * .12, L * .12, L * .12), c, Matrix.Translation(q)) for q, c in ((P[0], 'M_MnTinta'), (P[-1], 'M_HojaClara'))]
def tucan(o, p, M, k=1):
    NE, BL, CO, AM = 'M_MnTinta', 'M_MnCrema', 'M_MnCoral', 'M_CvAmarillo'; P = lambda *q: M @ (Vector(q) * k); g = M.to_3x3().to_4x4(); D = o.D
    p.pon(fundir(o, [esfera(.030 * k, 14, 10, M @ T(0, 0, .034 * k) @ R('X', 28) @ S(.90, 1.0, 1.35)), esfera(.0235 * k, 14, 10, M @ T(0, .014 * k, .076 * k)), capsula([P(0, .004, .060), P(0, .012, .074)], .020 * k, 12), capsula([P(0, -.014, .020), P(0, -.040, -.018)], [.016 * k, .010 * k], 10)], (70, 480, 1700), .0040 * k, 4), NE, sin_filo=True)
    bola(o, p, BL, P(0, .0225, .0600), .0185 * k, (.98, .72, 1.25), g @ R('X', 20), n=(5, 12, 22)); n = o.n(4, 9, 18)
    pico = suave([P(0, .030, .0780), P(0, .052, .0840), P(0, .076, .0800), P(0, .094, .0640)], o.n(1, 4, 8)); m = len(pico); e = [(.0165 - .0105 * (i / (m - 1)) ** 1.7) * k for i in range(m)]; c = round((m - 1) * .78)
    p.pon(bm_tubo(pico[:c + 1], 1, n, escala=e[:c + 1]), CO, sin_filo=True); p.pon(bm_tubo(pico[c:], 1, n, escala=e[c:-1] + [e[-1] * .35]), NE, sin_filo=True)
    if D: p.pon(bm_tubo([q + M.to_3x3() @ Vector((0, 0, .0058 * k)) for q in pico[:c + 1]], 1, n, escala=[x * .78 for x in e[:c + 1]]), AM, sin_filo=True)
    for s in (-1, 1):
        n3 = (M.to_3x3() @ Vector((s, .30, .12))).normalized(); p.pon(casquete(.0122 * k, 0, 90, o.n(6, 14, 24), 2), 'M_CvTurquesa', Matrix.Translation(P(s * .0145, .0190, .0800)) @ base_z(n3) @ S(1, 1, .72), sin_filo=True); ojo(o, p, P(s * .0185, .0205, .0805), n3, .0072 * k, None, ap=72, n=(5, 12, 20))
        D and p.pon(capsula(suave([P(s * .024, .004, .050), P(s * .030, -.012, .028), P(s * .016, -.034, .000)], 4), [.010 * k * t for t in (1, 1.2, 1.35, 1.45, 1.4, 1.2, .9, .6, .4)], 8), NE, sin_filo=True); [p.pon(bm_tubo([P(s * .010, .004, .004), P(s * .010 + x, .014, -.002), P(s * .010 + x, .012, -.010)], .0028 * k, 4), 'M_CvTurquesa') for x in (-.005, .005)] if D else None

def Manigua(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; PI, OR, SE, CR, TI, RS, CO = ['M_Mn' + q for q in ('Piel', 'Oro', 'Selva', 'Crema', 'Tinta', 'Rosa', 'Coral')]; o.MI, o.MF = 'M_ManiguaInterior', 'M_ManiguaFrente'
    N = [(.064, .150, .430, -.470, .080, .060, 'M_Hierro'), (.082, .176, .470, -.486, .095, .070, SE), (.104, .1885, .488, -.498, .105, .075, SE), (.1245, .1915, .497, -.502, .108, .075, PI), (.200, .1935, .501, -.503, .110, .075, PI), (.262, .1930, .492, -.502, .108, .075, PI), (.3095, .1910, .474, -.499, .104, .075, PI), (.345, .1895, .456, -.496, .100, .075, PI), (.400, .1865, .428, -.490, .096, .075, PI), (.455, .1820, .396, -.483, .092, .075, PI)]
    if not D: N = [N[i] for i in (0, 2, 3, 5, 6, 9)]
    bm = o.casco(N + o.techo(.455, .182, .396, -.483, .092, .075, .070, .072, .092, .062, PI, n=o.n(3, 8, 15), comba=.006), comba=.018); piel_uv(C, PI, .4552); cuenta(o, 'casco'); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras
    o.cinturon(.4560, o.n(.0066, .0058), SE, .0020, 5)
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d); costado(s, f, o, C, -.440, .385, .1290, .3045, (YD, YT), .1195, 'M_Manigua', lambda y, z: ((y + .440) / .855, 1 - (400 - (z - .1290) / .1755 * 400) / 1024), (5, 2), nu=o.n(0, 10, 14), nv=o.n(0, 5, 8))
        C.pon(bm_tubo([f(y, .3060, .0012) for y in (-.440 + .825 * i / o.n(2, 14, 22) for i in range(o.n(3, 15, 23)))], o.n(.0056, .0046), o.n(3, 6)), CR, fantasma=True)
        cuenta(o, 'costado')
        for y0 in (YD, YT): o.paso(OR, s, y0)
        for a, b in ((-.150, .175),) + (((-.440, -.398),) if D else ()): cara(C, [f(y, .0990, .0016 if D else .004) for y in (a + (b - a) * i / o.n(2, 8) for i in range(o.n(3, 9)))], [f(y, .1265, .0016 if D else .004) for y in (a + (b - a) * i / o.n(2, 8) for i in range(o.n(3, 9)))], lambda u, v, *, L=(b - a): ((.02 + u * L / .62), 1 - (508 - v * 100) / 1024), 'M_Manigua', hacia=(s, 0, 0))
        cuenta(o, 'pasos')
        # ventanas de esquinas gordas con marco de cana
        for i in range(5):
            y, zc, w, al = .246 - .142 * i, .3810, .114, .112; o.parche(V, f, y, zc, w, al, .036, o.MI, o.uvl, nu=o.n(0, 4, 6), nv=o.n(0, 3, 4), seg=o.n(1, 5, 9), n0=(1, 1), d=.0016); o.marco(C, f, y, zc, w + .004, al + .004, .038, .0052, CR, .0012, seg=o.n(1, 5, 9), n=o.n(0, 4, 7)); D and o.marco(C, f, y, zc, w + .020, al + .020, .046, .0024, SE, .0006, seg=4, n=3)
        cuenta(o, 'ventanas')
        # alero de hojas
        rnd = random.Random(3 + s); nh = o.n(8, 22, 22)
        for i in range(nh):
            y = .372 - .800 * (i + .5) / nh; b = f(min(y, .34), .4560, .002); L = (.044 if i % 3 else .060) * rnd.uniform(.9, 1.1); DC.pon_hoja(E, Matrix.Translation(b) @ R('Z', -90 * s + rnd.uniform(-16, 16)) @ R('X', -50), L, L * .62, 10, .42, 'M_HojaClara' if i % 2 else 'M_Hoja', ao=1, filas=(0, .45, 1) if not D else o.n(0, (0, .30, .68, 1), (0, .18, .45, .75, 1)))
        cuenta(o, 'alero')
        # faros con parpado de gato, orejas
        o.faro(s, .1185, .177, mat=CR, gx=-4, y=.499)
        M = Matrix.Translation(Vector((s * .1185, .4990, .177))) @ R('Z', -4 * s) @ R('X', -90)
        for a0, a1, r, w in ((18, 168, .0520, .0075), ) if D else ((20, 165, .0530, .0090), ): C.pon(bm_tubo([M @ Vector((-s * r * math.cos(a) * (1.0 if 1 else 1), -r * math.sin(a), .004)) for a in (math.radians(a0 + (a1 - a0) * i / o.n(4, 14, 24)) for i in range(o.n(5, 15, 25)))], w, o.n(3, 7, 10), escala=[.35 + .65 * math.sin(math.pi * (.10 + .82 * i / o.n(4, 14, 24))) for i in range(o.n(5, 15, 25))]), TI, sin_filo=True)
        cuenta(o, 'faros')
        Mo = T(s * .118, .318, .492) @ R('Z', -12 * s) @ R('Y', 20 * s) @ R('X', 10); n = o.n(9, 22, 36); per = [(.056, -.004), (.058, .006), (.054, .016), (.044, .021), (.036, .015), (.018, .007), (0, .005)] if D else [(.057, -.004), (.055, .016), (.040, .016), (0, .006)]
        C.pon(bm_torno(per, n), lambda q: RS if q.calc_center_median().xy.length < .036 else OR, Mo @ T(0, 0, .034) @ S(1.18, 1, 1.28) @ R('X', -90), sin_filo=True); C.pon(bm_torno([(.0565, -.002), (.046, -.018), (.026, -.026), (0, -.029)] if D else [(.0565, -.002), (.035, -.024), (0, -.028)], n), lambda q: TI if q.calc_center_median().xy.length > .026 else CR, Mo @ T(0, 0, .034) @ S(1.18, 1, 1.28) @ R('X', -90), sin_filo=True)
        for z, m_, r in ((.2350, 'M_FaroRojo', .0185), (.1800, 'M_FaroNaranja', .0145)): o.luz(h(s * .1520, z), normal(h, s * .1520, z), r, m_, CR)
        cuenta(o, 'orejas')
        # parabrisas de dos hojas
        go = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in ((-.070, -.044), (0, -.048), (.064, -.036), (.072, .010), (.054, .044), (0, .050), (-.066, .048), (-.072, 0), (-.070, -.044))], o.n(1, 4, 7))][:-1]; gs = lambda x, z, d, s=s: Q.frente(s * x, z, d)
        o.parche(V, gs, .0790, .3810, .146, .102, 0, o.MF, lambda x, z, s=s: o.uvf(s * x * 1.05, z + .010), cont=go, nu=o.n(0, 8, 12), nv=o.n(0, 5, 7), d=.0022, n0=(3, 2)); o.marco(C, gs, .0790, .3810, .146, .102, 0, .0052, CR, .0012, n=6, cont=[(a * 1.04, b * 1.05) for a, b in go]); D and o.marco(C, gs, .0790, .3810, .146, .102, 0, .0034, SE, .0006, cont=[(a * 1.14, b * 1.18) for a, b in go])
        if D: o.limpia(s, .040, .3320, .092, .374)
        hs = lambda x, z, d, s=s: Q.atras(s * x, z, d); gt = contorno_redondo(.112, .088, .032, o.n(1, 4, 8)); o.parche(V, hs, .0700, .3830, .112, .088, 0, o.MI, lambda x, z: (.5 + x * .9, (z - Z0) / ZA), cont=gt, nu=5, nv=4, d=.0020, n0=(1, 1)); o.marco(C, hs, .0700, .3830, .112, .088, 0, .0046, CR, .0012, n=5, cont=[(a * 1.05, b * 1.07) for a, b in gt])
        o.espejo(s, .366, .405, .150, mat=SE, forma=(.048, .060, .022), dz=.020)
        cuenta(o, 'parabrisas')
        # hocico: cachetes, bigotes y colmillo
        bola(o, C, CR, (s * .0330, g(s * .03, .172, 0).y + .003, .1720), .0440, (1.02, .66, .86), n=(7, 16, 32))
        if D:
            for i, (z, a) in enumerate(((.186, 10), (.175, 0), (.164, -10))): b = Vector((s * .052, g(s * .052, z, 0).y + .016, z)); C.pon(bm_tubo([b, b + Vector((s * .026, .012, math.sin(math.radians(a)) * .02)), b + Vector((s * .046, .006, math.sin(math.radians(a)) * .046 - .004))], .0016, 5, escala=[1, .8, .3]), TI, sin_filo=True); C.pon(esfera(.0026, 8, 6, T(s * (.028 + .011 * i), g(s * .03, .172, 0).y + .0245 - .0030 * i, .176 - .006 * (i % 2))), TI, sin_filo=True)
            C.pon(bm_torno([(.0052, 0), (.0040, -.008), (0, -.0150)], 10), OJ, T(s * .0200, g(0, .15, 0).y + .0170, .1460), sin_filo=True)
    cuenta(o, 'hocico')
    y0 = g(0, .205, 0).y; placa_c(o, C, T(0, y0 + .0225, .2060) @ R('X', 90 + 6) @ R('Y', 180), [(-.026, .012), (-.018, -.006), (0, -.018), (.018, -.006), (.026, .012), (.012, .018), (-.012, .018)], .020, RS, .0065, sin_filo=True)
    C.pon(capsula([(0, y0 + .027, .186), (0, y0 + .0285, .166)], .0030, o.n(3, 6), 1), TI, sin_filo=True); D and C.pon(bm_tubo(suave([(-.040, y0 + .0215, .1520), (-.020, y0 + .0285, .1490), (0, y0 + .0270, .1640), (.020, y0 + .0285, .1490), (.040, y0 + .0215, .1520)], 5), .0026, 6), TI, sin_filo=True); bola(o, C, RS, (0, y0 + .010, .1400), .0150, (1.15, .9, .75), n=(4, 12, 20))
    o.parachoque(1, .094, .512, SE, tope=CO); o.parachoque(-1, .094, .512, SE, tope=CO); o.bajos(.25, .82)
    cuenta(o, 'atras')
    # ---- atras: perezoso colgado
    za, zb, xa = .1330, .2990, .122; o.parche(C, h, 0, (za + zb) / 2, 2 * xa, zb - za, .020, 'M_Manigua', lambda x, z: ((450 - x / xa * 440) / 2048, 1 - (1010 - (z - za) / (zb - za) * 490) / 1024), nu=10, nv=6, n0=(3, 2), d=.0014); o.marco(C, h, 0, (za + zb) / 2, 2 * xa, zb - za, .020, .0040, CR, .0010)
    cuenta(o, 'cola con')
    # ---- cola con anillos
    P = suave([(0, -.470, .440), (0, -.520, .470), (.006, -.546, .540), (.022, -.530, .615), (.056, -.482, .664), (.100, -.436, .668), (.122, -.420, .636), (.104, -.440, .612)], o.n(2, 6, 10)); m = len(P); rr = [.0275 * (1 - .42 * i / (m - 1)) for i in range(m)]; an = lambda i: TI if i / (m - 1) > .84 or (int(i / (m - 1) * 9) % 2 and i / (m - 1) > .10) else OR
    i = 0
    while i < m - 1:
        j = i + 1
        while j < m - 1 and an(j) == an(i): j += 1
        E.pon(capsula(P[i:j + 1], rr[i:j + 1], o.n(5, 14, 22), o.n(1, 3, 5)) if j == m - 1 else bm_tubo(P[i:j + 1], 1, o.n(5, 14, 22), escala=rr[i:j + 1], tapas=i == 0), an(i), sin_filo=True); i = j
    cuenta(o, 'letrero de tab')
    # ---- letrero de tabla sobre la frente, entre las orejas
    o.letrero(T(0, .3560, .5180) @ R('X', 90 + 10) @ R('Y', 180), .132, .058, .070, SE, CR, r=.016); rnd = random.Random(7)
    for s in (-1, 1):
        for k, (L, a, e) in enumerate(((.085, 62, 30), (.070, 100, 18), (.062, 28, 44))[:o.n(2, 3)]): DC.pon_hoja(E, T(s * .058, .352, .520) @ R('Z', -s * a), L, L * .46, e, .5, ('M_HojaClara', 'M_Hoja')[k % 2], ao=1, filas=(0, .45, 1) if not D else o.n(0, (0, .30, .68, 1), (0, .18, .45, .75, 1)))
        flor_p(o, E, (s * .072, .368, .530), (s * .5, 1, .5), .024, (CO, 'M_CvRosa')[s > 0], 'M_CvAmarillo', o.n(5, 6, 8), 1)
    cuenta(o, 'parrilla')
    # ---- parrilla de guadua con la selva encima
    ry0, ry1, rx = -.350, .215, .126; o.parrilla(ry0, ry1, rx, (.548, .582), mat='M_CvAmarillo' if False else 'M_Madera', tabla=o.n('M_HojaClara', 'M_Madera'), parales=5, r=.0058, rc=.030, n=6); zt = .553
    def mata_(x, y, r, n, sem, alto=1): # cogollo de hojas grandes
        q = random.Random(sem); g0 = q.uniform(0, 360)
        for i in range(n): t = i / max(1, n - 1); L = r * (1.10 - .35 * t) * q.uniform(.9, 1.1); DC.pon_hoja(E, T(x, y, zt) @ R('Z', g0 + 137.5 * i) @ T(0, r * .05, 0) @ R('Y', q.uniform(-12, 12)), L, L * .52, (18 + 50 * t) * alto, .55 - .12 * t, 'M_HojaClara' if q.random() < .35 + .4 * t else 'M_Hoja', ao=.74 + .26 * t, filas=(0, .45, 1) if not D else o.n(0, (0, .30, .68, 1), (0, .16, .42, .72, 1)))
    mata_(-.050, -.250, .150, o.n(6, 14, 15), 2, 1.15); mata_(.066, -.130, .125, o.n(5, 12, 13), 5, 1.15); mata_(-.070, -.060, .110, o.n(4, 10, 11), 9, 1.1); D and mata_(.070, .040, .085, 8, 12)
    cuenta(o, 'heliconias')
    # heliconias
    for x, y, a, gz, L in ((.030, -.262, 8, 40, .150), (-.100, -.170, 16, 160, .120), (.104, -.060, 14, -40, .110))[:o.n(2, 3)]:
        M = T(x, y, zt) @ R('Z', gz) @ R('X', -a); E.pon(bm_tubo([M @ Vector((0, 0, 0)), M @ Vector((0, 0, L))], .0040, o.n(3, 6)), 'M_HojaClara')
        for i in range(o.n(3, 4, 5)): s = 1 if i % 2 else -1; z = L * (.50 + .13 * i * 5 / o.n(3, 4, 5)); k = 1 - .12 * i; b = M @ T(0, 0, z) @ R('Y', s * 52); E.pon(bm_torno([(.0030, 0), (.0105 * k, .014), (.0070 * k, .032), (0, .052 * k)], o.n(4, 8, 12)), CO, b @ S(.62, 1, 1), sin_filo=True); D and E.pon(bm_torno([(.0030, .020), (.0062, .034), (0, .056 * k)], 6), 'M_CvAmarillo', b @ S(.5, 1, 1) @ T(0, 0, 0), sin_filo=True)
    # racimo de bananos y costal
    nb = o.n(4, 7)
    for c in range(o.n(1, 2)):
        M = T(.030, .165 - .012 * c, zt + .020 + .020 * c) @ R('Z', -62 + 10 * c); E.pon(capsula([M @ Vector((-.010, 0, .004)), M @ Vector((.012, 0, .002))], .0085, o.n(4, 8), 2), 'M_HojaClara', sin_filo=True) if D else None
        for i in range(nb): a = i - (nb - 1) / 2; banano(o, E, M @ R('Z', a * (15 - 3 * c)) @ T(.042 - .003 * c, 0, 0) @ R('X', a * 7), .041 - .004 * c)
    o.costal(T(-.066, .085, zt + .022) @ R('Z', 12), .036, .050, .024, 5, (.55,))
    cuenta(o, 'tucan en la')
    # ---- tucan en la baranda y micos en las ventanas
    tucan(o, E, T(-.080, .212, .590) @ R('Z', 14), 1.15)
    for s, i, pose in ((1, 1, 'saluda'), (-1, 1, 'banano')): y = .246 - .142 * i; x = abs(Q.lado(s, y, .345, 0).x); miquito(o, E, T(s * (x - .004), y, .3350) @ R('Z', -90 * s + (14 if s > 0 else -14)) @ S(1.16), pose)
    cuenta(o, 'if D')
    if D:                                                   # la cola del mico cuelga por fuera
        for s in (-1, 1): y = .246 - .142 - .010; E.pon(capsula(suave([(s * .186, y, .336), (s * .212, y - .004, .318), (s * .210, y - .008, .280), (s * .206, y - .024, .260), (s * .206, y - .038, .274), (s * .207, y - .030, .288)], o.n(0, 4, 8)), [.0062 - .0024 * i / (5 * o.n(0, 4, 8)) for i in range(5 * o.n(0, 4, 8) + 1)], o.n(0, 6, 10)), 'M_MnMono', sin_filo=True)
    # bejuco que baja por atras
    rnd = random.Random(4)
    for s, P in ((-1, [(-.070, -.330, .585), (-.128, -.372, .560), (-.166, -.410, .470), (-.186, -.420, .390), (-.180, -.440, .330)]), (1, [(.040, -.335, .588), (.120, -.385, .556), (.160, -.440, .470), (.176, -.455, .400)])):
        P = suave(P, o.n(1, 6, 10)); E.pon(bm_tubo(P, .0046, o.n(3, 6)), 'M_HojaLuna' if False else 'M_Hoja')
        for i in range(o.n(4, 11, 13)): t = (i + .5) / o.n(4, 11, 13) * (len(P) - 1); k = int(t); DC.pon_hoja(E, Matrix.Translation(P[k].lerp(P[k + 1], t - k)) @ R('Z', (90 if s < 0 else -90) + rnd.uniform(-70, 70)), .042, .027, rnd.uniform(0, 34), .5, ('M_HojaClara', 'M_Hoja')[i % 2], filas=(0, .5, 1))
    cuenta(o, 'rs = o.ruedas(')
    rs = o.ruedas(rin=OR, banda=CR, tapa=TI, radios=o.n(0, 6))
    if D:                                                   # huella en la tapa
        for w, sg in zip(rs, (-1, 1, -1, 1)):
            M = T(*w.pivote) @ R('Y', 90 * sg) @ R('Z', 90 * sg)
            for a, b, r in ((0, -.004, .0095), (-.0125, .0070, .0042), (-.0045, .0120, .0046), (.0045, .0120, .0046), (.0125, .0070, .0042)): w.pon(bm_torno([(r, .036), (r * .85, .0405), (0, .0415)], o.n(0, 12, 20)), CR, M @ T(a, b, 0), sin_filo=True)
    return rs
BUSES['Manigua'] = Manigua
if __name__ == '__main__': principal()
