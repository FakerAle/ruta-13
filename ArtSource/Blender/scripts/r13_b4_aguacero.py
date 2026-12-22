# -*- coding: utf-8 -*-
"""Aguacero, el bus de agua: pecera que da la vuelta, olas por los lados, una ola grande que lo empuja y un pececito en su pecera del techo."""
from r13_flota3 import *
from r13_b3_batiscafo import pez as pez_
from r13_b4_candela import px, piel
AG, LU, OL, ES, PE, MA, CR, VI = 'M_Aguacero', 'M_AgLuz', 'M_AgOla', 'M_AgEspuma', 'M_AgPerla', 'M_AgMar', 'M_AgCoral', 'M_AgVidrio'
PZ_ = (0, .092, .118)                        # centro de la pecera (sobre el techo se le suma la altura)
def rampa_ola(t): return px(1250, 622 + 326 * min(1, max(0, t)))
def cresta_perfil(k=1):
    """corte de una ola que rompe: (y, z, t de color); nace atras, sube y se enrosca hacia adelante"""
    return [(q[0] * k, q[1] * k, q[2]) for q in ((-.150, .000, .98), (-.128, .070, .80), (-.092, .132, .60), (-.040, .172, .40), (.014, .182, .22), (.058, .164, .10), (.082, .128, .02), (.076, .096, .00), (.058, .100, .06), (.052, .124, .14), (.026, .138, .26), (-.010, .126, .40), (-.034, .096, .52), (-.046, .056, .68), (-.044, .000, .95))]
