# -*- coding: utf-8 -*-
"""Centella, el bus de rayo: metal azul noche, nubes de tormenta por los costados, bobinas de cobre y una nubecita grunona que manda los rayos."""
from r13_flota3 import *
from r13_b4_candela import px, piel
CE, LU, RA, NO_, AC, CO, VI, ES = 'M_Centella', 'M_CeLuz', 'M_CeRayo', 'M_CeNoche', 'M_CeAcero', 'M_CeCobre', 'M_CeVioleta', 'M_CeEsfera'
RAYO = [(.10, 1.0), (-.42, .42), (-.10, .42), (-.30, 0), (-.26, -.02), (.40, .58), (.06, .58), (.38, 1.0)]
def rayo_c(o, p, M, w, h, g=.012, mat=RA):
    """rayo macizo: la punta abajo en el origen, la cabeza hacia +Y"""
    q = [(a * w, b * h) for a, b in RAYO]; p.pon(macizo(q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1], g, .0032 if o.D else 0, 0, o.D < 2), mat, M, uv=lambda co, n: (co.y * 3 + co.z * 2, co.x * 5), ao=1)
def nube(o, p, M, bolas, tri, z0, z1, vox=.0056, it=6):
    b = fundir(o, [esfera(r, 24, 16, M @ T(x, y, z) @ S(*(e if len(q) else (1, 1, 1)))) for x, y, z, r, *q in bolas for e in (q[0] if q else (1, 1, 1),)], tri, vox, it); p.pon(b, LU if False else CE, uv=lambda co, n: px(250, 858 + 154 * (1 - min(1, max(0, (co.z - z0) / (z1 - z0))))), sin_filo=True)
def bobina(o, x, y, h, k=1):
    """bobina de Tesla: base, alambre de cobre, plato y esfera; devuelve el centro de la esfera"""
    E, D = o.E, o.D; z0 = o.Q.techo(x, y).z - .004; M = T(x, y, z0) @ S(k, k, 1); n = o.n(9, 22, 40)
    E.pon(bm_torno([(.046, 0), (.047, .010), (.036, .016), (.030, .026)] if D else [(.046, 0), (.030, .024)], n), AC, M); E.pon(bm_torno([(.0205, .020), (.0205, h - .020)] if D else [(.0265, .020), (.0245, h - .020)], n), CO if not D else NO_, M)
    if D: v = 7; E.pon(bm_tubo([M @ Vector((.0245 * math.cos(PI2 * v * t), .0245 * math.sin(PI2 * v * t), .032 + (h - .062) * t)) for t in (i / (v * o.n(0, 12, 24)) for i in range(v * o.n(0, 12, 24) + 1))], .0056, o.n(3, 5, 8)), CO, sin_filo=True)
    E.pon(bm_torno([(.018, h - .026), (.040, h - .014), (.046, h - .004), (.040, h + .006), (.016, h + .012)] if D else [(.018, h - .024), (.046, h - .004), (.016, h + .012)], n), AC, M); c = Vector((x, y, z0 + h + .036)); E.pon(esfera(.0310 * k, o.n(9, 20, 34), o.n(6, 13, 22)), ES, T(*c), sin_filo=True); o.D == 1 and print('R13 sitio bobina', tuple(round(q, 4) for q in c)); return c
