# -*- coding: utf-8 -*-
"""Los seis buses de la flota: Brisa, Chiva, Orbita, Mirador, Lucero y Niebla. Cada uno con su propia silueta."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota import *
def sm(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def normal(f, u, z): return (f(u, z, .03) - f(u, z, 0)).normalized()
def D_(o): return bool(o.D)
def tabla_surf(o, M, L, W, g, mats, curva=.10):
    """tabla de surf: lenteja con quilla levantada y franja al centro"""
    nx, ny = o.n((4, 8), (8, 18), (16, 44)); bm = bmesh.new(); lm = bm.faces.layers.int.new('mat'); up = []; dn = []
    for j in range(ny + 1):
        t = j / ny; w = W / 2 * max(.02, math.sin(math.pi * min(1, t * .97 + .03)) ** .60 * (1 - .22 * sm(.55, 1, t))); y = L * (t - .5); z = curva * L * (max(0, t - .55) ** 2 * 1.6 + max(0, .18 - t) ** 2)
        up.append([bm.verts.new((w * x, y, z + g * math.sqrt(max(0, 1 - x * x)) * (.35 + .65 * math.sin(math.pi * min(1, t * .94 + .05))))) for x in (2 * i / nx - 1 for i in range(nx + 1))]); dn.append([bm.verts.new((w * x, y, z - g * .55 * math.sqrt(max(0, 1 - x * x)))) for x in (2 * i / nx - 1 for i in range(nx + 1))])
    for A, s in ((up, 1), (dn, -1)):
        for j in range(ny):
            for i in range(nx):
                q = (A[j][i], A[j][i + 1], A[j + 1][i + 1], A[j + 1][i]); f = bm.faces.new(q if s > 0 else q[::-1]); c = abs((i + .5) / nx * 2 - 1); t = (j + .5) / ny; f[lm] = 1 if c < (.26 if nx > 4 else .5) and s > 0 else (2 if t > .80 or (t < .13) else 0)
    k = bm.faces.layers.int.get('mat'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); o.E.pon(bm, lambda f: mats[f[k]], M, uv=1, sin_filo=D_(o))
def rollo(o, M, r, L, mat, cinta='M_Cuero', n=2):
    k = o.n(7, 14, 28); o.E.pon(bm_torno([(0, -L / 2), (r * .55, -L / 2 - .002), (r * .95, -L / 2 + .004), (r, -L / 2 + .012), (r, L / 2 - .012), (r * .95, L / 2 - .004), (r * .55, L / 2 + .002), (0, L / 2)] if o.D else [(0, -L / 2), (r, -L / 2), (r, L / 2), (0, L / 2)], k), mat, M @ R('X', 90))
    if o.D: [o.E.pon(bm_torno([(r + .0005, -.006), (r + .0025, -.004), (r + .0025, .004), (r + .0005, .006)], k), cinta, M @ R('X', 90) @ T(0, 0, L * (.32 if n == 1 else .64) * (i - (n - 1) / 2) / max(1, n - 1))) for i in range(n)]
def flotador(o, p, M, R_, r, a='M_Coral', b='M_BarreraBlanca'):
    n, m = o.n((16, 5), (32, 10), (64, 18)); bm = bmesh.new(); lm = bm.faces.layers.int.new('mat'); A = [[bm.verts.new(((R_ + r * math.cos(PI2 * j / m)) * math.cos(PI2 * i / n), (R_ + r * math.cos(PI2 * j / m)) * math.sin(PI2 * i / n), r * math.sin(PI2 * j / m))) for j in range(m)] for i in range(n)]
    for i in range(n):
        for j in range(m): f = bm.faces.new((A[i][j], A[(i + 1) % n][j], A[(i + 1) % n][(j + 1) % m], A[i][(j + 1) % m])); f[lm] = int((i + n // 16) % (n // 4) < n // 8)
    p.pon(bm, lambda f: a if f[lm] else b, M, sin_filo=True)
def sombrero(o, M, r, mats=('M_Canasto', 'M_Caucho')):
    n = o.n(10, 26, 48); o.E.pon(bm_torno([(0, -.002), (r * .98, .004), (r, .008), (r * .80, .004), (r * .52, .006), (r * .47, .014), (r * .43, .038), (r * .34, .046), (r * .16, .041), (0, .042)] if o.D else [(0, 0), (r, .008), (r * .50, .006), (r * .42, .040), (0, .045)], n), mats[0], M, uv=lambda c, n: (math.atan2(c.y, c.x) / PI2 * 2, c.z * 4)); o.E.pon(bm_torno([(r * .520, .006), (r * .495, .0165), (r * .465, .0175)], n), mats[1], M)

# ==================================================================== BRISA: el bus de la costa
def Brisa(o):
    """marfil arriba, turquesa abajo, frente en V, ventanitas en la curva del techo, capota enrollada y tablas de surf"""
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; MA, TU, TE = 'M_BrisaMarfil', 'M_BrisaTurquesa', 'M_BrisaTecho'; ZB, ZT = .300, .446; o.MI, o.MF = 'M_BrisaInterior', 'M_BrisaFrente'
    def mapa(v):
        zb = ZB - .172 * max(0, 1 - abs(v.x) / .176) ** 1.10 * sm(.37, .455, v.y); z = v.z
        if .07 < z <= ZB: z = .07 + (z - .07) * (zb - .07) / (ZB - .07)
        elif ZB < z < .42: z = .42 - (.42 - z) * (.42 - zb) / (.42 - ZB)
        return Vector((v.x, v.y, z))
    o.mapa = mapa
    filas = [(.066, .158, .452, -.462, .070, .060, 'M_Hierro'), (.078, .176, .474, -.480, .085, .070, TU), (.095, .185, .484, -.488, .095, .075, TU)] + ([(.125, .189, .490, -.492, .100, .078, TU)] if D else []) + [(.170, .1905, .493, -.494, .102, .080, TU), (.235, .1910, .493, -.494, .102, .080, TU), (ZB, .1905, .490, -.493, .102, .080, MA), (.330, .1895, .484, -.491, .102, .080, MA)] + ([(.365, .1880, .475, -.488, .102, .080, MA)] if D else []) + [(.405, .1855, .463, -.484, .102, .080, MA), (ZT, .1820, .449, -.479, .102, .080, TE)]
    bm = o.casco(filas + o.techo(ZT, .1820, .449, -.479, .102, .080, .096, .118, .150, .110, TE, comba=.007), comba=.020); Q = o.Q = Forma(bm)
    o.cinturon(ZB, o.n(.0055, .0046), 'M_Cromo', .0012, 5)
    if D: o.cinturon(ZT, .0062, TE, .0028, 5); o.cinturon(.3205, .0020, TU, .0008, 4)
    y_v = [.300, .180, .060, -.060, -.180, -.300]
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        o.ventana(f, .3855, .386, .044, .092, .014, MA, riel=False, nu=3)
        for i, y in enumerate(y_v): o.ventana(f, y, .386, .100, .092, .020, MA)
        o.ventana(f, -.4030, .386, .062, .092, .020, MA, riel=False, nu=4)
        for i in range(7): y = .270 - .090 * i; (o.ventana if D else lambda f, y, z, w, h, r, m, uv=None, **k: o.parche(V, f, y, z, w, h, r, o.MI, uv))(f, y, .4925, .062, .026, .010, TE, uv=lambda y, z: ((y - Y0) / (Y1 - Y0), .86), riel=False, nu=2, nv=2, seg=4, goma=.0024, borde=.0018)      # claraboyas en la curva del techo
        for y0 in (YD, YT): o.paso(TU, s, y0)
        # la ola que corre por el costado
        n = o.n(26, 96, 180); P = lambda z0, a, fa: [(-.425 + .850 * i / n, z0 + a * math.sin(PI2 * (i / n) * 7 + fa)) for i in range(n + 1)]
        fi = lambda t: min(1, t / .09, (1 - t) / .09) ** .7; o.cinta(C, f, P(.2560, .0100, 0), lambda t: .0115 * max(.05, fi(t)), MA)
        if D: o.cinta(C, f, P(.2300, .0085, .9), lambda t: .0055 * max(.05, fi(t)), MA)
        # puerta doble de pasajeros (derecha) y junta del conductor
        if s > 0:
            for y in (.060, -.060): o.marco(C, f, y, .268, .116, .352, .016, .0026, 'M_Caucho', seg=3)
            for y in (.010, -.010): C.pon(bm_tubo([f(y, .286, .002), f(y, .282, .012), f(y, .222, .012), f(y, .218, .002)], .0032, o.n(3, 6)), 'M_Cromo')
            C.pon(bm_caja(.040, .220, .010, .003 if D else 0, 2), 'M_Hierro', T(.182, 0, .066))
            if D: C.pon(bm_caja(.026, .214, .004, .001, 1), 'M_Cromo', T(.194, 0, .0725))
        elif D: C.pon(bm_tubo([f(.352, z, .001) for z in (.215, .26, .30, .33)], .0018, 4), 'M_Caucho'); C.pon(bm_tubo([f(.365, .278, .002), f(.365, .278, .012), f(.385, .278, .012), f(.385, .278, .002)], .0030, 6), 'M_Cromo')
        if D:
            for i in range(6): C.pon(bm_tubo([f(-.372 - .011 * i, z, .0006) for z in (.315, .328)], .0016, 4), 'M_Hierro', ao=.7)                # tomas de aire del motor
        o.espejo(s, .418, .448, .162, forma=(.048, .048, .0235)); o.faro(s, .1185, .177)
        g = lambda x, z, d: Q.frente(x, z, d); o.luz(Q.frente(s * .1640, .2420), (normal(g, s * .1640, .2420) + Vector((0, .5, 0))).normalized(), .0105, 'M_FaroNaranja')
        h = Q.atras
        for z, m, r in ((.252, 'M_FaroRojo', .0165), (.205, 'M_FaroNaranja', .0125)): o.luz(h(s * .142, z), normal(h, s * .142, z), r, m)
        # parabrisas en dos hojas
        o.parche(V, g, s * .0790, .3860, .142, .102, .032, o.MF, lambda x, z: o.uvf(x * 1.02, z + .012), nu=9, nv=5, seg=6, d=.0016); o.marco(C, g, s * .0790, .3860, .147, .107, .034, .0046, 'M_Caucho', seg=5, n=5, lado=3)
        if D: o.marco(C, g, s * .0790, .3860, .158, .118, .038, .0026, 'M_Cromo', .0004, seg=5, lado=3); o.limpia(s, .040, .328, .096, .376)
    # ---- frente: emblema redondo con el 13, rejillas y letrero chico
    zE, rE = .2140, .0385; yE = max(Q.frente(x, z).y for x, z in ((0, zE), (0, zE - rE), (0, zE + rE), (rE, zE), (-rE, zE))); M = T(0, yE - .002, zE) @ R('X', 90) @ R('Y', 180); C.pon(bm_torno([(rE + .006, 0), (rE + .0055, .006), (rE + .001, .0085), (rE - .002, .005)], o.n(16, 40, 80)), 'M_Cromo', M)
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); bm.faces.new([bm.verts.new((x, y, .0052)) for x, y in cir(rE, o.n(16, 40, 80))])
    for l in bm.faces[:][0].loops: l[luv].uv = (.5 + l.vert.co.x / (2 * rE * 3.067), .5 + l.vert.co.y / (2 * rE))
    C.pon(bm, 'M_LetreroAlta', M, uv=None)
    if D:
        for i in range(3): z = .2780 + .0125 * i; C.pon(bm_tubo([Q.frente(x, z, .0012) for x in (-.052 - .010 * i, -.02, .02, .052 + .010 * i)], .0026, 6), 'M_Cromo')
    o.letrero(T(0, .4335, .4975) @ R('X', 90 + 16) @ R('Y', 180), .172, .066, .110, TU, r=.026)
    o.parachoque(1, .110, .510, MA); o.parachoque(-1, .112, .510, MA)
    if D: [C.pon(bm_tubo([(q.x, q.y, .110) for q in suave([(x, d * (y + .0075), 0) for x, y in ((-.187, .483), (-.163, .499), (-.11, .507), (0, .510), (.11, .507), (.163, .499), (.187, .483))], 4)], .0028, 5), 'M_Cromo') for d in (1, -1)]
    # ---- atras: luneta corrida, tapa del motor
    h = Q.atras; o.parche(V, h, 0, .388, .250, .084, .030, o.MI, lambda x, z: (.5 + x * .9, (z - Z0) / ZA), nu=10, seg=5); o.marco(C, h, 0, .388, .255, .089, .032, .0040, 'M_Caucho', seg=5, lado=3)
    if D:
        o.marco(C, h, 0, .210, .200, .120, .020, .0016, 'M_Caucho', seg=4)
        for i in range(6): C.pon(bm_tubo([h(x, .176 + .011 * i, .0010) for x in (-.070, 0, .070)], .0022, 5), 'M_Hierro', ao=.7)
        C.pon(bm_tubo([h(-.016, .252, .002), h(-.016, .252, .012), h(.016, .252, .012), h(.016, .252, .002)], .0032, 6), 'M_Cromo'); C.pon(bm_tubo([(-.12, -.30, .052), (-.12, -.44, .052), (-.12, -.515, .048)], .0075, 8), 'M_Cromo', ao=.8)
    o.bajos()
    # ---- capota de lona enrollada sobre los puestos de adelante
    n = o.n(4, 7)
    for i in range(n): y = .130 + .215 * i / (n - 1); rr_ = .0150 if D else .022; m = (MA, TU)[i % 2]; E.pon(bm_tubo([Q.techo(x, y, rr_ * .55) for x in (-.088, -.05, 0, .05, .088)], rr_, o.n(4, 10, 16), escala=[.8, 1, 1, 1, .8]), m, sin_filo=True)
    # ---- parrilla y carga de playa
    o.parrilla(-.385, .092, .134, (.570, .592, .614), mat='M_BrisaTecho' if D else 'M_Cromo', parales=6)
    tabla_surf(o, T(-.058, -.085, .642) @ R('Z', 1) @ R('Y', -27), .660, .128, .0140, ('M_BrisaTecho', TU, 'M_Coral')); tabla_surf(o, T(-.094, -.120, .622) @ R('Z', 2) @ R('Y', -33), .600, .118, .0130, ('M_Coral', MA, MA))
    E.pon(bm_caja(.100, .130, .070, .012 if D else .008, o.n(1, 3)), TU, T(.066, .020, .613)); E.pon(bm_caja(.104, .134, .022, .009 if D else .005, o.n(1, 3)), 'M_BarreraBlanca', T(.066, .020, .658))
    if D: E.pon(bm_tubo([(.020, -.030, .650), (.012, -.026, .634), (.012, .066, .634), (.020, .070, .650)], .0045, 8), 'M_Cromo'); [E.pon(bm_caja(.018, .006, .022, .002, 1), 'M_Cromo', T(.066 + x, .087, .644)) for x in (-.028, .028)]
    sombrero(o, T(.066, .018, .668 if D else .676) @ R('X', 6) @ R('Y', 5), .072, ('M_Paja', 'M_Coral'))
    o.canasta(T(.080, -.135, .576), .070, .048, .062, 6, 12, 3, False)
    for i, (x, y, z) in enumerate(((-.022, .012, .062), (.024, .016, .064), (.002, -.026, .066), (.004, .004, .094))[:o.n(3, 4)]): b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=o.n(1, 2, 3), radius=.0275); E.pon(b, 'M_Coco', T(.080 + x, -.135 + y, .576 + z) @ S(1, 1, 1.12), sin_filo=True)
    rollo(o, T(.078, -.262, .602) @ R('Z', 88), .024, .100, 'M_Coral', MA); rollo(o, T(.078, -.312, .600) @ R('Z', 92), .022, .100, MA, TU); rollo(o, T(.080, -.287, .640) @ R('Z', 86), .021, .096, TU, MA)
    # sombrilla cerrada, amarrada a la baranda derecha, y salvavidas atras
    k = o.n(6, 12, 24); P = [(.006, -.235), (.015, -.225), (.021, -.16), (.023, -.05), (.019, .08), (.008, .150), (.003, .165)]; bm = bm_torno(P, k); lm = bm.faces.layers.int.new('mat')
    for f in bm.faces: f[lm] = int(math.floor((math.atan2(f.calc_center_median().y, f.calc_center_median().x) / PI2 + .5) * k + .1)) % 2
    E.pon(bm, lambda f: 'M_Coral' if f[lm] else TE, T(.139, -.150, .636) @ R('X', -90), sin_filo=True); E.pon(bm_tubo([(.139, -.42, .636), (.139, .08, .636)], .0040, o.n(3, 6)), 'M_Madera')
    flotador(o, E, T(0, -.402, .604) @ R('X', 90) @ R('X', -12), .044, .0145)
    if D: o.cuerdas(((-.290, -.275), (-.060, -.075)), .136, .616, 'M_Rama')
    return o.ruedas(rin=MA, banda='M_BarreraBlanca', tapa='M_Cromo')
BUSES['Brisa'] = Brisa

# ==================================================================== CHIVA CAFETERA: camion de escalera pintado a mano
CH = lambda x0, y0, x1, y1: (lambda u, v: ((x0 + (x1 - x0) * u) / 2048, 1 - (y1 + (y0 - y1) * v) / 1024))      # recuadro de Chiva_C.png (px desde arriba) -> uv, v = 0 abajo
def cara(p, A, B, uvf, mat='M_Chiva', ao=1, hacia=None, fantasma=True):
    """tira de cuadros entre la linea A (abajo) y B (arriba); u corre por el largo"""
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A, B = [Vector(q) for q in A], [Vector(q) for q in B]; L = [0]
    for a, b in zip(A, A[1:]): L.append(L[-1] + max(1e-6, (b - a).length))
    va, vb = [bm.verts.new(q) for q in A], [bm.verts.new(q) for q in B]
    for i in range(len(A) - 1):
        f = bm.faces.new((va[i], va[i + 1], vb[i + 1], vb[i]))
        for l, (u, v) in zip(f.loops, ((L[i], 0), (L[i + 1], 0), (L[i + 1], 1), (L[i], 1))): l[luv].uv = uvf(u / L[-1], v, l.vert.co) if uvf.__code__.co_argcount >= 3 else uvf(u / L[-1], v)
    bm.normal_update()
    if hacia and sum((f.normal * f.calc_area() for f in bm.faces), Vector()).dot(Vector(hacia)) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    p.pon(bm, mat, uv=None, ao=ao, fantasma=fantasma)
def loft_y(o, secs, mat, n=None, ao=1, tapas=(True, True)):
    """capo y cuerpos a lo largo de Y: (y, medio ancho, z abajo, z arriba, exponente)"""
    n = n or o.n(8, 22, 40); bm = bmesh.new(); R_ = []
    for y, w, zb, zt, e in secs: R_.append([bm.verts.new((w * math.copysign(abs(math.cos(g)) ** e, math.cos(g)), y, zb + (zt - zb) * math.sin(g) ** e)) for g in (math.pi * i / n for i in range(n + 1))])
    for a, b in zip(R_, R_[1:]):
        for i in range(n): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    if tapas[0]: bm.faces.new(R_[0])
    if tapas[1]: bm.faces.new(R_[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); r = bm.copy(); o.C.pon(bm, mat, ao=ao); return r
def guardabarro(o, s, y0, z0, Rf, xi, xo, g0, g1, mat, rint=.1015):
    n = o.n(9, 26, 50); bm = bmesh.new(); A = []
    for i in range(n + 1):
        g = g0 + (g1 - g0) * i / n; r = Rf(g); c, q = math.cos(math.radians(g)), math.sin(math.radians(g)); xm = (xi + xo) / 2
        P = [(xi, r + .008), (xm, r + .012), (xo - .024, r + .008), (xo - .009, r + .001), (xo - .001, r - .012), (xo, rint + .010), (xo + .002, rint + .003), (xo - .003, rint), (xi, rint)] if o.D else [(xi, r + .010), (xo - .020, r + .009), (xo, r - .010), (xo, rint), (xi, rint)]
        A.append([bm.verts.new((s * x, y0 + rr * c, z0 + rr * q)) for x, rr in P])
    for a, b in zip(A, A[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(A[0]); bm.faces.new(A[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); r = bm.copy(); o.C.pon(bm, mat, ao=lambda c: .80 + .20 * min(1, max(0, (c.z - .07) / .10))); return r
def bombillo(o, p, co, r=.0062, mat='M_Bombillo'):
    if o.D: p.pon(bm_torno([(r * .5, r * 1.1), (r * .95, r * .5), (r, -r * .1), (r * .6, -r * .85), (0, -r * 1.1)], o.n(0, 7, 12)), mat, T(*co), sin_filo=True)
    else: b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=r * 1.15); p.pon(b, mat, T(*co), sin_filo=True)
def bugambilia_(o, pos, r, n, sem, hj):
    import r13_deco as DC
    if o.D: return DC.bugambilia(o.E, pos, r, n, sem, hj)
    rnd = random.Random(sem); B = Vector(pos)                  # tablero: petalos sueltos sin centro y hojas de cuatro triangulos
    for i in range(n + hj):
        t = (i % n + .5) / n; z = 1 - t * .95; a = i * 2.399963; q = math.sqrt(max(0, 1 - z * z)); v = Vector((q * math.cos(a), q * math.sin(a), z * .8 + .08))
        if i >= n: DC.pon_hoja(o.E, Matrix.Translation(B + v * r * .5) @ R('Z', math.degrees(a) - 90), r * .85, r * .5, 30, .4, 'M_HojaClara' if i % 2 else 'M_Hoja', ao=.85, filas=(0, .5, 1)); continue
        bm = bmesh.new(); c = bm.verts.new((0, 0, 0)); rr = r * .40; M = Matrix.Translation(B + v * r) @ R('Z', rnd.uniform(0, 360)) @ R('X', rnd.uniform(-38, 20))
        for k in range(5): b = PI2 * k / 5; w = [bm.verts.new((rr * m * math.cos(b + d), rr * m * math.sin(b + d), rr * h)) for m, d, h in ((.8, -.5, .24), (1.02, 0, .32), (.8, .5, .24))]; bm.faces.new((c, *w))
        o.E.pon(bm, 'M_Flor', M, uv=1, ao=rnd.uniform(.8, 1))
def Chiva(o):
    """trompa roja, parrilla cromada, costados abiertos con bancas, tableros pintados, corona de flores y carga de finca"""
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; RO, AM, AZ = 'M_ChivaRojo', 'M_ChivaAmarillo', 'M_ChivaAzul'; YA, YB, ZP0, ZP1, XP = .035, -.500, .124, .287, .190
    # ---- trompa y guardabarros
    capo = loft_y(o, [(.482, .058, .112, .286, .46), (.472, .076, .112, .300, .46), (.440, .088, .11, .309, .46), (.340, .108, .11, .315, .44), (.185, .140, .11, .318, .42)], RO)
    Rf = lambda g: .129 + (.034 * math.cos(math.radians(g)) ** 2 if g < 90 else -.004 * math.cos(math.radians(g)) ** 2); G = []
    for s in (-1, 1):
        G.append(guardabarro(o, s, YD, RR, Rf, .075, .192, -8, 187, RO))
        pod = bm_torno([(.0455, .062), (.0480, .046), (.0485, .020), (.0455, -.015), (.036, -.055), (.018, -.085), (0, -.090)] if D else [(.0465, .062), (.0485, .02), (.030, -.06), (0, -.09)], o.n(12, 28, 48)); C.pon(pod, RO, T(s * .1185, .432, .177) @ R('X', -90))
    o.Q = Forma(capo, *G)
    for s in (-1, 1): o.faro(s, .1185, .177, gx=-4, y=.492); o.luz(Vector((s * .150, .4275, .2110)), Vector((s * .25, .75, .60)).normalized(), .0090, 'M_FaroNaranja')
    # ---- parrilla de dientes, corona y filete del capo
    Mg = T(0, .484, .206) @ R('X', 90) @ R('Y', 180); C.pon(extruye(contorno_redondo(.132, .186, .030, o.n(2, 6, 12)), .016, .005 if D else .003, 0, not D), 'M_Cromo', Mg @ T(0, 0, -.004)); C.pon(bm_rect_redondo(.112, .164, .022, o.n(2, 5, 10)), 'M_Hierro', Mg @ T(0, 0, .0048), ao=.4)
    nb = o.n(5, 8); [C.pon(bm_caja(.114, .012 if not D else .010, .013 if not D else .0105, .0035 if D else 0, o.n(1, 2, 3)), 'M_Cromo', T(0, .4915, .206 - .070 + .140 * i / (nb - 1))) for i in range(nb)]
    C.pon(bm_caja(.012, .014, .166, .003 if D else 0, 2), 'M_Cromo', T(0, .4925, .206))
    C.pon(bm_tubo([(0, y, capo_z(y) + .001) for y in (.470, .430, .36, .28, .200)], .0040, o.n(3, 6), escala=[1.3, 1.1, 1, .9, .8]), 'M_Cromo')
    if D:
        C.pon(bm_torno([(.014, 0), (.013, .006), (.006, .012), (.005, .020), (0, .022)], 18), 'M_Cromo', T(0, .462, .304)); [C.pon(bm_tubo(suave([(s * .004, .466, .318), (s * .020, .452, .324), (s * .042, .430, .322)], 3), .0040, 6, escala=[1] * 3 + [.8] * 3 + [.4]), 'M_Cromo') for s in (-1, 1)]
        for s in (-1, 1):
            for i in range(5): y = .222 + .022 * i; C.pon(bm_tubo([o.Q.lado(s, y, z, .0012) for z in (.232, .252)], .0024, 5), 'M_Hierro', ao=.6)
    for s in (-1, 1): y0, y1, z0, z1 = .205, .425, .2585, .2880; o.parche(C, lambda y, z, d, s=s: o.Q.lado(s, y, z, d), (y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0, .010, 'M_Chiva', lambda y, z: CH(128, 960, 605, 1024)((y - y0) / (y1 - y0), (z - z0) / (z1 - z0)), nu=8, nv=3)
    # ---- cabina
    N = [(.095, .150, .186, .030, .030, .006, RO), (.112, .168, .200, .030, .032, .006, RO), (.200, .174, .206, .030, .034, .006, RO), (.298, .176, .208, .030, .036, .006, AM), (.308, .175, .206, .030, .036, .006, AM), (.380, .173, .198, .030, .036, .006, AM), (.466, .170, .188, .030, .036, .006, AM)]
    cab = o.casco(N if D else [N[0], N[2], N[3], N[6]], ruedas=None, comba=.010); q = o.Q; o.Q = Forma(cab)
    for s in (-1, 1):
        f = lambda y, z, d, s=s: o.Q.lado(s, y, z, d); g = lambda x, z, d: o.Q.frente(x, z, d); o.ventana(f, .112, .379, .102, .100, .016, AZ, riel=False, nu=3)
        o.parche(V, g, s * .0785, .380, .140, .112, .016, 'M_BusFrente', lambda x, z: o.uvf(x * 1.06, z + .006), nu=6, nv=3, seg=5, d=.0016); o.marco(C, g, s * .0785, .380, .146, .118, .018, .0046, 'M_Caucho', seg=4, n=5); D and o.marco(C, g, s * .0785, .380, .156, .128, .022, .0028, AZ, .0004, seg=4)
        o.parche(C, f, .114, .205, .092, .140, .014, 'M_Chiva', lambda y, z: CH(96, 16, 400, 432)((y - .068) / .092, (z - .135) / .140), nu=4, nv=4, d=.0012 if D else .0060); o.marco(C, f, .114, .205, .095, .143, .016, .0032, AM, .001 if D else .0050)
        if D: o.limpia(s, .030, .330, .092, .376); C.pon(bm_tubo([f(.064, .288, .002), f(.064, .288, .012), f(.084, .288, .012), f(.084, .288, .002)], .0032, 6), 'M_Cromo')
        C.pon(bm_caja(.056, .140, .014, .004 if D else 0, 2), 'M_Hierro', T(s * .164, .105, .074))                                                       # estribo
        if D: [C.pon(bm_caja(.050, .006, .004, .001, 1), 'M_Cromo', T(s * .164, .055 + .020 * i, .0825)) for i in range(6)]
        o.espejo(s, .206, .420, .160, forma=(.044, .078, .010))
    # ---- carroceria abierta: piso, tableros pintados, bancas y parales
    C.pon(bm_caja(.372, YA - YB, .016), 'M_ChivaBanco', T(0, (YA + YB) / 2, .116), uv=3); C.pon(bm_caja(.25, .34, .050), 'M_Hierro', T(0, -.20, .085), ao=.4)
    for s in (-1, 1):
        zl = lambda y: max(ZP0, RR + math.sqrt(max(0, .1060 ** 2 - (y - YT) ** 2)))
        for y0, y1, px, n in ((YA, -.165, (1042, 18, 1518, 430), 1), (-.165, -.385, (1554, 14, 2030, 432), o.n(10, 26, 44)), (-.385, YB, (618, 20, 918, 428), 1)):
            Y = [y0 + (y1 - y0) * i / n for i in range(n + 1)]; uvp = CH(*px); cara(C, [(s * XP, y, zl(y)) for y in Y], [(s * XP, y, ZP1) for y in Y], lambda u, v, co, y0=y0, y1=y1, uvp=uvp: uvp((co.y - y1) / (y0 - y1), (co.z - ZP0) / (ZP1 - ZP0)), hacia=(s, 0, 0), fantasma=False)
        C.pon(bm_caja(.004, YA - YB, ZP1 - .16), 'M_ChivaBanco', T(s * (XP - .008), (YA + YB) / 2, (ZP1 + .16) / 2), uv=3, ao=.9)
        A = [(s * (XP + .001), YT + .1060 * math.cos(math.pi * i / o.n(8, 24, 40)), RR + .1060 * math.sin(math.pi * i / o.n(8, 24, 40))) for i in range(o.n(8, 24, 40) + 1)]; A = [a for a in A if a[2] > .100]; C.pon(bm_tubo(A, .0062, o.n(3, 6, 10)), AM)
        for y0, y1, u0, u1 in ((YA, -.168, 0, 512), (-.382, YB, 640, 940)):                                                                           # faldon magenta
            C.pon(bm_caja(.012, y0 - y1, .026, .002 if D else 0, 1), AM, T(s * (XP - .003), (y0 + y1) / 2, .112)); cara(C, [(s * (XP + .0036), y, .1005) for y in (y0 - .003, y1 + .003)], [(s * (XP + .0036), y, .1235) for y in (y0 - .003, y1 + .003)], CH(u1, 836, u0, 892), hacia=(s, 0, 0))
        C.pon(bm_caja(.018, YA - YB + .008, .036, .003 if D else 0, 1), AM, T(s * (XP - .003), (YA + YB) / 2, ZP1 + .014)); cara(C, [(s * (XP + .0066), y, ZP1 + .001) for y in (YA, YB)], [(s * (XP + .0066), y, ZP1 + .027) for y in (YA, YB)], CH(1280, 706, 0, 766), hacia=(s, 0, 0))
        for y in (-.165, -.385) + ((YA - .004, YB + .004) if D else ()): C.pon(bm_tubo([(s * (XP + .001), y, max(ZP0, zl(y))), (s * (XP + .001), y, ZP1)], .0046, o.n(3, 6)), RO if y in (-.165, -.385) else AM)
        Yp = [YA - .008 + (YB - YA + .016) * i / o.n(4, 5) for i in range(o.n(5, 6))]
        for y in Yp:
            C.pon(bm_caja(.017, .017, .165, .004 if D else 0, 2), AM, T(s * .183, y, .390))
            if D: [C.pon(bm_torno([(.0125, -h_), (.0155, 0), (.0125, h_)], 12), m, T(s * .183, y, z)) for z, h_, m in ((.334, .006, RO), (.345, .004, AZ), (.452, .006, RO), (.441, .004, AZ))]
        for a, b in zip(Yp, Yp[1:]) if D else ():                                                                                                     # arquitos entre parales
            C.pon(bm_tubo([(s * .186, a + (b - a) * t, .466 - .022 * (abs(2 * t - 1) ** 2.2)) for t in (i / 8 for i in range(9))], .0045, 5), RO)
    for i in range(o.n(4, 5)):
        y = (Yp[i] + Yp[i + 1]) / 2 - .010; C.pon(bm_caja(.350, .062, .014, .003 if D else 0, 2), 'M_ChivaBanco', T(0, y, .228), uv=3); C.pon(bm_caja(.350, .012, .098, .003 if D else 0, 2), 'M_ChivaBanco', T(0, y - .036, .292) @ R('X', -8), uv=3)
        if D: [C.pon(bm_caja(.016, .052, .100), 'M_ChivaBanco', T(x, y, .172), ao=.6) for x in (-.15, .15)]; C.pon(bm_tubo([(-.170, y - .042, .346), (.170, y - .042, .346)], .0050, 6), 'M_Cromo')
    # ---- trasera pintada, escalera y luces
    cara(C, [(x, YB - .004, .105) for x in (-.188, .188)], [(x, YB - .004, .405) for x in (-.188, .188)], CH(2046, 450, 1410, 1004), hacia=(0, -1, 0), fantasma=False); C.pon(bm_caja(.376, .008, .300), AM, T(0, YB + .001, .255)); o.aro(C, [Vector((x, YB - .004, z)) for x, z in ((-.188, .105), (.188, .105), (.188, .405), (-.188, .405))], [Vector((0, -1, 0))] * 4, .0055, RO, 4 if D else 3)
    o.Q = Forma(bm_caja2(.376, .010, .300, T(0, YB, .255))); h = o.Q.atras
    for s in (-1, 1):
        for z, m, r in ((.150, 'M_FaroRojo', .0160), (.190, 'M_FaroNaranja', .0125)): o.luz(h(s * .160, z), Vector((0, -1, 0)), r, m)
        C.pon(bm_tubo([(s * .030 + .075, -.512, z) for z in (.130, .30, .545)], .0046, o.n(3, 6)), 'M_Cromo')
    for i in range(o.n(5, 9)): z = .160 + .350 * i / (o.n(5, 9) - 1); C.pon(bm_tubo([(.045, -.512, z), (.105, -.512, z)], .0038, o.n(3, 6)), RO)
    o.parachoque(-1, .092, .508, RO, k=.9, topes=False, w=.188)
    # ---- techo de colores
    T_ = o.techo(.487, .2030, .2390, -.5110, .055, .045, .030, .075, .075, .075, RO, n=o.n(2, 6, 12)); k = o.n(2, 6, 12)
    T_ = [q[:6] + ((AZ if i >= k - 1 else AM if i == k - 2 else RO),) for i, q in enumerate(T_)]
    tb = o.casco([(.466, .192, .228, -.500, .050, .040, 'M_ChivaTecho'), (.4664, .204, .240, -.512, .055, .045, AZ), (.4800, .2055, .2415, -.5135, .055, .045, AM), (.487, .2030, .2390, -.5110, .055, .045, RO)] + T_, ruedas=None, comba=.030, pon=False, ao=1)
    nb = o.n(6, 14, 14)
    for s in (-1, 1):
        for i in range(nb): y = .195 - .690 * i / (nb - 1); bombillo(o, F, (s * .2075, y, .4605))
        if D: C.pon(bm_tubo([(s * .2075, .195 - .690 * i / 26, .468 - (.0035 if i % 2 else 0)) for i in range(27)], .0014, 3), 'M_Caucho')
    # ---- corona pintada, franja roja y letrero
    nx = o.n(8, 22, 40); X = [-.186 + .372 * i / nx for i in range(nx + 1)]; yb = lambda x, z: .250 - .055 * (x / .186) ** 2 + (z - .48) * .16; al = lambda x: .484 + .034 + .072 * max(0, math.cos(math.pi / 2 * x / .190)) ** .8
    cara(C, [(x, yb(x, .484), .484) for x in X], [(x, yb(x, al(x)), al(x)) for x in X], lambda u, v, co: CH(576 + 430, 452, 576 - 430, 700)((co.x + .186) / .372, (co.z - .484) / .106), hacia=(0, 1, 0), fantasma=False); cara(C, [(x, yb(x, .484) - .014, .484) for x in X], [(x, yb(x, al(x)) - .014, al(x)) for x in X], lambda u, v: (u, v), AZ, hacia=(0, -1, 0), fantasma=False)
    C.pon(bm_tubo([(x, yb(x, al(x)) - .007, al(x) + .001) for x in X], .0088, o.n(4, 8)), AM); C.pon(bm_tubo([(x, yb(x, .484) - .004, .484) for x in X], .0060, o.n(3, 6)), AM)
    cara(C, [(x, yb(x, .441) - .002, .441) for x in X], [(x, yb(x, .481) - .002, .481) for x in X], CH(1120, 770, 160, 830), hacia=(0, 1, 0), fantasma=False); cara(C, [(x, yb(x, .441) - .002, .441) for x in X], [(x, yb(x, .441) - .050, .445) for x in X], lambda u, v: (u, v), RO, hacia=(0, 0, -1), fantasma=False); C.pon(bm_tubo([(x, yb(x, .441) - .004, .441) for x in X], .0046, o.n(3, 6)), AM)
    o.letrero(T(0, .2505, .4625) @ R('X', 90 - 6) @ R('Y', 180), .128, .056, .030, 'M_Caucho', AM, r=.017)
    for s in (-1, 1): o.luz(Vector((s * .158, yb(.158, .461) - .001, .461)), Vector((s * .35, 1, 0)).normalized(), .0110, 'M_Bombillo', AM)
    # ---- defensa cromada con flores y barra
    P = [(-.188, .452), (-.184, .474), (-.166, .492), (-.135, .502), (-.07, .5075), (0, .509)]; o.parachoque(1, .098, .509, 'M_Cromo', k=1.10, topes=False, placa=True, P=P); P2 = [(q.x, q.y) for q in suave([(x, y, 0) for x, y in P + [(-x, y) for x, y in P[-2::-1]]], o.n(1, 3, 6))]
    for x0, x1 in ((-.168, -.050), (.050, .168)): L = [(x, np.interp(x, [q[0] for q in P2], [q[1] for q in P2])) for x in (x0 + (x1 - x0) * i / o.n(2, 8) for i in range(o.n(3, 9)))]; cara(C, [(x, y + .0072, .0865) for x, y in L], [(x, y + .0072, .1095) for x, y in L], CH(320, 770, 0, 830), hacia=(0, 1, 0))
    if D: C.pon(bm_tubo(suave([(-.150, .500, .108), (-.150, .516, .124), (-.134, .518, .130), (0, .520, .131), (.134, .518, .130), (.150, .516, .124), (.150, .500, .108)], 3), .0052, 8), 'M_Cromo')
    o.bajos(.24, .80, .070)
    # ---- parrilla de madera y carga de la finca
    o.Q = Forma(tb); o.parrilla(-.470, .140, .160, (.540, .562, .584), mat=RO if not D else AM, tabla='M_Madera', parales=8, r=.0052)
    z = .546; o.canasta(T(-.045, .010, z), .098, .066, .088, 8, 14, 4); o.costal(T(.085, -.075, z + .064) @ R('X', 90) @ R('Z', 25), .050, .070, .046, 5, (.62,)); o.costal(T(-.010, -.246, z + .040) @ R('Z', 84) @ R('Y', 6), .050, .090, .040, 8, (-.5, .5)); o.maleta(T(.100, .060, z + .036) @ R('Z', 80), .110, .060, .070)
    M = T(-.062, -.168, z + .078) @ R('Z', -70) @ R('Y', -52); n = o.n(10, 28, 60); rr_ = .080                                                          # sombrero vueltiao
    prof = [(1, 0), (.93, .004), (.86, .003), (.79, .002), (.72, .001), (.65, .001), (.58, .002), (.50, .006), (.48, .024), (.46, .044), (.40, .058), (.26, .064), (0, .062)]; prof = prof if D else [prof[i] for i in (0, 2, 4, 6, 8, 10, 12)]
    bm = bmesh.new(); lm = bm.faces.layers.int.new('mat'); A = [[bm.verts.new((r * rr_ * math.cos(PI2 * j / n), r * rr_ * math.sin(PI2 * j / n), h_ + .014 * (abs(math.cos(PI2 * j / n)) ** 3) * max(0, r - .5) * 2)) for j in range(n)] for r, h_ in prof[:-1]]; t = bm.verts.new((0, 0, prof[-1][1]))
    for i, (a, b) in enumerate(zip(A, A[1:])):
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))[lm] = i % 2
    for j in range(n): bm.faces.new((A[-1][j], A[-1][(j + 1) % n], t))[lm] = len(A) % 2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.faces[:][-1].normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    E.pon(bm, lambda f: 'M_Caucho' if f[lm] else 'M_BarreraBlanca', M, sin_filo=True)
    import r13_deco as DC; E.pon(bm_torno([(.026, 0), (.036, .044), (.040, .048), (.034, .048), (0, .042)], o.n(8, 18, 32)), 'M_Teja' if 'M_Teja' in MATERIALES else 'M_Cuero', T(-.112, .095, z)); rnd = random.Random(8)
    for i in range(o.n(5, 9, 11)): t = i / o.n(4, 8, 10); DC.pon_hoja(E, T(-.112, .095, z + .040) @ R('Z', i * 137.5) @ T(0, .006, 0) @ R('Y', rnd.uniform(-10, 10)), .150 - .035 * t + rnd.uniform(-.01, .01), .052, 48 + 36 * t, .52 - .25 * t, 'M_HojaClara' if i % 3 else 'M_Hoja', ao=.82 + .18 * t, filas=(0, .4, 1) if not D else (0, .16, .42, .72, 1))
    for x, y, zz, r, n, sem, hj in ((-.110, -.415, .552, .078, o.n(12, 22, 34), 3, o.n(6, 24, 40)), (.110, -.385, .558, .073, o.n(12, 20, 30), 7, o.n(6, 20, 36)), (.005, -.440, .562, .064, o.n(8, 15, 24), 9, o.n(4, 16, 28))): bugambilia_(o, (x, y, zz), r, n, sem, hj)
    if D:
        for s, y0, sem in ((-1, -.455, 1), (1, -.405, 2), (1, -.445, 5)):                                                                             # guia que cae por la esquina
            rnd = random.Random(sem); P = suave([(s * .165, y0, .575), (s * .202, y0 - .008, .540), (s * .212, y0 - .010, .470), (s * .208, y0 - .006, .390)], 4); E.pon(bm_tubo(P, .0030, 4), 'M_HojaClara')
            for i, q in enumerate(P[2:]): DC.flor(E, q + Vector((s * .008, -.004, 0)), .0200 * rnd.uniform(.85, 1.1), sem * 50 + i); DC.pon_hoja(E, Matrix.Translation(q) @ R('Z', rnd.uniform(0, 360)), .040, .022, 10, .5, 'M_HojaClara', filas=(0, .4, 1))
        o.cuerdas(((-.262, -.250),), .160, .584)
    return o.ruedas(rin=RO, tapa='M_Cromo', radios=5 if D else 0)
def capo_z(y): return float(np.interp(y, (.185, .340, .440, .472, .482), (.318, .315, .309, .300, .286)))
def bm_caja2(x, y, z, M): b = bm_caja(x, y, z); b.transform(M); return b
BUSES['Chiva'] = Chiva

# ==================================================================== ORBITA 13: nave de pasajeros
def banda(p, f, ba, bb, nu, nv, mat, uv, d=.0012, ao=1):
    """superficie entre dos curvas (y, z) pegada al casco; devuelve los bordes"""
    n = lambda q, y: float(np.interp(y, [a[0] for a in q][::-1], [a[1] for a in q][::-1])); y0, y1 = ba[0][0], ba[-1][0]; bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); G = []
    for i in range(nu + 1):
        y = y0 + (y1 - y0) * i / nu; a, b = n(ba, y), n(bb, y); G.append([(y, b + (a - b) * j / nv) for j in range(nv + 1)])
    V_ = [[bm.verts.new(f(y, z, d)) for y, z in c] for c in G]
    for i in range(nu):
        for j in range(nv):
            q = bm.faces.new((V_[i][j], V_[i + 1][j], V_[i + 1][j + 1], V_[i][j + 1]))
            for l, (a, b) in zip(q.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[luv].uv = uv(*G[a][b])
    bm.normal_update(); h = f(*G[nu // 2][0], .05) - f(*G[nu // 2][0], 0)
    if sum((q.normal * q.calc_area() for q in bm.faces), Vector()).dot(h) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    p.pon(bm, mat, uv=None, ao=ao, sin_filo=True, fantasma=True); return [c[-1] for c in G], [c[0] for c in G]
def Orbita(o):
    """casco perla en gota, cupula oscura con cielo, banda violeta con estrellas, turbinas, aletas y discos de luz"""
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; PE, OS, VI, LC, LV = 'M_OrbitaPerla', 'M_OrbitaOscuro', 'M_OrbitaVioleta', 'M_LuzCian', 'M_LuzVioleta'; o.MI = 'M_OrbitaInterior'
    N = [(.060, .120, .395, -.440, .100, .080, OS), (.078, .152, .440, -.470, .130, .090, OS), (.098, .172, .474, -.490, .150, .100, PE), (.135, .184, .494, -.500, .160, .110, PE), (.177, .190, .500, -.505, .165, .110, PE), (.225, .191, .494, -.507, .165, .110, PE), (.262, .190, .474, -.507, .160, .110, PE), (.300, .188, .436, -.505, .155, .110, PE), (.340, .1855, .388, -.502, .150, .110, PE), (.380, .182, .338, -.497, .145, .110, PE), (.420, .177, .286, -.490, .140, .110, PE), (.450, .168, .246, -.480, .130, .105, PE)]
    if not D: N = [N[i] for i in (0, 2, 4, 6, 8, 11)]
    bm = o.casco(N + o.techo(.450, .168, .246, -.480, .130, .105, .052, .095, .170, .120, PE, comba=.005), rp=.0935, comba=.016); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras
    o.cinturon(.098, o.n(.0042, .0034), LC, .0006, 5)
    # ---- cupula de una pieza y cuarto de vidrio
    cu = [(-.150, .264), (-.08, .254), (0, .251), (.08, .254), (.150, .264), (.169, .300), (.160, .358), (.142, .410), (.112, .444), (0, .452), (-.112, .444), (-.142, .410), (-.160, .358), (-.169, .300)]; P = suave([(x, z, 0) for x, z in cu + cu[:1]], o.n(1, 3, 6))[:-1]; P = [(q.x, q.y - .352) for q in P]
    o.parche(V, g, 0, .352, 0, 0, 0, 'M_OrbitaCabina', lambda x, z: (x / .350 + .5, (z - .247) / .209), nu=30, nv=16, cont=P, d=.0030) if D else o.parche(V, g, 0, .352, .34, .2, 0, 'M_OrbitaCabina', lambda x, z: (x / .350 + .5, (z - .247) / .209), cont=P, d=.001, n0=(8, 6))
    o.marco(C, g, 0, .352, .338, .202, 0, .0066, OS, .0020, n=6, cont=P) if D else o.marco(C, g, 0, .352, .338, .202, 0, .0062, OS, .004, cont=P)
    if D: o.marco(C, g, 0, .352, .338, .202, 0, .0022, LC, .0062, n=5, cont=[(x * 1.030, z * 1.045) for x, z in P])
    sh = lambda w, hh, r, k=-.20: [(x + y * k, y) for x, y in contorno_redondo(w, hh, r, 5 if D else 1)]; HW = .100
    LAR = [(.445, .193), (.36, .236), (.22, .266), (.05, .284), (-.15, .298), (-.35, .308), (-.49, .318)]; LAB = [(.445, .188), (.40, .187), (.30, .192), (.20, .168), (.12, .134), (.03, .120), (-.06, .130), (-.17, .180), (-.30, .238), (-.42, .282), (-.49, .306)]
    sv = lambda q: [(v.x, v.y) for v in suave([(a, b, 0) for a, b in q], 6)]
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        for i in range(6):
            y = .085 - .090 * i; c = sh(.078, HW, .016); o.parche(V, f, y, .378, .078, HW, .016, o.MI, o.uvl, cont=c, nu=4, nv=4); o.marco(C, f, y, .378, .078, HW, .016, .0036, OS, n=5, cont=[(a * 1.03, b * 1.03) for a, b in c])
            if D: o.marco(C, f, y, .378, .078, HW, .016, .0018, 'M_Cromo', .0004, cont=[(a * 1.15, b * 1.12) for a, b in c])
        c = [(a - .190, b - .374) for a, b in ((.146, .326), (.262, .326), (.246, .352), (.218, .392), (.186, .424), (.130, .424))]; c = c if not D else [(v.x, v.y) for v in suave([(a, b, 0) for a, b in c + c[:1]], 1)][:-1]; o.parche(V, f, .190, .374, .11, .1, 0, o.MI, o.uvl, cont=c, nu=4, nv=4); o.marco(C, f, .190, .374, .11, .1, 0, .0036, OS, n=5, cont=c)
        # banda con estrellas (el 13 se lee en los dos costados)
        v0 = .5 if s > 0 else 0; uvb = lambda y, z, s=s, v0=v0: (((y + .50) / .96) if s > 0 else 1 - (y + .50) / .96, v0 + .5 * min(1, max(0, (z - .11) / .24)))
        ba, bb = banda(C, f, sv(LAR), sv(LAB), o.n(18, 34, 70), o.n(4, 5, 8), 'M_Orbita', uvb, .0026 if D else .0035)
        for q, m, r in ((ba, LV, .0030), (bb, LC, .0034)): C.pon(bm_tubo([f(y, z, .0026 if D else .004) for y, z in q[::o.n(2, 1)]], r, o.n(3, 5)), m, ao=1, fantasma=True)
        # faros en cuña con ceja de luz
        fa = [(.070, .159), (.100, .154), (.136, .163), (.160, .184), (.168, .206), (.146, .204), (.112, .191), (.082, .178)]; c = [(v.x - .1185, v.y - .180) for v in suave([(a, b, 0) for a, b in fa + fa[:1]], o.n(1, 4, 8))][:-1]; gs = lambda x, z, d, s=s: Q.frente(s * x, z, d)
        o.parche(F, gs, .1185, .180, .1, .05, 0, 'M_FaroAmbar', None, cont=c, nu=5, nv=2, d=.0050 if D else .0035, n0=(3, 1)); o.parche(F, gs, .1215, .1795, .1, .05, 0, 'M_FaroOrbita', None, cont=[(a * .62, b * .50) for a, b in c], nu=4, nv=2, d=.0068 if D else .0050, n0=(2, 1)); o.marco(C, gs, .1185, .180, .1, .05, 0, .0046, OS, .0016, n=6, cont=[(a * 1.05, b * 1.08) for a, b in c])
        if D: C.pon(bm_tubo([gs(x, z, .0026) for x, z in ((.076, .146), (.104, .1415), (.138, .150), (.166, .172), (.1745, .196))], .0026, 6), LC, fantasma=True)
        # turbinas
        k = o.n(10, 26, 48); M = T(s * .214, -.270, .214) @ R('X', -90); nac = [(.034, .128), (.0375, .140), (.042, .139), (.0445, .126), (.0455, .085), (.0455, .0), (.042, -.07), (.034, -.130), (.026, -.165), (.022, -.160)] if D else [(.034, .130), (.041, .140), (.0455, .10), (.044, -.04), (.026, -.165)]
        C.pon(bm_torno(nac, k), lambda q: OS if q.calc_center_median().z > .126 or q.calc_center_median().z < -.130 else VI if .072 < q.calc_center_median().z < .126 else PE, M) if D else C.pon(bm_torno(nac, k), PE, M)
        F.pon(bm_torno([(.0350, .131), (.0290, .124), (.0250, .112)], k), LC, M); C.pon(bm_torno([(.0250, .112), (.018, .100), (.011, .098)], k), VI, M); F.pon(bm_torno([(.011, .098), (.009, .116), (.004, .126), (0, .128)], o.n(6, 14, 26)), LV, M); F.pon(bm_torno([(.023, -.160), (.012, -.154), (0, -.150)], o.n(8, 20, 36)), LV, M)
        if D:
            for i in range(12): a = 360 * i / 12; C.pon(bm_caja(.0150, .0028, .010, 0, 1), 'M_Cromo', M @ R('Z', a) @ T(.0185, 0, .108) @ R('X', 34), ao=.9)
            for z in (.062, -.055): C.pon(bm_torno([(.0455, z - .003), (.0472, z), (.0455, z + .003)], k), LC if z < 0 else 'M_Cromo', M)
        C.pon(bm_caja(.040, .150, .026, .008 if D else 0, 2), PE, T(s * .186, -.262, .214))
        # aletas
        al = [(-.270, .400), (-.400, .545), (-.452, .600), (-.520, .612), (-.524, .590), (-.505, .520), (-.478, .400)]; b = extruye(al, .016, .0055 if D else 0, 0, not D); M = T(s * .128, 0, 0) @ R('Y', s * 13) @ T(0, 0, -.100 * 0) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        M = T(s * .128, 0, .42) @ R('Y', s * 14) @ T(0, 0, -.42) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); C.pon(b, PE, M, ao=1)
        pa = [(-.372, .472), (-.424, .536), (-.466, .584), (-.508, .593), (-.492, .520), (-.480, .472)]
        for sg in (-1, 1):
            b = bmesh.new(); b.faces.new([b.verts.new((x, y, sg * .0088)) for x, y in pa]); b.normal_update()
            if b.faces[:][0].normal.z * sg < 0: bmesh.ops.reverse_faces(b, faces=b.faces[:])
            C.pon(b, VI, M, fantasma=True); C.pon(bm_tubo([(x, y, sg * .0090) for x, y in (pa[0], pa[1], pa[2], pa[3])], .0030, o.n(3, 5)), LV, M, fantasma=True)
        # camaras laterales, luces rojas traseras, chorros
        C.pon(bm_torno([(0, .022), (.008, .019), (.0115, .010), (.0105, -.012), (0, -.030)] if D else [(0, .022), (.0115, .008), (0, -.030)], o.n(6, 16, 28)), PE, T(s * .216, .240, .312) @ R('X', -90)); C.pon(bm_tubo([(s * .184, .236, .306), (s * .212, .236, .311)], .0045, o.n(3, 6)), OS); D and F.pon(bm_torno([(.0055, .0205), (0, .0235)], 12), LC, T(s * .216, .240, .312) @ R('X', -90))
        F.pon(bm_tubo([h(s * x, z, .003) for x, z in ((.060, .286), (.100, .288), (.140, .296), (.166, .312))], .0062, o.n(3, 8)), 'M_FaroRojo'); D and C.pon(bm_tubo([h(s * x, z, .0012) for x, z in ((.052, .285), (.100, .287), (.142, .296), (.171, .315))], .0084, 6), OS)
        for y in (.335, .02, -.385):
            M = T(s * .072, y, .060); C.pon(bm_torno([(.030, .006), (.034, -.004), (.026, -.006), (.022, .000)] if D else [(.032, .004), (.026, -.006)], o.n(8, 20, 36)), OS, M); F.pon(bm_torno([(.025, -.003), (0, -.0035)], o.n(8, 20, 36)), LC, M)
            b = bmesh.new(); luv = b.loops.layers.uv.new('UVMap'); n = o.n(8, 16, 28)
            for r0, r1, z1 in ((.024, .031, .002),) + (((.013, .016, .006),) if D else ()):
                A = [(b.verts.new((r0 * math.cos(PI2 * i / n), r0 * math.sin(PI2 * i / n), -.004)), b.verts.new((r1 * math.cos(PI2 * i / n), r1 * math.sin(PI2 * i / n), z1 - .060))) for i in range(n)]
                for i in range(n):
                    q = b.faces.new((A[i][0], A[i][1], A[(i + 1) % n][1], A[(i + 1) % n][0]))
                    for l, uvq in zip(q.loops, ((.35, 1), (.35, 0), (.65, 0), (.65, 1))): l[luv].uv = uvq
            F.pon(b, 'M_Chorro', M, uv=None, ao=1, sin_filo=True, fantasma=True)
    # ---- nariz: barra de luz, toma baja y estrella
    F.pon(bm_tubo([g(x, .2265 + .10 * x * x, .0022 if D else .004) for x in (-.040, -.02, 0, .02, .040)], .0042, o.n(3, 8)), LC); o.parche(C, g, 0, .118, .190, .022, .010, OS, None, nu=8, nv=1, d=.0012 if D else .004)
    if D:
        o.marco(C, g, 0, .118, .194, .026, .012, .0026, 'M_Cromo', seg=4); [C.pon(bm_tubo([g(x, z, .0020) for x in (-.085, -.04, 0, .04, .085)], .0016, 4), LC, fantasma=True) for z in (.1135, .1225)]
        o.parche(C, g, 0, .196, .034, .034, 0, 'M_MarcoDorado', None, cont=estrella(.0165, .30, 4), nu=2, nv=2, d=.0022); C.pon(bm_torno([(.0190, 0), (.0215, .002), (.0215, .004), (.0190, .005)], 30), 'M_MarcoDorado', Matrix.Translation(g(0, .196, 0)) @ normal(g, 0, .196).to_track_quat('Z', 'Y').to_matrix().to_4x4())
        for x in (-1, 1): C.pon(bm_tubo([g(x * v.x, v.y, .0008) for v in suave([(.040, .1345, 0), (.046, .170, 0), (.054, .206, 0), (.074, .234, 0), (.128, .246, 0)], 9)], .0012, 4), 'M_OrbitaOscuro', ao=.9, fantasma=True)
    # ---- atras: motor grande y luneta
    o.parche(V, h, 0, .384, .210, .078, .030, o.MI, lambda x, z: (.5 + x * .9, (z - Z0) / ZA), nu=8, nv=3); o.marco(C, h, 0, .384, .215, .083, .032, .0044, OS, seg=5, lado=3); k = o.n(12, 34, 60); M = T(0, -.497, .196) @ R('X', 90)
    C.pon(bm_torno([(.066, .0), (.070, .010), (.066, .020), (.058, .022), (.054, .014)] if D else [(.068, 0), (.068, .018), (.054, .016)], k), OS, M); F.pon(bm_torno([(.054, .014), (.046, .017), (.038, .010)], k), LV, M); C.pon(bm_torno([(.038, .010), (.024, .004), (.018, .006)], k), VI, M); F.pon(bm_torno([(.018, .006), (.014, .016), (0, .020)], o.n(8, 20, 36)), LC, M)
    if D: [C.pon(bm_caja(.018, .0030, .010, 0, 1), 'M_Cromo', M @ R('Z', 22.5 * i) @ T(.028, 0, .010) @ R('X', 30)) for i in range(16)]
    # ---- modulo del letrero, bandeja y equipo de exploracion
    b = bm_torno([(0, .078), (.55, .076), (.84, .066), (.96, .040), (1, 0), (.96, -.055), (.78, -.115), (.45, -.155), (0, -.170)] if D else [(0, .078), (.84, .066), (1, 0), (.75, -.12), (0, -.17)], o.n(10, 28, 48)); C.pon(b, PE, T(0, .125, .478) @ Matrix(((.104, 0, 0, 0), (0, 0, 1, 0), (0, .056, 0, 0), (0, 0, 0, 1))), ao=.98)
    o.letrero(T(0, .222, .498) @ R('X', 90 + 8) @ R('Y', 180), .176, .072, .070, PE, LC, r=.030)
    o.Q = Forma(bm, bm_caja2(.9, 1.2, .002, T(0, 0, .45))); o.parrilla(-.385, .030, .112, (.522, .540, .556) if D else (.522, .548), mat='M_Cromo', tabla=None, parales=5, r=.0040, rc=.040); E.pon(extruye([(x, y - .178) for x, y in contorno_redondo(.222, .410, .040, o.n(1, 5, 9))], .012, .003 if D else 0, 0, not D), OS, T(0, 0, .520))
    n = o.n(10, 30, 56); bm = bm_torno([(.062, 0)] + [(.062 * math.cos(a), .064 * math.sin(a)) for a in (math.pi / 2 * i / o.n(3, 8, 14) for i in range(1, o.n(3, 8, 14)))] + [(0, .064)], n); E.pon(bm, 'M_OrbitaCabina', T(0, -.062, .536), uv=lambda c, nn: (.5 + c.x * 5.6, .48 + c.z * 5.6 + c.y * 1.2), sin_filo=True); E.pon(bm_torno([(.061, .010), (.071, .009), (.073, 0), (.071, -.010), (.058, -.010)] if D else [(.061, .010), (.073, 0), (.060, -.010)], n), PE, T(0, -.062, .537))
    if D: E.pon(bm_tubo([(.0725 * math.cos(PI2 * i / 30), -.062 + .0725 * math.sin(PI2 * i / 30), .5375) for i in range(30)], .0022, 4, cerrado=True), LC, fantasma=True)
    for x, y, r, L, m in ((-.076, -.170, .022, .110, PE), (-.076, -.222, .022, .110, PE)):
        pr = [(0, L / 2 + .012), (r * .7, L / 2 + .006), (r, L / 2 - .008), (r, -L / 2 + .008), (r * .7, -L / 2 - .006), (0, -L / 2 - .012)]; pr = pr if D else [(0, L / 2 + .01), (r, L / 2 - .008), (r, -L / 2 + .008), (0, -L / 2 - .01)]; E.pon(bm_torno(pr, o.n(7, 20, 32)), m, T(x + .016, y, .548) @ R('Y', 90)); D and [E.pon(bm_torno([(r, q - .006), (r + .0018, q - .004), (r + .0018, q + .004), (r, q + .006)], 20), c, T(x + .016, y, .548) @ R('Y', 90)) for q, c in ((-.030, VI), (.030, LC))]
    E.pon(bm_caja(.070, .080, .052, .006 if D else 0, 2), 'M_Madera', T(.060, -.190, .552), uv=4); D and [E.pon(bm_caja(.074, .010, .056, .002, 1), 'M_Cromo', T(.060, -.190 + y, .552)) for y in (-.026, .026)]
    M = T(-.020, -.322, .546); E.pon(bm_tubo([(0, 0, -.02), (0, 0, .030)], .0070, o.n(4, 10)), OS, M); Mp = M @ T(0, 0, .046) @ R('Z', 38) @ R('X', -52); E.pon(bm_torno([(0, .000), (.026, .005), (.044, .017), (.0455, .0185), (.043, .0200), (.025, .0095), (0, .0045)] if D else [(0, 0), (.045, .018), (.042, .020), (0, .004)], o.n(10, 28, 48)), PE, Mp); E.pon(bm_tubo([(0, 0, .004), (0, 0, .036)], .0020, o.n(3, 5)), 'M_Cromo', Mp); bombillo(o, E, Mp @ Vector((0, 0, .038)), .0060, LC)
    x, y = .076, -.318; E.pon(bm_torno([(.015, -.01), (.013, .020), (.006, .026), (.0035, .030), (.0026, .140)] if D else [(.013, 0), (.004, .03), (.003, .14)], o.n(5, 12, 20)), OS, T(x, y, .536)); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=o.n(1, 2, 3), radius=.0140); E.pon(b, LV, T(x, y, .684), sin_filo=True); D and E.pon(bm_torno([(.0075, -.002), (.0085, 0), (.0075, .002)], 14), LC, T(x, y, .630))
    # ---- discos de luz en lugar de ruedas (giran sobre X como las ruedas)
    L = []
    for nm, s, y in (('Rueda_DI', -1, YD), ('Rueda_DD', 1, YD), ('Rueda_TI', -1, YT), ('Rueda_TD', 1, YT)):
        x = s * (XR if D else .168); w = Pieza(nm, (x, y, RR)); M = T(x, y, RR) @ R('Y', 90 * s); k = o.n(14, 36, 64)
        w.pon(bm_torno([(.052, -.024), (.070, -.022), (.0765, -.010), (.0765, .008), (.0725, .020), (.066, .0245), (.0625, .021)] if D else [(.055, -.022), (.0765, -.006), (.0745, .016), (.0625, .022)], k), OS, M); w.pon(bm_torno([(.0640, .0225), (.0590, .0265), (.0535, .0225)], k), LC, M); w.pon(bm_torno([(.0535, .0225), (.046, .010), (.022, .006)], k), VI, M); w.pon(bm_torno([(.022, .006), (.020, .022), (.012, .028), (0, .029)] if D else [(.022, .006), (.016, .026), (0, .029)], o.n(8, 22, 40)), PE, M)
        for i in range(o.n(5, 10)): w.pon(bm_caja(.032, .0075 if D else .010, .0035, .0012 if D else 0, 1), 'M_Cromo' if D else LV, M @ R('Z', 360 / o.n(5, 10) * i) @ T(.0375, 0, .0165) @ R('X', 26))
        if D: w.pon(bm_torno([(.0115, .0282), (.008, .0305), (0, .0312)], 18), LV, M); w.pon(bm_tubo([(.0768 * math.cos(PI2 * i / 36), .0768 * math.sin(PI2 * i / 36), -.001) for i in range(36)], .0022, 4, cerrado=True), LV, M)
        L.append(w)
    return L
BUSES['Orbita'] = Orbita

# ==================================================================== MIRADOR: bus de dos niveles con salon de cristal y terraza
def telescopio(o, M):
    E, D = o.E, o.D; k = o.n(8, 20, 36)
    for a in (90, 210, 330): E.pon(bm_tubo([(0, 0, .052), (.034 * math.cos(math.radians(a)), .034 * math.sin(math.radians(a)), 0)], .0036 if D else .0046, o.n(3, 6)), 'M_Madera', M)
    Mt = M @ T(0, 0, .064) @ R('X', 90 + 24); E.pon(bm_torno([(0, .060), (.010, .060), (.012, .052), (.011, .020), (.015, .016), (.015, -.034), (.021, -.038), (.021, -.060), (.017, -.062), (0, -.056)] if D else [(0, .06), (.012, .05), (.013, -.03), (.021, -.04), (.020, -.06), (0, -.056)], k), lambda f: 'M_Cobre' if f.calc_center_median().z < -.034 or f.calc_center_median().z > .05 else 'M_MarcoDorado', Mt); D and E.pon(bm_torno([(.010, 0), (.012, .006), (.010, .012), (0, .014)], 14), 'M_Cobre', M @ T(0, 0, .046))
def Mirador(o):
    """rojo teja con franjas de cobre que suben a la terraza; salon alto de cristal y baranda con catalejo"""
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; RT, CO, CL, CR = 'M_MiradorTeja', 'M_Cobre', 'M_CobreClaro', 'M_MiradorCristal'; o.MI, o.MF = 'M_MiradorInterior', 'M_MiradorFrente'; import r13_deco as DC
    N = [(.066, .158, .455, -.462, .070, .050, 'M_Hierro'), (.080, .178, .480, -.484, .075, .050, RT), (.102, .1870, .489, -.492, .080, .050, RT), (.170, .1905, .494, -.496, .085, .050, RT), (.240, .1910, .493, -.496, .085, .050, RT), (.310, .1900, .487, -.495, .085, .050, RT), (.380, .1880, .472, -.492, .085, .050, RT), (.440, .1850, .452, -.488, .085, .050, RT)]
    if not D: N = [N[i] for i in (0, 2, 4, 5, 7)]
    bm = o.casco(N + o.techo(.440, .185, .452, -.488, .085, .050, .036, .030, .085, .022, RT, n=o.n(2, 6, 12), comba=.004), comba=.018); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras; o.cinturon(.4415, o.n(.0055, .0046), CO, .0012, 5)
    xs = [.306, .214, .122, .030, -.062, -.154]; sv = lambda q, n: [(v.x, v.y) for v in suave([(a, b, 0) for a, b in q], n)]
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        for i, y in enumerate(xs): o.ventana(f, y, .374, .082, .100, .012, CO, nu=3, nv=3)
        o.ventana(f, .388, .374, .050, .100, .014, CO, riel=False, nu=3, nv=3)
        for y0 in (YD, YT): o.paso(RT, s, y0)
        # tres franjas de cobre: salen de la trompa, corren por el costado y trepan a la terraza
        for k, (w, dz) in enumerate(((.0165, 0), (.0105, .0225), (.0060, .0385))):
            P = sv([(.459, .2300 + dz)] + ([] if D else [(.425, .2300 + dz), (.385, .2300 + dz)]) + [(.30, .2300 + dz), (.05, .2300 + dz), (-.120 + dz * .5, .2330 + dz), (-.205 + dz * .9, .2600 + dz * .72), (-.262 + dz * 1.15, .3200 + dz * .40), (-.302 + dz * 1.2, .390 + dz * .2), (-.330 + dz * 1.2, .4375)], o.n(1, 5, 8)); o.cinta(C, f, P, w * o.n(1.15, 1), CL, .0016 if D else .0040)
        if s > 0:
            for y in (.092, -.032): o.marco(C, f, y, .268, .118, .350, .012, .0022, 'M_Caucho', seg=3) if D else None
            C.pon(bm_caja(.040, .210, .010, .003 if D else 0, 2), 'M_Hierro', T(.182, .030, .066)); D and C.pon(bm_caja(.026, .204, .004, .001, 1), CO, T(.194, .030, .0725))
            if D: [C.pon(bm_tubo([f(y, .305, .002), f(y, .300, .012), f(y, .200, .012), f(y, .195, .002)], .0030, 6), CO) for y in (.042, .018)]
        elif D:
            for y in (.10, -.06): o.marco(C, f, y, .150, .130, .074, .008, .0016, 'M_Caucho', seg=3); C.pon(bm_tubo([f(y - .014, .176, .002), f(y - .014, .176, .010), f(y + .014, .176, .010), f(y + .014, .176, .002)], .0026, 5), CO)
        if D:
            for i in range(7): C.pon(bm_tubo([f(-.386 - .011 * i, z, .0008) for z in (.205, .255)], .0021, 4), CO, ao=.8)
        o.espejo(s, .418, .442, .164, mat=CO, forma=(.038, .066, .012)); o.faro(s, .1185, .177, mat=CO); o.luz(Q.frente(s * .1640, .2060), (normal(g, s * .1640, .2060) + Vector((0, .5, 0))).normalized(), .0095, 'M_FaroNaranja', CO)
        for z, m, r in ((.215, 'M_FaroRojo', .0165), (.168, 'M_FaroNaranja', .0130)): o.luz(h(s * .146, z), normal(h, s * .146, z), r, m, CO)
        o.parche(V, g, s * .0800, .3840, .146, .104, .020, o.MF, lambda x, z: o.uvf(x * 1.04, z + .010), nu=9, nv=4, seg=5, d=.0016); o.marco(C, g, s * .0800, .3840, .151, .109, .022, .0046, 'M_Caucho', seg=4, n=5, lado=3); D and (o.marco(C, g, s * .0800, .3840, .162, .120, .026, .0028, CO, .0004, seg=4, lado=3), o.limpia(s, .040, .330, .098, .378))
    # ---- frente: franjas de lado a lado, sol poniente de cobre y toma baja
    for w, dz in ((.0165, 0), (.0105, .0225), (.0060, .0385)): o.cinta(C, g, [(x, .2300 + dz) for x in (-.176 + .352 * i / o.n(6, 18, 30) for i in range(o.n(7, 19, 31)))], w * o.n(1.15, 1), CL, .0016 if D else .0040)
    M = T(0, Q.frente(0, .262).y - .002, .232) @ R('X', 90) @ R('Y', 180); n = o.n(9, 24, 44); me = lambda r0, r1: [(r0 * math.cos(math.pi * i / n), r0 * math.sin(math.pi * i / n)) for i in range(n + 1)] + ([(r1 * math.cos(math.pi * i / n), r1 * math.sin(math.pi * i / n)) for i in range(n, -1, -1)] if r1 else [])
    C.pon(extruye(me(.0300, 0), .012, .003 if D else 0, 0, not D), 'M_MarcoDorado', M @ T(0, 0, .006))
    for i in range(o.n(5, 9)): a = math.pi * (i + .5) / o.n(5, 9); L = .022 if i % 2 == 0 else .014; C.pon(bm_caja(L, .0062 if D else .0075, .008, .0015 if D else 0, 1), 'M_MarcoDorado', M @ R('Z', math.degrees(a)) @ T(.0345 + L / 2, 0, .006))
    o.parche(C, g, 0, .146, .128, .056, .012, 'M_Hierro', None, nu=6, nv=2, ao=.5, d=.0012); o.marco(C, g, 0, .146, .134, .062, .014, .0036, CO, seg=4); [C.pon(bm_tubo([g(x, z, .0030 if D else .005) for x in (-.060, 0, .060)], .0034, o.n(3, 6)), CO) for z in o.n((.137, .155), (.1295, .1405, .1515, .1625))]
    o.letrero(T(0, .420, .4795) @ R('X', 90 + 12) @ R('Y', 180), .176, .064, .090, RT, CO, r=.024); o.parachoque(1, .096, .512, CO, tope=CO); o.parachoque(-1, .098, .510, CO, tope=CO)
    # ---- atras: cuadro del atardecer, luneta y escalera de cobre
    o.parche(V, h, -.022, .380, .214, .086, .020, o.MI, lambda x, z: (.5 + x * .9, (z - Z0) / ZA), nu=8, nv=3); o.marco(C, h, -.022, .380, .219, .091, .022, .0042, 'M_Caucho', seg=4, lado=3); o.parche(C, h, 0, .222, .212, .118, .012, CR, lambda x, z: (.5 + x / .212, (z - .163) / .118), nu=6, nv=2); o.marco(C, h, 0, .222, .218, .124, .014, .0038, CO, seg=4, lado=3)
    ye = lambda x, z: h(x, min(z, .436)).y - .013 if z < .47 else -.4800; ZL = o.n((.270, .420, .480, .5580), (.270, .310, .350, .390, .430, .480, .520, .5560))
    for x in (.112, .160): C.pon(bm_tubo([(x, ye(x, z), z) for z in ZL] + [(x, -.4680, ZL[-1])], .0040, o.n(3, 6)), CO); D and [C.pon(bm_tubo([h(x, z, -.001), (x, ye(x, z), z)], .0034, 5), CO) for z in (.278, .428)]
    [C.pon(bm_tubo([(x, ye(x, z), z) for x in (.112, .160)], .0034, o.n(3, 5)), CO) for z in (.292 + .222 * i / o.n(3, 6) for i in range(o.n(4, 7)))]
    o.bajos()
    # ---- salon alto de cristal
    S_ = [(.452, .170, .204, -.205, .050, .030, RT), (.492, .1700, .190, -.205, .050, .030, CL), (.535, .1660, .166, -.204, .048, .030, CL), (.590, .1570, .134, -.201, .045, .030, RT)]; S_ = S_ if D else [S_[0], S_[1], S_[3]]
    sa = o.casco(S_ + o.techo(.590, .157, .134, -.201, .045, .030, .034, .046, .050, .030, RT, n=o.n(2, 5, 10), comba=.005), ruedas=None, comba=.012, pon=False); U = Forma(sa); tp = lambda x, y, d: U.techo(x, y, d); fr = lambda x, z, d: U.frente(x, z, d); o.cinturon(.4925, .0044, CO, .0010, 5, niv=S_)
    for s in (-1, 1):
        f = lambda y, z, d, s=s: U.lado(s, y, z, d)
        for y, w, c in ((.094, .108, [(-.054, -.040), (.066, -.040), (.036, .044), (-.054, .044)]), (-.030, .116, None), (-.145, .090, None)):
            if c: c = [(a + (b_ - a) * t, e + (g_ - e) * t) for (a, e), (b_, g_) in zip(c, c[1:] + c[:1]) for t in ((.06, .94) if D else (.08, .92))]
            o.parche(V, f, y, .5445, w, .084, .010, o.MI, lambda y, z: ((y - Y0) / (Y1 - Y0), (z - .502) / .098), nu=9, nv=5, cont=c, d=.0026); o.marco(C, f, y, .5445, w + .004, .088, .011, .0036, CO, .0020, cont=c and [(a * 1.04, b * 1.05) for a, b in c])
    o.parche(V, fr, 0, .5410, .236, .082, .016, o.MI, lambda x, z: (.5 + x * .9, (z - .492) / .098), nu=8, nv=4, d=.0016); o.marco(C, fr, 0, .5410, .242, .088, .018, .0040, CO, lado=3); D and [C.pon(bm_tubo([fr(x, z, .0020) for z in (.501, .54, .581)], .0026, 5), CO) for x in (-.042, .042)]
    for y, L in ((.044, .092), (-.056, .092), (-.150, .076)): o.parche(V, tp, 0, y, .196, L, .010, CR, lambda x, yy: (.08 + .84 * (yy + .19) / .28, .12 + .80 * (x + .098) / .196), nu=6, nv=3); o.marco(C, tp, 0, y, .202, L + .006, .012, .0034, CO)
    # ---- terraza: piso de tablas, baranda, catalejo, banca y macetas
    z = .486; y0, y1 = -.222, -.468; nt = o.n(1, 8); [E.pon(bm_caja(.318 / nt - .003 * (nt > 1), y0 - y1, .008, .0012 if D else 0, 1), 'M_Madera', T(-.159 + .318 * (i + .5) / nt, (y0 + y1) / 2, z - .004), uv=lambda c, n, i=i: (c.y * 1.6, c.x * 2.5 + i * .37), ao=.9) for i in range(nt)]
    PB = [(-.160, y0), (-.160, y1 + .045), (-.146, y1 + .014), (-.115, y1), (.115, y1), (.146, y1 + .014), (.160, y1 + .045), (.160, y0)]; R_ = lambda zz: [(x, y, zz) for x, y in PB]
    for zz, r in (((z + .070, .0056), (z + .042, .0034), (z + .016, .0034)) if D else ((z + .070, .0066), (z + .032, .0044))): E.pon(bm_tubo(R_(zz), r, o.n(3, 7)), CO, sin_filo=True)
    for x, y in ([(sx * .160, y0 - .045 * i) for sx in (-1, 1) for i in range(1, 5)] + [(-.115 + .046 * i, y1) for i in range(6)] if D else [(sx * .160, y) for sx in (-1, 1) for y in (-.31, -.42)] + [(0, y1)]): E.pon(bm_tubo([(x, y, z), (x, y, z + .070)], .0032 if D else .0046, o.n(3, 5)), CO); D and E.pon(bm_torno([(.0062, 0), (.0070, .004), (.0048, .010), (0, .011)], 10), 'M_MarcoDorado', T(x, y, z + .072))
    telescopio(o, T(-.052, -.392, z) @ R('Z', 158) @ S(1.22)); E.pon(bm_caja(.150, .040, .010, .003 if D else 0, 2), 'M_Madera', T(.040, -.250, z + .034), uv=3); E.pon(bm_caja(.150, .008, .044, .003 if D else 0, 2), 'M_Madera', T(.040, -.228, z + .064) @ R('X', -8), uv=3); [E.pon(bm_caja(.008, .036, .032), CO, T(.040 + x, -.250, z + .016)) for x in (-.060, .060)]
    for x, y, r, sem in ((.122, -.425, .046, 4), (-.128, -.262, .036, 11)): E.pon(bm_torno([(r * .52, 0), (r * .72, r * .80), (r * .80, r * .86), (r * .68, r * .88), (0, r * .78)], o.n(7, 16, 28)), 'M_Teja' if 'M_Teja' in MATERIALES else 'M_Cuero', T(x, y, z)); bugambilia_(o, (x, y, z + r * .86), r, o.n(8, 16, 24), sem, o.n(4, 16, 26))
    if D:
        for x, y in ((-.154, y1 + .022), (.154, y1 + .022)): F.pon(bm_torno([(.0055, 0), (.0105, .006), (.0105, .018), (.0055, .024)], 10), 'M_Bombillo', T(x, y, z + .082)); E.pon(bm_torno([(.0115, .024), (.008, .030), (.002, .036), (0, .036)], 12), CO, T(x, y, z + .082)); E.pon(bm_torno([(0, -.002), (.0085, 0), (.0085, .005)], 12), CO, T(x, y, z + .080))
    # ---- baul bajito sobre la cabina
    o.Q = Forma(bm); o.parrilla(.222, .372, .118, (.492, .508) if D else (.500,), mat=CO, parales=3, r=.0038, rc=.026, n=6); o.maleta(T(-.044, .300, .519) @ R('Z', 88), .112, .112, .038, 'M_Cuero'); rollo(o, T(.056, .298, .516) @ R('Z', 4), .020, .116, 'M_BrisaMarfil', CO); rollo(o, T(.094, .298, .513) @ R('Z', -3), .017, .112, 'M_Coral', 'M_Cuero')
    return o.ruedas(rin=CO, banda='M_BarreraBlanca', tapa='M_Cromo')
BUSES['Mirador'] = Mirador

# ==================================================================== LUCERO: aerodinamico de los anos treinta, azul noche y oro
def placa_(o, p, cont, M, g, mat, bisel=.003): p.pon(extruye(cont, g, bisel if o.D else 0, 0, not o.D), mat, M)
def guitarra(o, M, k=1):
    E, D = o.E, o.D; n = o.n(12, 34, 60); R_ = lambda a: .043 - .006 * math.cos(2 * a) * 1.0
    cu = [(-.030, .052), (-.034, .030), (-.026, .010), (-.034, -.008), (-.046, -.032), (-.044, -.058), (-.026, -.076), (0, -.081)]; cu = [(v.x, v.y) for v in suave([(x, y, 0) for x, y in cu], o.n(1, 4, 8))]; cu = [(0, .060), (-.018, .060)] + cu; cont = cu + [(-x, y) for x, y in cu[-2:0:-1]]
    M = M @ S(k); placa_(o, E, cont, M, .026, 'M_Madera', .004); placa_(o, E, [(x * .95, y * .96 - .0005) for x, y in cont], M @ T(0, 0, .0135), .003, 'M_Guitarra', .001)
    E.pon(bm_torno([(.0135, 0), (.0165, .0012), (.0135, .0024)], n), 'M_LuceroOro', M @ T(0, .012, .0150)); E.pon(bm_torno([(.0138, 0), (0, .0004)], n), 'M_Caucho', M @ T(0, .012, .0158)); E.pon(bm_caja(.030, .007, .005, .001 if D else 0, 1), 'M_Caucho', M @ T(0, -.044, .0175))
    E.pon(bm_caja(.0125, .135, .009, .002 if D else 0, 1), 'M_Madera', M @ T(0, .118, .0165)); E.pon(bm_caja(.021, .034, .008, .002 if D else 0, 1), 'M_Guitarra', M @ T(0, .199, .0155) @ R('X', -8))
    if D:
        for i in range(4): E.pon(bm_tubo([((-1.5 + i) * .0026, -.044, .0205), ((-1.5 + i) * .0024, .190, .0220)], .00055, 3), 'M_Cromo', M)
        for sg in (-1, 1):
            for j in range(3): E.pon(bm_torno([(.0028, 0), (.0028, .006), (0, .007)], 8), 'M_LuceroOro', M @ T(sg * .0105, .190 + .010 * j, .0155) @ R('Y', 90 * sg))
def Lucero(o):
    """trompa redonda, cola larga, claraboyas de barco, cometa de oro en el costado, aleta en el lomo y guitarra de serenata"""
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; NO, CI, OR, ES = 'M_LuceroNoche', 'M_LuceroCielo', 'M_LuceroOro', 'M_LuceroEstrella'; o.MI, o.MF = 'M_LuceroInterior', 'M_LuceroFrente'
    N = [(.064, .150, .430, -.470, .110, .110, 'M_Hierro'), (.080, .172, .470, -.495, .130, .130, CI), (.105, .184, .490, -.508, .140, .140, CI), (.1245, .1875, .496, -.511, .143, .143, NO), (.160, .190, .500, -.512, .145, .145, NO), (.205, .1915, .501, -.508, .145, .145, NO), (.250, .191, .495, -.495, .145, .145, NO), (.300, .189, .480, -.470, .145, .145, NO), (.345, .186, .452, -.436, .140, .145, NO), (.385, .181, .414, -.396, .135, .145, NO), (.425, .174, .366, -.346, .130, .140, NO), (.458, .163, .318, -.292, .120, .135, NO)]
    if not D: N = [N[i] for i in (0, 1, 3, 5, 7, 9, 11)]
    bm = o.casco(N + o.techo(.458, .163, .318, -.292, .120, .135, .056, .100, .150, .170, NO, n=o.n(2, 7, 14), comba=.005), comba=.018); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras; tp = lambda x, y, d: Q.techo(x, y, d); o.cinturon(.3000, o.n(.0040, .0030), OR, .0010, 5)
    est = lambda p, f, y, z, r, a=90, mat=ES, n=5, r2=.40, d=.0022: o.parche(p, f, y, z, 2 * r, 2 * r, 0, mat, None, cont=estrella(r, r2, n, math.radians(a)), nu=2, nv=2, d=d if D else .0015, n0=(1, 1))
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        for i in range(7):                                                          # claraboyas de barco
            y = .262 - .092 * i; z = .3675; r = .0385; c = cir(r, o.n(8, 24, 44)); o.parche(V, f, y, z, 2 * r, 2 * r, 0, o.MI, o.uvl, cont=c, nu=4, nv=4, n0=(1, 1), d=.0016); o.marco(C, f, y, z, .088, .088, 0, .0042, OR, .0010, n=6, cont=cir(r + .0030, o.n(8, 24, 44)))
            if D: [C.pon(bm_torno([(.0021, 0), (.0021, .0016), (0, .0026)], 6), OR, Matrix.Translation(f(y + .0440 * math.cos(a), z + .0440 * math.sin(a), 0)) @ normal(f, y, z).to_track_quat('Z', 'Y').to_matrix().to_4x4(), ao=.95) for a in (PI2 * (k + .5) / 6 for k in range(6))]
        for y0 in (YD, YT): o.paso(CI, s, y0)
        # cometa: lucero grande adelante y tres colas que se adelgazan hacia atras
        sv = lambda q: [(v.x, v.y) for v in suave([(a, b, 0) for a, b in q], o.n(1, 8, 14))]
        for dz0, dz1, w, y0, y1 in ((0, 0, .0200, .345, -.455), (.0235, .020, .0110, .300, -.330), (-.0215, -.022, .0110, .205, -.215)):
            P = sv([(y0 + (y1 - y0) * t, .2460 + dz0 + (dz1 - dz0) * t + .0130 * math.sin(math.pi * (2.0 * t + .15))) for t in (0, .14, .28, .42, .56, .70, .85, 1)]); o.cinta(C, f, P, lambda t, w=w: max(.0012, w * (1 - t) ** .75), OR, .0016 if D else .0035)
        est(C, f, .372, .2490, .0400, 90 - 12 * s, OR, d=.0030); est(F, f, .372, .2490, .0270, 90 - 12 * s, d=.0046)
        for y, z, r, a, n in ((.245, .2140, .0120, 70, 5), (.145, .1950, .0085, 100, 4), (.075, .2130, .0145, 84, 5), (.005, .1700, .0100, 60, 5), (-.060, .2080, .0090, 45, 4), (-.120, .1720, .0135, 100, 5), (-.175, .2150, .0080, 90, 4), (.040, .1480, .0070, 45, 4), (-.395, .2020, .0130, 75, 5), (-.440, .2300, .0090, 90, 4), (-.425, .1600, .0080, 50, 5), (.190, .2790, .0070, 90, 4), (-.020, .2800, .0070, 45, 4), (-.260, .2770, .0105, 80, 5), (-.370, .2800, .0070, 45, 4)): est(F, f, y, z, r * o.n(1.25, 1), a, n=n, r2=.40 if n == 5 else .28)
        if s > 0:
            D and o.marco(C, f, .015, .212, .118, .172, .020, .0020, 'M_Caucho', seg=4); C.pon(bm_caja(.040, .130, .010, .003 if D else 0, 2), 'M_Hierro', T(.180, .015, .068)); D and (C.pon(bm_caja(.026, .124, .004, .001, 1), OR, T(.192, .015, .0745)), C.pon(bm_tubo([f(.056, .240, .002), f(.056, .240, .012), f(.034, .240, .012), f(.034, .240, .002)], .0030, 6), OR))
        o.espejo(s, .362, .402, .139, mat=OR, forma=(.046, .046, .0225), dz=.034); C.pon(bm_torno([(.0455, .062), (.0480, .046), (.0485, .020), (.0455, -.015), (.036, -.055), (.018, -.085), (0, -.090)] if D else [(.0465, .062), (.0485, .02), (.030, -.06), (0, -.09)], o.n(12, 28, 48)), CI, T(s * .1185, .432, .177) @ R('X', -90)); o.faro(s, .1185, .177, mat=OR, gx=-4, y=.492); est(C, lambda x, z, d, s=s: Q.frente(s * x, z, d), .1560, .2420, .0130, 90, OR); o.luz(Q.frente(s * .1640, .1230), (normal(g, s * .1640, .1230) + Vector((0, .3, 0))).normalized(), .0090, 'M_FaroNaranja', OR)
        for z, m, r in ((.205, 'M_FaroRojo', .0180), (.160, 'M_FaroNaranja', .0130)): o.luz(h(s * .120, z), normal(h, s * .120, z), r, m, OR)
        # parabrisas en gota y luneta partida
        go = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in ((-.066, -.034), (0, -.044), (.066, -.030), (.070, .012), (.046, .042), (-.010, .046), (-.058, .040), (-.070, 0), (-.066, -.034))], o.n(1, 4, 7))][:-1]; gs = lambda x, z, d, s=s: Q.frente(s * x, z, d)
        o.parche(V, gs, .0800, .3700, .140, .090, 0, o.MF, lambda x, z, s=s: o.uvf(s * x * 1.05, z + .016), cont=go, nu=12, nv=7, d=.0022, n0=(3, 2)); o.marco(C, gs, .0800, .3700, .140, .090, 0, .0046, 'M_Caucho', .0012, n=5, cont=[(a * 1.03, b * 1.05) for a, b in go]); D and o.marco(C, gs, .0800, .3700, .140, .090, 0, .0030, OR, .0006, cont=[(a * 1.11, b * 1.16) for a, b in go])
        if D: o.limpia(s, .040, .3225, .092, .364)
        hs = lambda x, z, d, s=s: Q.atras(s * x, z, d); gt = [(a * .80, b * .78) for a, b in go]; o.parche(V, hs, .0640, .3800, .11, .07, 0, o.MI, lambda x, z: (.5 + x * .9, (z - Z0 + .01) / ZA), cont=gt, nu=8, nv=6, d=.0022, n0=(2, 1)); o.marco(C, hs, .0640, .3800, .11, .07, 0, .0040, OR, .0012, n=5, cont=[(a * 1.04, b * 1.07) for a, b in gt])
        # alas del letrero
        for i, (L, zz) in enumerate(((.072, .016), (.056, 0), (.040, -.015))): placa_(o, C, [(0, -.0065), (L * .7, -.0060), (L, .002), (L * .72, .0065), (0, .0065)][::s], T(s * .080, .262, .5105 + zz) @ R('X', 90 + 8) @ S(s, 1, 1) @ R('Z', 10), .008, OR, .0015)
    for P in ([g(x, .1245, .0012) for x in (-.168 + .336 * i / o.n(8, 24, 40) for i in range(o.n(9, 25, 41)))], [h(x, .1245, .0012) for x in (-.172 + .344 * i / o.n(8, 24, 40) for i in range(o.n(9, 25, 41)))]) + tuple([Q.lado(s, y, .1245, .0012) for y in (.180, .05, -.155)] for s in (-1, 1)): C.pon(bm_tubo(P, o.n(.0048, .0038), o.n(3, 5)), OR)
    # ---- cascada de oro en la trompa con estrella arriba
    sh = [(-.046, .118), (.046, .118), (.050, .200), (.040, .262), (.020, .294), (0, .302), (-.020, .294), (-.040, .262), (-.050, .200)]; P = [(v.x, v.y - .21) for v in suave([(a, b, 0) for a, b in sh + sh[:1]], o.n(1, 4, 6))][:-1]; o.parche(C, g, 0, .21, .1, .18, 0, 'M_Hierro', None, cont=P, nu=4, nv=10, d=.0014, ao=.5, n0=(2, 4)); o.marco(C, g, 0, .21, .1, .18, 0, .0038, OR, .0010, n=5, cont=[(a * 1.06, b * 1.02) for a, b in P])
    for x, z1 in (((0, .292), (.0130, .288), (-.0130, .288), (.0260, .272), (-.0260, .272), (.0385, .244), (-.0385, .244)) if D else ((0, .292), (.022, .276), (-.022, .276))): C.pon(bm_tubo([g(x, .122 + (z1 - .122) * t, .0034 if D else .0052) for t in (i / o.n(3, 8, 14) for i in range(o.n(4, 9, 15)))], .0040 if D else .0056, o.n(3, 6)), OR)
    M = Matrix.Translation(g(0, .304, .004)) @ normal(g, 0, .304).to_track_quat('Z', 'Y').to_matrix().to_4x4(); placa_(o, C, estrella(.034, .42), M, .012, OR, .003); F.pon(extruye(estrella(.0215, .42), .004, .001 if D else 0, 0, not D), ES, M @ T(0, 0, .007))
    o.letrero(T(0, .2640, .5110) @ R('X', 90 + 10) @ R('Y', 180), .166, .064, .100, NO, OR, r=.028); o.parachoque(1, .096, .512, OR, tope=OR); o.parachoque(-1, .096, .514, OR, tope=OR)
    M = Matrix.Translation(h(0, .270, .002)) @ normal(h, 0, .270).to_track_quat('Z', 'Y').to_matrix().to_4x4(); placa_(o, C, estrella(.046, .42), M, .010, OR, .003); F.pon(extruye(estrella(.029, .42), .004, .001 if D else 0, 0, not D), ES, M @ T(0, 0, .006)); D and [C.pon(bm_tubo([h(x, z, .0012) for x in (-.060, 0, .060)], .0024, 5), OR) for z in (.140, .152, .164, .176)]
    o.bajos(.24, .80)
    # ---- aleta del lomo y tragaluces de estrella
    Y = [-.085 - .345 * i / o.n(5, 14, 24) for i in range(o.n(6, 15, 25))]; b = [(y, Q.techo(0, y).z - .006) for y in Y]; t = [(y, Q.techo(0, y).z + .052 * math.sin(math.pi * min(1, (-.085 - y) / .345) ** .62) + .001) for y in Y]; cont = b + t[::-1]; Mf = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); fb = bmesh.new()
    vs = [[fb.verts.new((sx * .0065, y, z)) for y, z in q] for sx, q in ((-1, b), (-1, t), (1, t), (1, b))]
    for A, B in zip(vs, vs[1:]):
        for i in range(len(Y) - 1): fb.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    fb.faces.new([v[-1] for v in vs]); bmesh.ops.recalc_face_normals(fb, faces=fb.faces); C.pon(fb, CI, ao=1); C.pon(bm_tubo([(0, y, z) for y, z in t], .0085 if D else .0095, o.n(4, 8)), OR)
    for s in (-1, 1):
        for y, r in ((-.135, .0300), (-.222, .0260), (-.300, .0215)): est(V, tp, s * .082, y, r, 90, OR, d=.0016); est(F, tp, s * .082, y, r * .70, 90, d=.0032)
    # ---- parrilla corta: guitarra, maletin y farol de estrella
    o.parrilla(-.072, .205, .104, (.532, .546, .560) if D else (.532, .556), mat=OR, parales=4, r=.0040, rc=.034, n=6); guitarra(o, T(-.040, .018, .592) @ R('Z', 4) @ R('X', 20) @ R('Y', -24), 1.0); o.maleta(T(.058, .020, .570) @ R('Z', 88), .120, .070, .060, 'M_Cuero'); o.maleta(T(.054, .132, .560) @ R('Z', 84), .076, .056, .042, 'M_LuceroCielo' if D else 'M_Cuero', 'M_Cuero')
    M = T(.060, .000, .634); F.pon(extruye(estrella(.030, .50), .022, .006 if D else 0, 0, not D), ES, M @ R('Z', 25) @ R('X', 90)) ; E.pon(bm_tubo([(.060, .000, .612), (.060, .000, .600)], .006, o.n(4, 8)), OR)
    return o.ruedas(rin=CI, banda='M_BarreraBlanca', tapa=OR)
BUSES['Lucero'] = Lucero

# ==================================================================== NIEBLA: expedicion 4x4, trompa corta, barra de faros y canoa
def pino_c(h, w=.36, n=3):
    """silueta de pino de n pisos, centrada"""
    P = []; tr = h * .055
    for i in range(n): b = h * (-.34 + .27 * i); hw = h * w * (1 - .22 * i); P += [(hw, b), (hw * .42, b + h * .27 * .98)] if i < n - 1 else [(hw, b)]
    return [(-tr, -h * .5), (tr, -h * .5), (tr, -h * .34)] + P + [(0, h * .5)] + [(-x, y) for x, y in P[::-1]] + [(-tr, -h * .34)]
def canoa(o, M, L, W, H, mats=('M_Canoa', 'M_BrisaMarfil', 'M_Guitarra')):
    """canoa boca abajo, con franja clara junto a la borda"""
    ns, m = o.n((10, 6), (22, 12), (40, 20)); bm = bmesh.new(); A = []; bo = [[], []]
    for j in range(ns + 1):
        t = -1 + 2 * j / ns; w = max(.0015, W / 2 * (1 - abs(t) ** 2.5) ** .62); zb = .020 * abs(t) ** 4; h = H * (1 - .16 * t * t) + zb; y = L / 2 * t
        A.append([bm.verts.new((w * math.cos(g) if 0 < i < m else w * (1 if i == 0 else -1), y * (1 - .045 * math.sin(g) ** 2 * abs(t) ** 6), -zb + h * math.sin(g) ** .70)) for i, g in enumerate(math.pi * i / m for i in range(m + 1))]); bo[0].append((w, y, -zb)); bo[1].append((-w, y, -zb))
    k = 1 if o.D == 0 else 2 if o.D == 1 else 3; lm = bm.faces.layers.int.new('mat')
    for a, b in zip(A, A[1:]):
        for i in range(m): f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])); f[lm] = int(i < k or i >= m - k)
        f = bm.faces.new((a[m], a[0], b[0], b[m])); f[lm] = 2
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o.E.pon(bm, lambda f: mats[f[lm]], M, sin_filo=True)
    for q in bo: o.E.pon(bm_tubo(q, .0032 if o.D else .0042, o.n(3, 6)), mats[2], M)
    if o.D: o.E.pon(bm_tubo([(0, L / 2 * t, H * (1 - .16 * t * t) + .0005) for t in (-.94 + 1.88 * i / 16 for i in range(17))], .0022, 5), mats[2], M)
def bidon(o, p, M, mat='M_Coral'):
    D = o.D; p.pon(bm_caja(.027, .060, .078, .0075 if D else .004, o.n(1, 3)), mat, M); p.pon(bm_cilindro(.0085, .0085, .010, o.n(6, 14)), 'M_NieblaPlata', M @ T(0, .018, .042)); D and [p.pon(bm_tubo([(.0138, -.020 * k, -.026), (.0142, 0, 0), (.0138, .020 * k, .026)], .0026, 5), mat, M @ S(q, 1, 1)) for k in (-1, 1) for q in (-1, 1)]
    p.pon(bm_tubo([(0, -.024, .037), (0, -.022, .048), (0, .002, .048), (0, .004, .037)], .0034, o.n(3, 6)), mat, M)
def tronco(o, M, r, L, sem):
    rnd = random.Random(sem); n = o.n(7, 16, 28); bm = bm_torno([(r * .93, -L / 2), (r, -L / 2 + .004), (r * .97, 0), (r, L / 2 - .004), (r * .93, L / 2)] if o.D else [(r, -L / 2), (r, L / 2)], n)
    if o.D:
        for v in bm.verts: a = math.atan2(v.co.y, v.co.x); q = 1 + .035 * math.sin(a * 7 + sem) + .02 * math.sin(a * 3); v.co.x *= q; v.co.y *= q
    o.E.pon(bm, 'M_MaderaOscura', M @ R('X', 90), uv=3)
    for k in (-1, 1): o.E.pon(bm_torno([(r * .93, 0), (r * .90, .0015), (0, .0020)] if o.D else [(r, 0), (0, .001)], n), 'M_Guitarra', M @ T(0, k * L / 2, 0) @ R('X', -90 * k)); o.D and [o.E.pon(bm_torno([(r * q + .0007, .0018), (r * q, .0028), (r * q - .0007, .0018)], n), 'M_MaderaOscura', M @ T(0, k * L / 2, 0) @ R('X', -90 * k), ao=.95) for q in (.30, .60)]
def Niebla(o):
    """verde profundo con todas las aristas de plata, pinos en la niebla en el costado, defensa, esnorquel, barra de faros y canoa"""
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D; VE, PL, PI, HI = 'M_NieblaVerde', 'M_NieblaPlata', 'M_NieblaPinos', 'M_Hierro'; o.MI, o.MF = 'M_NieblaInterior', 'M_NieblaFrente'; CB = .008
    N = [(.092, .172, .452, -.446, .030, .030, HI), (.100, .184, .468, -.458, .032, .030, PL), (.124, .188, .474, -.463, .034, .030, VE), (.200, .1895, .476, -.464, .034, .030, VE), (.246, .1895, .473, -.464, .034, .030, VE), (.262, .1890, .464, -.464, .034, .030, VE), (.271, .1885, .446, -.464, .034, .030, VE), (.275, .1880, .420, -.464, .034, .030, VE), (.285, .1878, .406, -.464, .034, .030, VE), (.320, .1870, .404, -.463, .034, .030, VE), (.400, .1850, .400, -.462, .034, .030, VE), (.462, .1830, .396, -.461, .034, .030, VE)]
    if not D: N = [N[i] for i in (1, 2, 4, 6, 7, 8, 11)]
    bm = o.casco(N + o.techo(.462, .183, .396, -.461, .034, .030, .046, .034, .040, .030, VE, n=o.n(2, 6, 12), comba=.006), comba=CB); capo = bm_caja(.214, .118, .084, .022 if D else .014, o.n(1, 5)); capo.transform(T(0, .4185, .2815)); Q = o.Q = Forma(bm, capo); C.pon(capo.copy(), VE, uv=1); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras
    o.cinturon(.3030, o.n(.0055, .0044), PL, .0012, 5); o.cinturon(.4600, o.n(.0062, .0058), PL, .0024, 5); sq = math.sqrt(.5)
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        # aristas de plata: suben por la esquina, doblan sobre el guardabarro y siguen por el paral
        K = [q for q in N if q[0] > .098]; C.pon(bm_tubo([(s * (a - r + (r + .001) * sq), fr - CB * ((a - r) / .19) ** 2 - r + (r + .001) * sq, z) for z, a, fr, b, r, rr, m_ in K], o.n(.0062, .0050), o.n(3, 7)), PL); C.pon(bm_tubo([(s * (a - rr + (rr + .001) * sq), b + rr - (rr + .001) * sq, z) for z, a, fr, b, r, rr, m_ in (K if D else K[::len(K) - 1])], o.n(.0062, .0050), o.n(3, 7)), PL)
        o.parche(C, f, -.0310, .2530, .792, .0940, .002, PI, lambda y, z, s=s: ((y + .427) / .792, (z - .206) / .094), cont=[(-.396, -.047), (.396, -.047), (.366, .047), (-.396, .047)], nu=10, nv=6, n0=(4, 1), d=.0010); D and C.pon(bm_tubo([f(.365 - .030 * t, .206 + .094 * t, .0012) for t in (0, .25, .5, .75, 1)], .0026, 5), PL, fantasma=True)
        for y0 in (YD, YT): o.paso(PL, s, y0, g0=9.5, g1=170.5)
        for y, w in ((.3250, .098), (.2080, .086), (.1080, .086), (.0080, .086), (-.0920, .086), (-.1920, .086)): o.ventana(f, y, .3840, w, .100, .012, PL, riel=y < .3, nu=3, nv=3, borde=.0030)
        # estribo de tubo
        C.pon(bm_tubo([(s * .176, .180, .094), (s * .203, .160, .080), (s * .203, -.135, .080), (s * .176, -.155, .094)], o.n(.0095, .0078), o.n(4, 10)), PL); D and [C.pon(bm_caja(.030, .012, .008), HI, T(s * .188, y, .088)) for y in (.10, .0, -.09)]
        if s > 0:                                                                   # derecha: puerta, escalera al techo y esnorquel
            D and o.marco(C, f, .0580, .2760, .188, .330, .012, .0020, 'M_Caucho', seg=3, lado=3); D and [o.C.pon(bm_tubo([f(y, .318, .002), f(y, .318, .011), f(y - .024, .318, .011), f(y - .024, .318, .002)], .0030, 6), PL) for y in (.072,)]
            for y in (-.318, -.378): C.pon(bm_tubo([f(y, .308, .002), f(y, .314, .020), (s * .208, y, .470), (s * .190, y, .545), (s * .152, y, .556)], o.n(.0052, .0042), o.n(3, 7)), PL)
            for i in range(o.n(4, 6)): z = .332 + (.505 - .332) * i / o.n(3, 5); C.pon(bm_tubo([(s * (.2075 if z < .48 else .200), y, z) for y in (-.318, -.378)], o.n(.0046, .0036), o.n(3, 6)), PL)
            C.pon(bm_tubo(suave([(.176, .350, .290), (.200, .362, .296), (.208, .380, .318), (.206, .392, .400), (.2035, .392, .500), (.2035, .392, .530)], o.n(1, 4, 8)), o.n(.0110, .0098), o.n(5, 12)), HI); M = T(.2035, .3960, .5400); C.pon(bm_caja(.031, .040, .036, .008 if D else .004, o.n(1, 3)), HI, M); C.pon(bm_caja(.026, .004, .030, .0015 if D else 0, 1), PL, M @ T(0, .0195, 0)); D and [C.pon(bm_caja(.020, .004, .0026), HI, M @ T(0, .0205, -.009 + .006 * i), ao=.6) for i in range(4)]; D and [C.pon(bm_caja(.012, .016, .010, .002, 1), PL, T(.199, .392, z)) for z in (.345, .452)]
        else:                                                                       # izquierda: dos bidones en su cuna
            for y in (-.3120, -.3860): bidon(o, E, T(s * (.1865 + .0155), y, .3820), 'M_Canoa' if y > -.33 else 'M_LineaVia')
            for z in o.n((.362,), (.352, .404)): E.pon(bm_tubo([(s * .184, -.272, z), (s * .2185, -.274, z), (s * .2185, -.424, z), (s * .184, -.426, z)], o.n(.0044, .0034), o.n(3, 6)), PL)
            E.pon(bm_caja(.034, .152, .006), PL, T(s * .2020, -.349, .3400))
        o.espejo(s, .404, .452, .172, mat=HI, forma=(.044, .064, .009)); C.pon(bm_torno([(.0505, -.020), (.0505, .000), (.0480, .006), (.0455, .006)] if D else [(.0505, -.020), (.0480, .006)], o.n(12, 28, 56)), PL, T(s * .1185, .484, .177) @ R('X', -90)); o.faro(s, .1185, .177, mat=HI, gx=0, y=.492); o.luz(Q.frente(s * .1500, .2440), (normal(g, s * .1500, .2440) + Vector((0, .5, 0))).normalized(), .0100, 'M_FaroNaranja', PL)
        for z, m_, r in ((.222, 'M_FaroRojo', .0165), (.176, 'M_FaroNaranja', .0130)): o.luz(h(s * .150, z), normal(h, s * .150, z), r, m_, PL)
        # parabrisas plano de dos hojas y lunetas
        o.parche(V, g, s * .0810, .3900, .148, .102, .010, o.MF, lambda x, z: o.uvf(x * 1.06, z + .003), nu=5, nv=4, seg=4, d=.0016); o.marco(C, g, s * .0810, .3900, .152, .106, .012, .0046, 'M_Caucho', seg=3, n=5, lado=3); D and (o.marco(C, g, s * .0810, .3900, .162, .116, .016, .0028, PL, .0004, seg=3, lado=3), o.limpia(s, .040, .338, .096, .386))
        o.parche(V, h, s * .0830, .3880, .130, .092, .010, o.MI, lambda x, z: (.5 + x * .9, (z - Z0) / ZA), nu=4, nv=3); o.marco(C, h, s * .0830, .3880, .135, .097, .012, .0042, 'M_Caucho', seg=3, lado=3); D and o.marco(C, h, s * .0830, .3880, .145, .107, .014, .0028, PL, .0004, seg=3, lado=3)
        # capo: bordes y respiraderos
        D and C.pon(bm_tubo([Q.techo(s * .060, y, .0006) for y in (.462, .445, .425, .408)], .0028, 6), PL); D and [C.pon(bm_tubo([(s * .1076, .455 - .011 * i, .290), (s * .1076, .455 - .011 * i, .306)], .0020, 4), HI, ao=.8) for i in range(4)]
    # ---- frente: parrilla, pino de plata, defensa y malacate
    o.parche(C, g, 0, .2130, .122, .142, .010, HI, None, nu=4, nv=6, ao=.5, d=.0012, n0=(1, 2)); o.marco(C, g, 0, .2130, .127, .147, .012, .0040, PL, seg=4, lado=3)
    for z in o.n((.166, .260), (.158, .172, .186, .240, .254, .268)): C.pon(bm_tubo([g(x, z, .0030 if D else .006) for x in (-.058, 0, .058)], o.n(.0056, .0032), o.n(3, 6)), PL)
    M = Matrix.Translation(g(0, .2130, .003)) @ R('X', 90) @ R('Y', 180); C.pon(bm_torno([(.0275, 0), (.0275, .005), (.0245, .007), (.0235, .004), (0, .004)] if D else [(.0275, .004), (0, .006)], o.n(9, 28, 48)), lambda f_: PL if f_.calc_center_median().xy.length > .022 or not D else VE, M); placa_(o, C, pino_c(.036), M @ T(0, .0005, .0065), .005, PL if D else VE, .001)
    o.parachoque(1, .098, .503, HI, P=[(-.204, .452), (-.198, .484), (-.172, .499), (-.11, .502), (0, .503)], tope=PL); tb = o.n(.0078, .0064); ls = o.n(3, 8); C.pon(bm_tubo(suave([(-.064, .512, .100), (-.063, .517, .200), (-.054, .515, .268), (-.034, .512, .284), (.034, .512, .284), (.054, .515, .268), (.063, .517, .200), (.064, .512, .100)], o.n(1, 4, 8)), tb, ls), PL)
    for s in (-1, 1): C.pon(bm_tubo(suave([(s * .062, .517, .236), (s * .120, .518, .238), (s * .166, .508, .232), (s * .184, .490, .205), (s * .187, .482, .150), (s * .186, .484, .100)], o.n(1, 4, 8)), tb * .88, ls), PL)
    C.pon(bm_tubo([(-.063, .517, .236), (.063, .517, .236)], tb * .88, ls), PL)
    if D: C.pon(bm_tubo([(-.040, .506, .132), (.040, .506, .132)], .0125, 18), 'M_Cobre'); [C.pon(bm_caja(.012, .030, .034, .004, 2), PL, T(x, .502, .132)) for x in (-.046, .046)]; [C.pon(bm_tubo([(-.036 + .0052 * i, .506 + .0132 * math.cos(a), .132 + .0132 * math.sin(a)) for a in (PI2 * k / 12 for k in range(12))], .0014, 3, cerrado=True), 'M_Cuero', ao=.8) for i in range(15)]; [C.pon(bm_tubo(suave([(x, .506, .090), (x, .520, .086), (x, .521, .072), (x, .508, .070)], 3), .0036, 6), 'M_Canoa') for x in (-.145, .145)]
    # ---- visera, letrero y barra de faros de niebla
    C.pon(bm_caja(.338, .046, .0075, .003 if D else 0, 2), PL, T(0, .4130, .4590) @ R('X', -16)); o.letrero(T(0, .4020, .5000) @ R('X', 90 + 6) @ R('Y', 180), .166, .060, .080, VE, PL, r=.012)
    z = .5560; C.pon(bm_tubo(suave([(-.146, .338, Q.techo(-.146, .338).z - .002), (-.146, .340, z - .012), (-.138, .340, z), (.138, .340, z), (.146, .340, z - .012), (.146, .338, Q.techo(.146, .338).z - .002)], o.n(1, 3, 6)), o.n(.0066, .0056), o.n(3, 8)), PL)
    for x, m_ in ((-.1110, 'M_FaroAmbar'), (-.0370, 'M_Faro'), (.0370, 'M_Faro'), (.1110, 'M_FaroAmbar')): P = Vector((x, .3480, z + .0280)); d_ = Vector((0, 1, -.06)).normalized(); C.pon(bm_torno([(0, -.028), (.014, -.026), (.0225, -.012), (.0265, .001), (.0265, .006)] if D else [(0, -.026), (.0265, .004)], o.n(8, 24, 40)), HI, Matrix.Translation(P) @ d_.to_track_quat('Z', 'Y').to_matrix().to_4x4()); o.luz(P + d_ * .002, d_, .0225, m_, PL)
    # ---- atras: rueda de repuesto con el pino
    M = T(0, -.4660, .2270) @ R('X', 90); n = o.n(14, 36, 64); C.pon(bm_torno([(.030, -.002), (.066, 0), (.078, .007), (.080, .016), (.080, .028), (.078, .037), (.066, .043), (.060, .0435)] if D else [(.060, 0), (.080, .010), (.080, .034), (.060, .0435)], n), 'M_Caucho', M); C.pon(bm_torno([(.0610, .0420), (.0600, .0470), (.0550, .0490), (.0530, .0465), (0, .0475)] if D else [(.0610, .042), (.0550, .049), (0, .049)], n), lambda f_: PL if f_.calc_center_median().xy.length > .0530 else VE, M); placa_(o, C, pino_c(.080), M @ T(-.012, .002, .0485), .004, PL, .001); placa_(o, C, pino_c(.054), M @ T(.022, -.009, .0485), .003, PL, .001)
    o.parachoque(-1, .100, .503, HI, P=[(-.202, -.420), (-.197, -.458), (-.172, -.480), (-.11, -.494), (0, -.503)], tope=PL); D and C.pon(bm_tubo([h(0, z_, .0006) for z_ in (.132, .30, .452)], .0020, 4), 'M_Caucho')
    o.bajos(.25, .80, .070)
    # ---- techo: canoa boca abajo, troncos, carpa enrollada, baul de plata y farol
    ry = (-.428, .300); o.parrilla(*ry, .156, (.534, .551, .568) if D else (.534, .564), mat=PL, parales=6, r=.0042, rc=.030, n=7); canoa(o, T(-.072, -.066, .5530) @ R('Z', 1.5), .690, .128, .062)
    for x, zz, y, L, sem in ((.054, .5615, -.318, .176, 1), (.098, .5620, -.312, .188, 2), (.076, .5975, -.316, .170, 3)): tronco(o, T(x, y, zz) @ R('Z', (sem - 2) * 2), .0212, L, sem)
    if D: [E.pon(bm_tubo([(.030, y, .546), (.029, y, .566), (.050, y, .600), (.066, y, .6195), (.086, y, .6195), (.102, y, .600), (.1215, y, .566), (.121, y, .546)], .0030, 5), 'M_Costal', uv=2) for y in (-.368, -.262)]
    rollo(o, T(.076, -.166, .5680) @ R('Z', 90), .0290, .118, 'M_Canoa', 'M_BrisaMarfil'); rollo(o, T(.076, -.106, .5610) @ R('Z', 90), .0215, .112, 'M_BrisaMarfil', 'M_Cuero')
    M = T(.077, .010, .5700); E.pon(bm_caja(.116, .140, .060, .006 if D else 0, 2), PL, M); E.pon(bm_caja(.119, .143, .008, .002 if D else 0, 1), VE, M @ T(0, 0, .014))
    if D: [E.pon(bm_caja(.010, .012, .018, .002, 1), HI, M @ T(x, .071, .014)) for x in (-.032, .032)]; [E.pon(bm_caja(.018, .018, .018, .004, 1), HI, M @ T(x * .052, y * .064, q * .024)) for x in (-1, 1) for y in (-1, 1) for q in (-1, 1)]
    bidon(o, E, T(.050, .150, .5850) @ R('Z', 90), 'M_LineaVia'); o.costal(T(.098, .205, .5640) @ R('Z', 12), .036, .050, .022, 5, (-.3, .3) if D else ()); M = T(.080, .030, .6000); n = o.n(7, 18, 30)
    E.pon(bm_torno([(0, 0), (.0185, 0), (.0185, .008), (.0135, .011), (.0130, .012)] if D else [(.018, 0), (.016, .012)], n), HI, M); F.pon(bm_torno([(.0125, .011), (.0155, .021), (.0150, .032), (.0115, .040)] if D else [(.014, .011), (.013, .040)], n), 'M_FarolLuz', M); E.pon(bm_torno([(.0130, .039), (.0175, .042), (.0100, .050), (.0040, .053), (0, .054)] if D else [(.0175, .040), (0, .054)], n), PL, M); D and E.pon(bm_tubo([(-.017, 0, .030), (-.018, 0, .052), (-.009, 0, .066), (.009, 0, .066), (.018, 0, .052), (.017, 0, .030)], .0015, 4), PL, M)
    D and o.cuerdas(((-.036, -.036), (.222, .222)), .156, .568, 'M_Costal')
    return o.ruedas(rin=PL, tapa=HI, taco=2.6)
BUSES['Niebla'] = Niebla

if __name__ == '__main__': principal()
