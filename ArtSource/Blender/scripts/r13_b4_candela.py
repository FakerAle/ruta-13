# -*- coding: utf-8 -*-
"""Candela, el bus de fuego: brasa y cobre, boca de fogon, corona de llamas y una llamita viva en el techo."""
from r13_flota3 import *
CA, LU, BR, LL, CO, CB, OR = 'M_Candela', 'M_CaLuz', 'M_CaBrasa', 'M_CaLlama', 'M_CaCobre', 'M_CaCarbon', 'M_CaOro'
ZA_, ZB_ = .470, .094
FLAMA = [(-.34, 0), (-.50, .20), (-.46, .44), (-.24, .66), (-.16, .82), (-.20, 1.0), (.06, .84), (.20, .62), (.28, .52), (.38, .66), (.50, .40), (.46, .18), (.32, 0)]
def px(x, y): return (x / 2048, 1 - y / 1024)
def piel(p, mat, za, zb, alto, medio=.1935, fr=.499, tr=-.503):
    """la pintura da la vuelta: 0 en el centro de la nariz, 1 en el centro de la cola, igual por los dos lados"""
    i = p.mat(mat); L = 2 * medio + fr - tr
    for f in p.bm.faces:
        if f.material_index == i:
            c0 = f.calc_center_median(); adel = c0.y > -.05
            for l in f.loops: c = l.vert.co; q = (abs(c.x) + fr - c.y) if adel else (medio + fr - c.y + max(0, medio - abs(c.x))); l[p.uv].uv = (q / L, 1 - min(1, max(0, (za - c.z) / (za - zb))) * alto / 1024)
def rampa(z0, z1, x=760, y=860, w=120, h=156):
    """color segun la altura: punta arriba, raiz abajo"""
    return lambda co, n: px(x + w / 2, y + 3 + (h - 6) * (1 - min(1, max(0, (co.z - z0) / (z1 - z0)))))
def flama(o, p, M, w, h, g=.012, dentro=True, sg=1, mat=LU):
    """lengua de fuego plana y gorda: raiz en el origen, punta hacia +Y; el color va con el largo"""
    I = M.inverted(); q = [(sg * a * w, b * h) for a, b in (FLAMA if o.D else [FLAMA[i] for i in (0, 2, 4, 5, 7, 9, 11, 12)])]
    def uv(x, y): return lambda co, n: px(x + 60, y + 3 + 150 * (1 - min(1, max(0, (I @ co).y / h))))
    def placa(M, q, g, b, uv, atras):
        r = [(v.x, v.y) for v in suave([(x, y, 0) for x, y in q + [q[0]]], o.n(1, 2, 6))][:-1]; r = r if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) > 0 else r[::-1]; p.pon((macizo if atras else extruye)(r, g, b if o.D else 0, 0, o.D < 2), mat, M, uv=uv, sin_filo=o.D > 0)
    placa(M, q, g, min(.0045, g * .4), uv(760, 860), True)
    if dentro and o.D: placa(M @ T(0, h * .05, g * .5 + .0012), [(a * .52, b * .56) for a, b in q], .004, .0016, uv(900, 860), False)
def ventanita(o, f, y, zc, w, h, i, sg=1, r=.030):
    """ventana pintada (celda i de 230)"""
    uv = lambda a, z: px(230 * i + 115 + sg * (a - y) / w * 214, 612 + 112 - (z - zc) / h * 214); c = contorno_redondo(w, h, r, o.n(2, 5, 9)); o.parche(o.V, f, y, zc, w, h, r, LU, uv, nu=3, nv=3, n0=(1, 1), d=.0016, cont=c); o.marco(o.C, f, y, zc, w, h, r, .0050, CO, .0014, n=6, cont=[(a * 1.05, b * 1.05) for a, b in c])
