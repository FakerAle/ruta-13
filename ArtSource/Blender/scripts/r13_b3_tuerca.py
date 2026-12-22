# -*- coding: utf-8 -*-
"""Tuerca: el robot que se volvio bus. Cabeza con cara de pantalla, cuello de fuelle, brazos (uno saluda, otro lleva la llave inglesa), ventanas de tuerca, tuerca gigante en el techo y llave de cuerda atras."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota3 import *
BL, NA, CA, AC, TX, PA, OR_, LU = ['M_Tu' + q for q in ('Blanco', 'Naranja', 'Carbon', 'Acero')] + ['M_Tuerca', 'M_TuPantalla', 'M_TuOro', 'M_LuzCian']
def tuerca(o, p, M, Rr, r, h, mat, k=(1, 4, 7), bisel=.10, fondo=False):
    """tuerca hexagonal de verdad, agujero redondo, cantos biselados; base en z = 0 de M"""
    k = k[o.D]; n = 6 * k; A = []
    for i in range(6):
        a, b = [Vector((math.cos(PI2 * (i + q) / 6), math.sin(PI2 * (i + q) / 6), 0)) for q in (0, 1)]; A += [a.lerp(b, j / k) for j in range(k)]
    bm = bmesh.new(); D = o.D; F_ = []
    red = lambda q, t: (q.lerp(q.normalized() * .90, t))
    filas = [(Rr, 0, 0), (Rr, 0, h * .80), (Rr * (1 - bisel * .5), .5, h * .95), (Rr * (1 - bisel), 1, h), (None, 0, h), (None, 1, h * .90), (None, 2, 0 if not fondo else h * .25)] if D else [(Rr, 0, 0), (Rr, 0, h * .78), (Rr * (1 - bisel), 1, h), (None, 0, h), (None, 2, h * .2)]
    for rr, t, z in filas: F_.append([bm.verts.new((red(q, t) * rr + Vector((0, 0, z))) if rr else (q.normalized() * r * (1.10 if t == 0 else 1) + Vector((0, 0, z)))) for q in A])
    for a, b in zip(F_, F_[1:]): [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
    bm.normal_update(); p.pon(bm, mat, M)
def antena(o, p, M, alto, luz, rr=.0190):
    D = o.D; k = o.n(0, 34, 80); p.pon(bm_torno([(.0240, -.004), (.0240, .005), (.0150, .011), (.0075, .012)] if D else [(.0240, -.003), (.0100, .010)], o.n(6, 18, 30)), NA, M)
    if D: p.pon(bm_tubo([M @ Vector((.0095 * math.cos(a), .0095 * math.sin(a), .010 + (alto - .014) * i / k)) for i, a in enumerate(PI2 * 4.5 * i / k for i in range(k + 1))], .0030, o.n(3, 5, 8)), AC, sin_filo=True); p.pon(bm_tubo([M @ Vector((0, 0, .008)), M @ Vector((0, 0, alto))], .0042, 6), CA)
    else: p.pon(bm_tubo([M @ Vector((0, 0, .004)), M @ Vector((0, 0, alto))], .0080, 4), AC)
    o.F.pon(esfera(rr, o.n(8, 18, 30), o.n(5, 11, 18)), luz, M @ T(0, 0, alto + rr * .70), sin_filo=True); D and p.pon(bm_torno([(.0110, alto - .006), (.0150, alto), (.0125, alto + .005)], o.n(0, 16, 26)), NA, M)
def brazo_r(o, p, P, r0, r1, anillos):
    """brazo de fuelle: anillos que alternan gordo y flaco, de carbon y acero"""
    D = o.D; L = suave(P, 10); A = [0]
    for a, b in zip(L, L[1:]): A.append(A[-1] + (b - a).length)
    en = lambda t: next(L[i].lerp(L[i + 1], (t * A[-1] - A[i]) / max(1e-9, A[i + 1] - A[i])) for i in range(len(L) - 1) if t * A[-1] <= A[i + 1] + 1e-9)
    if not D: m = 4; p.pon(bm_tubo([en(i / m) for i in range(m + 1)], 1, 5, escala=[r0 + (r1 - r0) * i / m for i in range(m + 1)]), CA, sin_filo=True); return
    e = o.n(0, 4, 6); m = anillos * e; rayado(p, [en(i / m) for i in range(m + 1)], [(r0 + (r1 - r0) * i / m) * (1.10 - .22 * (.5 + .5 * math.cos(PI2 * i / e))) if e > 2 else (r0 + (r1 - r0) * i / m) * (.88 if i % 2 == 0 else 1.10) for i in range(m + 1)], o.n(5, 12, 18), lambda i: CA)
def llave(o, p, M, k, mat=AC):
    """llave inglesa: mango a lo largo de +Y, boca abierta arriba"""
    c = [(-.085, -.50), (.085, -.50), (.12, -.42), (.075, -.30), (.060, .10), (.10, .24), (.235, .34), (.275, .52), (.215, .70), (.135, .735), (.125, .56), (.055, .475), (-.055, .475), (-.125, .56), (-.135, .735), (-.215, .70), (-.275, .52), (-.235, .34), (-.10, .24), (-.060, .10), (-.075, -.30), (-.12, -.42)]
    p.pon(macizo([(x * k, y * k) for x, y in (c if o.D else c[:2] + [(.06, .10), (.25, .34), (.275, .52), (.175, .72), (.07, .475), (-.07, .475), (-.175, .72), (-.275, .52), (-.25, .34), (-.06, .10)])], .105 * k, .024 * k if o.D else 0, 0, not o.D), mat, M)

def Tuerca(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D
    # ---- chasis: los pies del robot
    N = [(.060, .150, .430, -.440, .080, .060, 'M_Hierro'), (.078, .178, .472, -.470, .100, .085, CA), (.104, .1880, .488, -.482, .110, .090, CA), (.150, .1900, .494, -.486, .112, .090, CA), (.200, .1890, .490, -.485, .112, .090, CA), (.226, .1800, .476, -.478, .110, .090, CA), (.240, .1620, .452, -.462, .100, .085, CA)]
    if not D: N = [N[i] for i in (0, 2, 4, 6)]
    bm = o.casco(N, comba=.018); Q = o.Q = Forma(bm); g, h = Q.frente, Q.atras; o.cinturon(.2000, o.n(.0078, .0066), NA, .0012, 6); cuenta(o, 'chasis')
    for s in (-1, 1):
        for y0 in (YD, YT): o.paso(NA, s, y0)
        o.luz(h(s * .1440, .168), normal(h, s * .1440, .168), .0190, 'M_FaroRojo', NA); o.luz(h(s * .1000, .168), normal(h, s * .1000, .168), .0125, 'M_FaroNaranja', NA)
        for y in (-.085, .0125, .110): P = Q.lado(s, y, .150, 0); o.luz(P, normal(lambda a, b, d, s=s: Q.lado(s, a, b, d), y, .150), .0150, LU, NA)
        if D: [tornillos(o, C, [Q.lado(s, y, .1120, .0004)], normal(lambda a, b, d, s=s: Q.lado(s, a, b, d), y, .1120), .0048, AC) for y in (-.12, -.0363, .0613, .145)]
    # ---- torso
    z0 = .4520; Z = [(.226, .1660, .096, -.462, .050, .080, CA), (.2480, .1840, .118, -.478, .055, .092, CA), (.2500, .1845, .1185, -.4785, .055, .092, BL), (.330, .1880, .122, -.482, .055, .095, BL), (.400, .1865, .120, -.480, .055, .095, BL), (z0, .1810, .114, -.474, .055, .095, BL)]
    if not D: Z = [Z[i] for i in (0, 2, 4, 5)]
    bm = o.casco(Z + o.techo(z0, .181, .114, -.474, .055, .095, .046, .052, .052, .060, BL, n=o.n(2, 6, 12), comba=.006), ruedas=(), comba=0, ao=lambda c: 1); B = Forma(bm); te = lambda x, y, d=0: B.techo(x, y, d); cuenta(o, 'torso')
    for s in (-1, 1):
        f = lambda y, z, d, s=s: B.lado(s, y, z, d); ya, yb, za, zb = -.396, .050, .2560, .4460
        o.parche(C, f, (ya + yb) / 2, (za + zb) / 2, yb - ya, zb - za, .020, TX, lambda y, z: ((772 + (y - ya) / (yb - ya) * 1274) / 2048, 1 - (398 - (z - za) / (zb - za) * 396) / 1024), nu=o.n(0, 4, 6), nv=o.n(0, 5, 8), n0=(1, 2), d=.0012)
        for i, y in enumerate((-.0640, -.1930, -.3220)):                 # ventanas de tuerca
            P = f(y, .3740, 0); M = mira_a(P, f(y, .3740, .03) - P); t = ((0, 2, 4), (1, 3, 5))[s > 0][i]; tuerca(o, C, M @ T(0, 0, -.006), .0660, .0480, .0215, (NA, OR_, NA)[i], (1, 3, 6), fondo=True); n = o.n(12, 26, 44); disco(V, M @ T(0, 0, .0040), .0490, n, PA, (160 + 320 * t, 770, 158), comba=.004)
    cuenta(o, 'costados')
    xa = .1200; o.parche(C, B.atras, 0, .3000, 2 * xa, .090, .016, PA, lambda x, z: ((1010 - x / xa * 238) / 2048, 1 - (500 - (z - .300) / .045 * 89) / 1024), nu=o.n(0, 6, 8), nv=o.n(0, 2, 3), n0=(1, 1), d=.0018); o.marco(C, B.atras, 0, .3000, 2 * xa + .004, .094, .018, .0055, NA, .0010, n=o.n(0, 5, 7), lado=4)
    # franja naranja y tuerca gigante en el techo
    for y0, y1 in ((-.388, .062),): o.parche(C, te, 0, (y0 + y1) / 2, .104, y1 - y0, .020, NA, None, nu=o.n(0, 6, 8), nv=o.n(0, 12, 16), n0=(2, 4), d=o.n(.0035, .0020)); D and [o.cinta(C, te, [(s * .062, y0 + .01 + (y1 - y0 - .02) * i / 8) for i in range(9)], .0070, CA, .0026) for s in (-1, 1)]
    yt = -.1700; zt = te(0, yt).z; tuerca(o, E, T(0, yt, zt - .010) @ R('Z', 30), .1380, .0760, .0700, OR_, (2, 8, 14), .09, True); F.pon(bm_torno([(.0770, 0), (.0500, .010), (0, .014)], o.n(12, 30, 50)), LU, T(0, yt, zt + .016), sin_filo=True)
    if D: [E.pon(bm_torno([(.0745 + .0030, z - .005), (.0715, z), (.0745 + .0030, z + .005)], o.n(0, 30, 50)), OR_, T(0, yt, zt), sin_filo=True) for z in (.034, .046)]
    for x, y in ((.135, -.380), (-.135, -.380), (.135, .050), (-.135, .050)): P = te(x, y); tuerca(o, C, Matrix.Translation(P) @ base_z(te(x, y, .03) - P) @ R('Z', 17), .0220, .0090, .0120, AC, (1, 2, 4)) if D else None
    cuenta(o, 'techo')
    # ---- llave de cuerda
    yk, zk = -.4780, .4080; n = o.n(6, 18, 30); C.pon(bm_torno([(.034, -.012), (.034, .004), (.026, .010), (.013, .012)] if D else [(.034, -.010), (.014, .010)], n), NA, T(0, yk, zk) @ R('X', 90)); C.pon(bm_tubo([(0, yk - .004, zk), (0, yk - .062, zk)], .0115, o.n(5, 12, 20)), OR_, sin_filo=True)
    Mk = T(0, yk - .0560, zk) @ R('Y', 12) @ R('X', 90)
    if D:
        for s in (-1, 1): Pk = [Mk @ Vector((s * (.0560 + .0360 * math.cos(a)), .0330 * math.sin(a), 0)) for a in (PI2 * i / o.n(0, 22, 40) for i in range(o.n(0, 22, 40)))]; C.pon(bm_tubo(Pk, .0115, o.n(0, 8, 14), cerrado=True), OR_, sin_filo=True)
        bola(o, C, OR_, Mk @ Vector((0, 0, 0)), .0210, (1, .8, 1), n=(0, 14, 24))
    else: [placa_c(o, C, Mk @ S(s, 1, 1), [(-.004, -.012), (.050, -.042), (.094, -.018), (.094, .018), (.050, .042), (-.004, .012)], .022, OR_) for s in (-1, 1)]
    cuenta(o, 'cuerda')
    # ---- cuello de fuelle
    r = .118; per = []
    for i in range(o.n(2, 4, 4)): y = .104 + .030 * i * o.n(2, 1); per += [(r * .86, y), (r, y + .010), (r, y + .020)] if D else [(r * .9, y), (r, y + .03)]
    C.pon(bm_torno(per + [(r * .86, .226)], o.n(12, 30, 48)), CA, T(0, 0, .3850) @ R('X', -90) @ S(1.06, .92, 1), sin_filo=True)
    # ---- cabeza ladeada
    C0 = Vector((0, .330, .430)); G = T(*C0) @ R('Y', -5) @ T(*-C0); o.mapa = lambda v: G @ v
    zb, zc = .2560, .5750; Hn = [(zb, .1480, .4440, .226, .060, .060, CA), (zb + .018, .1640, .4600, .212, .066, .066, CA), (zb + .0182, .1642, .4602, .2118, .066, .066, BL), (.330, .1720, .4700, .205, .070, .070, BL), (.430, .1745, .4730, .203, .070, .070, BL), (.520, .1730, .4710, .205, .070, .070, BL), (zc, .1680, .4640, .210, .068, .068, BL)]
    if not D: Hn = [Hn[i] for i in (0, 2, 4, 6)]
    bm = o.casco(Hn + o.techo(zc, .168, .464, .210, .068, .068, .050, .052, .054, .054, BL, n=o.n(2, 6, 12), comba=.006), ruedas=(), comba=.010, ao=lambda c: 1); H = Forma(bm); o.mapa = lambda v: v; hf = lambda x, z, d: H.frente(x, z, d); tc = lambda x, y, d=0: H.techo(x, y, d); HM = G.to_3x3().to_4x4()
    X = lambda x, z: ((G @ Vector((x, C0.y, z))).x, (G @ Vector((x, C0.y, z))).z); fh = lambda x, z, d: hf(*X(x, z), d)      # dibujos de la cara en ejes de la cabeza
    zs, ws, hs = .4350, .2840, .2240; o.parche(V, fh, 0, zs, ws, hs, .046, PA, lambda x, z: ((380 - x / ws * 752) / 2048, 1 - (292 - (z - zs) / hs * 582) / 1024), nu=o.n(0, 12, 18), nv=o.n(0, 8, 12), n0=(3, 2), d=.0030)
    o.marco(C, fh, 0, zs, ws + .010, hs + .010, .050, .0110, NA, .0030, n=o.n(0, 7, 10), lado=4, seg=o.n(2, 7, 10))
    if D: [C.pon(bm_torno([(.0052, 0), (.0042, .0034), (0, .0046)], 8), AC, Matrix.Translation(fh(x, z, .0005)) @ base_z(fh(x, z, .03) - fh(x, z, 0)), sin_filo=True, fantasma=True) for x in (-.150, .150) for z in (.300, .572)]
    cuenta(o, 'cabeza')
    for s in (-1, 1):                                                    # orejas de tornillo y antenas
        Mo = G @ T(s * .1700, .3350, .4450) @ R('Y', 90 * s); n = o.n(8, 26, 42); C.pon(bm_torno([(.052, -.010), (.052, .012), (.046, .019), (.030, .020)] if D else [(.052, -.008), (.046, .018), (0, .018)], n), NA, Mo); tuerca(o, C, Mo @ T(0, 0, .016), .0340, .0150, .0200, AC, (1, 3, 5)) if D else None; D and C.pon(bm_torno([(.0155, .020), (0, .022)], 14), CA, Mo)
        P = tc((G @ Vector((s * .0900, .330, .62))).x, .330); antena(o, E, Matrix.Translation(P) @ HM @ R('Y', s * 17), .070, (LU, 'M_FaroNaranja')[s > 0], o.n(.0220, .0200))
    o.parche(C, tc, 0, .332, .086, .140, .020, NA, None, nu=o.n(0, 6, 8), nv=o.n(0, 8, 12), n0=(2, 3), d=o.n(.0035, .0020)); cuenta(o, 'orejas')
    # ---- brazos
    for s in (-1, 1):
        ys, zs_ = .0660, .4120; xs = abs(B.lado(s, .054, zs_).x); Ms = T(s * xs, ys, zs_) @ R('Y', 90 * s); n = o.n(8, 26, 42); C.pon(bm_torno([(.052, -.012), (.052, .006), (.044, .014), (.030, .016)] if D else [(.052, -.010), (.040, .014)], n), NA, Ms); bola(o, E, AC, (s * (xs + .020), ys, zs_), .0350, n=(8, 20, 32))
        ph = Vector((s * .2270, ys + (.052 if s > 0 else .044), .5980)); Pb = [Vector((s * (xs + .022), ys, zs_ + .006)), Vector((s * .2410, ys + .012, zs_ + .040)), Vector((s * .2420, ys + .034, zs_ + .100)), ph - Vector((0, 0, .040))]; brazo_r(o, E, Pb, .0225, .0215, 9)
        Mp = Matrix.Translation(ph) @ R('Y', s * (4 if s > 0 else 1)); E.pon(bm_torno([(.0240, -.052), (.0330, -.046), (.0340, -.030), (.0300, -.018), (.0180, -.014)] if D else [(.0250, -.050), (.0335, -.034), (.0180, -.014)], o.n(7, 22, 36)), NA, Mp)
        Mm = Mp @ Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); k = .0640
        if s > 0: mano(o, E, Mm @ T(0, .014, 0), k, BL, 3, .46, .30, -1, n=(4, 9, 15))
        else:                                                           # puno con la llave inglesa
            E.pon(esfera(.5, o.n(7, 18, 30), o.n(5, 11, 18)), BL, Mm @ T(0, .016, 0) @ S(k * 1.06, k * 1.02, k * .92), sin_filo=True); Mll = Mp @ T(0, .006, .022) @ R('Y', 14) @ R('X', 90); llave(o, E, Mll @ T(0, .048, 0), .1900)
            if D: [E.pon(capsula(suave([Mll @ Vector((-.0230, yy, .006)), Mll @ Vector((-.0140, yy, -.0250)), Mll @ Vector((.0090, yy, -.0270)), Mll @ Vector((.0200, yy, -.0150))], 3), .0098, o.n(0, 8, 14), o.n(0, 2, 4)), BL, sin_filo=True) for yy in (-.020, .001, .022)]
    cuenta(o, 'brazos')
    # ---- faros, letrero y defensas
    for s in (-1, 1): C.pon(bm_torno([(0, -.068), (.018, -.066), (.036, -.050), (.0470, -.022), (.0475, .002)] if D else [(.012, -.058), (.0475, -.006)], o.n(10, 26, 44)), NA, T(s * .1185, .4920, .177) @ R('X', -90), sin_filo=True); o.faro(s, .1185, .177, AC, 1, -4, y=.499)
    o.letrero(T(0, .4860, .1680) @ R('X', 90) @ R('Y', 180), .124, .056, .050, NA, AC, r=.016)
    o.parachoque(1, .092, .512, AC, tope=NA, k=.92); o.parachoque(-1, .092, .500, AC, tope=NA, k=.92)
    W = o.ruedas(rin=AC, banda=BL, tapa=NA, radios=0)
    for w, (sd, y) in zip(W, ((-1, YD), (1, YD), (-1, YT), (1, YT))): x = sd * (XR if D else .1665); tuerca(o, w, T(x, y, RR) @ R('Y', 90 * sd) @ T(0, 0, .022) @ R('Z', 12), .0350, .0130, .0230, OR_, (1, 2, 4))
    cuenta(o, 'final'); return W
BUSES['Tuerca'] = Tuerca
if __name__ == '__main__': principal()