def ola3d(o, p, M, ancho, k, n, caida=.55, sem=1):
    """ola maciza: el corte se barre a lo ancho y baja hacia las puntas"""
    pr = cresta_perfil(); Q = [(a[0], a[1], a[2]) for a in pr]; S_ = suave([(y, z, t) for y, z, t in Q], o.n(1, 3, 6)); 
    if not o.D: S_ = [Vector(Q[i]) for i in (0, 2, 4, 5, 6, 7, 9, 11, 12, 14)]
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []; r = random.Random(sem)
    for i in range(n + 1):
        u = 2 * i / n - 1; e = 1 - (1 - caida) * abs(u) ** 2.2; dy = -.050 * u * u; wv = 1 + .035 * math.sin(u * 7 + sem); A.append([(bm.verts.new((u * ancho / 2 * (1 - .05 * (v.y / .18) ** 2), (v.x + dy) * k * (.75 + .25 * e), v.y * k * e * wv)), (.5, v.z)) for v in S_])
    y_c = max(range(len(S_)), key=lambda j: S_[j].y); largo = [0]; ua = lambda fila: fila[0][0].co.x / .372
    for q0, q1 in zip(S_, S_[1:]): largo.append(largo[-1] + math.hypot(q1.x - q0.x, q1.y - q0.y) * k)
    for a, b in zip(A, A[1:]):
        for (x, y) in zip(range(len(S_) - 1), range(1, len(S_))):
            f = bm.faces.new((a[x][0], b[x][0], b[y][0], a[y][0]))
            lomo = (S_[x].z + S_[y].z) / 2 > .24 and x < y_c; f.material_index = int(lomo)
            for l, (w, uu, i_) in zip(f.loops, ((a[x], ua(a), x), (b[x], ua(b), x), (b[y], ua(b), y), (a[y], ua(a), y))): l[luv].uv = (1 - largo[i_] * 1.9, uu * 1.05 + .5) if lomo else rampa_ola(w[1][1])
    for a in (A[0], A[-1]):
        f = bm.faces.new([w[0] for w in a])
        for l in f.loops: l[luv].uv = rampa_ola(1 - min(1, l.vert.co.z / (.18 * k)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); p.pon(bm, lambda f: OL if f.material_index == 1 else AG, M, uv=None, sin_filo=True)
    return lambda u, t=.5: M @ Vector((u * ancho / 2, (.082 - .050 * u * u) * k * (.75 + .25 * (1 - (1 - caida) * abs(u) ** 2.2)), .118 * k * (1 - (1 - caida) * abs(u) ** 2.2)))
def espuma(o, p, P, r, n=(5, 8, 18), mat=ES): bola(o, p, mat, P, r, (1, 1, .92), n=n)
def Aguacero(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D
    N = [(.064, .150, .440, -.470, .070, .060, 'M_Hierro'), (.080, .176, .474, -.486, .080, .070, MA), (.1050, .1890, .492, -.499, .090, .075, MA), (.1052, .1895, .4925, -.4995, .090, .075, AG), (.150, .1935, .500, -.503, .092, .078, AG), (.215, .1950, .502, -.504, .094, .080, AG), (.296, .1930, .492, -.501, .094, .080, AG), (.3150, .1922, .487, -.500, .094, .080, AG), (.3152, .1922, .4869, -.500, .094, .080, LU), (.375, .1895, .462, -.495, .094, .080, LU), (.4348, .1858, .432, -.487, .094, .080, LU), (.4350, .1858, .432, -.487, .094, .080, PE), (.462, .1820, .414, -.482, .092, .078, OL)]
    if not D: N = [N[i] for i in (0, 3, 5, 8, 11, 12)]
    bm = o.casco(N + o.techo(.462, .1820, .414, -.482, .092, .078, .064,   .062, .084, .054, OL, n=o.n(2, 7, 14), comba=.006), comba=.020); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras
    # pinturas que dan la vuelta: el mar abajo y la pecera a la altura de las ventanas
    L = 2 * .1935 + .500 + .503
    for m, za, zb, y0, al in ((AG, .3151, .100, 256, 350), (LU, .4349, .3151, 0, 250)):
        i = C.mat(m)
        for f in C.bm.faces:
            if f.material_index == i:
                c0 = f.calc_center_median(); adel = c0.y > -.05
                for l in f.loops: c = l.vert.co; q = (abs(c.x) + .5 - c.y) if adel else (.1935 + .5 - c.y + max(0, .1935 - abs(c.x))); l[C.uv].uv = (q / L, 1 - (y0 + 1 + (al - 2) * min(1, max(0, (za - c.z) / (za - zb)))) / 1024)
    i = C.mat(OL)
    for f in C.bm.faces:
        if f.material_index == i:
            for l in f.loops: c = l.vert.co; k = max(0, .526 - c.z); l[C.uv].uv = (-c.y * 1.25 + (k if c.y < 0 else -k) * .9, (c.x + math.copysign(k, c.x)) * 1.5 + .5)
    o.cinturon(.4640, o.n(.0074, .0064), PE, .0010, 6)
    o.cinturon(.3150, o.n(.0084, .0074), PE, .0016, 7); o.cinturon(.4350, o.n(.0070, .0060), PE, .0016, 6)
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        # parales de la pecera (seis ventanas grandes) con remaches de perla
        for i in range(o.n(6, 7)): y = .318 - (.130 if not D else .1085) * i * (1 if D else .98); C.pon(bm_tubo([f(y, z, .0030) for z in o.n((.316, .434), (.316, .375, .434), (.316, .345, .375, .405, .434))], o.n(.0062, .0056), o.n(3, 7, 10)), PE, sin_filo=True)
        # guardabarros de ola: cresta de espuma que se enrosca hacia atras
        for y0 in (YD, YT):
            o.paso(PE, s, y0, per=[(.1010, -.004), (.1015, .008), (.1070, .0150), (.1160, .0155), (.1235, .0100), (.1260, -.002)])
            k = o.n(4, 9, 10)
            for j in range(k):                                       # bolitas de espuma montadas en la aleta
                a = math.radians(18 + 150 * j / (k - 1)); r = .0125 + .0085 * math.sin(math.pi * j / (k - 1)) + .0025 * ((j * 7) % 3); espuma(o, C, f(y0 + .124 * math.cos(a), RR + .124 * math.sin(a), .0060), r, n=(5, 7, 16))
            # rizo: la ola se va hacia atras y se enrosca
            ce, rz = (y0 - .148 if y0 > 0 else y0 - .150, .172), .030
            if ce[0] > -.47:
                P = [f(y0 - .098, .152, .006), f(y0 - .120, .190, .009), f(y0 - .150, .206, .010)] + [f(ce[0] + rz * (1 - .55 * t) * math.cos(math.radians(100 + 300 * t)), ce[1] + rz * (1 - .55 * t) * math.sin(math.radians(100 + 300 * t)), .010) for t in (i / o.n(4, 8) for i in range(o.n(5, 9)))]
                brazo(o, C, ES, P, (.0135, .0145, .0120, .0105, .0095, .0085, .0075, .0060), n=(4, 8, 14), seg=(1, 3, 6))
        # faros de escafandra con perlas
        o.faro(s, .1185, .177, mat=PE, k=1.06, gx=-6, y=.503)
        if D: Mf = T(s * .1185, g(s * .1185, .177, 0).y - .002, .177) @ R('X', -90); [bola(o, C, CR, Mf @ Vector((.0545 * math.cos(PI2 * i / 8 + .39), .0545 * math.sin(PI2 * i / 8 + .39), .004)), .0062, n=(0, 9, 16)) for i in range(8)]
        o.luz(Q.frente(s * .166, .2560), (normal(g, s * .166, .2560) + Vector((0, .3, 0))).normalized(), .0100, 'M_FaroNaranja', PE)
        for z, m_, r in ((.2380, 'M_FaroRojo', .0200), (.1800, 'M_FaroNaranja', .0150)): o.luz(h(s * .1480, z), normal(h, s * .1480, z), r, m_, PE)
        o.espejo(s, .384, .405, .150, mat=PE, forma=(.048, .060, .022), dz=.020)
    # ---- parabrisas de una sola pieza (careta de buzo)
    w, al, z = .300, .112, .3780; c = contorno_redondo(w, al, .044, o.n(2, 7, 12)); o.parche(V, g, 0, z, w, al, .044, LU, lambda x, zz: px(350 - x / w * 660, 620 + 158 - (zz - z) / al * 312), cont=c, nu=18, nv=7, d=.0032, n0=(6, 2)); o.marco(C, g, 0, z, w, al, .044, .0074, PE, .0026, n=7, cont=[(a * 1.035, b * 1.09) for a, b in c])
    for s in (-1, 1): D and o.limpia(s, .040, .3265, .096, .372)
    # ---- frente: bigote de espuma y concha con perla (boca del bus)
    if True:
        n = o.n(7, 9, 11); per = [(0, 0)] + [((.092 + .010 * abs(math.cos(n * a / 1.0 * .5 * 2))) * math.sin(a), (.092 + .010 * abs(math.cos(n * a))) * math.cos(a)) for a in (math.radians(-78 + 156 * i / o.n(8, 36, 80)) for i in range(o.n(9, 37, 81)))]
        Mc = mira_a(g(0, .1330, .004), (0, 1, .10)); bm = bmesh.new(); v0 = bm.verts.new((0, .002, .004)); m = o.n(8, 36, 80); r_ = o.n(1, 3, 6); A_ = []
        for j in range(1, r_ + 1): t = j / r_; A_.append([bm.verts.new((t * x, t * y, .004 + (.020 * math.sin(math.pi * min(1, t * .78 + .12)) - .004 * t) * (1 + .22 * math.cos(2 * n * math.atan2(x, max(1e-6, y))) * t))) for x, y in per[1:]])
        for a, b in zip(A_[0], A_[0][1:]): bm.faces.new((v0, b, a))
        for X, Y in zip(A_, A_[1:]): [bm.faces.new((X[i], X[i + 1], Y[i + 1], Y[i])) for i in range(len(X) - 1)]
        bm.normal_update()
        if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        C.pon(bm, CR, Mc, sin_filo=True); 
        if D: [C.pon(bm_tubo([Mc @ Vector((r * math.sin(a), r * math.cos(a), .0070 + .0205 * math.sin(math.pi * min(1, r / .092 * .78 + .12)))) for r in (.020, .045, .070, .088)], .0032, 6), ES, sin_filo=True) for a in (math.radians(q) for q in (-60, -40, -20, 0, 20, 40, 60))]
        bola(o, C, PE, Mc @ Vector((0, .010, .022)), .0215, n=(8, 18, 30))
    o.parachoque(1, .094, .516, PE, tope=CR); o.parachoque(-1, .094, .516, PE, tope=CR)
    # ---- atras: escotilla con la tortuga
    w, al, z = .196, .110, .2280; cc = contorno_redondo(w, al, .040, o.n(2, 7, 12)); o.parche(V, h, 0, z, w, al, .04, LU, lambda x, zz: px(930 - x / w * 400, 620 + 115 - (zz - z) / al * 222), cont=cc, nu=6, nv=4, d=.0020, n0=(2, 1)); o.marco(C, h, 0, z, w, al, .04, .0070, PE, .0016, n=6, cont=[(a * 1.05, b * 1.09) for a, b in cc])
    if D: [bola(o, C, CR, h(a * 1.05, z + b * 1.09, .0050), .0052, n=(0, 9, 14)) for a, b in cc[::2]]
    o.bajos(.25, .82); cuenta(o, 'casco')
    # ---- techo: la gran ola que rompe hacia adelante
    zt = Q.techo(0, -.26).z; Mo = T(0, -.300, zt - .022); lab = ola3d(o, E, Mo, .372, 1.18, o.n(6, 18, 44), .60)
    k = o.n(5, 15, 15); rnd = random.Random(6)
    for i in range(k): u = -.90 + 1.80 * i / (k - 1); P = lab(u); r = (.0250 if D else .0290) * (1 - .30 * abs(u)) * rnd.uniform(.80, 1.12); espuma(o, E, P + Vector((0, -.002, rnd.uniform(-.004, .010))), r, n=(5, 7, 18))
    for i in range(o.n(5, 9, 9)): m = o.n(5, 9, 9); u = -.86 + 1.72 * i / (m - 1); c_ = 1 - .40 * abs(u) ** 2.2; P = Mo @ Vector((u * .186 * .95, (-.012 - .050 * u * u) * 1.18 * (.75 + .25 * c_), .1790 * 1.18 * c_)); bola(o, E, ES, P, (.0300 if D else .0330) * (1 - .25 * abs(u)) * (1.12 if i % 2 else .86), (1, 1.25, .46), R('X', 8), n=(5, 9, 16))
    # olitas a los lados del techo que vienen detras de la grande
    for s in (-1, 1):
        for j, (y, kk) in enumerate(((-.070, .52), (.060, .40), (.170, .30))[:o.n(2, 3)]): zz = Q.techo(s * .142, y).z; ola3d(o, E, T(s * .146, y, zz - .012) @ R('Z', s * -12), .064, kk, o.n(3, 8, 14), .55, j + 3)
    cuenta(o, 'olas')
    # ---- pecera con arena, coral y algas; el pececito va aparte para que nade
    zp = Q.techo(0, PZ_[1]).z - .004; Mp = T(0, PZ_[1], zp); n = o.n(12, 30, 56); r = .104
    E.pon(bm_torno([(.098, -.004), (.100, .010), (.090, .018), (.086, .026), (.080, .028)] if D else [(.100, -.004), (.096, .014), (.080, .026)], n), PE, Mp)
    if D: [bola(o, E, CR, Mp @ Vector((.0965 * math.cos(PI2 * i / 12), .0965 * math.sin(PI2 * i / 12), .0085)), .0064, n=(0, 9, 14)) for i in range(12)]
    E.pon(bm_torno([(.078, .024), (.060, .034), (.030, .040), (0, .042)], n), 'M_CvAmarillo' if False else 'M_Arena', Mp, uv=6)
    rnd = random.Random(2)
    for x, y, hh, m_ in ((-.040, -.026, .070, 'M_CvRosa'), (.044, -.022, .054, 'M_CvNaranja')):
        for a, l in ((0, 1), (32, .72), (-34, .66)): brazo(o, E, m_, [Mp @ Vector((x, y, .032)), Mp @ Vector((x + .4 * hh * math.sin(math.radians(a)) * l, y, .032 + hh * .55 * l)), Mp @ Vector((x + .75 * hh * math.sin(math.radians(a)) * l, y - .004, .032 + hh * l))], (.0078, .0070, .0062), n=(4, 8, 14), seg=(1, 3, 6))
    for x, y, hh, f_ in ((-.060, .010, .080, 0), (.062, .014, .092, 1.5))[:o.n(1, 2)]: cinta3(o, E, [Mp @ Vector((x + .007 * math.sin(f_ + t * 5), y, .030 + hh * t)) for t in (0, .25, .5, .75, 1)], .013, 'M_CvVerde', (1, .3, 0))
    # vidrio: esfera achatada con boca y borde de espuma
    pg = [(.0800, .0280)] + [(r * math.cos(a), .1040 + r * .92 * math.sin(a)) for a in (math.radians(-46 + 112 * i / o.n(5, 14, 24)) for i in range(o.n(6, 15, 25)))]; V.pon(bm_torno(pg, n), VI, Mp, sin_filo=True); rb, zb = pg[-1]
    E.pon(bm_torno([(rb - .006, zb - .002), (rb + .006, zb - .003), (rb + .010, zb + .005), (rb + .002, zb + .010), (rb - .006, zb + .006)] if D else [(rb - .004, zb - .003), (rb + .009, zb + .002), (rb - .004, zb + .009)], n), PE, Mp, sin_filo=True)
    # agua adentro: tapa clara un poco mas abajo del borde
    za = zb - .030; ra = r * math.cos(math.asin((za - .1040) / (r * .92))) - .002; V.pon(bm_torno([(ra, za), (ra * .6, za + .002), (0, za + .003)], n), VI, Mp, sin_filo=True)
    # reflejo del vidrio: dos gajos claros
    for a0, a1, b0, b1 in ((104, 160, 37, 50), (112, 122, 24, 32)):
        bm = bmesh.new(); kx = o.n(3, 8, 16); A_ = [[bm.verts.new(((r + .0015) * math.cos(math.radians(b)) * math.cos(math.radians(a)), (r + .0015) * math.cos(math.radians(b)) * math.sin(math.radians(a)), .1040 + (r + .0015) * .92 * math.sin(math.radians(b)))) for b in (b0 + (6 if i in (0, kx) else 0), b1 - (6 if i in (0, kx) else 0))] for i, a in ((i, a0 + (a1 - a0) * i / kx) for i in range(kx + 1))]
        [bm.faces.new((x[0], y[0], y[1], x[1])) for x, y in zip(A_, A_[1:])]; bm.normal_update()
        if sum(f.normal.dot(f.calc_center_median() - Vector((0, 0, .104))) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        V.pon(bm, ES, Mp, sin_filo=True, fantasma=True)
    pc = Mp @ Vector((0, .004, .1000)); o.D == 1 and print('R13 sitio pez', tuple(round(q, 4) for q in pc), 'cresta', tuple(round(q, 4) for q in lab(0)), tuple(round(q, 4) for q in lab(.9)), 'boca', tuple(round(q, 4) for q in Mp @ Vector((0, 0, zb)))); w = Pieza('Pez', pc); pez3(o, w, T(*pc), 1.28); cuenta(o, 'pecera')
    # letrero de caracol y gorrito de lluvia: sombrilla cerrada no; una estrella de mar
    o.letrero(T(0, .3660, .5120) @ R('X', 90 + 10) @ R('Y', 180), .146, .058, .070, MA, PE, r=.028)
    for s in (-1, 1): e = [(a, b) for a, b in estrella(.026, .52, 5, math.radians(90 + s * 14))]; P = Q.techo(s * .118, .300); placa_c(o, E, Matrix.Translation(P + Vector((0, 0, .004))) @ base_z(Vector((s * .5, .7, 1))), e, .012, CR if s > 0 else 'M_CvNaranja', .004, n=(1, 3, 5))
    cuenta(o, 'fin'); return o.ruedas(rin=PE, banda=OL, tapa=CR, radios=o.n(0, 6)) + [w]
def pez3(o, p, M, k):
    """pececito naranja de franjas blancas nadando hacia adelante (+Y), con cola y aletas; pieza aparte que mueve EfectosBus"""
    D = o.D; P = lambda *q: M @ Vector([c * k for c in q]); g = M.to_3x3().to_4x4(); NA, BL = 'M_CvNaranja', 'M_CvBlanco'; n = o.n(7, 16, 36); per = [(0, -.052), (.012, -.047), (.023, -.032), (.0310, -.012), (.0330, .008), (.0300, .026), (.0210, .041), (.0100, .049), (0, .051)]
    pr = [(q.x, q.y) for q in suave([(a, b, 0) for a, b in per], o.n(1, 3, 5))]; pr = [(max(0, a), b) for a, b in pr]
    p.pon(bm_torno(pr, n), lambda f: BL if any(a < f.calc_center_median().z / 1 < b for a, b in ((-.0265, -.0165), (.0105, .0215))) else NA, M @ S(k * .78, k, k * 1.02) @ R('X', -90), sin_filo=True)
    for s in (-1, 1): ojo(o, p, P(s * .0165, .0310, .0100), M.to_3x3() @ Vector((s * .92, .55, .20)), .0115 * k, None, mira=(-s * 14, 0), ap=42, n=(6, 14, 24))
    p.pon(bm_tubo([P(.0100 * math.sin(a), .0470 - .003 * abs(math.sin(a)), -.0085 - .0040 * math.cos(a)) for a in (math.radians(q) for q in (-80, -40, 0, 40, 80))], .0022 * k, o.n(3, 6, 10)), PU, sin_filo=True)
    Mv = M @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))          # plano YZ
    placa_c(o, p, Mv @ T(-.047 * k, 0, 0), [(a * k, b * k) for a, b in ((.004, .006), (-.018, .022), (-.044, .036), (-.040, .012), (-.030, 0), (-.040, -.012), (-.044, -.034), (-.018, -.020), (.004, -.006))], .0080 * k, 'M_CvAmarillo', .0026 * k, n=(1, 3, 6))
    placa_c(o, p, Mv, [(a * k, b * k) for a, b in ((.018, .026), (.006, .050), (-.014, .056), (-.022, .044), (-.028, .022))], .0074 * k, 'M_CvAmarillo', .0024 * k, n=(1, 3, 6))
    for s in (-1, 1): placa_c(o, p, M @ T(s * .024 * k, .006 * k, -.010 * k) @ R('Y', s * 28) @ S(s, 1, 1), [(a * k, b * k) for a, b in ((-.002, .008), (.020, .006), (.036, -.010), (.030, -.022), (.008, -.012), (-.002, -.006))], .0060 * k, 'M_CvAmarillo', .0020 * k, n=(1, 3, 5))
BUSES['Aguacero'] = Aguacero
