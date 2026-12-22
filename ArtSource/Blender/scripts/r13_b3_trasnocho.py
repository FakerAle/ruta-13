# -*- coding: utf-8 -*-
"""Trasnocho: el bus zombi que no ha dormido. Remiendos cosidos, ojos trasnochados, dientes torcidos, gorro de dormir y pasajeros zombis con su tinto."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota3 import *
FL.INTERIOR['Trasnocho'] = ('#6A38B0', '#FF8A2A', '#9CE85A', '#5A3A7A', '#E8D0FF')
PL, AL, MO, NO, CR, NA, ZO, LE = ['M_Tr' + q for q in ('Piel', 'Aleta', 'Morado', 'Noche', 'Crema', 'Naranja', 'Zombi', 'Lengua')]

def remiendo(o, p, f, cx, cz, w, h, g, t, punt=True):
    """retazo de tela cosido sobre la carroceria: t = 0 cuadros, 1 lunares, 2 rayas, 3 estrellas"""
    a = math.radians(g); ca, sa = math.cos(a), math.sin(a); q = [(-w * .50, -h * .47), (w * .47, -h * .52), (w * .52, h * .46), (-w * .46, h * .52)]; k = .62
    o.parche(p, f, cx, cz, w, h, 0, 'M_Trasnocho', lambda x, z: ((914 + 264 * t + 124 + ((x - cx) * ca + (z - cz) * sa) / max(w, h) * 210) / 2048, 1 - (556 + 124 - (-(x - cx) * sa + (z - cz) * ca) / max(w, h) * 210) / 1024), cont=[(x * ca - z * sa, x * sa + z * ca) for x, z in q], nu=o.n(0, 5, 8), nv=o.n(0, 5, 8), n0=(2, 2), d=.0022 if o.D else .0040)
    for (x0, z0), (x1, z1) in zip(q, q[1:] + q[:1]):
        L = math.hypot(x1 - x0, z1 - z0); n = max(1, round(L / (.021 if o.D else .060))); nx, nz_ = (z1 - z0) / L, -(x1 - x0) / L; R_ = lambda x, z: (cx + x * ca - z * sa, cz + x * sa + z * ca)
        for i in range(n): u = (i + .5) / n; x, z = x0 + (x1 - x0) * u, z0 + (z1 - z0) * u; e = .0085 if o.D else .0120; p.pon(bm_tubo([f(*R_(x + nx * e * j, z + nz_ * e * j), .0040 - .0012 * abs(j) + (0 if o.D else .003)) for j in o.n((-1, 1), (-1, 0, 1))], o.n(.0034, .0024), o.n(3, 4, 5)), NO, sin_filo=True, fantasma=True)
def diente(o, p, P, w, h, g=0, mat=CR, arriba=True):
    p.pon(bm_torno([(.50, 0), (.50, .55), (.40, .86), (.18, 1.0), (0, 1.02)] if o.D else [(.52, 0), (.48, .62), (0, 1.0)], o.n(4, 8, 14)), mat, T(*P) @ R('Y', g) @ (Matrix() if arriba else R('X', 180)) @ S(w, w * .62, h) @ R('Z', 45), sin_filo=True)
def taza(o, p, M, k=1, mat=NA):
    n = o.n(7, 16, 28); p.pon(bm_torno([(0, 0), (.0125, 0), (.0160, .004), (.0170, .030), (.0155, .030), (.0148, .025)] if o.D else [(.0130, 0), (.0170, .030), (.0150, .026)], n), mat, M @ S(k)); p.pon(bm_torno([(.0150, .0255), (0, .0258)], n), 'M_MnTinta', M @ S(k)); D = o.D; D and p.pon(bm_tubo([(.0160 + .0105 * math.sin(a), 0, .0155 - .0100 * math.cos(a)) for a in (math.pi * i / 8 for i in range(9))], .0026, 6), mat, M @ S(k), sin_filo=True)
def mano_z(o, p, M, k, mat, *a, **q): return mano(o, p, M, k, mat, *a, **q) if o.D else bola(o, p, mat, M @ Vector((0, 0, 0)), k * .62, (.8, .8, 1), n=(4, 5, 5))
def zombi(o, p, M, pose='taza'):
    """pasajero trasnochado de medio cuerpo; M: filo de la ventana, +Y hacia afuera, +Z arriba"""
    D = o.D; P = lambda *q: M @ Vector(q); g = M.to_3x3().to_4x4(); b = lambda mat, q, r, e=(1, 1, 1), gi=None, n=(6, 12, 24): bola(o, p, mat, P(*q), r, e, g @ (gi or Matrix()), n)
    b(MO, (0, .002, .014), .031, (1.05, .78, 1.05)); D and p.pon(bm_torno([(.0150, 0), (.0170, .004), (.0150, .009)], o.n(0, 12, 20)), CR, M @ T(0, .006, .040) @ S(1, .85, 1))
    gi = R('Z', -8) @ R('Y', -12 if pose == 'taza' else 14) @ R('X', -4); H = T(0, .028, .080) @ gi; q = lambda *v: tuple(H @ Vector(v)); hb = lambda mat, v, r, e=(1, 1, 1), n=(5, 12, 24): b(mat, q(*v), r, e, gi, n)
    hb(ZO, (0, 0, .002), .0360, (1.0, .92, 1.10), (7, 13, 30)); hb(ZO, (0, .006, -.022), .0265, (1.10, .95, .72), (5, 11, 26))
    for s in (-1, 1): hb(ZO, (s * .0360, -.002, -.002), .0100, (.55, .8, 1.1), (4, 9, 16))
    nv = lambda *v: (M.to_3x3() @ gi.to_3x3() @ Vector(v))
    if pose == 'taza':
        for s, r, c in ((-1, .0135, .34), (1, .0105, .52)): ojo(o, p, P(*q(s * .0140, .0265, .0060)), nv(s * .18, 1, 0), r, None, mira=(s * -6, -6), ap=26, parp=ZO, cierre=c, plano=.8, n=(6, 14, 22)); D and p.pon(bm_tubo([P(*q(s * .0140 + r * 1.05 * math.cos(a), .0325, .0040 + r * 1.12 * math.sin(a))) for a in (-2.6 + 2.0 * i / 6 for i in range(7))], .0016, 4), MO, sin_filo=True)
        # antifaz en la frente
        p.pon(bm_tubo([P(*q(.0368 * math.cos(a), .0345 * math.sin(a), .0215)) for a in (PI2 * i / o.n(6, 14, 24) for i in range(o.n(6, 14, 24)))], .0032, o.n(3, 5), cerrado=True), NO, sin_filo=True); [hb(NA, (s * .0125, .0285, .0250), .0118, (1.15, .45, .85), (5, 10, 18)) for s in (-1, 1)]
    else: p.pon(bm_tubo([P(*q(.0375 * math.cos(a), .0350 * math.sin(a), .0060)) for a in (PI2 * i / o.n(6, 14, 24) for i in range(o.n(6, 14, 24)))], .0036, o.n(3, 5), cerrado=True), NO, sin_filo=True); [hb(NA, (s * .0145, .0285, .0060), .0145, (1.1, .50, .92), (6, 12, 20)) for s in (-1, 1)]; D and [p.pon(bm_tubo([P(*q(s * .0145 + .0080 * math.cos(a), .0360, .0075 - .0045 * math.sin(a))) for a in (.2 + 2.7 * i / 6 for i in range(7))], .0013, 4), NO, sin_filo=True) for s in (-1, 1)]
    hb(NO, (0, .0270, -.0205), .0110, (1.35, .45, .62 if pose == 'taza' else 1.05), (6, 12, 20)); D and [diente(o, p, P(*q(x, .0318, -.0150)), .0048, .0062, 0, CR, False) for x in ((-.005,) if pose == 'taza' else (.004,))]
    rnd = random.Random(2)
    for i in range(o.n(3, 7, 9)): a = (i / o.n(2, 6, 8) - .5) * 2.1; v = Vector((math.sin(a) * .030, -.006, .034 + math.cos(a) * .006)); w = v + Vector((math.sin(a) * .014 + rnd.uniform(-.004, .004), rnd.uniform(-.006, .004), .020)); p.pon(bm_tubo([P(*q(*v)), P(*q(*w))], 1, o.n(3, 5), escala=[.0078, .0010]), MO, sin_filo=True)
    if pose == 'taza':
        L = brazo(o, p, MO, [P(.026, .008, .030), P(.050, .016, .016), P(.058, .030, .022)], [.0105, .0100, .0105], (4, 7, 14), (1, 3, 8)); mano_z(o, p, Matrix.Translation(L[-1]) @ g @ R('Z', 30) @ R('X', 70) @ T(0, .008, 0), .0180, ZO, 3, .40, .9, -1); taza(o, p, M @ T(.050, .050, .016) @ R('Y', 10), 1.05)
        L = brazo(o, p, MO, [P(-.026, .008, .028), P(-.046, .028, .010), P(-.040, .040, -.010)], [.0105, .0100, .0105], (4, 7, 14), (1, 3, 8)); mano_z(o, p, Matrix.Translation(L[-1]) @ g @ R('Z', 180) @ R('X', 100) @ T(0, .010, 0), .0180, ZO, 4, .32, .3, 1)
    else:
        for s in (-1, 1): L = brazo(o, p, MO, [P(s * .026, .008, .028), P(s * .050, .030, .018), P(s * .046, .044, -.012)], [.0105, .0100, .0105], (4, 7, 14), (1, 3, 8)); mano_z(o, p, Matrix.Translation(L[-1]) @ g @ R('Z', 180) @ R('X', 100) @ T(0, .010, 0), .0185, ZO, 4, .32, .25, s)
def brazo_z(o, p, M, pose, k=1):
    """brazo suelto que sale por la ventana"""
    P = lambda *q: M @ Vector(q); g = M.to_3x3().to_4x4()
    if pose == 'cuelga': L = brazo(o, p, MO, [P(0, -.010, .022), P(.002, .022, .022), P(.004, .034, -.006)], [.0130, .0125, .0140], (5, 8, 16), (1, 3, 8)); v = brazo(o, p, ZO, [P(.004, .034, -.004), P(.004, .034, -.034)], [.0095, .0085], (4, 7, 14), (1, 2, 3)); mano(o, p, Matrix.Translation(v[-1]) @ g @ R('Z', 180) @ R('X', 92) @ T(0, .011, 0), .0240, ZO, 4, .36, .25, 1, una=MO)
    else: L = brazo(o, p, MO, [P(0, -.010, .020), P(.004, .030, .022), P(.008, .040, .046)], [.0130, .0125, .0140], (5, 8, 16), (1, 3, 8)); v = brazo(o, p, ZO, [P(.008, .040, .044), P(.010, .036, .078)], [.0095, .0085], (4, 7, 14), (1, 2, 3)); mano(o, p, Matrix.Translation(v[-1]) @ g @ R('Y', 12) @ R('X', 84) @ T(0, .011, 0), .0250, ZO, 4, .46, .20, 1, una=MO)

def Trasnocho(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; o.MI, o.MF = 'M_TrasnochoInterior', 'M_TrasnochoFrente'
    def mapa(v):                                             # ladeado, abollado y con el techo vencido
        k = sm(.16, .30, v.z); v.x += .075 * max(0, v.z - .16) + k * .0045 * math.sin(v.y * 15 + v.z * 19); v.y += k * .004 * math.sin(v.x * 21 + v.z * 13); v.z += sm(.43, .50, v.z) * (.010 * math.sin(v.y * 9.5 + .9) - .10 * v.x * .6); return v
    o.mapa = mapa
    N = [(.060, .150, .430, -.470, .080, .060, 'M_Hierro'), (.078, .180, .470, -.490, .095, .075, PL), (.104, .1890, .486, -.499, .105, .080, PL), (.150, .1920, .496, -.502, .110, .080, PL), (.215, .1930, .496, -.503, .110, .080, PL), (.262, .1920, .482, -.502, .108, .080, PL), (.3100, .1900, .452, -.499, .104, .080, PL), (.345, .1885, .438, -.496, .100, .080, PL), (.400, .1860, .420, -.490, .096, .080, PL), (.450, .1820, .398, -.483, .092, .080, PL)]
    if not D: N = [N[i] for i in (0, 2, 4, 6, 7, 9)]
    bm = o.casco(N + o.techo(.450, .182, .398, -.483, .092, .080, .062, .070, .090, .060, PL, n=o.n(3, 8, 15), comba=.006), comba=.018); cuenta(o, 'casco'); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras; te = lambda x, y, d: Q.techo(x, y, d)
    o.cinturon(.4480, o.n(.0074, .0066), AL, .0022, 5)
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d); costado(s, f, o, C, -.440, .385, .0960, .3080, (YD, YT), .1195, 'M_Trasnocho', lambda y, z: ((y + .440) / .855, 1 - (540 - (z - .085) / .2255 * 540) / 1024), o.n((4, 2), (6, 2)), nu=o.n(0, 13, 16), nv=o.n(0, 7, 9), d=o.n(.0040, .0030))
        for y0 in (YD, YT): o.paso(AL if s * (y0 - .01) > 0 else MO, s, y0)
        # ventanas torcidas
        for i in range(5):
            y, zc, w, al = .246 - .142 * i, .3790 + (.004, -.003, .002, -.004, .003)[i], .112, .108; t = math.radians((4, -3, 5, -5, 3)[i] * s); c = [(a * math.cos(t) - b * math.sin(t), a * math.sin(t) + b * math.cos(t)) for a, b in contorno_redondo(w, al, .026, o.n(1, 4, 8))]
            o.parche(V, f, y, zc, w, al, 0, o.MI, o.uvl, cont=c, nu=o.n(0, 4, 6), nv=o.n(0, 3, 4), n0=(1, 1), d=.0016); o.marco(C, f, y, zc, w + .004, al + .004, 0, .0056, (MO, NO)[i % 2], .0012, n=o.n(0, 5, 7), cont=[(a * 1.03, b * 1.03) for a, b in c])
        y = .246 - .142 * 2; zc = .381                             # tablas clavadas
        for a, dz, L in ((11, .020, .150), (-8, -.026, .142)):
            c = f(y, zc + dz, .0090); C.pon(bm_caja(.0085, L, .030, .003 if D else 0, 1), 'M_Madera' if a > 0 else 'M_MaderaSeca', Matrix.Translation(c) @ R('X', a), uv=lambda co, n: (co.y * 2.2, co.z * 3)); D and tornillos(o, C, [c + Vector((s * .0042, u * (L / 2 - .012), u * (L / 2 - .012) * math.tan(math.radians(a)) + v)) for u in (-1, 1) for v in (-.006, .006)], (s, 0, 0), .0034)
        # orejas de espejo: uno bien puesto, el otro colgando
        if s > 0: o.espejo(s, .360, .402, .156, mat=MO, forma=(.048, .060, .022), dz=.020)
        else:
            P = suave([(-.140, .372, .420), (-.186, .404, .424), (-.212, .414, .400), (-.214, .414, .356)], o.n(1, 4, 7)); C.pon(bm_tubo(P, .0042, o.n(3, 5, 8)), MO); C.pon(extruye(contorno_redondo(.048, .060, .022, o.n(1, 4, 8)), .014, .005 if D else 0, 0, not D), MO, T(-.214, .414, .330) @ R('Y', -24) @ R('X', 90)); D and C.pon(bm_rect_redondo(.040, .052, .017, 4), 'M_Espejo', T(-.214, .414, .330) @ R('Y', -24) @ R('X', 90) @ T(0, 0, -.0074) @ R('Y', 180)); D and C.pon(bm_tubo([(-.232 + .022 * j / 6, .4065, .352 - .040 * j / 6 + (.003 if j % 2 else -.003)) for j in range(7)], .0011, 3), NO)
        for z, m_, r in ((.2350, 'M_FaroRojo', .0185), (.1800, 'M_FaroNaranja', .0145)): o.luz(h(s * .1520, z), normal(h, s * .1520, z), r, m_, MO)
        go = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in ((-.070, -.044), (0, -.048), (.064, -.036), (.072, .010), (.054, .040), (0, .046), (-.066, .044), (-.072, 0), (-.070, -.044))], o.n(1, 4, 7))][:-1]; dx = .012; gs = lambda x, z, d, s=s: Q.frente(s * x + dx, z, d)
        o.parche(V, gs, .0790, .3800 + s * .003, .146, .102, 0, o.MF, lambda x, z, s=s: o.uvf(s * x * 1.05, z + .010), cont=go, nu=o.n(0, 8, 12), nv=o.n(0, 5, 7), d=.0022, n0=(3, 2)); o.marco(C, gs, .0790, .3800 + s * .003, .146, .102, 0, .0054, MO, .0012, n=6, cont=[(a * 1.04, b * 1.05) for a, b in go])
        if D: (o.limpia(s, .052, .3320, .104, .374) if s > 0 else [C.pon(bm_tubo([g(-.040, .331, .005), g(-.072, .322, .011), g(-.088, .296, .011)], .0021, 5), 'M_Hierro'), C.pon(bm_tubo([g(-.070, .312, .013), g(-.106, .280, .010)], .0026, 5), 'M_Caucho')])
        hs = lambda x, z, d, s=s: Q.atras(s * x + .012, z, d); gt = contorno_redondo(.112, .084, .030, o.n(1, 4, 8)); o.parche(V, hs, .0700, .3810, .112, .084, 0, o.MI, lambda x, z: (.5 + x * .9, (z - Z0) / ZA), cont=gt, nu=o.n(0, 4, 5), nv=o.n(0, 3, 4), d=.0020, n0=(1, 1)); o.marco(C, hs, .0700, .3810, .112, .084, 0, .0048, NO, .0012, n=5, cont=[(a * 1.05, b * 1.07) for a, b in gt])
    cuenta(o, 'costados')
    # ---- la cara: ojos que alumbran, uno con parpado vencido y otro saltado en su resorte
    n = o.n(10, 22, 36)
    def globo(P, N_, r, ap=15, mira=(0, 0)):
        M = Matrix.Translation(Vector(P)) @ base_z(Vector(N_)); Fm = M @ R('X', -mira[1]) @ R('Y', mira[0]); C.pon(casquete(r, 0, 178, n, o.n(4, 9, 16)), OJ, M, sin_filo=True); F.pon(casquete(r * 1.020, 0, 47, n, o.n(2, 4, 7)), 'M_FaroTrasnocho', Fm, sin_filo=True, fantasma=True); F.pon(casquete(r * 1.045, 0, ap, n, o.n(1, 2, 4)), PU, Fm, sin_filo=True, fantasma=True); C.pon(bm_torno([(r * .745, r * .70), (r * .795, r * .685), (r * .80, r * .645)] if D else [(r * .74, r * .71), (r * .80, r * .64)], n), NO, Fm, sin_filo=True, fantasma=True); return M
    re = .0500; y0 = g(.1185, .177, 0).y; M = globo((.1185, y0 + .004, .1770), (.06, 1, .02), re, 17, (-4, -6)); C.pon(casquete(re * o.n(1.14, 1.085), 0, 90, n, o.n(3, 6, 10)), AL, M @ R('Y', 9) @ R('X', -84), sin_filo=True); C.pon(bm_tubo([M @ R('Y', 9) @ R('X', -84) @ Vector((re * o.n(1.12, 1.095) * math.cos(a), re * o.n(1.12, 1.095) * math.sin(a), 0)) for a in (PI2 * i / n for i in range(n))], .0038, o.n(3, 6), cerrado=True), PL, sin_filo=True)
    B = Vector((-.1185, g(-.1185, .177, 0).y, .1770)); Mh = Matrix.Translation(B) @ R('X', -90); C.pon(bm_torno([(.0510, -.006), (.0530, .004), (.0470, .0095), (.0400, .0060), (.0360, -.002), (0, -.004)] if D else [(.0520, -.004), (.0450, .0085), (.034, -.001), (0, -.002)], n), lambda q: AL if q.calc_center_median().xy.length > .038 else NO, Mh, sin_filo=True)
    O = Vector((-.1300, .5170, .1720)); P = [B.lerp(O, t) + Vector((0, 0, .010 * math.sin(math.pi * t))) for t in (i / 24 for i in range(25))]; vu = o.n(2.0, 4.0); K = o.n(9, 30, 90); rz = []
    for i in range(K): t = i / (K - 1); c = B.lerp(O - Vector((0, .030, -.006)), t) + Vector((0, 0, .008 * math.sin(math.pi * t))); rz.append(c + Vector((math.cos(vu * PI2 * t), 0, math.sin(vu * PI2 * t))) * (.0190 + .004 * t))
    C.pon(bm_tubo(rz, o.n(.0046, .0034), o.n(3, 6)), 'M_Cromo', sin_filo=True); M = globo(O, (-.16, 1, -.10), .0410, 13, (0, 0))
    for c, q in ((Vector((.1185, y0 + .010, .177)), re), (B + Vector((0, .006, 0)), .050)): # ojeras
        for j in range(o.n(1, 2)): C.pon(bm_tubo([g(c.x + (q + .006 + .008 * j) * math.cos(a), c.z - .002 + (q + .006 + .009 * j) * math.sin(a), .0030) for a in (math.radians(200 + 140 * i / o.n(4, 10, 18)) for i in range(o.n(5, 11, 19)))], 1, o.n(3, 6), escala=[(.0060 - .0018 * j) * math.sin(math.pi * (.08 + .84 * i / o.n(4, 10, 18))) for i in range(o.n(5, 11, 19))]), MO, sin_filo=True, fantasma=True)
    # nariz achatada y ceja despeinada
    bola(o, C, PL, (.006, g(0, .200, 0).y + .002, .2000), .0235, (1.15, .75, .88), n=(6, 14, 26)); [bola(o, C, NO, (.006 + s * .0110, g(0, .192, 0).y + .0165, .1915), .0058, (1.2, .6, .9), n=(4, 8, 14)) for s in (-1, 1)] if D else None
    # boca: hueco oscuro, dientes torcidos, quijada salida y lengua
    cb = [(-.158, .016), (-.150, -.036), (.150, -.040), (.158, .018), (.080, .012), (0, .018), (-.080, .012)]; o.parche(C, g, 0, .1130, .316, .07, 0, NO, None, cont=[(v.x, v.y) for v in suave([(a, b, 0) for a, b in cb[:1] + cb[1:] + cb[:1]], o.n(1, 2, 4))][:-1], nu=o.n(0, 14, 22), nv=2, n0=(5, 1), d=.0016 if D else .0035)
    lb = lambda x: .1310 + .0060 * math.cos(x * 40); C.pon(bm_tubo([g(x, lb(x), .0035) for x in (-.162 + .324 * i / o.n(6, 20, 34) for i in range(o.n(7, 21, 35)))], 1, o.n(4, 8, 12), escala=[.0098 * max(.3, math.sin(math.pi * (.04 + .92 * i / o.n(6, 20, 34))) ** .4) for i in range(o.n(7, 21, 35))]), AL, sin_filo=True)
    for x, w, a, k in ((-.128, .026, 4, 0), (-.094, .030, -5, 0), (-.034, .032, 3, 1), (.000, .030, -3, 0), (.066, .034, 5, 0), (.118, .024, -8, 0))[::o.n(2, 1)]: q = g(x, .122, .006); diente(o, C, (x, q.y, lb(x) - .002), w, .030 + .006 * math.sin(x * 70), a, 'M_MarcoDorado' if k else CR, False)
    jw = [(-.172, .440), (-.166, .474), (-.140, .502), (-.080, .516), (0, .520), (.080, .516), (.140, .502), (.166, .474), (.172, .440)]; P = suave([(x, y, .0690 + .022 * (abs(x) / .17) ** 3) for x, y in jw], o.n(1, 3, 6)); C.pon(capsula(P, [.0180] * len(P), o.n(5, 12, 20), o.n(1, 3, 5)), AL, T(0, 0, 0), sin_filo=True)
    for x, w, a, hh in ((-.140, .024, -8, .026), (-.070, .032, 6, .036), (-.034, .028, -4, .026), (.094, .032, -7, .036), (.136, .022, 10, .024))[o.n(1, 0)::o.n(2, 1)]: y = float(np.interp(abs(x), (0, .08, .14, .166), (.520, .516, .502, .474))); diente(o, C, (x, y - .004, .0800), w, hh, a, CR, True)
    L = suave([(.030, .490, .0960), (.033, .520, .0960), (.036, .541, .0830), (.037, .5450, .0580), (.036, .5400, .0400)], o.n(1, 4, 7)); m = len(L); bt = bm_tubo(L, 1, o.n(5, 10, 18), escala=[.0250 * (1 if i < m - 2 else .86 if i == m - 2 else .5) for i in range(m)])
    for v in bt.verts:                                     # aplana la lengua en el sentido de la curva
        k = min(range(m), key=lambda i: (L[i] - v.co).length); t = (L[min(k + 1, m - 1)] - L[max(k - 1, 0)]).normalized(); nn = t.cross(Vector((1, 0, 0))).normalized(); v.co -= nn * (v.co - L[k]).dot(nn) * .66
    C.pon(bt, LE, sin_filo=True); D and C.pon(bm_tubo([a + (L[min(i + 1, m - 1)] - L[max(i - 1, 0)]).normalized().cross(Vector((1, 0, 0))).normalized() * -.0090 for i, a in enumerate(L[2:-2], 2)], .0016, 4), MO, sin_filo=True, fantasma=True)
    remiendo(o, C, g, -.052, .2800, .080, .062, 9, 0); D and [C.pon(extruye(contorno_redondo(w, .0170, .0084, 4), .0030, .001, 0, False), c, Matrix.Translation(g(.082, .262, .0020 + e)) @ base_z(normal(g, .082, .262)) @ R('Z', 34), sin_filo=True) for w, c, e in ((.052, 'M_MnCara', 0), (.018, CR, .0008))]
    cuenta(o, 'cara')
    o.parachoque(-1, .092, .512, NO, tope=MO); o.bajos(.25, .82)
    za, zb, xa = .1330, .2990, .122; o.parche(C, h, 0, (za + zb) / 2, 2 * xa, zb - za, .020, 'M_Trasnocho', lambda x, z: ((450 - x / xa * 440) / 2048, 1 - (1012 - (z - za) / (zb - za) * 462) / 1024), nu=o.n(0, 9, 12), nv=o.n(0, 5, 6), n0=(2, 1), d=o.n(.004, .0014)); o.marco(C, h, 0, (za + zb) / 2, 2 * xa, zb - za, .020, .0042, AL, .0010)
    # ---- techo remendado
    remiendo(o, C, te, -.070, -.120, .104, .104, 12, 1); remiendo(o, C, te, .074, -.385, .088, .088, -16, 3); remiendo(o, C, te, -.078, .290, .078, .066, -10, 2)
    # ---- letrero torcido, colgado de una punta
    o.letrero(T(.004, .3620, .5060) @ R('Y', 9) @ R('X', 90 + 10) @ R('Y', 180), .140, .058, .060, MO, CR, r=.014)
    cuenta(o, 'techo')
    # ---- gorro de dormir
    zt = Q.techo(.01, .10).z; P = suave([(.012, .105, zt - .030), (.014, .104, zt + .022), (.018, .088, zt + .088), (.032, .018, zt + .158), (.072, -.092, zt + .176), (.130, -.196, zt + .124), (.176, -.262, zt + .030), (.196, -.290, zt - .058)], o.n(2, 5, 9)); m = len(P); rr = [float(np.interp(i / (m - 1) * 7, range(8), (.1280, .1270, .1080, .0860, .0620, .0420, .0280, .0180))) for i in range(m)]; nf = o.n(7, 9); nn = o.n(8, 22, 34); fr = lambda i: int((i + .01) / (m - 1) * nf)
    rayado(E, P, rr, nn, lambda i: (MO, CR)[fr(i) % 2])
    K = o.n(9, 20, 30); ban = []
    if D: ban = [esfera(.0250 + .0040 * math.sin(i * 2.7), 10, 7, T(.012 + .1300 * math.cos(PI2 * i / K), .106 + .1300 * math.sin(PI2 * i / K), Q.techo(.012 + .122 * math.cos(PI2 * i / K), .106 + .122 * math.sin(PI2 * i / K)).z + .012)) for i in range(K)]; E.pon(fundir(o, ban, (0, 900, 2600), .0065, 4), CR, sin_filo=True)
    else: E.pon(bm_tubo([(.012 + .130 * math.cos(PI2 * i / 10), .106 + .130 * math.sin(PI2 * i / 10), Q.techo(.012 + .122 * math.cos(PI2 * i / 10), .106 + .122 * math.sin(PI2 * i / 10)).z + .012) for i in range(10)], .0270, 4, cerrado=True), CR, sin_filo=True)
    b = esfera(.0400, o.n(8, 18, 30), o.n(6, 12, 20)); [setattr(v, 'co', v.co * (1 + .10 * nz.noise(v.co * 70))) for v in b.verts]; E.pon(b, NA, Matrix.Translation(P[-1] + Vector((.003, -.004, -.022))), sin_filo=True)
    cuenta(o, 'gorro')
    # ---- despertador, almohada
    za = Q.techo(-.050, -.320).z; E.pon(bm_caja(.150, .105, .046, .020 if D else .010, o.n(1, 3, 5), o.n(0, 2, 3)), 'M_CvBlanco', T(-.060, -.330, za + .020) @ R('Z', 10), sin_filo=True); D and [E.pon(bm_caja(.012, .1065, .0475, .0202, 3, 1), 'M_TrMorado', T(-.060, -.330, za + .020) @ R('Z', 10) @ T(x, 0, 0), sin_filo=True, fantasma=True) for x in ()]
    M = T(-.058, -.322, za + .084) @ R('Z', 20) @ R('X', 62); n = o.n(8, 24, 40); E.pon(bm_torno([(0, -.018), (.036, -.018), (.044, -.012), (.045, .010), (.041, .017), (.036, .014)] if D else [(0, -.018), (.045, -.010), (.043, .016)], n), 'M_CvRosa', M, sin_filo=True); E.pon(bm_torno([(.0385, .0130), (0, .0138)], n), CR, M)
    E.pon(bm_tubo([M @ Vector((0, 0, .0160)), M @ Vector((.018, .010, .0160))], .0026, 3 if not D else 5), NO); E.pon(bm_tubo([M @ Vector((0, 0, .0165)), M @ Vector((.020, -.018, .0165))], .0020, 3 if not D else 5), NA); D and [E.pon(bm_caja(.0026, .0070, .0016), NO, M @ R('Z', 30 * i) @ T(0, .0310, .0146), fantasma=True) for i in range(12)]
    for s in (-1, 1): Mb = M @ R('Z', -s * 33) @ T(0, .0500, 0); E.pon(casquete(.0185, 0, 92, o.n(6, 14, 22), o.n(1, 4, 6)), 'M_MarcoDorado', Mb @ R('X', -90), sin_filo=True); E.pon(bm_tubo([M @ R('Z', -s * 147) @ Vector((0, .042, 0)), M @ R('Z', -s * 147) @ Vector((0, .058, 0))], .0040, o.n(3, 7)), 'M_MarcoDorado')
    D and E.pon(bm_tubo([M @ Vector((.020 * math.cos(a), .058 + .020 * math.sin(a), 0)) for a in (math.pi * i / 10 for i in range(11))], .0028, 6), 'M_MarcoDorado')
    cuenta(o, 'despertador')
    # ---- manos y pasajeros
    for s in (-1, 1):
        for i, pose in ((1, ('dormido', 'taza')[s > 0]), (3, ('arriba', 'cuelga')[s > 0]), (4, ('cuelga', 'arriba')[s > 0])):
            if not D and i == 4 - (s > 0): continue
            y = .246 - .142 * i; x = abs(Q.lado(s, y, .345, 0).x); M = T(s * (x - (.016 if i == 1 else .004)), y, .3360) @ R('Z', -90 * s); (zombi(o, E, M @ R('Z', 14 * s) @ S(1.14), pose) if i == 1 else brazo_z(o, E, M, pose))
    cuenta(o, 'zombis')
    rin = ((MO, CR), (MO, CR), (NA, None), (MO, CR))
    return [o.rueda(n_, sg, y, rin=r, banda=b_, tapa=NO, radios=o.n(0, 6)) for (n_, sg, y), (r, b_) in zip((('Rueda_DI', -1, YD), ('Rueda_DD', 1, YD), ('Rueda_TI', -1, YT), ('Rueda_TD', 1, YT)), rin)]
BUSES['Trasnocho'] = Trasnocho
if __name__ == '__main__': principal()
