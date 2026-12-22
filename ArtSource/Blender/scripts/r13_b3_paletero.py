# -*- coding: utf-8 -*-
"""Paletero: el carrito de helados. Cono gigante acostado sobre el techo, helado derretido chorreando, toldos de rayas, pinguinos paleteros en la ventana, paletas, campanita y ringlete."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota3 import *
FL.INTERIOR['Paletero'] = ('#E8568E', '#6FE0BE', '#FFE39A', '#E89A5A', '#FFF3DC')
CR, FR, ME, VA, CH, CE, CI, PI_, TX, LU, NG, AM = ['M_Pa' + q for q in ('Crema', 'Fresa', 'Menta', 'Vainilla', 'Choco', 'Cereza', 'Cielo', 'Pinguino')] + ['M_Paletero', 'M_PaLuz', 'M_Pupila', 'M_RuSol']; BA = 'M_PaBarquillo'
def helado(o, p, mat, P, r, eje, sem, falda=True):
    """bola de helado: cara batida con surcos y falda irregular hacia -eje"""
    D = o.D; n = o.n(10, 26, 52) if r > .03 else o.n(6, 14, 22); M = Matrix.Translation(Vector(P)) @ base_z(Vector(eje)); rnd = random.Random(sem); F = [rnd.uniform(0, 6.28) for _ in range(6)]
    bm = esfera(r, n, round(n * .6))
    for v in bm.verts:
        c = v.co / r; a = math.atan2(c.y, c.x); v.co *= 1 + o.n(0, .020) * (math.sin(5 * a + 3 * c.z + F[0]) * (1 - c.z * c.z) + .7 * math.sin(9 * c.z + 2 * a + F[1]))
    p.pon(bm, mat, M, sin_filo=True)
    if falda:
        k, m = o.n(10, 36, 80), o.n(3, 6, 14); A = []; bm = bmesh.new()
        for i in range(k):
            a = PI2 * i / k; w = 1 + .10 * math.sin(5 * a + F[2]) + .07 * math.sin(8 * a + F[3]); q = .5 + .5 * math.sin(7 * a + F[4])
            A.append([bm.verts.new(((r * .93 + r * .16 * w * math.cos(g)) * math.cos(a), (r * .93 + r * .16 * w * math.cos(g)) * math.sin(a), -r * .34 + r * (.13 + (.12 * q if math.sin(g) < 0 else 0)) * math.sin(g))) for g in (PI2 * (j + .5) / m for j in range(m))])
        for i in range(k):
            for j in range(m): bm.faces.new((A[i][j], A[(i + 1) % k][j], A[(i + 1) % k][(j + 1) % m], A[i][(j + 1) % m]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); p.pon(bm, mat, M, sin_filo=True, fantasma=True)
    return M
def chispitas(o, p, M, r, n, sem, a1=78, L=.020, mats=(FR, AM, CI, CR, ME)):
    rnd = random.Random(sem); ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        t = math.acos(1 - (1 - math.cos(math.radians(a1))) * (i + .5) / n); a = i * ga + sem; N_ = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))); q = M @ T(*(N_ * (r * 1.012))) @ base_z(N_) @ R('Z', rnd.uniform(0, 180)); p.pon(capsula([q @ Vector((-L / 2, 0, 0)), q @ Vector((L / 2, 0, 0))], .0042 if o.D else .0058, o.n(3, 5, 9), o.n(1, 1, 3)), mats[i % len(mats)], sin_filo=True, fantasma=True)
def paleta(o, p, M, k, mats, muerde=True, palo=True):
    """paleta de palo: de pie en el plano XZ de M, la punta hacia +Z, altura 2.1k"""
    n = o.n(3, 8, 16); c = [(-.50, 0), (.50, 0)] + ([(.50, 1.06), (.38, 1.08), (.31, 1.20), (.19, 1.22), (.13, 1.34), (.02, 1.38), (.04, 1.59)][:: 1 if o.D else 2] + [(.50 * math.cos(a), 1.10 + .50 * math.sin(a)) for a in (math.pi * (.52 + .48 * i / n) for i in range(n + 1))] if muerde else [(.50 * math.cos(a), 1.10 + .50 * math.sin(a)) for a in (math.pi * i / (2 * n) for i in range(2 * n + 1))])
    cz = [0] + [1.55 * i / len(mats) for i in range(1, len(mats))]; bm = macizo([(x * k, z * k) for x, z in c], .34 * k, .075 * k if o.D else 0, 0, not o.D)
    for z in cz[1:]: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, z * k, 0), plane_no=(0, 1, 0))
    p.pon(bm, lambda f: mats[min(len(mats) - 1, int(max(0, f.calc_center_median().y) / k / 1.55 * len(mats)))], M @ R('X', 90))
    if o.D: [p.pon(capsula([M @ Vector((x * k, s * .172 * k, .22 * k)), M @ Vector((x * k, s * .172 * k, (1.06 if x < 0 else .92) * k))], .035 * k, 6, 2), CR, sin_filo=True, fantasma=True) for x in (-.18, .18) for s in (-1, 1)]
    if palo: p.pon(capsula([M @ Vector((0, 0, .1 * k)), M @ Vector((0, 0, -.62 * k))], .085 * k, o.n(4, 8, 12), o.n(1, 2, 4)), BA, sin_filo=True)
def pinguino(o, p, M, gorro=ME, trato=0, s=1, e=.80):
    """paletero de medio cuerpo en la ventana. M: filo del mostrador, +Y hacia afuera, +Z arriba; e = tamano"""
    D = o.D; P = lambda *q: M @ (Vector(q) * e); g = M.to_3x3().to_4x4(); b = lambda mat, q, r, es=(1, 1, 1), gi=None, n=(6, 14, 32): bola(o, p, mat, P(*q), r * e, es, g @ (gi or Matrix()), n); Me = M @ S(e); rr = lambda *q: [v * e for v in q]
    b(PI_, (0, -.002, .030), .0460, (1.0, .82, 1.06)); b(CR, (0, .010, .026), .0400, (.84, .82, 1.02), n=(5, 12, 28))
    b(PI_, (0, .006, .086), .0420, (1.06, .94, .94)); [b(CR, (q * .0150, .0130, .0800), .0280, (.82, .98, .95), n=(4, 11, 26)) for q in (-1, 1)]; D and [b(FR, (q * .0265, .0335, .0720), .0075, (1, .5, .7), n=(0, 8, 16)) for q in (-1, 1)]
    for q in (-1, 1): ojo(o, p, P(q * .0150, .0370, .0905), M.to_3x3() @ Vector((q * .22, 1, .05)), .0115 * e, None, mira=(-q * 6, 0), ap=48, plano=.8, n=(5, 12, 22))
    b('M_RuCoral', (0, .0470, .0750), .0115, (1.25, 1.15, .62), n=(4, 10, 22))
    if D: p.pon(bm_torno([(.0260, -.004), (.0290, 0), (.0260, .004)], o.n(0, 18, 34)), FR, Me @ T(0, .004, .0545) @ S(1, .92, 1), sin_filo=True); [b(FR, (q * .0085, .0330, .0530), .0078, (1.1, .6, .9), R('Y', q * 24), n=(0, 8, 16)) for q in (-1, 1)]
    Mg = Me @ T(0, .004, .1175) @ R('X', -6) @ R('Y', s * 5) @ S(1.08, 1, 1); ng = o.n(6, 18, 34); p.pon(bm_torno([(.0335, -.006), (.0350, .004), (.0345, .012), (.0330, .014)] if D else [(.0345, -.004), (.0345, .013)], ng), gorro, Mg, sin_filo=True); p.pon(bm_torno([(.0335, .012), (.0350, .024), (.0250, .029), (0, .027)] if D else [(.0340, .012), (.0300, .027), (0, .028)], ng), CR, Mg, sin_filo=True)
    # aletas: una ofrece el helado, la otra se apoya en el mostrador
    brazo(o, p, PI_, [P(s * .036, .006, .050), P(s * .060, .024, .034), P(s * .064, .046, .040)], rr(.0145, .0135, .0100), (4, 8, 16), (1, 3, 8)); h = Vector((s * .0650, .0520, .046)) * e
    if trato == 0: paleta(o, p, M @ T(*h) @ T(0, 0, .010) @ R('Y', s * 12), .0320 * e, (AM, FR, FR), True)
    else:
        Mc = M @ T(*h) @ R('Y', s * 12) @ S(e) @ T(0, 0, -.020); p.pon(bm_torno([(.0035, 0), (.0180, .042), (.0160, .044), (0, .044)], o.n(6, 12, 22)), BA, Mc, sin_filo=True); helado(o, p, FR, Mc @ Vector((0, 0, .054)), .0205 * e, Mc.to_3x3() @ Vector((0, 0, 1)), 3, False); bola(o, p, CH, Mc @ Vector((0, 0, .080)), .0160 * e, n=(6, 12, 22)); bola(o, p, CE, Mc @ Vector((0, 0, .098)), .0062 * e, n=(4, 8, 16))
    brazo(o, p, PI_, [P(-s * .036, .006, .050), P(-s * .056, .018, .026), P(-s * .050, .034, .008)], rr(.0145, .0135, .0100), (4, 8, 16), (1, 3, 8))
def toldo(o, p, s, ya, yb, z0, x0, x1, dz, n, cae=.020):
    """toldo de rayas con faldon de ondas; con cara de abajo"""
    D = o.D; m = o.n(1, 2, 5); k = o.n(2, 4, 10); w = (yb - ya) / n
    for i in range(n):
        for lado in o.n((1,), (1, -1)):
            bm = bmesh.new(); e = 0 if lado > 0 else -.0035; F = []
            for j in range(m + 1): t = j / m; x = x0 + (x1 - x0) * t; z = z0 - dz * (t ** 1.25) + e; F.append([bm.verts.new((s * x, ya + w * (i + q / k), z)) for q in range(k + 1)])
            F.append([bm.verts.new((s * (x1 + .0015 + (0 if lado > 0 else -.0035)), ya + w * (i + q / k), z0 - dz - cae * (.45 + .55 * math.sin(math.pi * q / k) ** .6))) for q in range(k + 1)])
            for a, b in zip(F, F[1:]): [bm.faces.new((a[q], a[q + 1], b[q + 1], b[q])) for q in range(k)]
            bm.normal_update(); z = sum(f.normal.z * f.calc_area() for f in bm.faces)
            if z * lado < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
            p.pon(bm, (FR, CR)[i % 2], fantasma=True, ao=1 if lado > 0 else .72)
    D and [p.pon(bm_tubo([(s * (x0 - .004), y, z0 - .060), (s * (x1 - .006), y, z0 - dz - .004)], .0030, 6), 'M_GrLaton') for y in (ya + .010, yb - .010)]
def goteo(o, p, mat, z0, gotas, base=.010, K=(44, 204, 400), d=.0095, tope=None):
    """faldon de helado derretido alrededor del casco: gotas = [(u, ancho, largo)] con u en vueltas (0 = centro del frente, por el lado +X)"""
    K = K[o.D]; N = o.niv
    def anillo(z):
        i = max(k for k in range(len(N)) if N[k][0] <= z + 1e-6); a, b = N[i], N[min(i + 1, len(N) - 1)]; t = (z - a[0]) / max(1e-6, b[0] - a[0]); v = [a[k] + (b[k] - a[k]) * t for k in range(1, 6)]; q = [Vector((x, y)) for x, y in o.corte(*v, o.comba)]; L = [0]
        for c, e in zip(q, q[1:] + q[:1]): L.append(L[-1] + (e - c).length)
        return q + q[:1], L, z
    def punto(A, u): q, L, z = A; t = (u % 1) * L[-1]; i = min(len(q) - 2, max(k for k in range(len(q)) if L[k] <= t + 1e-9)); return q[i].lerp(q[i + 1], (t - L[i]) / max(1e-9, L[i + 1] - L[i]))
    zz = [z0 + .004 - .0105 * i for i in range(18)]; AN = [anillo(z) for z in zz]; per = AN[0][1][-1]; filas = ((0, -.002), (.0, 1), (.5, 1.0), (.82, 1.25), (.97, .95), (1.0, .2)) if o.D == 1 else ((0, -.002), (.0, .9), (.35, 1.0), (.65, 1.12), (.85, 1.3), (.95, 1.1), (.995, .7), (1.0, .1)) if o.D else ((0, .5), (.75, 1.1), (1.0, .3))
    bm = bmesh.new(); G = []
    for i in range(K):
        u = i / K; l = base
        for c, w, h in gotas: e = ((u - c + .5) % 1 - .5) * per / w * 2; l = max(l, base + (h - base) * max(0, 1 - e * e) ** .56) if abs(e) < 1 else l
        if tope: l = min(l, tope(punto(AN[0], u)))
        fila = []
        for t, q in filas:
            z = z0 - l * t; j = min(len(zz) - 2, max(0, int((zz[0] - z) / .0105))); a, b = punto(AN[j], u), punto(AN[j + 1], u); P = a.lerp(b, (zz[j] - z) / .0105); a2, b2 = punto(AN[j], u - .004), punto(AN[j], u + .004); tn = (b2 - a2).normalized(); nn = Vector((-tn.y, tn.x)); nn = nn if nn.dot(P - Vector((0, max(-.35, min(.30, P.y))))) > 0 else -nn; grueso = d * (q if q > 0 else 0) * (1 if t < .6 else min(1, .6 + l / .05)) + min(0, q); Q_ = P + nn * grueso; fila.append(bm.verts.new((Q_.x, Q_.y, z)))
        G.append(fila)
    for i in range(K):
        for j in range(len(filas) - 1): bm.faces.new((G[i][j], G[(i + 1) % K][j], G[(i + 1) % K][j + 1], G[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.dot(Vector((f.calc_center_median().x, f.calc_center_median().y, 0))) * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    p.pon(bm, mat, sin_filo=True, fantasma=True)

def Paletero(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; o.MI, o.MF = 'M_PaleteroInterior', 'M_PaleteroFrente'; zr = .4350
    N = [(.060, .150, .430, -.470, .080, .060, 'M_Hierro'), (.078, .178, .470, -.484, .110, .090, ME), (.104, .1870, .488, -.494, .120, .095, ME), (.150, .1900, .498, -.498, .125, .100, ME), (.215, .1910, .498, -.499, .125, .100, ME), (.2620, .1900, .486, -.498, .125, .100, ME), (.2625, .1895, .4855, -.4975, .125, .100, CR), (.300, .1880, .462, -.495, .122, .100, CR), (.345, .1862, .440, -.491, .118, .100, CR), (.400, .1840, .418, -.486, .112, .100, CR), (zr, .1820, .402, -.482, .108, .100, FR)]
    if not D: N = [N[i] for i in (0, 2, 3, 5, 7, 10)]
    bm = o.casco(N + o.techo(zr, .182, .402, -.482, .108, .100, .052, .062, .080, .062, FR, n=o.n(3, 7, 13), comba=.008), comba=.022); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras; te = lambda x, y, d=0: Q.techo(x, y, d); cuenta(o, 'casco')
    o.cinturon(.2640, o.n(.0078, .0066), FR, .0026, 6)
    dr = random.Random(11); gotas = []; u = .012
    while u < .995: w = dr.uniform(.058, .084) * o.n(1.5, 1); gotas.append((u, w, dr.uniform(.028, .046) if len(gotas) % 2 else dr.uniform(.060, .098))); u += (w * .86) / 2.05
    YA, YB, zm, zt = -.330, .130, .2980, .4020
    tope = lambda P: .013 if abs(P.x) > .150 and YA - .030 < P.y < YB + .030 else .042 if abs(P.x) > .150 and .15 < P.y < .34 else .028 if P.y > .38 and abs(P.x) < .130 else 1
    goteo(o, C, FR, zr + .003, gotas, tope=tope); cuenta(o, 'goteo')
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        costado(s, f, o, C, -.430, .390, .0960, .2560, (YD, YT), .1195, TX, lambda y, z: ((y + .440) / .84 * 1500 / 2048, 1 - (300 - (z - .096) / .166 * 300) / 1024), o.n((4, 2), (6, 2)), nu=o.n(0, 13, 16), nv=o.n(0, 6, 8), d=o.n(.0040, .0030))
        for y0 in (YD, YT): o.paso(FR, s, y0)
        # ventana de despacho, mostrador y toldo
        yc, w = (YA + YB) / 2, YB - YA; zc = (zm + zt) / 2; ha = zt - zm; o.parche(V, f, yc, zc, w, ha, .018, LU, lambda y, z: ((500 + (y - yc) / w * 984) / 2048, 1 - (435 - (z - zc) / ha * 246) / 1024), nu=o.n(0, 8, 12), nv=o.n(0, 3, 4), n0=(2, 1), d=.0014); o.marco(C, f, yc, zc, w + .006, ha + .006, .020, .0058, ME, .0014, n=o.n(0, 5, 7))
        xb = abs(f(yc, zm, 0).x); C.pon(extruye(contorno_redondo(.052, w + .030, .014, o.n(1, 4, 7)), .0120, .0035 if D else 0, 0, not D), CR, T(s * (xb + .010), yc, zm - .004)); D and [C.pon(macizo([(0, 0), (.026, 0), (0, -.030)], .008, .002, 0, False), FR, T(s * (xb - .002), y, zm - .010) @ S(s, 1, 1) @ R('X', 90)) for y in (YA + .030, yc, YB - .030)]
        toldo(o, E, s, YA - .014, YB + .014, zr - .001, .182, .2400, .014, o.n(7, 9), .017)
        cuenta(o, 'toldo'); pinguino(o, E, Matrix.Translation(Vector((s * (xb + .010), yc + .030, zm - .004))) @ Matrix(((0, s, 0, 0), (-s, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ R('Z', s * 22), (ME, CI)[s > 0], int(s > 0), s)
        cuenta(o, 'pinguino')
        if D:                                               # copa con chispas y servilletero sobre el mostrador
            Mk = T(s * (xb + .014), yc - .120, zm + .002); C.pon(bm_torno([(.0110, 0), (.0120, .003), (.0040, .008), (.0040, .016), (.0160, .026), (.0185, .040), (.0165, .040)], o.n(0, 16, 26)), CI, Mk, sin_filo=True); helado(o, C, VA, Mk @ Vector((0, 0, .044)), .0155, (0, 0, 1), 8, False); bola(o, C, CE, Mk @ Vector((0, 0, .0615)), .0050, n=(0, 10, 16)); C.pon(bm_tubo([Mk @ Vector((.006, 0, .046)), Mk @ Vector((.016, .004, .074))], .0030, 6), BA)
            for i, (c, c2) in enumerate(((VA, FR), (CH, CR))): Mk = T(s * (xb + .014), yc + .128 + .040 * i, zm + .002); C.pon(bm_torno([(.0120, 0), (.0165, .030), (.0150, .030), (0, .026)], o.n(0, 14, 24)), c, Mk); C.pon(bm_torno([(.0165, .030), (.0175, .034), (.0120, .038), (0, .039)], o.n(0, 14, 24)), c2, Mk, sin_filo=True)
        cuenta(o, 'mostrador')
        # ventanilla del que maneja
        o.ventana(f, .252, .3470, .124, .098, .026, ME, nu=4)
        o.faro(s, .1185, .177, CR); o.luz(g(s * .1500, .2300, .001), normal(g, s * .1500, .2300), .0120, 'M_FaroNaranja', FR)
        for z, m_, r in ((.2300, 'M_FaroRojo', .0170), (.1780, 'M_FaroNaranja', .0135)): o.luz(h(s * .1480, z), normal(h, s * .1480, z), r, m_, CR)
        n = o.n(12, 30, 50); yf = Q.frente(s * .1185, .177).y - .006; D and C.pon(bm_tubo([(s * .1185 + .0500 * (1 + .060 * math.cos(9 * a)) * math.cos(a), yf + .004, .177 + .0500 * (1 + .060 * math.cos(9 * a)) * math.sin(a)) for a in (PI2 * i / (n * 2) for i in range(n * 2))], .0055, 6, cerrado=True), FR, sin_filo=True)
    cuenta(o, 'costados')
    # ---- frente
    o.parche(V, g, 0, .3450, .286, .112, .040, o.MF, lambda x, z: o.uvf(x * .92, z + .020), nu=o.n(0, 10, 18), nv=o.n(0, 4, 7), n0=(4, 1), d=.0020); o.marco(C, g, 0, .3450, .290, .116, .042, .0062, ME, .0024, n=o.n(0, 5, 7), seg=o.n(2, 6, 9), lado=3); D and [o.limpia(s, .030, .2960, .076, .334) for s in (-1, 1)]
    Mm = mira_a(g(0, .2160, .0035), normal(g, 0, .2160)); n = o.n(12, 30, 48); disco(C, Mm, .0380, n, TX, (570, 775, 179), comba=.004); C.pon(bm_torno([(.0375, -.004), (.0415, -.002), (.0415, .004), (.0375, .006)] if D else [(.0420, -.004), (.0370, .005)], n), FR, Mm)
    bo = [(-.066, .1420), (-.036, .1260), (0, .1215), (.036, .1260), (.066, .1420)]; C.pon(capsula([g(v.x, v.y, .0030) for v in suave([(a, b, 0) for a, b in bo], o.n(1, 4, 7))], .0068, o.n(4, 9, 14), o.n(1, 2, 4)), FR, sin_filo=True, fantasma=True); D and [bola(o, C, FR, g(s * .0690, .1440, .003), .0095, (1, .6, 1), n=(0, 12, 18)) for s in (-1, 1)]
    o.parachoque(1, .092, .512, CR, tope=FR); o.parachoque(-1, .092, .510, CR, tope=FR); o.bajos(.25, .82)
    za, zb, xa = .1330, .3700, .128; o.parche(C, h, 0, (za + zb) / 2, 2 * xa, zb - za, .030, TX, lambda x, z: ((1250 - x / xa * 236) / 2048, 1 - (480 - (z - (za + zb) / 2) / (zb - za) * 334) / 1024), nu=o.n(0, 9, 12), nv=o.n(0, 6, 8), n0=(2, 2), d=o.n(.004, .0014)); o.marco(C, h, 0, (za + zb) / 2, 2 * xa, zb - za, .030, .0056, ME, .0010, n=o.n(0, 5, 7)); D and (C.pon(bm_tubo([h(.108, .270, .004), h(.108, .268, .018), h(.108, .228, .018), h(.108, .226, .004)], .0042, 7), 'M_GrLaton'), [C.pon(bm_caja(.030, .012, .012, .003, 2), 'M_GrLaton', Matrix.Translation(h(-.126, z, .004))) for z in (.190, .310)])
    cuenta(o, 'frente')
    # ---- cono gigante acostado
    A = Vector((0, -.5050, .5360)); B = Vector((0, .0300, .5860)); ej = (B - A).normalized(); L = (B - A).length; Mc = Matrix.Translation(A) @ base_z(ej); rb = .1120; n = o.n(14, 40, 66); m = o.n(2, 8, 12); per = [(.0120 + (rb - .0120) * t, L * t) for t in (i / m for i in range(m + 1))]; faja(C, Mc, per, n, TX, (1512, 2, 2046, 534)); C.pon(bm_torno([(0, -.010), (.0075, -.007), (.0120, 0)] if D else [(0, -.008), (.0120, 0)], o.n(6, 14, 22)), BA, Mc, sin_filo=True)
    C.pon(bm_torno([(rb - .002, L - .046), (rb + .0075, L - .042), (rb + .0125, L - .020), (rb + .0135, L + .004), (rb + .0060, L + .008), (rb - .010, L + .002)] if D else [(rb - .002, L - .046), (rb + .0120, L - .030), (rb + .0135, L + .006), (rb - .010, L + .004)], n), BA, Mc, sin_filo=True)
    D and [C.pon(bm_tubo([Mc @ Vector(((rb + .0105) * math.cos(a), (rb + .0105) * math.sin(a), L - .038)), Mc @ Vector(((rb + .0145) * math.cos(a), (rb + .0145) * math.sin(a), L + .002))], .0042, 5), BA, sin_filo=True) for a in (PI2 * i / 18 for i in range(18))]
    c1, c2, c3 = B + ej * .030, B + ej * .030 + Vector((0, .1400, .0130)), B + ej * .030 + Vector((0, .2580, .0230)); e1 = (c2 - c1).normalized(); M1 = helado(o, E, ME, c1, .1130, ej, 1); M2 = helado(o, E, CH, c2, .1020, e1, 2); M3 = helado(o, E, VA, c3, .0860, (c3 - c2).normalized(), 3)
    chispitas(o, E, Matrix.Translation(c2) @ R('X', 8), .1020, o.n(9, 22, 44), 4, 74, .021, (FR, AM, CI, CR, ME))
    if D:                                                   # pedacitos de chocolate en la menta
        rnd = random.Random(8)
        for i in range(o.n(0, 15, 24)): a, t = rnd.uniform(0, PI2), rnd.uniform(.1, 1.25); v = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a) * .9 - .25, math.cos(t))).normalized(); E.pon(bm_caja(.016, .011, .008), CH, Matrix.Translation(c1 + v * .1120) @ base_z(v) @ R('Z', rnd.uniform(0, 180)), fantasma=True)
    # salsa de fresa sobre la vainilla y la cereza
    k = o.n(12, 40, 64); ms = o.n(2, 6, 9); r3 = .0860; Ms = Matrix.Translation(c3) @ R('X', -8); bs = bmesh.new(); tp = bs.verts.new((0, 0, r3 * 1.055)); W = []
    for i in range(k): a = PI2 * i / k; am = math.radians(58 + 16 * math.sin(4 * a + .6) + 9 * math.sin(7 * a)); W.append([bs.verts.new(Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))) * r3 * e) for t, e in [(am * (j + 1) / ms, 1.055) for j in range(ms)] + [(am * 1.03, .99)]])
    for i in range(k): b = (i + 1) % k; bs.faces.new((tp, W[i][0], W[b][0])); [bs.faces.new((W[i][j], W[i][j + 1], W[b][j + 1], W[b][j])) for j in range(ms)]
    bmesh.ops.recalc_face_normals(bs, faces=bs.faces); E.pon(bs, FR, Ms, sin_filo=True, fantasma=True); Pc = Ms @ Vector((0, 0, r3 + .0150)); bola(o, E, CE, Pc, .0250, (1, 1, .94), n=(9, 22, 36)); E.pon(bm_tubo(suave([Pc + Vector((0, 0, .019)), Pc + Vector((.004, -.010, .038)), Pc + Vector((.016, -.026, .048))], o.n(1, 4, 7)), .0030, o.n(3, 6, 9)), 'M_MnSelva', sin_filo=True)
    Mb = Matrix.Translation(c2 + Vector((-.046, -.030, .072))) @ R('Y', -26) @ R('X', 14); nb = o.n(7, 18, 28); rayado(E, [Mb @ Vector((0, 0, z)) for z in (-.02, .012, .032, .052, .072, .092)], [.0145] * 6, nb, lambda i: (BA, CH)[i % 2]) if D else E.pon(bm_tubo([Mb @ Vector((0, 0, -.02)), Mb @ Vector((0, 0, .092))], .0150, nb), BA, sin_filo=True)
    cuenta(o, 'cono')
    # ---- paletas de pie en las esquinas de atras
    for s in (-1, 1): z = te(s * .128, -.345).z; paleta(o, E, T(s * .132, -.345, z + .030) @ R('Y', s * 12) @ R('Z', 90 + s * 18), .0880, ((CI, CR, FR), (AM, 'M_RuCoral', FR))[s > 0], s < 0)
    # ---- letrero, campanita y ringlete
    o.letrero(T(0, .4020, .4780) @ R('X', 90 - 8) @ R('Y', 180), .148, .060, .060, FR, CR, r=.020)
    xk, yk = .1340, .3150; zk = te(xk, yk).z; P = suave([(xk, yk, zk - .012), (xk, yk - .002, zk + .050), (xk, yk + .004, zk + .096), (xk, yk + .026, zk + .112), (xk, yk + .050, zk + .100)], o.n(1, 4, 8)); E.pon(bm_tubo(P, .0052, o.n(4, 8, 12)), 'M_GrLaton', sin_filo=True); nk = o.n(9, 24, 38); Mk = T(xk, yk + .050, zk + .098) @ R('X', 8); E.pon(bm_torno([(.0020, .003), (.0120, -.002), (.0190, -.014), (.0215, -.034), (.0270, -.046), (.0330, -.052), (.0320, -.056), (.0240, -.050), (0, -.040)] if D else [(0, .002), (.0190, -.014), (.0215, -.034), (.0330, -.054), (0, -.044)], nk), 'M_GrLaton', Mk, sin_filo=True); bola(o, E, CE, Mk @ Vector((0, 0, -.0580)), .0090, n=(5, 12, 20)); D and [E.pon(bm_tubo(suave([(xk, yk + .047, zk + .104), (xk + q * .022, yk + .050, zk + .118), (xk + q * .028, yk + .050, zk + .100), (xk, yk + .050, zk + .102)], 5), .0035, 6), FR, sin_filo=True) for q in (-1, 1)]
    xk = -.1340; zk = te(xk, yk).z; E.pon(bm_tubo([(xk, yk, zk - .012), (xk, yk + .004, zk + .100)], .0052, o.n(4, 8, 12)), CR, sin_filo=True); Mv = T(xk, yk + .012, zk + .098) @ R('Z', 14) @ R('X', -90 + 10); na = 4 if not D else 6
    for i in range(na):
        Ma = Mv @ R('Z', 360 * i / na); q = [(0, 0, .002), (.050, -.004, .002), (.046, .034, .004), (.020, .030, .012)]; bm = bmesh.new(); v = [bm.verts.new(a) for a in q]; c = bm.verts.new((.030, .012, .0130)); [bm.faces.new((v[j], v[(j + 1) % 4], c)) for j in range(4)]; bm.normal_update(); E.pon(bm, (FR, AM, CI, ME, 'M_RuCoral', VA)[i], Ma); bm = bmesh.new(); bm.faces.new([bm.verts.new(a) for a in q[::-1]]); bm.normal_update(); E.pon(bm, (FR, AM, CI, ME, 'M_RuCoral', VA)[i], Ma, ao=.7)
    bola(o, E, CE, Mv @ Vector((0, 0, .0110)), .0090, n=(5, 12, 20)); cuenta(o, 'adornos')
    W = o.ruedas(rin=FR, banda=CR, tapa=FR)
    for w, (sg, y) in zip(W, ((-1, YD), (1, YD), (-1, YT), (1, YT))): x = sg * (XR if D else .1665); disco(w, T(x, y, RR) @ R('Y', 90 * sg) @ T(0, 0, .0290), .0490 if D else .0520, o.n(10, 28, 48), TX, (190, 775, 178), comba=.0190)
    return W
BUSES['Paletero'] = Paletero
if __name__ == '__main__': principal()
