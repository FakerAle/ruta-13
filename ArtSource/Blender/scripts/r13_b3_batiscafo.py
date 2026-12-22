# -*- coding: utf-8 -*-
"""Batiscafo: el submarino que aprendio a rodar. Cupula de vidrio al frente, torreta con pulpo capitan, periscopio, helice, tanques y un pez asomado por el ojo de buey."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota3 import *
RO, MA, CR, LA, PU_, VE, PZ, AL, TX, VI = 'M_BaRojo', 'M_BaMarino', 'M_BaCrema', 'M_GrLaton', 'M_BaPulpo', 'M_BaVentosa', 'M_BaPez', 'M_BaAleta', 'M_Batiscafo', 'M_BaVidrio'
ZC, KX, KZ = .322, 1.06, .985
def pez(o, p, M, k=1):
    """pez curioso asomado: +Y hacia afuera, +Z arriba"""
    D = o.D; P = lambda *q: M @ Vector([c * k for c in q]); g = M.to_3x3().to_4x4(); b = lambda mat, q, r, e=(1, 1, 1), gi=None, n=(7, 16, 28): bola(o, p, mat, P(*q), r * k, e, g @ (gi or Matrix()), n)
    b(PZ, (0, .016, .002), .0460, (.84, 1.12, 1.0), n=(8, 20, 34)); b(CR, (0, .026, -.014), .0360, (.82, 1.08, .86), n=(6, 16, 28))
    for s in (-1, 1): ojo(o, p, P(s * .0270, .0430, .0185), M.to_3x3() @ Vector((s * .75, 1, .12)), .0165 * k, None, mira=(-s * 10, 0), ap=32, n=(6, 14, 24))
    p.pon(bm_tubo([P(.0125 * math.cos(a), .0650 - .004 * abs(math.sin(a)), -.0090 + .0090 * math.sin(a)) for a in (PI2 * i / o.n(6, 14, 24) for i in range(o.n(6, 14, 24)))], .0056 * k, o.n(3, 7, 12), cerrado=True), 'M_MnCoral', sin_filo=True); b(NO_, (0, .0630, -.0090), .0090, (1, .4, .75), n=(5, 10, 16))
    ct = [(-.5, -.2), (-.62, .30), (-.30, .74), (.10, .62), (.46, .22), (.5, -.2)]; placa_c(o, p, M @ T(0, .008 * k, .038 * k) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), [(a * .062 * k, c * .048 * k) for a, c in ct], .0080 * k, AL, .0025 * k)
    for s in (-1, 1): placa_c(o, p, M @ T(s * .040 * k, .018 * k, -.014 * k) @ R('Y', s * 24) @ R('Z', s * 18) @ S(s, 1, 1), [(a * k, c * k) for a, c in ((-.004, -.010), (.026, -.022), (.048, -.014), (.050, .008), (.028, .014), (-.004, .010))], .0070 * k, AL, .0022 * k)
    if D: [b('M_MnCoral', (x, y, z), r, (1, 1, .5), n=(0, 8, 14)) for x, y, z, r in ()]
def Batiscafo(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; H = T(0, 0, ZC) @ S(KX, 1, KZ) @ R('X', -90)                             # torno con eje +Y
    # ---- casco a presion
    n = o.n(18, 48, 84); per = [(.1520, .345), (.1620, .334), (.1700, .310), (.1720, .270), (.1720, .250), (.1720, -.270), (.1700, -.300), (.1600, -.345), (.1380, -.395), (.1080, -.435), (.0720, -.462), (.0400, -.474), (0, -.476)]
    per = per if D else [per[i] for i in (0, 2, 4, 5, 8, 10, 12)]
    bm = bm_torno(per, n); T1 = bm.copy(); T1.transform(H); Q = o.Q = Forma(T1); bm2 = bm_torno([q for q in per if q[1] >= .249], n); C.pon(bm2, RO, H, sin_filo=True); bm3 = bm_torno([q for q in per if q[1] <= -.269], n); C.pon(bm3, (lambda f: CR if f.calc_center_median().z > -.345 else RO) if D else RO, H, sin_filo=True)
    # tramo pintado: banda crema a los costados, rojo arriba y abajo
    g0, g1 = -32, 50; bt = bmesh.new(); luv = bt.loops.layers.uv.new('UVMap'); ny = o.n(3, 8, 12); nt = o.n(5, 12, 20)
    for s in (-1, 1):
        W = [[bt.verts.new((s * .1720 * math.cos(a), -.270 + .520 * j / ny, .1720 * math.sin(a))) for j in range(ny + 1)] for a in (math.radians(g0 + (g1 - g0) * i / nt) for i in range(nt + 1))]
        for i in range(nt):
            for j in range(ny):
                f = bt.faces.new((W[i][j], W[i][j + 1], W[i + 1][j + 1], W[i + 1][j])) if s > 0 else bt.faces.new((W[i][j], W[i + 1][j], W[i + 1][j + 1], W[i][j + 1]))
                for l in f.loops: a = math.degrees(math.atan2(l.vert.co.z, abs(l.vert.co.x))); l[luv].uv = (((l.vert.co.y + .270) / .520 * 1400) / 2048, 1 - (672 * (1 - (a - g0) / (g1 - g0))) / 1024)
    bt.normal_update(); C.pon(bt, TX, T(0, 0, ZC) @ S(KX, 1, KZ), uv=None, sin_filo=True)
    for a0, a1 in ((g1, 180 - g1), (180 - g0, 360 + g0)):
        bt = bmesh.new(); nk = o.n(5, 12, 20); W = [[bt.verts.new((.1720 * math.cos(a), y, .1720 * math.sin(a))) for y in (-.270, .250)] for a in (math.radians(a0 + (a1 - a0) * i / nk) for i in range(nk + 1))]; [bt.faces.new((W[i][0], W[i][1], W[i + 1][1], W[i + 1][0])) for i in range(nk)]; bt.normal_update(); C.pon(bt, RO, T(0, 0, ZC) @ S(KX, 1, KZ), sin_filo=True)
    def fleje(y, r, g, m_=LA, rem=0):
        C.pon(bm_torno([(r, y - g), (r + .0055, y - g * .7), (r + .0055, y + g * .7), (r, y + g)] if D else [(r - .002, y - g), (r + .006, y), (r - .002, y + g)], n), m_, H)
        if D and rem: [C.pon(bm_torno([(.0038, 0), (.0030, .0026), (0, .0034)], 6), LA if m_ != LA else MA, H @ R('Z', 360 * i / rem) @ T(r + .0055, 0, y) @ R('Y', 90), sin_filo=True, fantasma=True) for i in range(rem)]
    fleje(.256, .1720, .0110, LA, 22); fleje(-.2700, .1715, .0110, LA, 22); D and fleje(-.348, .1590, .0060, LA); cuenta(o, 'casco')
    # ---- cupula de vidrio
    Rc = .1500; yc = .350; nd = o.n(16, 36, 60); md = o.n(4, 11, 18); bd = bmesh.new(); luv = bd.loops.layers.uv.new('UVMap'); A = [[bd.verts.new((Rc * math.sin(t) * math.cos(a), Rc * .98 * math.cos(t), Rc * math.sin(t) * math.sin(a))) for a in (PI2 * i / nd for i in range(nd))] for t in (math.radians(92 * j / md) for j in range(1, md + 1))]; o_ = bd.verts.new((0, Rc * .98, 0))
    for i in range(nd):
        k = (i + 1) % nd; bd.faces.new((o_, A[0][i], A[0][k]))
        for j in range(md - 1): bd.faces.new((A[j][i], A[j + 1][i], A[j + 1][k], A[j][k]))
    for f in bd.faces:
        for l in f.loops: v = l.vert.co; t = math.degrees(math.atan2(math.hypot(v.x, v.z), v.y / .98)) / 92; a = math.atan2(v.z, v.x); l[luv].uv = ((1724 - 322 * t * math.cos(a)) / 2048, 1 - (336 - 322 * t * math.sin(a)) / 1024)
    bmesh.ops.recalc_face_normals(bd, faces=bd.faces); V.pon(bd, VI, T(0, yc, ZC), uv=None, sin_filo=True)
    C.pon(bm_torno([(.1500, -.016), (.1660, -.016), (.1700, -.008), (.1700, .006), (.1640, .014), (.1520, .016), (.1480, .010)] if D else [(.1500, -.014), (.1700, -.004), (.1500, .015)], n), LA, T(0, yc, ZC) @ R('X', -90)); D and [C.pon(bm_torno([(.0062, 0), (.0062, .003), (.0035, .0052), (0, .0052)], 6), MA, T(0, yc, ZC) @ R('X', -90) @ R('Z', 360 * i / 14) @ T(.1600, 0, .0135)) for i in range(14)]
    cuenta(o, 'cupula')
    # ---- patin con ruedas
    N = [(.070, .148, .440, -.452, .060, .060, 'M_Hierro'), (.086, .174, .466, -.470, .075, .070, MA), (.110, .1810, .474, -.478, .080, .075, MA), (.150, .1810, .470, -.474, .080, .075, MA), (.180, .1720, .455, -.462, .080, .075, MA), (.196, .1500, .430, -.440, .080, .075, MA), (.200, .1100, .390, -.400, .080, .075, MA)]; N = N if D else [N[i] for i in (0, 2, 4, 6)]
    bm = o.casco(N, comba=.016); K = Forma(bm); g, h = K.frente, K.atras; o.Q = K; o.cinturon(.1500, o.n(.0062, .0052), LA, .0016, 6)
    for s in (-1, 1):
        for y0 in (YD, YT): o.paso(CR, s, y0)
        # tanque de lastre
        M = T(s * .1900, .0125, .126) @ R('X', 90); C.pon(bm_torno([(0, -.118), (.016, -.115), (.028, -.104), (.0335, -.088), (.0335, .088), (.028, .104), (.016, .115), (0, .118)] if D else [(0, -.116), (.0335, -.088), (.0335, .088), (0, .116)], o.n(8, 20, 34)), lambda f: RO if abs(f.calc_center_median().z) < .060 else CR, M, sin_filo=True); D and [C.pon(bm_torno([(.0335, -.005), (.0368, -.003), (.0368, .003), (.0335, .005)], 20), LA, M @ T(0, 0, z)) for z in (-.062, .062)]
    cuenta(o, 'patin')
    # ---- ojos de buey: pasajeros y pez asomado
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        for i, y in enumerate((.185, .055, -.075, -.205)):
            z = .350; r = .0440; np_ = o.n(10, 24, 40); P0 = f(y, z, 0); Nn = (f(y, z, .03) - P0).normalized(); Nn = (Nn + Vector((s * .6, 0, 0))).normalized(); M = mira_a(P0, Nn); t = (4 if i == 1 else {0: 0, 2: 1, 3: 3}[i] if s > 0 else {0: 2, 2: 3, 3: 0}[i]); C.pon(bm_torno([(r - .001, -.030), (r + .011, -.022), (r + .013, .004), (r + .009, .0105), (r + .002, .0115), (r - .002, .006)] if D else [(r + .012, -.024), (r + .011, .007), (r - .002, .006)], np_), LA, M); disco(V, M @ T(0, 0, .0050), r, np_, VI, (172 + 344 * t, 852, 160), comba=.004)
            D and [C.pon(bm_torno([(.0036, 0), (.0028, .0022), (0, .0030)], 6), MA, M @ T((r + .0060) * math.cos(a), (r + .0060) * math.sin(a), .0108), fantasma=True) for a in (PI2 * q / 8 + .39 for q in range(8))]
            if i == 1: pez(o, E, M @ T(0, -.002, .012) @ Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ R('Z', -s * 16), 1.06)
    cuenta(o, 'ojos')
    # ---- torreta, escotilla, periscopio
    zt = ZC + .172 * KZ - .020; n = o.n(14, 36, 60); Tt = T(0, -.045, zt) @ S(.80, 1.22, 1); C.pon(bm_torno([(.126, 0), (.114, .016), (.1060, .034), (.1030, .060), (.1010, .104), (.0970, .112)] if D else [(.126, 0), (.106, .034), (.1010, .108)], n), lambda f: RO if f.calc_center_median().z < .034 or not D else CR if f.calc_center_median().z < .062 else RO, Tt, sin_filo=True); C.pon(bm_torno([(.1000, .100), (.1080, .104), (.1080, .114), (.1000, .119), (.094, .118)] if D else [(.100, .100), (.1080, .110), (.094, .118)], n), LA, Tt); C.pon(bm_torno([(.096, .115), (0, .116)], n), MA, Tt); zt += .115
    for s in (-1, 1): M = mira_a((s * .0800, -.045, zt - .038), (s, 0, 0)); C.pon(bm_torno([(.0250, -.008), (.0260, .006), (.0200, .010), (.0180, .006)], o.n(8, 20, 34)), LA, M); F.pon(bm_torno([(.0190, .005), (.011, .011), (0, .013)], o.n(8, 16, 28)), 'M_FaroNaranja', M)
    o.letrero(T(0, .0800, zt - .032) @ R('X', 90 - 10) @ R('Y', 180), .124, .054, .036, MA, LA, r=.016)
    ye = -.012; Me = T(0, ye, zt); ne = o.n(12, 30, 48); C.pon(bm_torno([(.0640, -.002), (.0660, .010), (.0620, .019), (.0560, .019), (.0540, .006)] if D else [(.0650, -.002), (.0620, .018), (.054, .008)], ne), CR, Me); C.pon(bm_torno([(.0550, .008), (0, .009)], ne), 'M_Hierro', Me, ao=.5)
    Mt = T(-.010, ye - .064, zt + .016) @ R('X', 68) @ T(0, .058, 0); C.pon(bm_torno([(0, -.007), (.052, -.007), (.0590, -.002), (.0590, .003), (.050, .008), (.030, .014), (0, .016)] if D else [(0, -.006), (.0590, 0), (.030, .013), (0, .015)], ne), RO, Mt, sin_filo=True); D and [C.pon(bm_tubo([(.0230 * math.cos(a), .0230 * math.sin(a), .0220) for a in (PI2 * i / 18 for i in range(18))], .0038, 6, cerrado=True), LA, Mt, sin_filo=True), [C.pon(bm_tubo([(-.022 * math.cos(a), -.022 * math.sin(a), .0220), (.022 * math.cos(a), .022 * math.sin(a), .0220)], .0026, 5), LA, Mt) for a in (.5, .5 + math.pi / 2)]]
    P = suave([(.066, -.112, zt - .010), (.066, -.112, zt + .060), (.066, -.112, zt + .118), (.066, -.100, zt + .142), (.066, -.068, zt + .146), (.066, -.046, zt + .146)], o.n(1, 4, 8)); C.pon(bm_tubo(P, .0150, o.n(6, 14, 24)), LA, sin_filo=True); C.pon(bm_torno([(.0150, 0), (.0250, .006), (.0265, .030), (.0230, .036), (.0205, .030)] if D else [(.0150, 0), (.0265, .010), (.0240, .036)], o.n(8, 22, 36)), RO, T(.066, -.048, zt + .146) @ R('X', -90)); F.pon(bm_torno([(.0215, .030), (.012, .036), (0, .038)], o.n(8, 18, 30)), 'M_LuzCian', T(.066, -.048, zt + .146) @ R('X', -90)); D and [C.pon(bm_torno([(.0150, -.005), (.0195, -.003), (.0195, .003), (.0150, .005)], 16), CR, T(.066, -.112, zt + q)) for q in (.030, .090)]
    cuenta(o, 'torreta')
    # ---- pulpo capitan
    b = lambda mat, q, r, e=(1, 1, 1), gi=None, n=(8, 20, 34): bola(o, E, mat, (q[0], ye + q[1], zt + q[2]), r, e, gi, n); gi = R('Z', 10) @ R('Y', 6)
    b(PU_, (0, -.004, .058), .0480, (1.0, .94, 1.02), gi); b(PU_, (0, 0, .026), .0400, (1.08, 1, .70))
    for s in (-1, 1): ojo(o, E, (s * .0190 + .002, ye + .0360, zt + .0550), (s * .28, 1, .02), .0165, None, mira=(-s * 4, 2), ap=34, n=(7, 16, 26))
    D and E.pon(bm_tubo([(.002 + .013 * math.sin(a), ye + .0440 - .002 * abs(a), zt + .0400 - .0070 * math.cos(a)) for a in (-1.15 + 2.3 * i / 9 for i in range(10))], .0024, 5), NO_, sin_filo=True, fantasma=True); D and [b('M_MnRosa', (s * .0300 + .002, .0330, .0400), .0070, (1, .5, .7), None, (0, 10, 16)) for s in (-1, 1)]
    for a, dz, al in ((-62, 0, 1), (62, 0, 1), (-138, 0, 1), (140, 0, 1), (-24, 0, .7), (26, 0, .8)) if D else ((-62, 0, 1), (62, 0, 1)):
        c, sn = math.sin(math.radians(a)), math.cos(math.radians(a)); Pt = [(c * .030, ye + sn * .030, zt + .022), (c * .060, ye + sn * .060, zt + .030), (c * .080, ye + sn * .080, zt + .010), (c * .084, ye + sn * .084, zt - .022 * al), (c * .098, ye + sn * .098, zt - .032 * al)]; L = brazo(o, E, PU_, Pt, [.0155, .0140, .0115, .0085, .0050], (5, 10, 18), (1, 4, 8))
    for s, Pt in ((1, [(.030, .012, .026), (.066, .022, .034), (.092, .020, .070), (.084, .012, .108), (.100, .010, .126)]),): L = brazo(o, E, PU_, [(x, ye + y, zt + z) for x, y, z in Pt], [.0155, .0140, .0120, .0090, .0055], (5, 10, 18), (1, 5, 9)); D and [bola(o, E, VE, L[k] + Vector((-.0065, .0065, 0)), .0048, (1, 1, 1), None, (0, 8, 12)) for k in (9, 12, 15, 18) if k < len(L)]
    Mg = T(.004, ye - .012, zt + .1000) @ R('Z', 10) @ R('Y', 10) @ R('X', 8); ng = o.n(9, 24, 38); E.pon(bm_torno([(.0360, -.004), (.0372, .010), (.0480, .022), (.0500, .030), (.0440, .037), (.020, .041), (0, .042)] if D else [(.0365, -.004), (.0490, .026), (.0300, .040), (0, .042)], ng), lambda f: MA if f.calc_center_median().z < .006 else CR, Mg, sin_filo=True); E.pon(bm_torno([(.0385, -.005), (.0395, 0), (.0385, .005)], ng), LA, Mg) if D else None; b_ = [(x * .036, .030 + y) for x, y in ((-1, 0), (-.8, .016), (-.4, .027), (0, .030), (.4, .027), (.8, .016), (1, 0), (.5, .004), (0, .006), (-.5, .004))]; placa_c(o, E, Mg @ T(0, 0, -.004) @ R('X', -14), b_, .0050, MA, .0015, (1, 2, 4)); D and E.pon(bm_torno([(.0085, 0), (.0070, .004), (0, .005)], 14), LA, Mg @ T(0, .0400, .0140) @ R('X', -70))
    cuenta(o, 'pulpo')
    # ---- cola: timones, aro y helice
    ct = [(0, -.085), (.030, -.070), (.066, -.040), (.085, 0), (.085, .030), (.050, .044), (0, .048)]
    for a in (0, 90, 180, 270):
        Mf = T(0, -.4180, ZC) @ R('Y', -a) @ T(.100, 0, 0); placa_c(o, C, Mf, [(x * 1.02, y) for x, y in ct], .0150, MA if a % 180 == 90 else RO, .005)
        if D: C.pon(bm_tubo([Mf @ Vector((x * 1.03, y, 0)) for x, y in ((.030, -.072), (.068, -.040), (.088, 0), (.088, .030))], .0048, 6), LA, sin_filo=True)
    na = o.n(14, 34, 56); Ma = T(0, -.5050, ZC) @ R('X', 90); C.pon(bm_torno([(.1000, -.026), (.1090, -.022), (.1120, 0), (.1070, .022), (.1000, .026), (.0960, .018), (.0960, -.018), (.1000, -.026)] if D else [(.0965, -.022), (.1110, -.016), (.1080, .022), (.0965, .022), (.0965, -.022)], na), CR if D else CR, Ma, sin_filo=True); D and C.pon(bm_torno([(.1105, -.006), (.1145, -.004), (.1145, .004), (.1105, .006)], na), LA, Ma)
    C.pon(bm_torno([(.022, -.034), (.024, -.010), (.023, .010), (.016, .024), (.007, .031), (0, .033)] if D else [(.024, -.034), (.023, .010), (0, .033)], o.n(8, 20, 34)), LA, Ma, sin_filo=True)
    for i in range(4):
        pala = [(.014, -.010), (.040, -.024), (.074, -.030), (.090, -.012), (.088, .012), (.064, .022), (.036, .014), (.014, .010)]; q = [(v.x, v.y) for v in suave([(a, b_, 0) for a, b_ in pala + pala[:1]], o.n(1, 3, 6))][:-1]; bp = macizo(q, .0065, .002 if D else 0, 0, not D)
        for v in bp.verts: t = math.radians(34 - 160 * (v.co.x - .02)); y, z = v.co.y, v.co.z; v.co.y, v.co.z = y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)
        C.pon(bp, LA, Ma @ R('Z', 90 * i + 20), sin_filo=True)
    if D: [C.pon(bm_tubo([Ma @ Vector((.018 * math.cos(a), .018 * math.sin(a), -.030)), Ma @ Vector((.1000 * math.cos(a), .1000 * math.sin(a), -.018))], .0050, 7), MA) for a in (math.radians(45 + 90 * i) for i in range(4))]
    cuenta(o, 'helice')
    # ---- faros, defensas, cubierta
    for s in (-1, 1):
        C.pon(bm_torno([(0, -.070), (.016, -.068), (.034, -.052), (.0455, -.024), (.0465, .002)] if D else [(.010, -.060), (.0465, -.006)], o.n(10, 26, 44)), RO, T(s * .1185, .4900, .177) @ R('X', -90), sin_filo=True); o.faro(s, .1185, .177, LA, 1, -4, y=.498); D and [C.pon(bm_tubo([(s * .1185 + .0470 * math.cos(a), .520, .177 + .0470 * math.sin(a)), (s * .1185 + .0470 * math.cos(a), .470, .177 + .0470 * math.sin(a))], .0032, 5), LA) for a in ()]
        o.luz(h(s * .120, .135), normal(h, s * .120, .135), .0170, 'M_FaroRojo', LA)
    o.parachoque(1, .100, .512, LA, tope=RO, k=.90); o.parachoque(-1, .094, .498, LA, tope=RO, k=.85)
    zd = lambda x, y, d=0: Q.techo(x, y, d)                              # cubierta de madera y barandas
    for y0, y1 in ((-.330, -.185), (.095, .235)):
        o.parche(C, zd, 0, (y0 + y1) / 2, .150, y1 - y0, .030, 'M_Madera', lambda x, y: (y * 1.6, x * 3), nu=o.n(0, 5, 8), nv=o.n(0, 2, 3), n0=(3, 1), d=.0030); o.marco(C, zd, 0, (y0 + y1) / 2, .152, y1 - y0 + .002, .030, .0050, CR, .0020, n=o.n(0, 5, 8))
    if D:
        for s in (-1, 1): Pb = [zd(s * .088, y, .034) for y in (.225, .160, .100)]; C.pon(bm_tubo([zd(s * .088, .232, .002)] + Pb + [zd(s * .088, .092, .002)], .0036, 6), LA, sin_filo=True); C.pon(bm_tubo([zd(s * .088, .160, .001), Pb[1]], .0030, 5), LA); Pb = [zd(s * .088, y, .034) for y in (-.195, -.255, -.315)]; C.pon(bm_tubo([zd(s * .088, -.188, .002)] + Pb + [zd(s * .088, -.322, .002)], .0036, 6), LA, sin_filo=True); C.pon(bm_tubo([zd(s * .088, -.255, .001), Pb[1]], .0030, 5), LA)
    Mz = T(0, -.262, zd(0, -.262).z + .016); flotador(o, E, Mz, .036, .0145, RO, CR); rnd = random.Random(2)
    cuenta(o, 'final')
    return o.ruedas(rin=RO, banda=CR, tapa=LA, radios=o.n(5, 6, 6))
NO_ = 'M_Pupila'
BUSES['Batiscafo'] = Batiscafo
if __name__ == '__main__': principal()
