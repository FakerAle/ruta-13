# -*- coding: utf-8 -*-
"""Segunda entrega de la flota: Carnaval (de Barranquilla) y Espanto (el bus fantasma). Mismo uso que r13_buses.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_buses import *
import r13_flota as FL, r13_deco as DC
FL.INTERIOR.update(Carnaval=('#7A2ED8', '#F01E82', '#FFC81E', '#10BEBE', '#FFE9B0'), Espanto=('#1E4A5A', '#2A5A78', '#7CFFC8', '#22384E', '#BFEFD8'))
def base_z(N): return N.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
def flor_p(o, p, P, N, r, mat, cen, petalos=None, capas=None, giro=0):
    """flor de papel: petalos acanalados en una o dos capas y boton"""
    D = o.D; n = petalos or o.n(5, 7, 9); M = Matrix.Translation(Vector(P)) @ base_z(Vector(N)) @ R('Z', giro)
    for c in range(capas or o.n(1, 2, 2)):
        bm = bmesh.new(); rr = r * (1 - .34 * c); z0 = r * (.10 + .20 * c)
        for i in range(n):
            a = PI2 * (i + .5 * c) / n; h = math.pi / n * .98; A = ((-1, .74), (0, 1.0), (1, .74)) if not D else ((-1, .60), (-.72, .90), (-.30, .98), (0, .92), (.30, .98), (.72, .90), (1, .60)); v0 = bm.verts.new((0, 0, z0)); q = [bm.verts.new((rr * k * math.cos(a + h * d), rr * k * math.sin(a + h * d), z0 + rr * (.30 * k * k + (.07 if abs(d) < .1 and D else 0)))) for d, k in A]
            for x, y in zip(q, q[1:]): bm.faces.new((v0, x, y))
        p.pon(bm, mat if not c else (mat, cen)[0], M, uv=1, ao=lambda co, B=M.translation.copy(), rr=rr: .62 + .38 * min(1, (co - B).length / rr), sin_filo=True)
    p.pon(bm_torno([(r * .26, r * .10), (r * .22, r * .34), (0, r * .42)], o.n(5, 10, 18)), cen, M @ T(0, 0, r * .16 * (o.n(1, 2, 2) - 1)), sin_filo=True)
def cinta3(o, p, P, w, mat, lado=None, n=None):
    """cinta de tela: sigue P con ancho w, de canto variable"""
    P = suave(P, n or o.n(2, 8, 14)); bm = bmesh.new(); ant = None; m = len(P)
    for i, c in enumerate(P):
        t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); l = Vector(lado) if lado else t.cross(Vector((0, 0, 1))); g = .9 * math.sin(i / m * 5.5); l = (Matrix.Rotation(g, 3, t) @ l).normalized() * w / 2; k = 1 if i < m - 1 else .25; q = (bm.verts.new(c - l * k), bm.verts.new(c + l * k))
        if ant: bm.faces.new((*ant, *q[::-1]))
        ant = q
    p.pon(bm, mat, uv=2, ao=lambda co: 1, sin_filo=True)
def pluma(o, p, M, L, w, k, curva=.25):
    """pluma ancha con la pintura k (0..5) de Carnaval_C"""
    n = o.n(4, 10, 18); m = o.n(2, 2, 4); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []; x0 = (664 + 128 * k) / 2048
    for i in range(n + 1): t = i / n; h = w / 2 * max(.10, math.sin(math.pi * min(1, t ** 1.35 * .97 + .02)) ** .55 if t < .995 else .10) * (.35 + .65 * t); A.append([(bm.verts.new((h * (2 * j / m - 1), L * t, curva * L * t * t - .10 * h * abs(2 * j / m - 1))), (x0 + 120 / 2048 * (.5 + (j / m - .5) * .94), (8 + 352 * t) / 1024)) for j in range(m + 1)])
    for a, b in zip(A, A[1:]):
        for j in range(m):
            q = (a[j], a[j + 1], b[j + 1], b[j]); f = bm.faces.new([v[0] for v in q])
            for l, v in zip(f.loops, q): l[luv].uv = v[1]
    p.pon(bm, 'M_CarnavalPluma', M, uv=None, ao=lambda co: 1, sin_filo=True)
CA = lambda x0, y0, x1, y1: (lambda u, v: ((x0 + (x1 - x0) * u) / 2048, 1 - (y1 + (y0 - y1) * v) / 1024))
def costado(s, f, o, p, ya, yb, za, zb, ruedas, rr, mat, uv, n0, nu=14, nv=8, d=.0012):
    """panel pintado a todo lo largo, recortado alrededor de las ruedas"""
    cy, cz = (ya + yb) / 2, (za + zb) / 2; C = [(yb, zb), (ya, zb), (ya, za)]; k = o.n(6, 14, 22)
    for y0 in sorted(ruedas):
        e = math.asin((za - RR) / rr); A = [(y0 + rr * math.cos(math.pi - e - (math.pi - 2 * e) * i / k), RR + rr * math.sin(math.pi - e - (math.pi - 2 * e) * i / k)) for i in range(k + 1)]; C += A
    C += [(yb, za)]; o.parche(p, f, cy, cz, yb - ya, zb - za, 0, mat, uv, cont=[(y - cy, z - cz) for y, z in C], nu=nu, nv=nv, n0=n0, d=d)
def Carnaval(o):
    """fucsia y turquesa, costados pintados, cachos de torito con corona de flores, faros en flor, abanico de plumas y cintas"""
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; RO, NA, AM, VE, TU, MO, BL = ['M_Cv' + c for c in ('Rosa', 'Naranja', 'Amarillo', 'Verde', 'Turquesa', 'Morado', 'Blanco')]; o.MI, o.MF = 'M_CarnavalInterior', 'M_CarnavalFrente'; CC = (RO, AM, TU, NA, MO, VE)
    N = [(.064, .150, .440, -.470, .070, .060, 'M_Hierro'), (.082, .176, .474, -.486, .080, .070, TU), (.104, .1885, .490, -.498, .085, .070, TU), (.1245, .1915, .496, -.502, .085, .070, RO), (.200, .1935, .499, -.503, .085, .070, RO), (.262, .1930, .495, -.502, .085, .070, RO), (.300, .1915, .484, -.500, .085, .070, RO), (.3005, .1910, .483, -.499, .085, .070, AM), (.345, .1895, .464, -.496, .085, .070, AM), (.400, .1865, .436, -.490, .085, .070, AM), (.462, .1820, .402, -.483, .085, .070, TU)]
    if not D: N = [N[i] for i in (0, 2, 3, 4, 7, 10)]
    bm = o.casco(N + o.techo(.462, .182, .402, -.483, .085, .070, .062, .060, .080, .050, TU, n=o.n(2, 7, 14), comba=.006), comba=.016); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras; o.cinturon(.3002, o.n(.0062, .0054), AM, .0012, 5); o.cinturon(.4620, o.n(.0070, .0062), RO, .0030, 5)
    arco = lambda w, al, n: [(-w / 2, -al / 2), (w / 2, -al / 2)] + [(w / 2 * math.cos(a), al / 2 - w / 2 + w / 2 * math.sin(a)) for a in (math.pi * i / n for i in range(n + 1))]
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        costado(s, f, o, C, -.440, .415, .1290, .2955, (YD, YT), .1195, 'M_Carnaval', lambda y, z: ((y + .440) / .855, 1 - (380 - (z - .1290) / .1665 * 380) / 1024), (6, 2))
        for y0 in (YD, YT): o.paso(AM, s, y0)
        # zocalo de triangulos entre ruedas y colas
        for a, b in ((-.150, .175),) + (((-.440, -.398),) if D else ()): cara(C, [f(y, .1015, .0016 if D else .004) for y in (a + (b - a) * i / o.n(2, 8) for i in range(o.n(3, 9)))], [f(y, .1262, .0016 if D else .004) for y in (a + (b - a) * i / o.n(2, 8) for i in range(o.n(3, 9)))], lambda u, v, *, L=(b - a): ((.02 + u * L / .62), 1 - (496 - v * 100) / 1024), 'M_Carnaval', hacia=(s, 0, 0))
        # ventanas de arco con marco de dos colores y toldito de flores
        for i in range(6):
            y, zc, w, al = .262 - .118 * i, .3815, .094, .122; c = arco(w, al, o.n(4, 12, 20)); o.parche(V, f, y, zc, w, al, 0, o.MI, o.uvl, cont=c, nu=4, nv=4, n0=(1, 1), d=.0016); o.marco(C, f, y, zc, w, al, 0, .0044, CC[i % 6], .0010, n=6, cont=[(a * 1.05, b * 1.03) for a, b in c])
            if D: o.marco(C, f, y, zc, w, al, 0, .0022, BL, .0006, cont=[(a * 1.17, b * 1.11) for a, b in c])
        # banderines de papel bajo el alero
        nb = o.n(9, 22, 22)
        for i in range(nb):
            y0, y1 = .330 - .790 * i / nb, .330 - .790 * (i + 1) / nb; b = bmesh.new(); z = .4600; P = [f(min(y, .36), z, .0075) for y in (y0, y1)]; q = P[0].lerp(P[1], .5) + Vector((s * .004, 0, -.026)); b.faces.new([b.verts.new(v) for v in (P[0], P[1], q)]); E.pon(b, CC[(i * 2 + (i // 3)) % 6], uv=1, ao=1, sin_filo=True)
        # faros en flor
        M = Matrix.Translation(Vector((s * .1185, g(s * .1185, .177, 0).y - .001, .177))) @ R('X', -90) @ R('Z', 0); n = o.n(8, 11, 11); b = bmesh.new()
        for i in range(n):
            a = PI2 * i / n; hh = math.pi / n * 1.06; A = ((-1, .66), (0, 1), (1, .66)) if not D else ((-1, .60), (-.90, .78), (-.62, .93), (-.25, 1.0), (.25, 1.0), (.62, .93), (.90, .78), (1, .60)); q = [b.verts.new((.0760 * k * math.cos(a + hh * d), .0760 * k * math.sin(a + hh * d), .0075 + .012 * (1 - k))) for d, k in A]; c0 = [b.verts.new((.040 * math.cos(a + hh * d), .040 * math.sin(a + hh * d), .0120)) for d in (-1, 1)]; b.faces.new((c0[0], *q, c0[1]))
        C.pon(b, BL, M, uv=1, ao=lambda co, B=M.translation.copy(): .60 + .40 * min(1, max(0, ((co - B).length - .040) / .030)), sin_filo=True); o.faro(s, .1185, .177, mat=AM, gx=-4, y=.500); o.luz(Q.frente(s * .163, .2520), (normal(g, s * .163, .2520) + Vector((0, .3, 0))).normalized(), .0100, 'M_FaroNaranja', AM)
        for z, m_, r in ((.2300, 'M_FaroRojo', .0185), (.1750, 'M_FaroNaranja', .0145)): o.luz(h(s * .1480, z), normal(h, s * .1480, z), r, m_, AM)
        # parabrisas redondeado de dos hojas y lunetas
        go = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in ((-.070, -.046), (0, -.050), (.068, -.040), (.074, .010), (.056, .046), (0, .052), (-.066, .050), (-.072, 0), (-.070, -.046))], o.n(1, 4, 7))][:-1]; gs = lambda x, z, d, s=s: Q.frente(s * x, z, d)
        o.parche(V, gs, .0790, .3820, .146, .102, 0, o.MF, lambda x, z, s=s: o.uvf(s * x * 1.05, z + .010), cont=go, nu=12, nv=7, d=.0022, n0=(3, 2)); o.marco(C, gs, .0790, .3820, .146, .102, 0, .0050, 'M_Caucho', .0012, n=5, cont=[(a * 1.03, b * 1.04) for a, b in go]); D and o.marco(C, gs, .0790, .3820, .146, .102, 0, .0034, RO, .0006, cont=[(a * 1.12, b * 1.15) for a, b in go])
        if D: o.limpia(s, .040, .3305, .092, .374)
        hs = lambda x, z, d, s=s: Q.atras(s * x, z, d); gt = contorno_redondo(.112, .088, .030, o.n(1, 4, 8)); o.parche(V, hs, .0700, .3830, .112, .088, 0, o.MI, lambda x, z: (.5 + x * .9, (z - Z0) / ZA), cont=gt, nu=5, nv=4, d=.0020, n0=(1, 1)); o.marco(C, hs, .0700, .3830, .112, .088, 0, .0044, TU, .0012, n=5, cont=[(a * 1.05, b * 1.07) for a, b in gt])
        o.espejo(s, .372, .405, .150, mat=AM, forma=(.048, .060, .022), dz=.020)
    # ---- frente: banda de rombos, sonrisa dorada y flor grande
    X = [-.150 + .300 * i / o.n(6, 20, 36) for i in range(o.n(7, 21, 37))]; cara(C, [g(x, .2620, .0016 if D else .0050) for x in X], [g(x, .2940, .0016 if D else .0050) for x in X], lambda u, v: (u * .42, 1 - (632 - v * 112) / 1024), 'M_Carnaval', hacia=(0, 1, 0))
    for i in range(o.n(4, 7)):
        z = .118 + (.200 - .118) * i / (o.n(4, 7) - 1); w = .052 + .012 * math.sin(math.pi * i / (o.n(4, 7) - 1)); C.pon(bm_tubo([g(x, z - .006 * (1 - (x / w) ** 2), .0034) for x in (w * (2 * k / o.n(2, 6) - 1) for k in range(o.n(3, 7)))], o.n(.0056, .0046), o.n(3, 7)), AM)
    flor_p(o, C, g(0, .2480, .004), normal(g, 0, .2480), .050, RO if False else BL, AM, o.n(6, 9, 11)); D and flor_p(o, C, g(0, .2480, .012), normal(g, 0, .2480), .031, NA, AM, 7, 1, 20)
    for s in (-1, 1): flor_p(o, C, g(s * .062, .2440, .003), normal(g, s * .062, .2440), .028, TU, AM, o.n(5, 7, 9), 1); D and [DC.pon_hoja(C, Matrix.Translation(g(s * .040, .228, .003)) @ base_z(normal(g, s * .04, .228)) @ R('Z', a), .040, .020, 12, .5, 'M_HojaClara', filas=(0, .4, 1)) for a in (s * 120, s * 160)]
    o.parachoque(1, .094, .512, AM, tope=RO); o.parachoque(-1, .094, .512, AM, tope=RO)
    # ---- atras: mascara pintada entre rayos
    za, zb, xa = .1330, .2930, .118; cx = [-xa + 2 * xa * i / o.n(3, 14, 24) for i in range(o.n(4, 15, 25))]; o.parche(C, h, 0, (za + zb) / 2, 2 * xa, zb - za, .020, 'M_Carnaval', lambda x, z: ((320 - x / xa * 300 * .86) / 2048, 1 - (1016 - (z - za) / (zb - za) * 360) / 1024), nu=10, nv=6, n0=(3, 2), d=.0014); o.marco(C, h, 0, (za + zb) / 2, 2 * xa, zb - za, .020, .0040, AM, .0010)
    o.bajos(.25, .82)
    # ---- cachos de torito con aros, letrero y corona de flores
    for s in (-1, 1):
        P = suave([(s * .070, .345, .505), (s * .118, .352, .528), (s * .168, .360, .570), (s * .178, .362, .630), (s * .158, .364, .682)], o.n(2, 7, 12)); m = len(P); E.pon(bm_tubo(P, .0240, o.n(6, 14, 24), escala=[1 - .80 * (i / (m - 1)) ** 1.15 for i in range(m)]), BL, sin_filo=True); fin = P[-1]; q = bmesh.new(); bmesh.ops.create_icosphere(q, subdivisions=o.n(1, 2, 3), radius=.0110); E.pon(q, AM, T(*fin), sin_filo=True)
        for t, c in ((.20, RO), (.40, TU), (.58, NA), (.75, MO)) if D else ((.26, RO), (.58, TU)): i = int(t * (m - 1)); u = t * (m - 1) - i; a = P[i].lerp(P[i + 1], u); d = (P[i + 1] - P[i]).normalized(); r = .0240 * (1 - .80 * t ** 1.15); E.pon(bm_torno([(r * .9, -.0070), (r * 1.10, -.0055), (r * 1.08, .0055), (r * .86, .0070)] if D else [(r * .98, -.0065), (r * 1.10, 0), (r * .92, .0065)], o.n(6, 14, 24)), c, Matrix.Translation(a) @ base_z(d), sin_filo=True)
    o.letrero(T(0, .3740, .5240) @ R('X', 90 + 8) @ R('Y', 180), .150, .062, .090, MO, AM, r=.026); rnd = random.Random(5); nf = o.n(7, 11, 11)
    for i in range(nf): a = math.pi * (i / (nf - 1)); x, z = -.098 * math.cos(a), .524 + .054 * math.sin(a); flor_p(o, E, (x, .376 - .008 * (i % 2), z), (x * 4, 1, .25 + .35 * math.sin(a)), .0320 if i % 2 else .0260, CC[(i * 5) % 6] if i != nf // 2 else BL, AM if CC[(i * 5) % 6] != AM else RO, o.n(5, 7, 9), 1 if not D else 2, i * 20)
    # ---- abanico de plumas
    for capa, (n, L, w, ab, y, z, inc) in enumerate(((o.n(9, 11), .300, .074, 76, -.335, .515, 52), (o.n(7, 9), .205, .062, 70, -.318, .518, 40))):
        for i in range(n): a = -ab + 2 * ab * i / (n - 1); pluma(o, E, T(0, y - .004 * (i % 2), z) @ R('X', inc) @ R('Z', -a) @ T(0, .020, 0), L * (1 - .10 * abs(a) / ab), w, (i * (1 if capa else 5) + 1 + capa * 3) % 6, .16)
    M = T(0, -.318, .510) @ R('X', 46); E.pon(extruye([(.078 * math.cos(math.pi * i / o.n(6, 16, 28)), .078 * math.sin(math.pi * i / o.n(6, 16, 28))) for i in range(o.n(7, 17, 29))], .018, .004 if D else 0, 0, not D), MO, M); m = o.n(5, 7)
    for i in range(m): a = math.pi * (i + .5) / m; flor_p(o, E, M @ Vector((.064 * math.cos(a), .064 * math.sin(a), .012)), (M.to_3x3() @ Vector((0, 0, 1))), .0235, (AM, RO, TU, BL, NA)[i % 5], RO if i % 5 == 0 else AM, None, 1)
    flor_p(o, E, M @ Vector((0, .020, .014)), M.to_3x3() @ Vector((0, 0, 1)), .0360, BL, RO, o.n(6, 8, 10), None)
    # ---- cintas que vuelan atras
    for i, (x, c, z, L, f_) in enumerate(((-.150, RO, .500, .17, 0), (-.095, AM, .506, .20, 1.2), (-.040, TU, .508, .16, 2.3), (.035, NA, .508, .19, .6), (.090, VE, .506, .17, 1.8), (.145, MO, .500, .20, 2.9))): cinta3(o, E, [(x + .016 * math.sin(f_ + t * 4.4), -.400 - L * .78 * t, z - .150 * t ** 1.5 + .022 * math.sin(f_ + t * 6)) for t in (0, .2, .4, .6, .8, 1)], .020, c, (1, 0, 0))
    # ---- templete de bombillos con tambores
    Pq = [(-.135, .235), (.135, .235), (.135, -.205), (-.135, -.205)]; zp = .655
    for i, (x, y) in enumerate(Pq): z = Q.techo(x, y).z; E.pon(bm_tubo([(x, y, z - .004), (x, y, zp)], .0060, o.n(4, 8)), BL); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=o.n(1, 2, 3), radius=.0115); E.pon(b, (RO, AM, TU, NA)[i], T(x, y, zp + .004), sin_filo=True); D and E.pon(bm_tubo([(x + .0064 * math.cos(k * .9), y + .0064 * math.sin(k * .9), z + (zp - z) * k / 30) for k in range(31)], .0020, 4), (RO, TU)[i % 2])
    for (a, b, cm) in ((0, 1, .030), (1, 2, .040), (2, 3, .030), (3, 0, .040)) + (((0, 2, .022), (1, 3, .022)) if D else ()):
        A, B = Vector((*Pq[a], zp)), Vector((*Pq[b], zp)); n = o.n(3, 7) if cm > .025 else o.n(2, 8); kc = o.n(3, 14); E.pon(bm_tubo([A.lerp(B, t) - Vector((0, 0, cm * 4 * t * (1 - t))) for t in (i / kc for i in range(kc + 1))], .0018 * o.n(1.5, 1), 3), 'M_Caucho')
        for i in range(n): t = (i + .5) / n; bombillo(o, F, A.lerp(B, t) - Vector((0, 0, cm * 4 * t * (1 - t) + .008)), o.n(.0090, .0078), (('M_Bombillo', 'M_FaroNaranja', 'M_FaroVerde' if 'M_FaroVerde' in MATERIALES else 'M_Bombillo'))[i % 2 if True else 0])
    def tambora(M, r, al, c, c2):
        n = o.n(7, 24, 44); E.pon(bm_torno([(r * .94, 0), (r * 1.06, al * .5), (r * .96, al)], n), c, M, uv=2); E.pon(bm_torno([(r * .98, al), (r * .90, al + .004), (0, al + .004)], n), BL, M); [E.pon(bm_torno([(r * .95, z - .006), (r * 1.07, z - .005), (r * 1.07, z + .005), (r * .95, z + .006)] if D else [(r * .97, z - .005), (r * 1.08, z), (r * .97, z + .005)], n), c2, M) for z in (.006, al - .006)]
        k = o.n(4, 10); E.pon(bm_tubo([(r * 1.075 * math.cos(PI2 * i / (2 * k)), r * 1.075 * math.sin(PI2 * i / (2 * k)), .012 if i % 2 else al - .012) for i in range(2 * k)], .0026, 3, cerrado=True), BL, M)
    zt = Q.techo(0, 0).z - .003; tambora(T(-.052, .110, zt), .056, .082, RO, AM); tambora(T(.062, .070, zt), .044, .104, TU, NA); tambora(T(-.058, -.045, zt + .044) @ R('Z', 20) @ R('Y', 90) @ T(0, 0, -.050), .045, .100, NA, MO)
    for s, x, c in ((1, .030, VE), (-1, .085, AM)):                              # maracas
        M = T(x, -.080, zt + .020) @ R('Z', 24 * s) @ R('X', 78); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=o.n(6, 16, 28), v_segments=o.n(4, 10, 18), radius=.0250); E.pon(b, c, M @ T(0, 0, .030) @ S(1, 1, 1.15), sin_filo=True); E.pon(bm_tubo([M @ Vector((0, 0, z)) for z in (.008, -.030, -.060)], .0062, o.n(4, 8)), 'M_Madera', uv=3); D and E.pon(bm_torno([(.0252, .026), (.0262, .030), (.0252, .034)], 16), RO, M)
    for i, (x, y, r, c) in enumerate(((.020, .175, .030, MO), (.118, .160, .026, AM), (-.118, .030, .027, VE), (.112, -.020, .028, RO), (-.005, -.125, .030, TU), (-.105, -.135, .026, AM), (.095, -.160, .027, NA))[:o.n(2, 7)]): P = Q.techo(x, y, .004); flor_p(o, E, P, (x * 2, .1, 1), r, c, BL if c == AM else AM, None, None, i * 31)
    return o.ruedas(rin=AM, banda=BL, tapa=RO, radios=o.n(0, 6))
BUSES['Carnaval'] = Carnaval

def banco(o, p, s, y0, sem, mat='M_Bruma'):
    """banco de neblina fundido en una sola nube: abraza la rueda por abajo y se enrosca hacia atras"""
    rnd = random.Random(sem); bm = bmesh.new()
    def bola(x, y, z, r, e=(1, 1, 1)): b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=r); b.transform(T(x, y, z) @ S(*e)); me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    for k in range(9): t = k / 8; y = y0 + .105 - .270 * t; r = .020 + .016 * math.sin(math.pi * min(1, t * 1.15)) + rnd.uniform(-.003, .004); bola(s * (.178 + .010 * math.sin(k * 2.1 + sem)), y, r * .42, r, (.80, 1.25, .80))
    for k in range(5): t = k / 4; bola(s * (.150 + .02 * (k % 2)), y0 + .07 - .22 * t, .012, .024, (1.1, 1.3, .6))
    for (a, b, rr, gi, w) in ((-.085, .038, .026, 1.55, .0125), (.030, .052, .017, 1.45, .0090)):          # dos rizos
        for k in range(26): t = k / 25; g = -math.pi / 2 - t * math.pi * gi; q = rr * (1 - .62 * t); bola(s * .184, y0 + a + q * math.cos(g) - .02, b + q * math.sin(g) * 1.0, w * (1 - .55 * t))
    me = bpy.data.meshes.new('nube'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('nube', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0042; m = ob.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 5; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); n = sum(len(f.vertices) - 2 for f in ob.evaluated_get(dg).data.polygons); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = o.n(104, 900, 3200) / n
    bpy.context.view_layer.update(); r = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); bm = bmesh.new(); bm.from_mesh(r); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -.004], context='FACES'); p.pon(bm, mat, uv=2, ao=lambda q: .66 + .34 * min(1, max(0, q.z / .045)), sin_filo=True, fantasma=True)
def Espanto(o):
    """trompa larga, cola caida y guardabarros de gota; flores de luna que alumbran, cresteria de hierro, faroles verdes y neblina en las ruedas"""
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; NG, NO, PL, LU, BR = 'M_EspantoNegro', 'M_EspantoNoche', 'M_EspantoPlata', 'M_EspantoLuz', 'M_Bruma'; o.MI, o.MF = 'M_EspantoInterior', 'M_EspantoFrente'
    capo = loft_y(o, [(.504, .026, .120, .262, .66), (.496, .044, .112, .284, .60), (.470, .066, .110, .302, .54), (.400, .090, .11, .317, .48), (.290, .116, .11, .325, .46), (.170, .142, .11, .330, .44)], NG); G = []
    gota = lambda k: (lambda g: .126 + (.026 * math.cos(math.radians(g)) ** 2 if g < 90 else k * sm(88, 188, g) ** 1.5))
    for s in (-1, 1):
        G.append(guardabarro(o, s, YD, RR, gota(.150), .070, .193, -10, 188, NO)); G.append(guardabarro(o, s, YT, RR, gota(.112), .100, .195, 6, 188, NO))
        C.pon(bm_torno([(.0455, .062), (.0480, .046), (.0485, .020), (.0455, -.015), (.036, -.055), (.018, -.085), (0, -.090)] if D else [(.0465, .062), (.0485, .02), (.030, -.06), (0, -.09)], o.n(10, 28, 48)), NG, T(s * .1185, .432, .177) @ R('X', -90))
    o.Q = Forma(capo, *G); QF = o.Q
    for s in (-1, 1):
        o.faro(s, .1185, .177, mat=PL, gx=-4, luz='M_FaroEspanto', y=.492); o.luz(Vector((s * .152, .4250, .2090)), Vector((s * .25, .75, .60)).normalized(), .0085, LU, PL)
        if D: C.pon(bm_tubo([Vector((s * .1185, .350 + .02 * i, .2215 + .006 * math.sin(i * .6))) for i in range(6)], .0030, 6), PL)
        # filete que alumbra sobre cada gota
        for y0, k, g0, g1 in ((YD, .150, 6, 176), (YT, .112, 20, 176)): rf = gota(k); C.pon(bm_tubo([(s * .1905, y0 + (rf(q) - .006) * math.cos(math.radians(q)), RR + (rf(q) - .006) * math.sin(math.radians(q))) for q in (g0 + (g1 - g0) * i / o.n(7, 24, 40) for i in range(o.n(8, 25, 41)))], o.n(.0046, .0034), o.n(3, 6)), LU)
    # ---- parrilla de quilla: barras altas de plata con luz detras
    nb = o.n(3, 5)
    for s in (-1, 1):
        for i in range(nb):
            t = (i + .5) / nb; y = .498 - .064 * t; z1 = .262 + .036 * t ** .6; P = [QF.lado(s, y, z, .0030) for z in (.128 + (z1 - .128) * k / o.n(2, 6) for k in range(o.n(3, 7)))]; C.pon(bm_tubo(P, o.n(.0046, .0036), o.n(3, 6)), PL)
        if D: o.parche(C, lambda y, z, d, s=s: QF.lado(s, y, z, d), .462, .200, .064, .126, .010, LU, None, nu=5, nv=5, d=.0008)
        for i in range(o.n(0, 5)): y = .200 + .030 * i; C.pon(bm_tubo([QF.lado(s, y, z, .0014) for z in (.246, .262, .278)], .0030, 5), LU if i % 2 else PL)
    C.pon(bm_tubo([(0, y, z) for y, z in ((.508, .118), (.511, .200), (.505, .266), (.484, .296), (.440, .313), (.340, .3235), (.200, .3310))], o.n(.0062, .0052), o.n(4, 8)), PL)
    # polilla de plata y luz en la punta del capo
    Mp = T(0, .470, .306) @ R('X', 62); al = lambda k: [(v.x * k, v.y * k) for v in suave([(a, b, 0) for a, b in ((.003, -.004), (.030, .026), (.062, .032), (.054, .004), (.030, -.010), (.040, -.034), (.022, -.044), (.004, -.020), (.003, -.004))], o.n(1, 4, 7))][:-1]
    for s in (-1, 1): q = extruye(al(.92), .005, .0012 if D else 0, 0, not D); C.pon(q, PL, Mp @ S(s, 1, 1) @ R('Y', -24), invertir=s < 0); D and C.pon(extruye(al(.60), .003, 0, 0, True), LU, Mp @ S(s, 1, 1) @ R('Y', -24) @ T(.008, .001, .0030), invertir=s < 0)
    C.pon(bm_tubo([Mp @ Vector((0, y, .002)) for y in (.016, 0, -.026)], .0050, o.n(4, 8), escala=[.6, 1, .4]), PL)
    # ---- cabina y cola caida
    N = [(.095, .150, .176, -.440, .030, .100, 'M_Hierro'), (.112, .170, .192, -.478, .032, .130, NG), (.200, .1780, .200, -.492, .034, .140, NG), (.2900, .1800, .204, -.482, .036, .140, NG), (.3145, .1795, .203, -.472, .040, .140, NG), (.360, .1770, .196, -.444, .050, .140, NG), (.410, .1720, .180, -.402, .060, .135, NG), (.455, .1640, .156, -.352, .070, .130, NG), (.480, .1560, .136, -.318, .075, .125, NG)]
    if not D: N = [N[i] for i in (0, 2, 3, 6, 8)]
    cab = o.casco(N + o.techo(.480, .156, .136, -.318, .075, .125, .046, .090, .090, .130, NG, n=o.n(2, 7, 14), comba=.005), ruedas=None, comba=.014); Q = o.Q = Forma(cab); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras; o.cinturon(.3010, o.n(.0046, .0036), LU, .0012, 5); o.cinturon(.4680, o.n(.0050, .0040), PL, .0020, 5)
    oj = lambda w, a, n: [(-w / 2, -a / 2), (w / 2, -a / 2), (w / 2, a * .08)] + [(w / 2 - w * (1 - math.cos(t)) * .5 / (1 - math.cos(1.15)), a * .08 + a * .42 * math.sin(t) / math.sin(1.15)) for t in (1.15 * i / n for i in range(1, n + 1))] + [(-(w / 2 - w * (1 - math.cos(t)) * .5 / (1 - math.cos(1.15))), a * .08 + a * .42 * math.sin(t) / math.sin(1.15)) for t in (1.15 * i / n for i in range(n - 1, 0, -1))] + [(-w / 2, a * .08)]
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d); ya, yb = -.420, .165
        o.parche(C, f, (ya + yb) / 2, .2200, yb - ya, .146, .004, 'M_EspantoPanel', lambda y, z: ((y - ya) / (yb - ya), .04 + .92 * (z - .147) / .146), nu=12, nv=5, n0=(4, 1), d=.0012 if D else .0040)
        for i in range(5):                                                       # ventanas de ojiva
            y, zc, w, a = .098 - .0900 * i, .3830, .0640, .1240; c = oj(w, a, o.n(2, 7, 12)); o.parche(V, f, y, zc, w, a, 0, o.MI, o.uvl, cont=c, nu=3, nv=4, n0=(1, 1), d=.0016); o.marco(C, f, y, zc, w, a, 0, .0036, PL, .0010, n=6, cont=[(x_ * 1.07, z_ * 1.04) for x_, z_ in c]); D and C.pon(bm_tubo([f(y, z, .0026) for z in (zc - a / 2 + .003, zc, zc + a * .40)], .0016, 4), PL)
            if D and i < 4: C.pon(bm_tubo([f(y - .045, z, .0016) for z in (.322, .350, .384, .420)], .0022, 5), LU)
        o.parche(V, g, s * .0660, .3930, .116, .102, 0, o.MF, lambda x, z: o.uvf(x * 1.12, z - .004), cont=contorno_redondo(.116, .102, .024, o.n(1, 4, 8)), nu=6, nv=4, d=.0018, n0=(2, 1)); o.marco(C, g, s * .0660, .3930, .121, .107, .026, .0044, PL, .0010, seg=4, n=5); D and o.limpia(s, .026, .345, .076, .386)
        hs = lambda x, z, d, s=s: Q.atras(s * x, z, d); c = oj(.070, .104, o.n(2, 7, 12)); o.parche(V, hs, .0520, .3900, .070, .104, 0, o.MI, lambda x, z: (.5 + x * .9, (z - Z0) / ZA), cont=c, nu=4, nv=5, d=.0020, n0=(1, 1)); o.marco(C, hs, .0520, .3900, .070, .104, 0, .0036, PL, .0012, n=5, cont=[(a * 1.07, b * 1.05) for a, b in c])
        o.espejo(s, .172, .425, .146, mat=PL, forma=(.044, .070, .020)); o.luz(Q.atras(s * .118, .215), normal(h, s * .118, .215), .0185, 'M_FaroRojo', PL); o.luz(Q.atras(s * .124, .168), normal(h, s * .124, .168), .0130, LU, PL)
        C.pon(bm_caja(.034, .300, .012, .004 if D else 0, 2), 'M_Hierro', T(s * .172, .010, .078)); C.pon(bm_tubo([(s * .190, .150, .081), (s * .190, -.135, .081)], o.n(.0046, .0034), o.n(3, 6)), LU)
        # neblina que se arrastra desde cada rueda
        for y0, sem in ((YD, 1), (YT, 4)): banco(o, E, s, y0, sem)
    h0 = Q.atras(0, .245, .002); D and o.parche(C, h, 0, .240, .150, .100, .016, 'M_EspantoPanel', lambda x, z: (.5 - x * .95, .10 + .80 * (z - .190) / .100), nu=8, nv=4, d=.0012)
    o.parachoque(1, .092, .514, PL, tope=LU if D else PL); o.parachoque(-1, .092, .508, PL, tope=PL); o.bajos(.24, .80, .070)
    # ---- letrero verde con penacho de hierro
    o.letrero(T(0, .1600, .5030) @ R('X', 90 + 8) @ R('Y', 180), .150, .060, .070, NG, PL, mat='M_LetreroEspanto', r=.014); z0 = .532
    for x, a, c in ((0, .060, LU), (-.030, .040, PL), (.030, .040, PL), (-.058, .026, PL), (.058, .026, PL)): M = T(x, .150, z0); E.pon(bm_torno([(.0040, 0), (.0034, a * .5), (.0078, a * .58), (.0034, a * .68), (.0060, a * .78), (0, a)] if D else [(.0046, 0), (.0070, a * .6), (0, a)], o.n(4, 8)), c, M, sin_filo=True)
    # ---- cresteria de lanzas alrededor del techo
    ry0, ry1, rx = -.262, .118, .124; o.parrilla(ry0, ry1, rx, (.540, .572), mat=PL, tabla='M_MaderaSeca', parales=6, r=.0040, rc=.028, n=6); nl = o.n(5, 11)
    for s in (-1, 1):
        for i in range(nl):
            y = ry0 + .026 + (ry1 - ry0 - .052) * i / (nl - 1); a = .042 if i % 2 == 0 else .030; E.pon(bm_torno([(.0030, -.030), (.0030, a * .36), (.0072, a * .52), (.0044, a * .74), (0, a)] if D else [(.0040, 0), (.0070, a * .5), (0, a)], o.n(4, 8)), PL, T(s * (rx + .001), y, .572), sin_filo=True)
            if D and i < nl - 1: ym = y + (ry1 - ry0 - .052) / (nl - 1) / 2; E.pon(bm_tubo([(s * rx, ym + .013 * math.cos(q), .556 + .013 * math.sin(q)) for q in (PI2 * k / 10 for k in range(10))], .0020, 4, cerrado=True), PL)
    # ---- cuatro faroles de llama verde en las esquinas
    for s in (-1, 1):
        for y, yy in ((ry1 + .012, 1), (ry0 - .010, -1)):
            x = s * (rx + .004); zt = .640; E.pon(bm_tubo(suave([(x, y, .535), (x, y, .610), (x + s * .004, y + yy * .004, zt), (x + s * .022, y + yy * .010, zt + .010), (x + s * .036, y + yy * .014, zt - .006)], o.n(1, 3, 6)), o.n(.0046, .0038), o.n(3, 6)), PL); M = T(x + s * .036, y + yy * .014, zt - .062); n = o.n(5, 6, 6)
            E.pon(bm_torno([(0, -.006), (.0130, -.004), (.0150, .002), (.0130, .006)] if D else [(.0140, -.004), (.0130, .006)], n), PL, M); F.pon(bm_torno([(.0120, .006), (.0165, .024), (.0145, .036)] if D else [(.0130, .006), (.0155, .036)], n), LU, M); E.pon(bm_torno([(.0145, .036), (.0200, .038), (.0110, .050), (.0040, .056), (0, .058)] if D else [(.0195, .037), (0, .058)], n), PL, M); D and [E.pon(bm_tubo([M @ Vector((r * math.cos(a), r * math.sin(a), z)) for r, z in ((.0124, .006), (.0170, .024), (.0150, .036))], .0013, 3), PL) for a in (PI2 * k / 6 for k in range(6))]
    # ---- carga: jaula con una luz viva, vitrola, baules y bejuco de flores de luna
    z = .546; o.maleta(T(-.050, -.030, z + .034) @ R('Z', 4), .120, .090, .066, 'M_EspantoBaul', 'M_Cuero'); o.maleta(T(-.056, -.026, z + .084) @ R('Z', -10), .092, .070, .034, 'M_Cuero', 'M_EspantoBaul')
    M = T(.062, .046, z); E.pon(bm_cilindro(.044, .044, .008, o.n(8, 20, 36)), PL, M @ T(0, 0, .004)); n = o.n(6, 12); per = [(.041, .006), (.043, .050), (.037, .078), (.022, .097), (.003, .104)]
    for i in range(n): a = PI2 * i / n; E.pon(bm_tubo([M @ Vector((r * math.cos(a), r * math.sin(a), zz)) for r, zz in (per if D else (per[0], per[1], per[3], per[4]))], o.n(.0024, .0016), o.n(3, 4)), PL)
    D and [E.pon(bm_tubo([M @ Vector((r * math.cos(q), r * math.sin(q), zz)) for q in (PI2 * k / 24 for k in range(24))], .0018, 4, cerrado=True), PL) for r, zz in ((.0430, .050), (.0400, .068))]; E.pon(bm_tubo([M @ Vector((.008 * math.cos(q), 0, .112 + .008 * math.sin(q))) for q in (PI2 * k / o.n(6, 12) for k in range(o.n(6, 12)))], .0020, 3, cerrado=True), PL); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=o.n(1, 3, 4), radius=.0200); F.pon(b, LU, M @ T(0, 0, .046), sin_filo=True); F.pon(bm_tubo(suave([M @ Vector(v) for v in ((.006, 0, .058), (.014, .004, .070), (.004, .002, .080), (.010, 0, .090))], o.n(1, 4)), .0060, o.n(4, 8), escala=None if False else [1 - .85 * i / (3 * o.n(1, 4)) for i in range(3 * o.n(1, 4) + 1)]), LU, sin_filo=True)
    M = T(.050, -.095, z) @ R('Z', 28); E.pon(bm_caja(.078, .078, .036, .006 if D else 0, o.n(1, 2)), 'M_EspantoBaul', M @ T(0, 0, .018), uv=3); E.pon(bm_cilindro(.033, .033, .005, o.n(8, 20, 36)), 'M_Caucho', M @ T(0, 0, .0385)); E.pon(bm_tubo(suave([M @ Vector(v) for v in ((0, .034, .036), (0, .046, .060), (0, .030, .086), (0, .004, .096))], o.n(1, 4, 7)), .0056, o.n(4, 8)), PL); E.pon(bm_torno([(.0060, 0), (.0100, .018), (.0200, .038), (.0420, .056), (.0430, .057), (.0190, .040), (.0040, .016)] if D else [(.0060, 0), (.0160, .034), (.0430, .057), (.0100, .030)], o.n(8, 22, 40)), lambda q: LU if q.normal.dot(q.calc_center_median() * Vector((1, 1, 0))) < 0 and D else PL, M @ T(0, .008, .096) @ R('X', 58))
    rnd = random.Random(4)
    for s, P, nf in ((-1, [(-.060, -.205, .585), (-.135, -.232, .560), (-.160, -.250, .480), (-.172, -.300, .400), (-.166, -.350, .320)], o.n(5, 9)), (1, [(.020, -.190, .585), (.110, -.232, .572), (.156, -.258, .490), (.170, -.300, .420)], o.n(4, 7)), (0, [(-.060, -.205, .585), (-.010, -.232, .592), (.050, -.210, .586)], o.n(2, 4))):
        P = suave(P, o.n(2, 6, 10)); E.pon(bm_tubo(P, .0044, o.n(3, 6)), 'M_HojaLuna')
        for i in range(nf): t = (i + .5) / nf * (len(P) - 1); k = int(t); c = P[k].lerp(P[k + 1], t - k); d = Vector((c.x * 1.2, -.25, .5 if c.z > .5 else .15)).normalized(); flor_p(o, E, c + d * .010, d, rnd.uniform(.022, .031), 'M_FlorLuna', LU, 5, 1, rnd.uniform(0, 70))
        for i in range(nf * o.n(0, 2)): t = rnd.uniform(0, len(P) - 1.01); k = int(t); DC.pon_hoja(E, Matrix.Translation(P[k].lerp(P[k + 1], t - k)) @ R('Z', rnd.uniform(0, 360)), .042, .026, rnd.uniform(0, 40), .5, 'M_HojaLuna', filas=(0, .5, 1))
    return o.ruedas(rin=NO, tapa=PL, radios=o.n(0, 6))
BUSES['Espanto'] = Espanto
if __name__ == '__main__': principal()