def cano(o, x, y, z0, h, r, inc=-10):
    """chimenea de cobre con anillo y corona de fuego; devuelve la boca"""
    M = T(x, y, z0) @ R('X', -inc); n = o.n(8, 20, 34); o.E.pon(bm_torno([(r * 1.35, -.01), (r * 1.35, .010), (r, .018), (r, h * .78), (r * 1.10, h * .80), (r * 1.10, h * .86), (r * 1.45, h), (r * 1.20, h), (r * .8, h * .90), (0, h * .88)] if o.D else [(r * 1.2, -.01), (r, .02), (r, h * .8), (r * 1.4, h), (r * .8, h * .92), (0, h * .9)], n), CO, M)
    if o.D: o.E.pon(bm_torno([(r * 1.02, h * .34), (r * 1.16, h * .36), (r * 1.16, h * .44), (r * 1.02, h * .46)], n), CB, M)
    b = M @ Vector((0, 0, h)); k = o.n(3, 5)
    for i in range(k): a = 360 * i / k; flama(o, o.E, M @ T(0, 0, h * .94) @ R('Z', a) @ T(0, r * .55, 0) @ R('X', 82), r * 1.5, r * (2.9 if i % 2 else 2.3), .008, False)
    flama(o, o.E, M @ T(0, 0, h * .94) @ R('X', 90) @ R('Y', 30), r * 1.7, r * 3.6, .012, False); o.D == 1 and print('R13 sitio chimenea', tuple(round(c, 4) for c in b)); return b
