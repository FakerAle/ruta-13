# -*- coding: utf-8 -*-
"""Greca: la locomotora cafetera. Una greca de cobre con llaves y pocillos, caldera con flejes de laton, pocillo gigante por chimenea y cabina vino tinto."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota3 import *
FL.INTERIOR['Greca'] = ('#7A2430', '#E88A3A', '#FFE0A0', '#8A5A34', '#FBE8C4')
CO, VI, RO, LA, CR, TI, HI, TX = 'M_GrCobre', 'M_GrVino', 'M_GrRojo', 'M_GrLaton', 'M_GrCrema', 'M_GrTinto', 'M_Hierro', 'M_Greca'
def aro_t(p, M, r, g, mat, n, m): p.pon(bm_tubo([(r * math.cos(PI2 * i / n), r * math.sin(PI2 * i / n), 0) for i in range(n)], g, m, cerrado=True), mat, M, sin_filo=True)
def pocillo(o, p, M, k, n, oreja=0):
    """pocillo de loza con tinto; k = tamano (1 = chimenea)"""
    D = o.D; per = [(.026, 0), (.034, .004), (.050, .014), (.0605, .034), (.066, .062), (.0680, .094)]; per = per if D else [per[0], per[3], per[5]]
    p.pon(bm_torno([(0, 0), (.026, 0)], n), CR, M @ S(k)); faja(p, M @ S(k), per, n, TX, (0, 240, 1400, 480), a0=oreja)
    p.pon(bm_torno([(.0680, .094), (.0695, .098), (.0665, .1005), (.0620, .098), (.0600, .080)] if D else [(.0680, .094), (.0620, .098), (.0600, .084)], n), 'M_GrCrema', M @ S(k), sin_filo=True); disco(p, M @ S(k) @ T(0, 0, .0835), .0612, n, TX, (1860, 900, 115))
    a = math.radians(oreja); P = suave([(.060 + x, 0, z) for x, z in ((-.004, .082), (.024, .086), (.040, .066), (.034, .040), (.012, .026), (-.012, .024))], o.n(1, 4, 8)); p.pon(bm_tubo(P, .0082, o.n(4, 7, 14)), 'M_GrCrema', M @ S(k) @ R('Z', oreja), sin_filo=True)

def Greca(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; o.MI, o.MF = 'M_GrecaInterior', 'M_GrecaFrente'; X = lambda y, z, s=1: T(0, y, z) @ R('X', -90)      # eje del torno hacia +Y
    # ---- chasis, estribos y viga delantera
    C.pon(bm_caja(.250, .930, .040, .008 if D else 0, 2), VI, T(0, -.020, .112), ao=.85); C.pon(bm_caja(.200, .860, .036), HI, T(0, -.010, .080), ao=.5)
    if D: [C.pon(bm_tubo([(-.14, y, RR), (.14, y, RR)], .012, 8), HI, ao=.5) for y in (YD, YT)]; [C.pon(bm_caja(.256, .900, .0050, .002, 1), LA, T(0, -.020, z)) for z in (.1010, .1235)]
    for s in (-1, 1):
        C.pon(bm_caja(.088, .700, .014, .004 if D else 0, 2), 'M_Madera', T(s * .168, .092, .184), uv=lambda c, n: (c.y * 1.6, c.x * 3)); C.pon(bm_tubo([(s * .211, y, .184) for y in (-.258, .442)], .0085, o.n(4, 8, 14)), LA); D and [C.pon(bm_tubo([(s * .120, y, .128), (s * .205, y, .176)], .0060, 6), LA) for y in (-.14, .16, .43)]
        # cilindro de vapor entre las ruedas
        M = T(s * .168, .0125, .108) @ R('X', 90); C.pon(bm_torno([(0, -.075), (.028, -.075), (.0345, -.066), (.0345, .066), (.028, .075), (0, .075)], o.n(8, 18, 32)), CO, M); D and [aro_t(C, M @ T(0, 0, z), .0350, .0035, LA, o.n(0, 18, 32), 5) for z in (-.050, .050)]; D and C.pon(bm_tubo([(s * .168, .088, .108), (s * .168, .200, .100)], .0062, 8), LA); D and C.pon(bm_tubo([(s * .168, -.063, .108), (s * .168, -.172, .100)], .0062, 8), LA)
    C.pon(bm_caja(.392, .026, .050, .009 if D else 0, 2), RO, T(0, .462, .128)); D and [C.pon(bm_torno([(.0065, 0), (.0055, .004), (0, .005)], 8), LA, T(x, .475, .128) @ R('X', -90)) for x in (-.180, -.060, .060, .180)]
    # quitapiedras: bigote de barras en punta
    nb = o.n(4, 5, 5)
    for s in (-1, 1):
        for i in range(nb): t = (i + .5) / nb; a = (s * .172 * t, .478, .112); b = (s * .178 * t, .536 - .046 * t, .026); C.pon(capsula([a, (a[0], .492, .096), b], [.0115] * 3, o.n(4, 8, 14), o.n(1, 2, 4)) if D else bm_tubo([a, b], .0135, 4), (LA, RO)[i % 2], sin_filo=True)
        C.pon(bm_tubo([(0, .537, .028), (s * .176, .492, .028)], .0090, o.n(4, 8, 14)), LA, sin_filo=True)
    cuenta(o, 'chasis')
    # ---- caldera con flejes y cara de reloj
    n = o.n(16, 36, 64); zc, rc = .300, .1150; C.pon(bm_torno([(rc, -.30), (rc, 0)], n), CO, X(.385, zc), sin_filo=True)
    for y in ((.385, .245, .150) if D else (.385, .190)): C.pon(bm_torno([(rc, -.0095), (rc + .0060, -.0075), (rc + .0060, .0075), (rc, .0095)] if D else [(rc, -.011), (rc + .007, 0), (rc, .011)], n), LA, X(y, zc))
    D and tornillos(o, C, [(.1212 * math.cos(a), .385, zc + .1212 * math.sin(a)) for a in ()], (0, 0, 1)); D and [C.pon(bm_torno([(.0040, 0), (.0030, .0026), (0, .0034)], 6), LA, X(.403, zc) @ T(.112 * math.cos(a), .112 * math.sin(a), .045), sin_filo=True, fantasma=True) for a in (PI2 * i / 18 for i in range(18))]
    C.pon(bm_torno([(rc, -.010), (rc + .0055, .002), (rc + .0055, .040), (rc - .003, .050), (.099, .053), (.094, .047), (.090, .048)] if D else [(rc + .004, -.005), (rc + .004, .044), (.094, .052)], n), VI, X(.395, zc)); C.pon(bm_torno([(.092, .046), (.086, .058), (.070, .066), (.062, .067)] if D else [(.094, .050), (.062, .067)], n), CO, X(.395, zc), sin_filo=True)
    C.pon(bm_torno([(.066, .062), (.0665, .071), (.0620, .0745), (.0580, .0715), (.0570, .066)] if D else [(.0665, .064), (.0620, .0745), (.057, .066)], n), LA, X(.395, zc), sin_filo=True); disco(C, mira_a((0, .4625, zc), (0, 1, 0)), .0585, n, TX, (1860, 640, 130), comba=.0015)
    D and [C.pon(bm_caja(.022, .010, .012, .003, 1), LA, T(0, .4530, zc) @ R('Y', a) @ T(.0800, 0, 0)) for a in (0, 90, 180, 270)]; cuenta(o, 'caldera')
    # ---- faros en su farol de laton
    for s in (-1, 1):
        C.pon(bm_torno([(0, -.058), (.016, -.057), (.034, -.046), (.0455, -.022), (.0465, .002)] if D else [(.010, -.055), (.0465, -.006)], o.n(10, 26, 44)), CO, X(.4880, .177) @ T(s * .1185, 0, 0), sin_filo=True); o.faro(s, .1185, .177, LA, 1, -4, y=.496); C.pon(bm_torno([(.013, 0), (.011, .010), (.015, .018), (0, .0185)], o.n(6, 12)), LA, T(s * .1185, .466, .222 - .006)); C.pon(bm_tubo([(s * .1185, .466, .150), (s * .1185, .466, .132)], .012, o.n(4, 10)), LA)
    # ---- la greca
    U = T(0, -.030, 0); n = o.n(20, 44, 80); rg = .1660
    C.pon(bm_torno([(.140, .132), (.140, .160), (.176, .170), (.181, .180), (.179, .192), (rg + .002, .200)] if D else [(.140, .132), (.179, .178), (rg + .002, .200)], n), LA, U); C.pon(bm_torno([(rg, .200), (rg + .0015, .250), (rg, .302)] if D else [(rg, .200), (rg, .302)], n), CO, U, sin_filo=True)
    faja(C, U, [(rg + .0015, .302), (rg + .0015, .402)], n, TX, (0, 0, 2048, 230)); D and [aro_t(C, U @ T(0, 0, z), rg + .002, .0042, LA, n, 6) for z in (.3010, .4030)]
    C.pon(bm_torno([(rg + .001, .403), (rg + .009, .410), (rg + .010, .422), (rg + .002, .430), (.158, .432)] if D else [(rg + .001, .403), (rg + .010, .418), (.158, .432)], n), LA, U); C.pon(bm_torno([(.159, .430), (.154, .452), (.140, .480), (.116, .505), (.088, .521), (.062, .529)] if D else [(.159, .430), (.146, .470), (.108, .510), (.056, .530)], n), CO, U, sin_filo=True); C.pon(bm_torno([(.064, .527), (.066, .534), (.052, .541), (.030, .546), (.018, .558), (.016, .570), (.026, .578), (.026, .584), (.014, .590)] if D else [(.064, .527), (.058, .540), (.018, .558), (.024, .582)], o.n(10, 28, 48)), LA, U, sin_filo=True)
    bola(o, C, RO, (0, -.030, .609), .0270, (1, 1, .95), n=(7, 16, 28)); cuenta(o, 'greca')
    for s in (-1, 1):
        # orejas de la tapa
        P = suave([(s * .128, -.030, .490), (s * .160, -.030, .520), (s * .186, -.030, .504), (s * .180, -.030, .462), (s * .158, -.030, .440)], o.n(1, 4, 8)); C.pon(bm_tubo(P, .0088, o.n(4, 8, 14)), LA, sin_filo=True)
        # visor con el nivel del tinto
        for a, zb, zt in ((34, .212, .292),):
            c = lambda r, z: Vector((s * r * math.cos(math.radians(a)), -.030 + r * math.sin(math.radians(a)), z)); V.pon(bm_tubo([c(.181, zb), c(.181, zt)], .0090, o.n(5, 10, 18)), 'M_GrCrema', sin_filo=True) if D else None; C.pon(bm_tubo([c(.181, zb), c(.181, zb + .052)], .0098, o.n(5, 10, 18)), TI, sin_filo=True) if D else None; D and [C.pon(bm_tubo([c(.160, z), c(.184, z)], .0120, 10), LA) for z in (zb, zt)]
        # llave con su pocillo
        for yy in (-.092, .032) if D else (-.030,):
            b = math.sqrt(rg * rg - (yy + .030) ** 2); P = suave([(s * (b - .004), yy, .262), (s * (b + .022), yy, .262), (s * (b + .038), yy, .256), (s * (b + .040), yy, .234)], o.n(1, 4, 8)); C.pon(bm_tubo(P, 1, o.n(5, 9, 16), escala=[.0095 - .0015 * i / (len(P) - 1) for i in range(len(P))]), LA, sin_filo=True); C.pon(bm_torno([(.016, 0), (.0165, .004), (.010, .008)], o.n(6, 14, 24)), LA, T(s * (b - .002), yy, .262) @ R('Y', 90 * s)); C.pon(bm_tubo([(s * (b + .024), yy, .262), (s * (b + .024), yy, .286)], .0046, o.n(4, 8)), LA); C.pon(capsula([(s * (b + .024), yy - .015, .289), (s * (b + .024), yy + .015, .289)], [.0068] * 2, o.n(4, 8, 14), o.n(1, 3, 5)), RO, sin_filo=True)
            Mp = T(s * (b + .032), yy, .1915); pocillo(o, E, Mp @ T(0, 0, .0035), .34, o.n(6, 14, 26), -90 if yy < -.03 else 90); E.pon(bm_torno([(0, 0), (.020, .0005), (.031, .0055), (.0300, .0075), (.012, .0040)], o.n(6, 18, 30)), CR, Mp, sin_filo=True) if D else None
        # tubo de cobre de la cupula a la caldera
        P = suave([(s * .070, .045, .505), (s * .076, .100, .512), (s * .078, .165, .490), (s * .074, .200, .440), (s * .064, .205, .392)], o.n(2, 5, 9)); C.pon(bm_tubo(P, .0110, o.n(5, 10, 18)), CO, sin_filo=True); C.pon(bm_torno([(.020, -.004), (.020, .006), (.013, .012)], o.n(6, 14, 24)), LA, T(s * .064, .205, .396)); D and C.pon(bm_torno([(.018, -.004), (.018, .006), (.012, .011)], o.n(6, 14, 24)), LA, T(s * .071, .058, .500) @ R('X', -70))
        # pasamanos de la caldera
        if D: C.pon(bm_tubo([(s * .128, .140, .346), (s * .134, .155, .356), (s * .134, .405, .356), (s * .128, .420, .346)], .0048, o.n(4, 7, 12)), LA, sin_filo=True); [C.pon(bm_tubo([(s * .100, y, .350), (s * .134, y, .356)], .0046, 6), LA) for y in (.180, .280, .380)]
    cuenta(o, 'llaves')
    # ---- chimenea: pocillo gigante con plato y cuchara
    yc = .306; Z = T(0, yc, 0); n = o.n(16, 36, 60); C.pon(bm_torno([(.058, .366), (.058, .392), (.056, .410), (.040, .424), (.036, .434), (.046, .446)] if D else [(.056, .372), (.038, .428), (.046, .446)], n), LA, Z); C.pon(bm_torno([(.030, .444), (.060, .446), (.094, .455), (.1105, .467), (.1120, .4710), (.1080, .4715), (.088, .4610), (.055, .4550), (.030, .4540)] if D else [(.040, .444), (.112, .469), (.106, .471), (.040, .455)], n), CR, Z, sin_filo=True); D and aro_t(C, Z @ T(0, 0, .4700), .1030, .0022, 'M_LuceroCielo', n, 4)
    pocillo(o, C, Z @ T(0, 0, .4540), 1.22, n, -90)
    if D: P = suave([(-.034, yc - .010, .548), (-.056, yc - .004, .588), (-.088, yc + .004, .636)], 6); C.pon(bm_tubo(P, .0040, 7), 'M_Cromo', sin_filo=True); bola(o, C, 'M_Cromo', P[-1], .0090, (1, .55, 1.2)); [E.pon(bm_caja(.018, .018, .016, .004, 2), 'M_CvBlanco', Z @ R('Z', a) @ T(0, .094, .4690) @ R('Z', g), sin_filo=True) for a, g in ((38, 20), (22, -25))]; [E.pon(esfera(.0070, 8, 6, S(1.3, .95, .8)), TI, Z @ R('Z', a) @ T(0, .095, .4680) @ R('Z', g), sin_filo=True) for a, g in ((-30, 40), (-42, -10), (-56, 80))]
    o.letrero(T(0, .4460, .4430) @ R('X', 90 + 8) @ R('Y', 180), .132, .054, .046, VI, LA, r=.015); cuenta(o, 'chimenea')
    # ---- cabina
    a, f, b = .186, -.226, -.492; N = [(.134, a - .006, f - .004, b + .006, .020, .045, VI), (.146, a, f, b, .022, .050, VI), (.196, a, f, b, .022, .050, VI), (.320, a, f, b, .022, .050, VI), (.330, a - .002, f, b + .002, .022, .050, CR), (.450, a - .006, f - .002, b + .006, .022, .050, CR)]; N = N if D else [N[0], N[3], N[5]]
    bm = bmesh.new(); ant = None; lm = bm.faces.layers.int.new('mat'); ms = [VI, CR]; m0 = VI
    for z, a_, f_, b_, rf, rr, mt in N:
        A = [bm.verts.new((x, y, z)) for x, y in o.corte(a_, f_, b_, rf, rr, 0)]
        if ant:
            for i in range(len(A)): j = (i + 1) % len(A); q = bm.faces.new((ant[j], ant[i], A[i], A[j])); q[lm] = ms.index(m0 if D else VI if z < .4 else CR)
        else: bm.faces.new(A)
        ant, m0 = A, mt
    bm.faces.new(ant[::-1]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); Q = o.Q = Forma(bm); h = Q.atras; C.pon(bm, lambda q: ms[q[lm]], ao=lambda c: .84 + .16 * min(1, max(0, (c.z - .12) / .10)))
    for s in (-1, 1):
        g = lambda y, z, d, s=s: Q.lado(s, y, z, d); cy, cz = -.3560, .2370; w, hh = .232, .1180
        o.parche(C, g, cy, cz, w, hh, .016, TX, lambda y, z: ((500 - (y - cy) / w * 1000) / 2048 if s < 0 else (500 - (y - cy) / w * 1000) / 2048, 1 - (740 - (z - cz) / hh * 480) / 1024), nu=o.n(0, 6, 8), nv=2, n0=(4, 1), d=.0014); o.marco(C, g, cy, cz, w, hh, .016, .0036, LA, .0010, n=o.n(0, 5, 7))
        C.pon(bm_tubo([g(y, .3250, .0015) for y in (-.440, -.246)], .0052, o.n(3, 6, 10)), LA)
        for yv in (-.3010, -.4080):                           # ventanas de arco
            ct = [(x, z) for x, z in [(.041, -.046), (.041, .012)] + [(.041 * math.cos(q), .012 + .034 * math.sin(q)) for q in (math.pi * i / o.n(4, 10, 18) for i in range(1, o.n(4, 10, 18)))] + [(-.041, .012), (-.041, -.046)]]; o.parche(V, g, yv, .3880, .082, .092, 0, o.MI, lambda y, z: ((y * 1.9 + .30 - Y0) / (Y1 - Y0), (z + .012 - Z0) / ZA), cont=ct, nu=o.n(0, 3, 4), nv=o.n(0, 3, 4), n0=(1, 1), d=.0016); o.marco(C, g, yv, .3880, .084, .094, 0, .0052, VI, .0012, n=o.n(0, 5, 8), cont=[(x * 1.03, z * 1.03) for x, z in ct]); D and C.pon(bm_tubo([g(yv - .037, .3960, .0030), g(yv + .037, .3960, .0030)], .0022, 5), LA)
        # estribo y farolito
        C.pon(bm_caja(.060, .086, .010, .003 if D else 0, 1), LA, T(s * .176, -.235, .122)) if D else None
        for x, z, m_, r in ((.1500, .262, 'M_FaroRojo', .0170), (.1500, .212, 'M_FaroNaranja', .0140)): o.luz(h(s * x, z), normal(h, s * x, z), r, m_, LA)
        ct = contorno_redondo(.104, .082, .026, o.n(1, 4, 8)); o.parche(V, h, s * .0700, .3900, .104, .082, 0, o.MI, lambda x, z: (.5 + x * .9, (z - Z0) / ZA), cont=ct, nu=o.n(0, 3, 4), nv=o.n(0, 3, 4), n0=(1, 1), d=.0016); o.marco(C, h, s * .0700, .3900, .106, .084, 0, .0050, VI, .0012, n=o.n(0, 5, 8), cont=[(x * 1.03, z * 1.03) for x, z in ct])
    w, hh = .246, .094; o.parche(C, h, 0, .2440, w, hh, .014, TX, lambda x, z: ((1355 - x / w * 690) / 2048, 1 - (632 - (z - .2440) / hh * 264) / 1024), nu=o.n(0, 4, 6), nv=1, n0=(1, 1), d=.0014); o.marco(C, h, 0, .2440, w, hh, .014, .0036, LA, .0010, n=o.n(0, 5, 7)); o.parachoque(-1, .118, .506, LA, tope=RO, k=.95)
    # techo de vagon
    pr = lambda ex, zb, h_: [(.214 + ex) * 1, zb, h_]; nt = o.n(8, 22, 36); bt = bmesh.new(); R_ = []
    for y, e in ((-.520, 0), (-.512, .004), (-.214, .004), (-.206, 0)) if D else ((-.516, 0), (-.208, 0)): R_.append([bt.verts.new(((.210 + e) * math.copysign(abs(math.cos(q)) ** .62, math.cos(q)), y, .4420 + (.076 + e) * math.sin(q) ** .80)) for q in (math.pi * i / nt for i in range(nt + 1))])
    for A, B in zip(R_, R_[1:]):
        for i in range(nt): bt.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bt.faces.new(R_[0]); bt.faces.new(R_[-1][::-1]); bt.faces.new([v for A in (R_[0][:1], R_[-1][:1], R_[-1][-1:], R_[0][-1:]) for v in A]) if not D else [bt.faces.new((A[0], B[0], B[-1], A[-1])) for A, B in zip(R_, R_[1:])]
    bmesh.ops.recalc_face_normals(bt, faces=bt.faces); C.pon(bt, VI); [C.pon(bm_tubo([(.213 * math.copysign(abs(math.cos(q)) ** .62, math.cos(q)), y, .4430 + .0785 * math.sin(q) ** .80) for q in (math.pi * i / nt for i in range(nt + 1))], o.n(.0062, .0048), o.n(3, 6)), LA, sin_filo=True) for y in (-.516, -.210)]; D and [C.pon(bm_tubo([(s * .2120, -.516, .4420), (s * .2120, -.210, .4420)], .0048, 6), LA) for s in (-1, 1)]
    cuenta(o, 'cabina')
    # ---- carga: costales de cafe, uno abierto
    o.costal(T(-.072, -.300, .553) @ R('Z', 82), .054, .086, .036, 3, (0,)); o.costal(T(.085, -.418, .548) @ R('Z', 20), .052, .078, .034, 5, (.55,)); Mc = T(.070, -.290, .516); E.pon(bm_torno([(.044, 0), (.054, .020), (.052, .044), (.056, .056), (.054, .062), (.046, .056), (.044, .048)] if D else [(.044, 0), (.054, .030), (.054, .060), (.044, .050)], o.n(8, 20, 34)), 'M_Costal', Mc, uv=4, sin_filo=True); E.pon(bm_torno([(.047, .048), (.030, .062), (0, .068)], o.n(8, 18, 30)), TI, Mc, ao=.7); rnd = random.Random(4)
    for i in range(o.n(6, 22, 40)): t = (i + .5) / o.n(6, 22, 40); q = .040 * math.sqrt(t); g_ = i * 2.4; E.pon(esfera(o.n(.0135, .0095), o.n(5, 8, 14), o.n(4, 5, 9), S(1.35, 1, .72)), TI if i % 4 else 'M_GrRojo', Mc @ T(q * math.cos(g_), q * math.sin(g_), .070 - .014 * t) @ R('Z', rnd.uniform(0, 180)) @ R('X', rnd.uniform(-25, 25)), sin_filo=True)
    P = suave([(-.130, -.440, .512), (-.104, -.436, .548), (-.066, -.430, .560), (-.030, -.424, .548), (-.010, -.420, .514)], o.n(1, 3, 5)); D and [E.pon(bm_tubo(P, .0055, 6), LA, sin_filo=True)]
    # faro de cola / campana
    M = T(-.070, -.430, .5140); E.pon(bm_torno([(.030, .004), (.026, .012), (.021, .026), (.017, .036), (.008, .042), (0, .043)] if D else [(.030, .004), (.020, .030), (0, .043)], o.n(7, 18, 30)), LA, M, sin_filo=True)
    cuenta(o, 'carga')
    return o.ruedas(rin=RO, banda=LA if D else CR, tapa=LA, radios=o.n(5, 10, 10))
BUSES['Greca'] = Greca
if __name__ == '__main__': principal()