def Centella(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D
    # casco aerodinamico: nariz baja y cola en punta, con filo a media altura
    N = [(.064, .150, .440, -.470, .060, .050, 'M_Hierro'), (.080, .176, .478, -.486, .070, .055, NO_), (.1050, .1890, .496, -.500, .075, .060, NO_), (.1052, .1895, .4965, -.5005, .075, .060, CE), (.150, .1930, .503, -.504, .078, .060, CE), (.225, .1955, .505, -.506, .080, .060, CE), (.270, .1945, .498, -.505, .080, .060, CE), (.315, .1915, .478, -.502, .080, .060, CE), (.375, .1870, .444, -.496, .080, .060, CE), (.420, .1830, .416, -.489, .080, .060, CE), (.455, .1795, .392, -.480, .080, .060, NO_)]
    if not D: N = [N[i] for i in (0, 3, 5, 7, 10)]
    bm = o.casco(N + o.techo(.455, .1795, .392, -.480, .080, .060, .062, .060, .110, .056, NO_, n=o.n(2, 7, 14), comba=.006), comba=.024); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras; piel(C, CE, .455, .094, 600, .1935, .503, -.506)
    o.cinturon(.4560, o.n(.0074, .0064), AC, .0026, 6)
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        # ventanas inclinadas hacia adelante
        for i in range(6):
            y, zc, w, al = .238 - .116 * i, .3760, .090, .104; inc = lambda a, b: (a + b * .22, b); c = [inc(a, b) for a, b in contorno_redondo(w, al, .022, o.n(2, 4, 8))]
            o.parche(V, f, y, zc, w, al, 0, LU, lambda a, z, y=y, zc=zc, i=i, s=s: px(230 * i + 115 + s * (a - y - (z - zc) * .22) / .104 * 214, 612 + 112 - (z - zc) / .104 * 214), cont=c, nu=3, nv=3, n0=(1, 1), d=.0016); o.marco(C, f, y, zc, w, al, 0, .0046, AC, .0012, n=6, cont=[(a * 1.06, b * 1.06) for a, b in c])
        # rayo largo en relieve desde el faro hasta la cola
        P = [(.408, .2720), (.170, .2840), (.196, .2600), (-.100, .2720), (-.074, .2470), (-.440, .2600)]; w0 = (.030, .034, .034, .032, .030, .004); arriba = [(y, z + a / 2) for (y, z), a in zip(P, w0)]; abajo = [(y - .010, z - a / 2) for (y, z), a in zip(P, w0)]
        for d, e, m_ in ((.0040, 1.0, NO_), (.0085, .66, RA)) if D else ((.0060, 1.0, RA),):
            bm = bmesh.new(); A_ = []
            for i, ((y, z), a) in enumerate(zip(P, w0)):
                A_.append(((y + .004, z + a * .5 * e), (y - .004, z - a * .5 * e)))
            for (a, b), (c, q) in zip(A_, A_[1:]):
                m = o.n(2, 7, 12); fila = [[bm.verts.new(f(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, d)) for t in (j / m for j in range(m + 1))] for p0, p1 in ((a, c), ((a[0] / 2 + b[0] / 2, a[1] / 2 + b[1] / 2), (c[0] / 2 + q[0] / 2, c[1] / 2 + q[1] / 2)), (b, q))]
                if D: [setattr(v, 'co', f(v.co.y, v.co.z, d + .0050 * e)) for v in fila[1]]
                [bm.faces.new((x[j], x[j + 1], y_[j + 1], y_[j])) for x, y_ in zip(fila, fila[1:]) for j in range(m)]
            bm.normal_update()
            for fc in bm.faces:
                if fc.normal.x * s < 0: fc.normal_flip()
            C.pon(bm, m_, uv=lambda co, n: (-co.y * 1.4, co.z * 4), sin_filo=True, fantasma=True)
        for y0 in (YD, YT): o.paso(AC, s, y0, per=[(.1010, -.004), (.1015, .010), (.1080, .0175), (.1180, .0150), (.1250, .0070), (.1265, -.002)])
        # aletas de cola con filo encendido
        ct = [(-.300, .000), (-.360, .062), (-.470, .128), (-.545, .150), (-.520, .090), (-.500, .030), (-.486, -.020), (-.400, -.020)]; Mv = T(s * .163, 0, .452) @ R('Y', s * 12) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); placa_c(o, E, Mv, ct, .014, VI, .005, n=(1, 2, 5)); sup = suave([(-.330, .034, 0), (-.360, .066, 0), (-.470, .131, 0), (-.548, .153, 0)], o.n(1, 4, 8)); E.pon(bm_tubo([Mv @ v for v in sup], o.n(.0070, .0060), o.n(3, 6, 10)), RA, uv=2, sin_filo=True)
        # faros con aro de acero y paredes de nube
        o.faro(s, .1185, .182, mat=AC, k=1.06, gx=-6, y=.504, luz='M_FaroCentella')
        o.luz(Q.frente(s * .167, .2480), (normal(g, s * .167, .2480) + Vector((0, .3, 0))).normalized(), .0095, 'M_FaroNaranja', AC)
        for z, m_, r in ((.2380, 'M_FaroRojo', .0200), (.1800, 'M_FaroNaranja', .0150)): o.luz(h(s * .1480, z), normal(h, s * .1480, z), r, m_, AC)
        # parabrisas en dos hojas afiladas
        go = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in ((-.071, -.046), (0, -.051), (.066, -.040), (.076, .000), (.062, .036), (0, .050), (-.066, .052), (-.073, 0), (-.071, -.046))], o.n(1, 4, 7))][:-1]; gs = lambda x, z, d, s=s: Q.frente(s * x, z, d)
        o.parche(V, gs, .0785, .3680, .150, .104, 0, LU, lambda x, z, s=s: px(1720 - s * x / .158 * 316, 612 + 136 - (z - .3680) / .104 * 268), cont=go, nu=12, nv=7, d=.0024, n0=(3, 2)); o.marco(C, gs, .0785, .3680, .150, .104, 0, .0056, AC, .0014, n=6, cont=[(a * 1.06, b * 1.08) for a, b in go])
        if D: o.limpia(s, .040, .3185, .092, .360)
        o.espejo(s, .356, .396, .150, mat=AC, forma=(.048, .060, .022), dz=.020)
    # ---- frente: dinamo encendida con nubes a los lados y rayo de emblema
    P = g(0, .1950, .002); Md = mira_a(P, (0, 1, .06)); n = o.n(12, 36, 64); C.pon(bm_torno([(.0740, -.010), (.0740, .006), (.0690, .014), (.0620, .014), (.0580, .006)] if D else [(.0740, -.008), (.0700, .012), (.0580, .006)], n), AC, Md); disco(V, Md @ T(0, 0, .0065), .0600, n, LU, (80, 936, 77), comba=.006)
    if D: [C.pon(bm_torno([(.0052, 0), (.0040, .0034), (0, .0046)], 9), NO_, Md @ T(.0672 * math.cos(PI2 * i / 10), .0672 * math.sin(PI2 * i / 10), .0125)) for i in range(10)]
    rayo_c(o, C, mira_a(g(0, .2720, .010), (0, 1, .14)) @ T(.002, -.016, .004), .058, .066, .014)
    o.parachoque(1, .094, .520, AC, tope=VI); o.parachoque(-1, .094, .516, AC, tope=VI)
    # ---- atras: pila que alumbra y lunetas
    for i in range(3):
        x = -.062 + .062 * i; Pb = h(x, .2150, .004); M = Matrix.Translation(Pb); k = o.n(8, 18, 30); C.pon(bm_torno([(0, -.050), (.024, -.050), (.026, -.046), (.026, .040), (.024, .044), (.010, .044), (.010, .054), (0, .055)] if D else [(0, -.050), (.026, -.050), (.026, .042), (.010, .044), (.010, .054), (0, .054)], k), VI if i % 2 == 0 else NO_, M); C.pon(bm_torno([(.0268, -.014), (.0282, -.010), (.0282, .014), (.0268, .018)] if D else [(.027, -.014), (.029, .002), (.027, .018)], k), RA if i % 2 == 0 else ES, M, uv=6)
    if D: C.pon(bm_tubo([h(x, z, .030) for x, z in ((-.100, .165), (-.100, .240), (.100, .240), (.100, .165))], .0050, 7), AC)
    for s in (-1, 1): hs = lambda x, z, d, s=s: Q.atras(s * x, z, d); c = contorno_redondo(.112, .090, .024, o.n(2, 4, 8)); o.parche(V, hs, .0740, .3760, .112, .090, 0, LU, lambda x, z, s=s: px(230 * (2 if s > 0 else 1) + 115 - s * (x - .0740) / .112 * 214, 612 + 112 - (z - .3760) / .112 * 214), cont=c, nu=4, nv=3, d=.0018, n0=(1, 1)); o.marco(C, hs, .0740, .3760, .112, .090, 0, .0046, AC, .0012, n=6, cont=[(a * 1.05, b * 1.07) for a, b in c])
    o.bajos(.25, .82); cuenta(o, 'casco')
    # ---- techo: tres bobinas y la nubecita
    B = [bobina(o, 0, -.330, .150, 1.20), bobina(o, -.108, -.150, .092, .92), bobina(o, .108, -.150, .092, .92)]
    zt = Q.techo(0, .11).z; M = T(0, .100, zt + .030); L = lambda *q: M @ Vector(q)
    for s in (-1, 1): brazo(o, E, AC, [(s * .060, .100, zt - .006), (s * .058, .100, zt + .030)], (.010, .009), n=(4, 8, 12), seg=(1, 2, 4))
    nube(o, E, M, [(0, 0, .050, .068), (-.062, -.006, .036, .048), (.064, -.004, .038, .050), (-.106, -.010, .024, .031), (.108, -.008, .024, .031), (-.030, -.030, .082, .048), (.034, -.028, .088, .044), (0, .034, .034, .050), (-.040, .030, .024, .040), (.042, .030, .024, .040), (0, -.050, .044, .052), (0, 0, .016, .062, (1.75, .95, .40))], (560, 2800, 9000), zt + .024, zt + .160)
    o.D == 1 and print('R13 sitio nube', tuple(round(q, 4) for q in L(0, 0, .06)))
    # cara: ojos entrecerrados, cejas bravas y puchero
    for s in (-1, 1):
        ojo(o, E, L(s * .0300, .0740, .0500), (s * .18, 1, .14), .0205, 'M_CeRayo' if False else None, mira=(-s * 5, -4), ap=40, parp=VI if D else None, cierre=.24, n=(7, 16, 26)); brazo(o, E, NO_, [L(s * .0080, .0900, .0660), L(s * .0290, .0920, .0790), L(s * .0560, .0840, .0850)], (.0064, .0072, .0040), n=(4, 8, 14), seg=(1, 3, 6)); bola(o, E, 'M_CvRosa', L(s * .0550, .0705, .0300), .0100, (1, .4, .62), n=(5, 10, 18))
    E.pon(bm_tubo([L(.0170 * math.cos(a), .0905 - .002 * abs(math.cos(a)), .0190 + .0090 * math.sin(a)) for a in (math.pi * i / o.n(4, 9, 16) for i in range(o.n(5, 10, 17)))], .0036, o.n(4, 7, 10)), PU, sin_filo=True)
    # rayo grande sobre el techo, de la nariz a la bobina de atras, y dos filos claros
    PR = [(.012, .335, .020), (-.040, .150, .052), (.030, .135, .060), (-.034, -.060, .056), (.034, -.080, .056), (-.004, -.300, .014)]
    for d, e, m_ in (((.0030, 1.45, VI), (.0062, 1, RA)) if D else ((.0050, 1.15, RA),)):
        bm = bmesh.new(); ar = [[bm.verts.new(Q.techo(x + k * w * e / 2, y - k * w * .30, d)) for k in (-1, 1)] for (x, y, w) in [(PR[i][0] + (PR[i + 1][0] - PR[i][0]) * t, PR[i][1] + (PR[i + 1][1] - PR[i][1]) * t, PR[i][2] + (PR[i + 1][2] - PR[i][2]) * t) for i in range(5) for t in ((j / o.n(2, 5) for j in range(o.n(2, 5))))] + [PR[-1]]]
        [bm.faces.new((a[0], a[1], b[1], b[0])) for a, b in zip(ar, ar[1:])]; bm.normal_update()
        for fc in bm.faces:
            if fc.normal.z < 0: fc.normal_flip()
        E.pon(bm, m_, uv=lambda co, n: (-co.y * 1.6, co.x * 4), sin_filo=True, fantasma=True)
    for s in (-1, 1): E.pon(bm_tubo([Q.techo(s * .134, .300 - .720 * t, .002) for t in (i / o.n(3, 12) for i in range(o.n(4, 13)))], o.n(.0052, .0044), o.n(3, 6)), ES, sin_filo=True)
    # rayitos que le cuelgan y pararrayos con veleta
    for s, x, y, a, k in ((-1, -.112, .110, 14, .95), (1, .114, .110, -14, .95)): rayo_c(o, E, Matrix.Translation((x, y + .030, zt - .004)) @ R('Z', 180) @ R('X', 90) @ R('Z', a), .050 * k, .066 * k, .010)
    o.letrero(T(0, .3420, .5020) @ R('X', 90 + 12) @ R('Y', 180), .140, .056, .070, NO_, AC, r=.022)
    # antenas de la nariz y cables de las bobinas
    zz = Q.techo(0, -.24).z
    for s in (-1, 1):
        if D: E.pon(bm_tubo(suave([(s * .108, -.150, B[1].z - .126), (s * .080, -.220, zz + .020), (s * .040, -.290, zz + .016), (0, -.330, zz + .024)], 6), .0050, 7), CO, sin_filo=True)
        for j, y in enumerate((.010, -.050)[:o.n(1, 2)]): P = Q.techo(s * .120, y + .01); E.pon(bm_caja(.040, .034, .012, .003 if D else 0, 1), AC, T(P.x, P.y, P.z + .004) @ R('Y', s * 16)); E.pon(bm_torno([(.010, .006), (.0085, .016), (0, .019)], o.n(6, 12, 20)), RA if j == 0 else ES, T(P.x, P.y, P.z + .004) @ R('Y', s * 16), uv=5)
    cuenta(o, 'techo'); return o.ruedas(rin=AC, banda=RA, tapa=VI, radios=o.n(0, 5))
BUSES['Centella'] = Centella