def Candela(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D
    N = [(.064, .150, .440, -.470, .070, .060, 'M_Hierro'), (.080, .176, .474, -.486, .080, .070, CB), (.1050, .1885, .490, -.498, .085, .070, CB), (.1052, .1890, .4905, -.4985, .085, .070, CA), (.150, .1925, .497, -.502, .085, .070, CA), (.215, .1940, .499, -.503, .085, .070, CA), (.300, .1920, .486, -.500, .085, .070, CA), (.360, .1890, .462, -.495, .085, .070, CA), (.415, .1855, .436, -.488, .085, .070, CA), (.462, .1815, .410, -.482, .085, .070, BR)]
    if not D: N = [N[i] for i in (0, 3, 5, 6, 9)]
    bm = o.casco(N + o.techo(.462, .1815, .410, -.482, .085, .070, .066, .060, .082, .052, BR, n=o.n(2, 7, 14), comba=.006), comba=.018); Q = o.Q = Forma(bm); g = lambda x, z, d: Q.frente(x, z, d); h = Q.atras
    for m in (CA,): piel(C, m, ZA_, ZB_, 600)
    i = C.mat(BR)
    for f in C.bm.faces:
        if f.material_index == i:
            for l in f.loops: c = l.vert.co; k = 1 + max(0, .52 - c.z) * 1.2; l[C.uv].uv = (c.x * 2.3 * k, c.y * 2.3)
    o.cinturon(.4600, o.n(.0078, .0068), CO, .0030, 6)
    # ---- costados: ventanas redondeadas, guardabarros de llamas y corona
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        for i in range(6): ventanita(o, f, .262 - .118 * i, .3820, .096, .112, i, s)
        for y0 in (YD, YT):
            o.paso(CO, s, y0, per=[(.1010, -.004), (.1015, .008), (.1070, .0160), (.1160, .0165), (.1235, .0110), (.1260, -.002)])
            # lenguas esculpidas que se van hacia atras
            for (a0, L, w, up), k in zip(((148, .150, .046, .030), (112, .120, .040, .036), (170, .105, .036, .004)), range(o.n(2, 3))):
                A = math.radians(a0); y, z = y0 + .112 * math.cos(A), RR + .112 * math.sin(A); P = [(y + .012, z - .004), (y - L * .35, z + up * .30), (y - L * .70, z + up * .40), (y - L, z + up * 1.15)]
                if y - L < -.49: continue
                Pt = suave([(a, b, 0) for a, b in P], o.n(2, 6, 11)); m = len(Pt); R_ = [w * .5 * (1 - (j / (m - 1)) ** 1.25) * (1 + .22 * math.sin(j / (m - 1) * 5)) + .0012 for j in range(m)]; q = [(p.x + r * .25, p.y + r) for p, r in zip(Pt, R_)] + [(p.x - r * .25, p.y - r) for p, r in list(zip(Pt, R_))[::-1]]
                for esc, d, x, kk in ((1, .0085, 760, 0),) + (((.50, .0125, 900, 1),) if D else ()):
                    bm = bmesh.new(); A_ = []; nn = o.n(2, 4, 6)
                    for p, r in zip(Pt, R_): A_.append([bm.verts.new(f(p.x, p.y + r * esc * (2 * j / nn - 1), .0005 + d * math.sqrt(max(0, 1 - (2 * j / nn - 1) ** 2)) * min(1, r / .008))) for j in range(nn + 1)])
                    for a, b in zip(A_, A_[1:]):
                        for j in range(nn): bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
                    bm.normal_update()
                    if sum(c.normal.x for c in bm.faces) * s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
                    ya, yb = Pt[0].x, Pt[-1].x; C.pon(bm, LU, uv=lambda co, n, ya=ya, yb=yb, x=x: px(x + 60, 863 + 150 * (1 - min(1, max(0, (co.y - ya) / (yb - ya))))), sin_filo=True, fantasma=True)
        # corona: llamas de cobre y fuego a lo largo del alero, tumbadas hacia atras
        n = o.n(6, 9)
        for i in range(n):
            y = .296 - .706 * i / (n - 1); b = f(y, .4640, .004); flama(o, E, Matrix.Translation(b) @ Matrix(((0, 0, s, 0), (-s * 1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ R('X', -s * 0) @ R('Z', s * -24) @ R('X', 20), .062 if i % 2 == 0 else .048, .086 if i % 2 == 0 else .060, .010, True, -s)
        # faros con ceja de fuego
        o.faro(s, .1185, .177, mat=CO, k=1.06, gx=-6, y=.500); Mf = T(s * .1185, g(s * .1185, .177, 0).y + .002, .177) @ R('X', -90)
        for a in (o.n((40, 90, 140), (28, 62, 96, 130, 160), (28, 62, 96, 130, 160))): flama(o, C, Mf @ R('Z', -(a if s > 0 else 180 - a)) @ T(.044, 0, .004) @ R('Z', -90), .030, .034 if a not in (90, 96) else .044, .008, False, s)
        o.luz(Q.frente(s * .165, .2560), (normal(g, s * .165, .2560) + Vector((0, .3, 0))).normalized(), .0100, 'M_FaroNaranja', CO)
        for z, m_, r in ((.2380, 'M_FaroRojo', .0200), (.1800, 'M_FaroNaranja', .0150)): o.luz(h(s * .1480, z), normal(h, s * .1480, z), r, m_, CO)
        # parabrisas de dos hojas: nino de gorra y perro
        go = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in ((-.070, -.044), (0, -.050), (.066, -.042), (.074, .008), (.058, .044), (0, .052), (-.066, .052), (-.073, 0), (-.070, -.044))], o.n(1, 4, 7))][:-1]; gs = lambda x, z, d, s=s: Q.frente(s * x, z, d)
        o.parche(V, gs, .0785, .3820, .150, .106, 0, LU, lambda x, z, s=s: px(1720 - s * x / .158 * 316, 612 + 136 - (z - .3820) / .106 * 268), cont=go, nu=12, nv=7, d=.0022, n0=(3, 2)); o.marco(C, gs, .0785, .3820, .150, .106, 0, .0056, CO, .0014, n=6, cont=[(a * 1.06, b * 1.08) for a, b in go])
        if D: o.limpia(s, .040, .3305, .092, .374)
        o.espejo(s, .372, .405, .150, mat=CO, forma=(.048, .060, .022), dz=.020)
    # ---- boca de fogon: brasas, barrotes torcidos, arco de cobre y emblema
    w, al, z = .150, .108, .182; c = [(-w / 2, -al / 2 + .016), (-w / 2 + .016, -al / 2), (w / 2 - .016, -al / 2), (w / 2, -al / 2 + .016)] + [(w / 2 * math.cos(a), al / 2 - .052 + .052 * math.sin(a)) for a in (math.pi * i / o.n(4, 14, 24) for i in range(o.n(5, 15, 25)))]
    o.parche(V, g, 0, z, w, al, 0, LU, lambda x, zz: px(210 + x / w * 404, 860 + 78 - (zz - z) / al * 150), cont=c, nu=8, nv=5, d=.0024, n0=(2, 2)); o.marco(C, g, 0, z, w, al, 0, .0086, CO, .0020, n=7, cont=[(a * 1.05, b * 1.07) for a, b in c])
    for i in range(o.n(4, 6)): m = o.n(4, 6); x = -w / 2 + w * (i + 1) / (m + 1); zt = z + al / 2 - .052 + .052 * math.sqrt(max(0, 1 - (x / (w / 2)) ** 2)); C.pon(bm_tubo([g(x, z - al / 2 + (zt - z + al / 2) * t, .0095) for t in (0, .5, 1)], .0044, o.n(4, 8)), CB)
    if D: C.pon(bm_tubo([g(-w / 2 + w * t, z - .010, .0112) for t in (i / 10 for i in range(11))], .0036, 6), CO)
    e = g(0, .2700, .004); flama(o, C, Matrix.Translation(e) @ base_z(Vector((0, 1, .10))) @ T(0, -.026, .004) if False else mira_a(e, (0, 1, .12)) @ T(0, -.030, .002), .052, .070, .012)
    o.parachoque(1, .094, .514, CO, tope=OR); o.parachoque(-1, .094, .514, CO, tope=OR)
    # ---- atras: puerta del fogon
    w, al, z = .176, .092, .2150; cc = contorno_redondo(w, al, .030, o.n(1, 6, 10)); o.parche(V, h, 0, z, w, al, .03, LU, lambda x, zz: px(590 - x / w * 290, 860 + 78 - (zz - z) / al * 150), cont=cc, nu=6, nv=4, d=.0020, n0=(2, 1)); o.marco(C, h, 0, z, w, al, .03, .0070, CO, .0016, n=6, cont=[(a * 1.05, b * 1.09) for a, b in cc])
    for x in o.n((-.03, .03), (-.054, -.018, .018, .054), (-.054, -.018, .018, .054)): C.pon(bm_tubo([h(x, z - al / 2, .0085), h(x, z + al / 2, .0085)], .0040, o.n(4, 8)), CB)
    for s in (-1, 1): hs = lambda x, zz, d, s=s: Q.atras(s * x, zz, d); ventanita(o, hs, .0760, .3820, .112, .092, 1 if s > 0 else 3, -1)
    o.bajos(.25, .82); cuenta(o, 'casco')
    # ---- techo: fogon con la llamita, lena, olla y dos canos
    zt = Q.techo(0, .06).z - .004; M = T(0, .060, zt); n = o.n(12, 32, 56)
    E.pon(bm_torno([(.104, 0), (.108, .010), (.092, .018), (.098, .030), (.118, .052), (.124, .056), (.124, .064), (.112, .064), (.100, .050), (0, .046)] if D else [(.104, 0), (.094, .020), (.122, .058), (.112, .064), (0, .048)], n), lambda f: CB if f.calc_center_median().xy.length < .110 or f.calc_center_median().z < .05 else CO, M)
    rnd = random.Random(4); k = o.n(7, 11, 13)
    for i in range(k): a = PI2 * i / k; r = .088; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=o.n(1, 1, 3), radius=.019); E.pon(b, BR if i % 3 else CB, M @ T(r * math.cos(a), r * math.sin(a), .055 + .004 * rnd.random()) @ R('Z', i * 40) @ S(1.15, .95, .70), uv=lambda co, n: (co.x * 6 + co.z * 5, co.y * 6 + co.z * 3), sin_filo=True)
    # la llamita: gota gorda con copete de tres lenguas
    zz = .052; L = lambda *q: M @ Vector(q); cap = lambda P, r: capsula([M @ Vector(q) for q in suave(P, 8)], [float(np.interp(j / (len(P) - 1) / 8, range(len(r)), [v for v in r])) if False else float(np.interp(j / ((len(P) - 1) * 8), [t / (len(r) - 1) for t in range(len(r))], r)) for j in range((len(P) - 1) * 8 + 1)], 14, 4)
    cuerpo = [esfera(.074, 28, 18, M @ T(0, 0, zz + .058) @ S(1, .94, .90)), cap([(0, -.004, zz + .085), (.004, -.022, zz + .140), (-.014, -.046, zz + .190), (.012, -.074, zz + .236)], (.058, .044, .026, .004)), cap([(-.040, -.004, zz + .070), (-.070, -.018, zz + .112), (-.062, -.036, zz + .150), (-.084, -.056, zz + .184)], (.036, .028, .016, .003)), cap([(.040, -.004, zz + .070), (.068, -.018, zz + .104), (.084, -.034, zz + .136), (.076, -.054, zz + .172)], (.036, .026, .015, .003))]
    b = fundir(o, cuerpo, (400, 1700, 8000), vox=.0058, it=6); z0 = zt + zz; E.pon(b, LU, uv=rampa(z0 - .01, z0 + .225), sin_filo=True)
    # barriga clara y cara
    E.pon(esfera(.0600, o.n(10, 22, 36), o.n(7, 14, 24), M @ T(0, .0165, zz + .044) @ S(1, 1, .84)), LU, uv=rampa(z0 - .02, z0 + .24, 900), sin_filo=True)
    for s in (-1, 1):
        ojo(o, E, L(s * .0270, .0665, zz + .068), (s * .22, 1, .16), .0185, None, mira=(-s * 6, 4), ap=40, n=(7, 16, 26)); bola(o, E, 'M_CaOro' if False else 'M_CvRosa', L(s * .0480, .0610, zz + .042), .0100, (1, .4, .65), n=(5, 10, 18))
    y1 = .0790; E.pon(bm_tubo([L(.0190 * math.cos(a), y1 + .0010 - .0025 * abs(math.cos(a)), zz + .0400 + .0130 * math.sin(a)) for a in (math.pi + math.pi * i / o.n(4, 9, 16) for i in range(o.n(5, 10, 17)))], .0036, o.n(4, 7, 10)), PU, sin_filo=True)
    if D: E.pon(casquete(.0125, 0, 90, 16, 4), 'M_CaLuz', Matrix.Translation(L(0, .0740, zz + .0330)) @ R('X', -90) @ S(1, .6, .35), uv=lambda co, n: px(820, 868))
    for s in (-1, 1): brazo(o, E, LU, [L(s * .064, .022, zz + .040), L(s * .094, .040, zz + .052), L(s * .100, .056, zz + .086 if s > 0 else zz + .034)], (.0150, .0130, .0150), n=(5, 10, 16), uv=rampa(z0 - .04, z0 + .20)); 
    o.D == 1 and print('R13 sitio llamita', tuple(round(c, 4) for c in L(0, 0, zz)), 'copete', tuple(round(c, 4) for c in L(.012, -.074, zz + .236)))
    cuenta(o, 'llamita')
    # lena cruzada atras y olla de sancocho
    zt2 = Q.techo(0, -.13).z
    for (x, y, a, z, L_, r) in ((-.092, -.115, 8, .020, .150, .0210), (-.050, -.120, -7, .020, .150, .0200), (-.072, -.115, 3, .052, .140, .0190))[:o.n(3, 3)]: MM = T(x, y, zt2 + z - .004) @ R('Z', a) @ R('X', 90) @ T(0, 0, -L_ / 2); E.pon(bm_torno([(0, 0), (r * .92, 0), (r, .004), (r, L_ - .004), (r * .92, L_), (0, L_)] if D else [(0, 0), (r, 0), (r, L_), (0, L_)], o.n(7, 14, 24)), 'M_Rama', MM, uv=3); D and [E.pon(bm_cilindro(r * .80, r * .80, .0012, 14), 'M_Costal', MM @ T(0, 0, q), sin_filo=True) for q in (-.0002, L_ - .001)]
    Mo = T(.076, -.112, zt2 - .003); nn = o.n(10, 24, 44); E.pon(bm_torno([(.030, 0), (.052, .006), (.060, .026), (.060, .052), (.056, .060), (.062, .064), (.062, .069), (.054, .069), (.051, .060), (0, .060)] if D else [(.034, 0), (.060, .024), (.058, .062), (.052, .068), (0, .060)], nn), CB, Mo); E.pon(bm_torno([(.0535, .0615), (.030, .0640), (0, .0645)], nn), OR, Mo)
    if D: [bola(o, E, m_, Mo @ Vector((x, y, .0640)), r, (1, 1, .55), n=(0, 10, 18)) for x, y, r, m_ in ((-.022, .012, .0150, 'M_CvAmarillo'), (.018, .020, .0125, 'M_HojaClara'), (.012, -.020, .0155, 'M_CvNaranja'), (-.018, -.022, .0110, 'M_HojaClara'))]; [E.pon(bm_tubo([Mo @ Vector((s * .058, -.014, .046)), Mo @ Vector((s * .074, -.012, .050)), Mo @ Vector((s * .074, .012, .050)), Mo @ Vector((s * .058, .014, .046))], .0042, 7), CO) for s in (-1, 1)]
    E.pon(bm_tubo([Mo @ Vector((.020, .010, .062)), Mo @ Vector((.056, .040, .100))], .0046, o.n(4, 8)), 'M_Madera', uv=3)
    for s in (-1, 1): cano(o, s * .094, -.300, Q.techo(s * .094, -.300).z - .006, .120, .0270, 12)
    # letrero de forja al frente
    o.letrero(T(0, .3560, .5180) @ R('X', 90 + 10) @ R('Y', 180), .140, .058, .070, CB, CO, r=.026)
    for s, a, k in ((-1, 34, .9), (1, -34, .9), (0, 0, 1.15)): flama(o, E, T(s * .052, .350, .543 - abs(s) * .004) @ R('Y', -a * .0) @ R('X', 82) @ R('Z', a), .044 * k, .056 * k, .012, True, 1 if s >= 0 else -1)
    cuenta(o, 'techo'); return o.ruedas(rin=CO, banda=LL, tapa=OR, radios=o.n(0, 7))
BUSES['Candela'] = Candela
