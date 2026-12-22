# -*- coding: utf-8 -*-
"""Segunda entrega, bloque A: glorieta, islas, casitas, paradero, losas de terror, hoja y peaje.
Uso: Blender -b -P r13_tablero2.py -- [pieza...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_deco import *
from r13_fase2 import tejado, cumbrera, rz, ruidof, mezcla, fin, ventanal, moldura_arco, banca, arco_pts
import r13_carretera as C
from mathutils.geometry import delaunay_2d_cdt

def interp(tabla, x, k=1):
    x = max(tabla[0][0], min(tabla[-1][0], x))
    for a, b in zip(tabla, tabla[1:]):
        if x <= b[0]: t = (x - a[0]) / (b[0] - a[0]); return a[k] + (b[k] - a[k]) * t
    return tabla[-1][k]
def ss(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ glorieta
EJE = .30; R_F = .06; FX, FY = .16 + R_F, math.sqrt((.46 + R_F) ** 2 - (.16 + R_F) ** 2); A_F = math.degrees(math.atan2(FY, FX))
def camino_esquina(n=12, m=5):
    """borde de la esquina nororiental: boca este -> empalme -> arco -> empalme -> boca norte. P + D*.16 cae en el filo del asfalto"""
    q = [(Vector((.5, 0, 0)), Vector((0, 1, 0)))]
    for i in range(m + 1): a = math.radians(mezcla(270, 180 + 90 - A_F, i / m)); u = Vector((math.cos(a), math.sin(a), 0)); q.append((Vector((FY, FX, 0)) + u * (R_F + .16), -u))
    for i in range(1, n): a = math.radians(mezcla(90 - A_F, A_F, i / n)); u = Vector((math.cos(a), math.sin(a), 0)); q.append((u * EJE, u))
    for i in range(m + 1): a = math.radians(mezcla(180 + A_F, 180, i / m)); u = Vector((math.cos(a), math.sin(a), 0)); q.append((Vector((FX, FY, 0)) + u * (R_F + .16), -u))
    q.append((Vector((0, .5, 0)), Vector((1, 0, 0)))); s = 0; o = []
    for i, (P, D) in enumerate(q):
        if i: s += ((P + D * .16) - (q[i - 1][0] + q[i - 1][1] * .16)).length
        o.append((P, D, s))
    return o

def altura_glorieta(x, y, k):
    """perfil del asfalto: el del anillo, que en las bocas se vuelve el de las vias vecinas. k = 1 altura, 2 oclusion"""
    r = math.hypot(x, y); a = interp(C.ASF, r - EJE, k); l, b = (x, abs(y)) if abs(y) > abs(x) else (y, abs(x)); return mezcla(a, interp(C.ASF, l, k), ss(.40, .495, b)) if r > EJE else a

def glorieta():
    p = Pieza('Glorieta'); esq = camino_esquina(); B = C.BORD; borde = []
    for k in range(4):
        M = rz(90 * k); borde += [(M @ (P + D * .16)) for P, D, s in esq]
        for x in (.142, .085, 0, -.085, -.142): borde.append(M @ Vector((x, .5, 0)))        # boca norte de esta vuelta, de este a oeste
    ni = 44; dentro = [Vector((.14 * math.cos(2 * math.pi * i / ni), .14 * math.sin(2 * math.pi * i / ni), 0)) for i in range(ni)]; V = [v.to_2d() for v in borde]; nb = len(V); V += [v.to_2d() for v in dentro]; E = [(i, (i + 1) % nb) for i in range(nb)] + [(nb + i, nb + (i + 1) % ni) for i in range(ni)]
    for r in (.158, .215, .30, .385, .442): V += [Vector((r * math.cos(2 * math.pi * (i + .5) / ni), r * math.sin(2 * math.pi * (i + .5) / ni))) for i in range(ni)]
    for k in range(4):
        for x in (-.142, -.085, 0, .085, .142): V.append((rz(90 * k) @ Vector((x, .472, 0))).to_2d())
    co, _, ca, *_ = delaunay_2d_cdt(V, E, [], 1, 1e-5); bm = bmesh.new(); la = bm.loops.layers.float.new('aoM'); vs = [bm.verts.new((v.x, v.y, altura_glorieta(v.x, v.y, 1))) for v in co]
    for f in ca:
        c = sum((co[i] for i in f), Vector((0, 0))) / 3
        if c.length < .139: continue
        g = bm.faces.new([vs[i] for i in f]); g.normal_update()
        if g.normal.z < 0: g.normal_flip()
        for l in g.loops: l[la] = altura_glorieta(l.vert.co.x, l.vert.co.y, 2)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    p.pon(bm, 'M_Asfalto', uv=C.plana)
    for k in range(4):
        M = rz(90 * k); p.pon(C.barrer(B, esq), 'M_Bordillo', M, uv=None); C.tapa(PM(p, M), (Vector((0, .5, 0)), Vector((1, 0, 0)), 0), (0, 1, 0))
        # pasto de la esquina y un par de matas
        bm = bmesh.new(); cor = [(P + D * .2) for P, D, s in esq]; q = [bm.verts.new((v.x, v.y, .0012)) for v in cor] + [bm.verts.new((.5, .5, .0012))]; cen = q[-1]; ex = len(q) - 1
        for i in range(ex - 1):
            f = bm.faces.new((cen, q[i + 1], q[i])); f.normal_update()
            if f.normal.z < 0: f.normal_flip()
        p.pon(bm, 'M_Hierba', M, uv=C.plana)
    for k, (x, y, r, s) in enumerate(((.425, .415, .085, 3), (-.43, .41, .070, 5), (-.41, -.43, .085, 8), (.415, -.425, .072, 11))): mata(p, (x, y, 0), r, 6, s, .6); p.pon(bm_roca(.024, 60 + k, .7, 1), 'M_Piedra', T(x - .055 * (1 if x > 0 else -1), y + .040 * (1 if y > 0 else -1), .004), uv=2)
    # bordillo de la isla y su pasto
    k = []; n = 36
    for i in range(n + 1): a = -2 * math.pi * i / n; u = Vector((math.cos(a), math.sin(a), 0)); k.append((u * EJE, -u, .14 * 2 * math.pi * i / n))
    p.pon(C.barrer(B, k), 'M_Bordillo', uv=None); p.pon(bm_torno([(.102, .004), (.085, .016), (.045, .024), (0, .026)], 20), 'M_HierbaClara', uv=C.plana); mata(p, (0, 0, .018), .075, 7, 21, .7)
    L = 2 * math.pi * EJE; C.linea(p, C.arco((0, 0), EJE, 7.5, 367.5, 96), [(L * (i + .22) / 12, L * (i + .78) / 12) for i in range(12)])
    o = p.objeto(35); hornear_ao([o], dist=.06, fuerza=.6, suelo=0, minimo=.4); return [o]

class PM:
    """pieza con una transformacion puesta delante"""
    def __init__(s, p, M): s.p = p; s.M = M
    def pon(s, bm, mat, M=None, **k): s.p.pon(bm, mat, s.M @ (M or Matrix()), **k)

def cierre():
    p = Pieza('Glorieta_Cierre'); a0, a1 = 61.5, 118.5; n = 16; cam = []
    for i in range(n + 1): a = math.radians(mezcla(a1, a0, i / n)); u = Vector((math.cos(a), math.sin(a), 0)); cam.append((u * EJE, u, .46 * math.radians(a1 - a0) * i / n))
    cam = [(P, D, s) for P, D, s in cam[::-1]]; cam = [(P, D, cam[0][2] - s) for P, D, s in cam]
    al = .0020; B = [(r, z + (al if z > .012 else .0008), a) for r, z, a in C.BORD[:5]]; p.pon(C.barrer(B, cam), 'M_Bordillo', uv=None)
    # lomito de pasto que tapa los bordillos que se abrian hacia la boca
    bm = bmesh.new(); la = bm.loops.layers.float.new('aoM'); A = []; m = 22; X = .272
    for i in range(m + 1):
        x = -X + 2 * X * i / m; h = ss(X, .214, abs(x)); yc = math.sqrt(.4865 ** 2 - x * x); fila = []
        for t, z, q in ((0, .0255, .60), (.22, .0315, .92), (.60, .0345, 1), (1, .0325, 1)): y = mezcla(yc, .5008, t); fila.append((bm.verts.new((x, y, .0015 + (z + .0025 * ruidof(x * 22, y * 22)) * h)), q))
        fila.append((bm.verts.new((x, .5008, 0)), .6)); A.append(fila)
    for a, b in zip(A, A[1:]):
        for j in range(4):
            f = bm.faces.new((a[j][0], b[j][0], b[j + 1][0], a[j + 1][0])); K = (a[j][1], b[j][1], b[j + 1][1], a[j + 1][1])
            for l, q in zip(f.loops, K): l[la] = q
    p.pon(bm, 'M_Hierba', uv=C.plana)
    for x, y, r, s in ((-.115, .482, .052, 4), (.120, .480, .058, 9), (.015, .488, .040, 14)): mata(p, (x, y, .028), r, 5, s, .7)
    o = p.objeto(40); hornear_ao([o], dist=.05, fuerza=.5, suelo=0, minimo=.45); return [o]

# ------------------------------------------------------------------ islas
def base_isla(p, r=.17, mat='M_Hierba', alto=.036, n=32, sube=.008):
    p.pon(bm_torno([(r, .008), (r - .001, alto - .007), (r - .005, alto), (r - .020, alto), (r - .024, alto - .006)], n), 'M_Bordillo', uv=lambda co, nn: (math.atan2(co.y, co.x) * r, co.z * 3 + math.hypot(co.x, co.y) * 2))
    p.pon(bm_torno([(r - .022, alto - .005), (r * .5, alto - .002 + sube * .7), (0, alto - .002 + sube)], n), mat, uv=(lambda co, nn: (co.x * 2.4 + .5, co.y * 2.4 + .5)) if mat != 'M_Hierba' else C.plana)

def florecita(p, x, y, z, r, mat, sem):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r); p.pon(bm, mat, T(x, y, z) @ S(1, 1, .8), sin_filo=True)

def mini_palma(p, x, y, z, alto, L, sem, frondas=12, r=.020, curva=.03):
    """palma chica: tronco anillado y frondas arqueadas de foliolos"""
    rnd = random.Random(sem); n = 8; N = 7; eje = lambda t: Vector((x + curva * math.sin(t * 2), y + curva * .6 * t * t, z + alto * t)); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []
    for i in range(N + 1): t = i / N; c = eje(t); q = r * (1.45 - .62 * t ** .5 if t < .12 else 1.0 - .22 * t); A.append([(bm.verts.new(c + Vector((math.cos(6.2832 * j / n), math.sin(6.2832 * j / n), 0)) * q), j / n * .6, t * alto * 2.4) for j in range(n + 1)])
    for a, b in zip(A, A[1:]):
        for j in range(n):
            q = (a[j], a[j + 1], b[j + 1], b[j]); f = bm.faces.new([v[0] for v in q])
            for l, v in zip(f.loops, q): l[luv].uv = (v[1], v[2])
    p.pon(bm, 'M_TroncoPalma', uv=None); K = eje(1); p.pon(bm_torno([(r * .8, -.05), (r * 1.15, -.02), (r * .9, .02), (0, .04)], 7), 'M_HojaPalma', Matrix.Translation(K), uv=2, ao=.8)
    for i in range(frondas):
        t = i / (frondas - 1); az = i * 137.5 + rnd.uniform(-9, 9); l0 = L * rnd.uniform(.92, 1.08) * (1 - .22 * t); alza = mezcla(.10, 1.5, t ** 1.2); cae = mezcla(.95, .85, t); M = Matrix.Translation(K) @ rz(az); m = 7; vis = mezcla(.55, 1, min(1, t * 1.4))
        P = [Vector((l0 * u * (1 - .14 * u), 0, l0 * (alza * u - cae * u * u))) for u in (k / m for k in range(m + 1))]; bm = bmesh.new()
        for k in range(1, m + 1):
            u = k / m; ll = l0 * .42 * math.sin(math.pi * min(1, .14 + .80 * u)) ** .7; T0 = (P[k] - P[k - 1]).normalized(); w = l0 / m * .62
            for s in (-1, 1):
                d = (T0 * .66 + Vector((0, s, 0)) * .78 + Vector((0, 0, -.36))).normalized(); a = bm.verts.new(P[k] - T0 * w); b = bm.verts.new(P[k] + T0 * w * .4); c = bm.verts.new(P[k] + d * ll * .55 + T0 * w * .5 + Vector((0, 0, .008))); e = bm.verts.new(P[k] + d * ll + Vector((0, 0, -ll * .2)))
                for q in ((a, b, c), (a, c, e)):
                    f = bm.faces.new(q); f.normal_update()
                    if f.normal.z < 0: f.normal_flip()
        p.pon(bm, 'M_HojaPalma', M, uv=2, ao=vis * rnd.uniform(.85, 1)); p.pon(bm_tubo(P[::2] + [P[-1]], .0045, 3, escala=[1.3, 1, .7, .4, .3][:len(P[::2]) + 1]), 'M_HojaPalma', M, uv=2, ao=vis)

def isla_palma():
    p = Pieza('Isla_Palma'); base_isla(p); mini_palma(p, -.005, .02, .03, .66, .215, 5, 13, .021)
    for x, y, r, s in ((-.085, .045, .036, 5), (.080, .060, .030, 7), (.055, -.085, .026, 9)): p.pon(bm_roca(r, s, .8, 2 if r > .03 else 1), 'M_Piedra', T(x, y, .045), uv=2)
    bugambilia(p, (-.070, -.060, .036), .050, 10, 3, 8); bugambilia(p, (.095, -.020, .036), .036, 7, 5, 6); mata(p, (.015, -.080, .036), .060, 6, 4, .7); mata(p, (.02, .100, .036), .060, 5, 6, .5); return fin(p, .12, .85, .40)

def isla_fuente():
    p = Pieza('Isla_Fuente'); base_isla(p, mat='M_Adoquin'); n = 16
    p.pon(bm_torno([(.128, .034), (.132, .044), (.124, .050), (.120, .088), (.128, .094), (.130, .104), (.122, .110), (.108, .110), (.104, .104), (.104, .070)], n), 'M_Bordillo', uv=2.5)
    for i in range(n):                                          # banda de azulejos
        a = 2 * math.pi * (i + .5) / n; p.pon(bm_caja(.034, .004, .024, .0015, 1), ('M_PintaAzul', 'M_ChivaAmarillo')[i % 2], rz(math.degrees(a) - 90) @ T(0, .1215, .069))
    p.pon(bm_torno([(.106, .092), (.05, .093), (0, .093)], n), 'M_Agua', uv=lambda co, nn: (co.x * 2 + .5, co.y * 2 + .5))
    p.pon(bm_torno([(.036, .086), (.034, .100), (.018, .112), (.015, .150), (.020, .165), (.034, .174), (.062, .190), (.070, .204), (.068, .210), (.058, .210), (.052, .202)], 14), 'M_Bordillo', uv=2.5)
    p.pon(bm_torno([(.060, .203), (.02, .206), (0, .207)], 14), 'M_Agua', uv=lambda co, nn: (co.x * 2, co.y * 2)); p.pon(bm_torno([(.016, .200), (.011, .212), (.010, .236), (.020, .246), (.022, .256), (.015, .270), (.006, .278), (0, .286)], 10), 'M_Bordillo', uv=2.5)
    for i in range(6):                                          # chorros que caen de la taza
        a = math.radians(60 * i + 30); c, s = math.cos(a), math.sin(a); q = [(r * c, r * s, z) for r, z in ((.066, .208), (.076, .196), (.083, .160), (.086, .096))]; p.pon(bm_tubo(q, .0085, 5, escala=[.8, 1, 1.1, 1.5]), 'M_Cascada', uv=lambda co, nn: (math.atan2(co.y, co.x) * .4, co.z * 2), ao=1, fantasma=True); C.aro(p, .086 * c, .086 * s, .0945, .006, .020, 'M_Espuma', 8)
    for i in range(4): a = math.radians(90 * i + 45); bugambilia(p, (.146 * math.cos(a), .146 * math.sin(a), .034), .022, 4, 20 + i, 4)
    return fin(p, .09, .85, .45)

def farol_triple(p, M, alto, k=1.15, mat='M_Hierro'):
    q = PM(p, M); q.pon(bm_torno([(.044, 0), (.044, .016), (.034, .024), (.026, .030), (.025, .050), (.030, .056), (.030, .064), (.017, .076), (.013, .16), (.011, alto * .62), (.016, alto * .63), (.016, alto * .655), (.009, alto * .67), (.009, alto * .86), (.018, alto * .88), (.018, alto * .90)], 9), mat, uv=2)
    C.farolito(q_(p, M), 0, 0, alto * .90, k)
    for s in (-1, 1): q.pon(bm_tubo([(0, 0, alto * .66), (s * .045, 0, alto * .70), (s * .085, 0, alto * .69), (s * .098, 0, alto * .635), (s * .098, 0, alto * .60)], .0060, 5), mat); C.farolito(q_(p, M), s * .098, 0, alto * .60 - .100 * k * .92, k * .92)
class q_:
    """para funciones que piden pieza y usan T(x, y, z): las manda a traves de M"""
    def __init__(s, p, M): s.p = p; s.M = M
    def pon(s, bm, mat, M=None, *a, **k): s.p.pon(bm, mat, s.M @ (M or Matrix()), *a, **k)

def isla_farol():
    p = Pieza('Isla_Farol'); base_isla(p); farol_triple(p, T(0, 0, .036), .60, 1.2)
    for i in range(7):
        a = math.radians(i * 360 / 7 - 90); r = .100; x, y = r * math.cos(a), r * math.sin(a)
        if i % 2: mata(p, (x, y, .034), .062, 5, 30 + i, .7)
        else: bugambilia(p, (x, y, .036), .042, 8, 40 + i, 7)
    return fin(p, .10, .85, .42)

# ------------------------------------------------------------------ casitas
def ventanita(p, x, y, z, w, h, marco='M_MaderaOscura', hojas=None, repisa=None, arco=False):
    """ventana encendida que mira al sur, con marco, cruceta y (si se pide) contraventanas abiertas"""
    M = T(x, y, z) @ R('X', 90)
    if arco: pts = arco_pts(w, h, 6)
    else: pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, b, .002)) for a, b in pts]); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_VentanaLuz', M, uv=lambda co, n: ((co.x - x) / w + .5, (co.z - z) / h))
    e = max(.0055, w * .085); p.pon(bm_tubo([M @ Vector((a, b, .004)) for a, b in pts], e, 4, cerrado=True), marco, uv=2); p.pon(bm_caja(e * .9, h, .006), marco, M @ T(0, h / 2, .005), uv=2); p.pon(bm_caja(w, e * .9, .006), marco, M @ T(0, h * .58, .005), uv=2)
    if hojas:
        for s in (-1, 1): p.pon(bm_caja(w * .46, h * 1.06, .008, .002, 1), hojas, M @ T(s * (w * .5 + w * .27), h * .5, .006) @ R('Y', -s * 16), uv=2)
    if repisa: p.pon(bm_caja(w * 1.5, .014, .016, .003, 1), repisa, T(x, y - .010, z - .008))

def portal(p, x, y, z, w, h, mat, marco='M_PintaBlanca', luz=True):
    """puerta de madera pintada, con montante encendido y perilla"""
    M = T(x, y, z) @ R('X', 90); hp = h * .74
    p.pon(bm_caja(w, hp, .012, .002, 1), mat, M @ T(0, hp / 2, .003), uv=2)
    for s in (-1, 1): p.pon(bm_caja(w * .34, hp * .36, .006, .003, 1), mat, M @ T(s * w * .22, hp * .70, .010), uv=2, ao=.82); p.pon(bm_caja(w * .34, hp * .34, .006, .003, 1), mat, M @ T(s * w * .22, hp * .26, .010), uv=2, ao=.82)
    pts = [(-w / 2, hp), (w / 2, hp)] + [(w / 2 * math.cos(math.pi * i / 6), hp + (h - hp) * math.sin(math.pi * i / 6)) for i in range(1, 6)]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, b, .003)) for a, b in pts]); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_VentanaLuz', M, uv=lambda co, n: ((co.x - x) / w * .6 + .5, .55))
    p.pon(bm_tubo([M @ Vector(v) for v in [(-w / 2, 0, .005), (-w / 2, hp, .005)] + [(w / 2 * math.cos(math.pi * i / 6), hp + (h - hp) * math.sin(math.pi * i / 6), .005) for i in range(5, 0, -1)] + [(w / 2, hp, .005), (w / 2, 0, .005)]], w * .10, 4), marco, uv=2)
    bolita(p, M @ Vector((w * .30, hp * .48, .014)), w * .07, 'M_BordeParada', 1); p.pon(bm_caja(w * 1.5, .030, .014, .004, 1), 'M_Bordillo', T(x, y - .015, z + .003), uv=2)

def balcon(p, x0, x1, y, z, prof, mat, n=9, alto=.052, flores=4, sem=1):
    """balcon de madera al sur: piso, ganchos, barandal torneado y flores que cuelgan"""
    L = x1 - x0; xc = (x0 + x1) / 2; yf = y - prof; p.pon(bm_caja(L + .012, prof + .008, .012, .003, 1), 'M_MaderaOscura', T(xc, y - prof / 2, z), uv=2)
    for i in range(3): x = x0 + L * (.10 + .40 * i); p.pon(bm_tubo([(x, y, z - .038), (x, y - prof * .55, z - .020), (x, yf + .006, z - .006)], .0055, 4), 'M_MaderaOscura')
    p.pon(bm_caja(L + .012, .011, .011, .002, 1), mat, T(xc, yf, z + alto)); p.pon(bm_caja(L, .008, .007), mat, T(xc, yf, z + .016))
    for s in (x0, x1): p.pon(bm_caja(.011, prof, .011, .002, 1), mat, T(s, y - prof / 2, z + alto)); p.pon(bm_caja(.013, .013, alto + .012, .002, 1), mat, T(s, yf, z + alto / 2))
    for i in range(1, n): p.pon(bm_caja(.0065, .0065, alto), mat, T(x0 + L * i / n, yf, z + alto / 2))
    for i in range(flores): bugambilia(p, (x0 + L * (i + .5) / flores, yf - .008, z + alto * .78), .021, 6, sem * 10 + i, 4)

def cuerpo_casa(p, x, y0, y1, h, zc, mat, zoc='M_ZocaloRojo', fronton='y', z0=.030):
    """muros y hastiales. fronton 'y' = cumbrera norte-sur (frente en punta); 'x' = cumbrera este-oeste; None = a cuatro aguas"""
    yc = (y0 + y1) / 2; bm = bmesh.new(); A = [bm.verts.new(v) for v in ((-x, y0, z0), (x, y0, z0), (x, y1, z0), (-x, y1, z0))]; B = [bm.verts.new((v.co.x, v.co.y, h)) for v in A]
    if fronton == 'y': s, n = bm.verts.new((0, y0, zc)), bm.verts.new((0, y1, zc)); bm.faces.new((A[0], A[1], B[1], s, B[0])); bm.faces.new((A[2], A[3], B[3], n, B[2])); bm.faces.new((A[1], A[2], B[2], B[1])); bm.faces.new((A[3], A[0], B[0], B[3]))
    elif fronton == 'x': e, o = bm.verts.new((x, yc, zc)), bm.verts.new((-x, yc, zc)); bm.faces.new((A[1], A[2], B[2], e, B[1])); bm.faces.new((A[3], A[0], B[0], o, B[3])); bm.faces.new((A[0], A[1], B[1], B[0])); bm.faces.new((A[2], A[3], B[3], B[2]))
    else:
        for i in range(4): bm.faces.new((A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); p.pon(bm, mat, uv=1.6)
    p.pon(bm_caja(2 * x + .010, y1 - y0 + .010, .052, .004, 1), zoc, T(0, yc, z0 + .026), uv=1.6)
    for sx in (-1, 1): p.pon(bm_caja(.016, .016, h - z0 - .01, .002, 1), 'M_PintaBlanca', T(sx * (x - .002), y0 + .002, (h + z0) / 2 + .02))

def chimenea(p, x, y, z, h=.085, mat='M_Pared'):
    p.pon(bm_caja(.042, .042, h, .003, 1), mat, T(x, y, z + h / 2), uv=2); p.pon(bm_caja(.056, .056, .012, .003, 1), 'M_Teja', T(x, y, z + h), uv=2); p.pon(bm_caja(.026, .026, .008), 'M_Hierro', T(x, y, z + h + .006), ao=.5)

def isla_casita_a():
    """frente en punta, crema con zocalo rojo, balcon turquesa"""
    p = Pieza('Isla_Casita_A'); base_isla(p, .212, 'M_Adoquin', .034, 36, .002); x, y0, y1, h, zc = .134, -.098, .096, .392, .540; cuerpo_casa(p, x, y0, y1, h, zc, 'M_Pared')
    ex = x + .044; ys, yn = y0 - .034, y1 + .028; za = h - .044 * (zc - h) / x + .004
    tejado(p, (-ex, yn, za), (-ex, ys, za), (0, yn, zc + .006), (0, ys, zc + .006), .054, .072, 3); tejado(p, (ex, ys, za), (ex, yn, za), (0, ys, zc + .006), (0, yn, zc + .006), .054, .072, 4); cumbrera(p, (0, ys - .004, zc + .012), (0, yn, zc + .012), .024, .06)
    for s in (-1, 1): p.pon(bm_tubo([(s * ex, ys - .001, za - .006), (0, ys - .001, zc - .002)], .0095, 4), 'M_AzulColonial', uv=2)
    portal(p, 0, y0 - .004, .034, .086, .176, 'M_AzulColonial')
    for s in (-1, 1): ventanita(p, s * .090, y0 - .004, .092, .060, .088, 'M_AzulColonial', None, 'M_ZocaloRojo')
    balcon(p, -.124, .124, y0, .238, .040, 'M_AzulColonial', 9, .042, 4, 2); ventanita(p, 0, y0 - .004, .246, .080, .128, 'M_AzulColonial', arco=True)
    for s in (-1, 1): ventanita(p, s * .090, y0 - .004, .272, .052, .080, 'M_AzulColonial')
    Mr = T(0, y0 - .004, .440) @ R('X', 90); p.pon(bm_torno([(.034, 0), (.034, .008), (.026, .010), (.025, .004)], 12), 'M_AzulColonial', Mr); bm = bmesh.new(); bm.faces.new([bm.verts.new((.026 * math.cos(math.pi * i / 6), .026 * math.sin(math.pi * i / 6), .005)) for i in range(12)]); p.pon(bm, 'M_VentanaLuz', Mr, uv=lambda co, n: (co.x * 10 + .5, (co.z - .440) * 10 + .5))
    chimenea(p, .076, .050, .460, .095)
    for s in (-1, 1): C.farolito(p, s * .056, y0 - .014, .150, .50); maceta(p, s * .070, y0 - .052, .018, 11 + s, .033)
    return fin(p, .10, .85, .42)

def isla_casita_b():
    """dos pisos a cuatro aguas, amarilla con madera verde y balcon corrido"""
    p = Pieza('Isla_Casita_B'); base_isla(p, .215, 'M_Ladrillo', .034, 36, .002); x, y0, y1, h = .150, -.098, .084, .424; cuerpo_casa(p, x, y0, y1, h, 0, 'M_ParedAmarilla', 'M_PintaVerde', None)
    ex, ys, yn, za, zr, xr, yr = .184, -.146, .114, .418, .520, .086, -.006
    for q, s in (((( -ex, ys, za), (ex, ys, za), (-xr, yr, zr), (xr, yr, zr)), 3), (((ex, ys, za), (ex, yn, za), (xr, yr, zr), (xr, yr + .001, zr)), 5), (((-ex, yn, za), (-ex, ys, za), (-xr, yr + .001, zr), (-xr, yr, zr)), 6), (((ex, yn, za), (-ex, yn, za), (xr, yr, zr), (-xr, yr, zr)), 7)): tejado(p, *q, .058 if s < 7 else .075, .080, s)
    cumbrera(p, (-xr, yr, zr + .004), (xr, yr, zr + .004), .023, .06)
    for s in (-1, 1): cumbrera(p, (s * ex, ys, za + .010), (s * xr, yr, zr + .006), .021, .06)
    p.pon(bm_caja(2 * ex - .01, .010, .014, .002, 1), 'M_PintaVerde', T(0, ys + .006, za - .010))
    balcon(p, -.162, .162, y0, .222, .036, 'M_PintaVerde', 11, .042, 5, 4)
    for i in (0, 3): xx = -.162 + .324 * i / 3; p.pon(bm_caja(.014, .014, .200, .002, 1), 'M_PintaVerde', T(xx, y0 - .036, .318)); p.pon(bm_caja(.014, .014, .190, .002, 1), 'M_PintaVerde', T(xx, y0 - .036, .128))
    portal(p, 0, y0 - .004, .034, .082, .168, 'M_PintaVerde'); ventanita(p, 0, y0 - .004, .230, .070, .124, 'M_PintaVerde', arco=True)
    for s in (-1, 1): ventanita(p, s * .098, y0 - .004, .092, .056, .086, 'M_PintaBlanca', 'M_PintaVerde'); ventanita(p, s * .098, y0 - .004, .258, .056, .084, 'M_PintaBlanca', 'M_PintaVerde')
    chimenea(p, -.064, .046, .455, .085, 'M_ParedAmarilla')
    for s in (-1, 1): C.farolito(p, s * .056, y0 - .016, .142, .50); maceta(p, s * .128, y0 - .062, .018, 15 + s, .033)
    return fin(p, .10, .85, .42)

def isla_casita_c():
    """una planta y buhardilla, coral con puerta azul, porche en punta y chimenea de piedra"""
    p = Pieza('Isla_Casita_C'); base_isla(p, .214, 'M_Hierba', .034, 36, .003); x, y0, y1, h, zc = .152, -.084, .092, .286, .418; yc = (y0 + y1) / 2; cuerpo_casa(p, x, y0, y1, h, zc, 'M_ParedCoral', 'M_PintaAzul', 'x')
    ex = x + .032; ov = .030; pe = (zc - h) / (yc - y0); ys, yn = y0 - ov, y1 + ov; za = h - ov * pe + .006
    tejado(p, (-ex, ys, za), (ex, ys, za), (-ex, yc, zc + .006), (ex, yc, zc + .006), .056, .072, 3); tejado(p, (ex, yn, za), (-ex, yn, za), (ex, yc, zc + .006), (-ex, yc, zc + .006), .070, .100, 4); cumbrera(p, (-ex, yc, zc + .012), (ex, yc, zc + .012), .024, .06)
    for s in (-1, 1): p.pon(bm_tubo([(s * ex, ys, za - .006), (s * ex, yc, zc - .002), (s * ex, yn, za - .006)], .0080, 4), 'M_PintaBlanca')
    # porche en punta adelantado, a la izquierda
    px, pw, py, ph, pz = -.066, .068, -.130, .236, .326; q = q_(p, T(px, 0, 0)); bm = bmesh.new(); A = [bm.verts.new(v) for v in ((-pw, py, .03), (pw, py, .03), (pw, py, ph), (0, py, pz), (-pw, py, ph))]; bm.faces.new(A); B = [bm.verts.new(v) for v in ((pw, y0, .03), (pw, y0, ph), (-pw, y0, .03), (-pw, y0, ph))]; bm.faces.new((A[1], B[0], B[1], A[2])); bm.faces.new((B[2], A[0], A[4], B[3])); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True); q.pon(bm, 'M_PintaBlanca', uv=1.6)
    e = pw + .024; zb = ph - .024 * (pz - ph) / pw + .004; yb = y0 + .050
    tejado(q, (-e, yb, zb), (-e, py - .020, zb), (0, yb, pz + .006), (0, py - .020, pz + .006), .050, .066, 8); tejado(q, (e, py - .020, zb), (e, yb, zb), (0, py - .020, pz + .006), (0, yb, pz + .006), .050, .066, 9); cumbrera(q, (0, py - .024, pz + .011), (0, yb, pz + .011), .021, .055)
    for s in (-1, 1): q.pon(bm_tubo([(s * e, py - .021, zb - .005), (0, py - .021, pz - .001)], .0085, 4), 'M_PintaAzul')
    portal(p, px, py - .004, .034, .090, .178, 'M_PintaAzul', 'M_PintaAzul'); bolita(p, (px, py - .008, .262), .016, 'M_FarolLuz', 2)
    ventanita(p, .078, y0 - .004, .096, .098, .124, 'M_PintaBlanca', None); 
    for s in (-1, 1): p.pon(bm_caja(.022, .010, .132, .002, 1), 'M_PintaAzul', T(.078 + s * .066, y0 - .008, .158))
    p.pon(bm_caja(.120, .024, .022, .003, 1), 'M_MaderaOscura', T(.078, y0 - .014, .082), uv=2)
    for i in range(4): bugambilia(p, (.034 + .030 * i, y0 - .018, .094), .020, 6, 30 + i, 3)
    # buhardilla encendida, adelantada al faldon
    bx, bw, by, bz, bh = .078, .050, y0 - .004, .300, .392; q = q_(p, T(bx, 0, 0)); bm = bmesh.new(); A = [bm.verts.new(v) for v in ((-bw, by, bz - .03), (bw, by, bz - .03), (bw, by, bh - .012), (0, by, bh + .034), (-bw, by, bh - .012))]; bm.faces.new(A); B = [bm.verts.new(v) for v in ((bw, by + .08, bz - .03), (bw, by + .08, bh - .012), (-bw, by + .08, bz - .03), (-bw, by + .08, bh - .012))]; bm.faces.new((A[1], B[0], B[1], A[2])); bm.faces.new((B[2], A[0], A[4], B[3])); q.pon(bm, 'M_PintaBlanca', uv=1.6)
    tejado(q, (-bw - .014, by + .085, bh - .020), (-bw - .014, by - .014, bh - .020), (0, by + .085, bh + .042), (0, by - .014, bh + .042), .046, .060, 11); tejado(q, (bw + .014, by - .014, bh - .020), (bw + .014, by + .085, bh - .020), (0, by - .014, bh + .042), (0, by + .085, bh + .042), .046, .060, 12); ventanita(p, bx, by - .003, bz - .002, .064, .084, 'M_PintaAzul')
    for k in range(4): p.pon(bm_caja(.052 - .004 * k, .050 - .003 * k, .060, .008, 1), 'M_Piedra', T(-x - .004 + .002 * k, .050, .060 + .126 * k) @ S(1, 1, 2.1), uv=2, liso=False)
    p.pon(bm_caja(.056, .054, .014, .004, 1), 'M_Bordillo', T(-x + .002, .050, .506), uv=2); p.pon(bm_caja(.026, .026, .010), 'M_Hierro', T(-x + .002, .050, .514), ao=.5)
    mata(p, (.135, -.122, .032), .050, 5, 5, .7); bugambilia(p, (.045, -.158, .034), .030, 7, 8, 5)
    return fin(p, .10, .85, .42)

# ------------------------------------------------------------------ paradero
def paradero():
    """caseta abierta al sur: techo corto y echado hacia atras para que se vean la banca y quien espera"""
    p = Pieza('Paradero'); W, D = .33, .21; p.pon(bm_caja(W, D, .022, .005, 1, 3), 'M_Ladrillo', T(0, 0, .011), uv=lambda co, n: (co.x * 2.6, (co.y if abs(n.z) > .5 else co.z) * 2.6)); p.pon(bm_anillo(contorno_redondo(W + .012, D + .012, .016, 2), [(0, 0), (.001, .022), (.004, .027), (.016, .027), (.019, .022)]), 'M_Bordillo', uv=2)
    xp, yb, yf = .138, .076, .016; zt = .300
    for s in (-1, 1):
        for y, z in ((yb, zt + .020), (yf, zt - .004)): p.pon(bm_caja(.018, .018, z - .02, .003, 1), 'M_PintaVerde', T(s * xp, y, .02 + (z - .02) / 2)); p.pon(bm_caja(.028, .028, .014, .004, 1), 'M_Bordillo', T(s * xp, y, .031), uv=2)
        p.pon(bm_tubo([(s * xp, yf, zt - .060), (s * (xp - .022), yf, zt - .028), (s * (xp - .050), yf, zt - .014)], .0060, 4), 'M_PintaVerde')
    p.pon(bm_caja(2 * xp, .012, .250, .003, 1, 2), 'M_ParedAmarilla', T(0, yb, .150), uv=2); p.pon(bm_caja(2 * xp, .016, .050, .002, 1), 'M_PintaVerde', T(0, yb - .001, .050)); p.pon(bm_caja(2 * xp, .018, .010, .003, 1), 'M_PintaVerde', T(0, yb - .001, .082))
    p.pon(bm_caja(.080, .006, .060, .002, 1), 'M_PintaBlanca', T(-.082, yb - .009, .178)); p.pon(bm_caja(.066, .004, .046, .001, 1), 'M_PintaAzul', T(-.082, yb - .012, .178)); p.pon(bm_tubo([(-.106, yb - .015, .166), (-.092, yb - .015, .186), (-.078, yb - .015, .170), (-.060, yb - .015, .190)], .0028, 3), 'M_ChivaAmarillo')
    p.pon(bm_caja(2 * xp + .02, .014, .016, .003, 1), 'M_PintaVerde', T(0, yf, zt - .004))
    ex = .170; y0, y1, yc = -.018, .114, .060; tejado(p, (-ex, y0, zt - .004), (ex, y0, zt - .004), (-ex, yc, zt + .052), (ex, yc, zt + .052), .050, .050, 3); tejado(p, (ex, y1, zt + .012), (-ex, y1, zt + .012), (ex, yc, zt + .052), (-ex, yc, zt + .052), .070, .080, 4); cumbrera(p, (-ex, yc, zt + .056), (ex, yc, zt + .056), .021, .055)
    for s in (-1, 1): p.pon(bm_tubo([(s * (ex - .002), y0 + .002, zt - .010), (s * (ex - .002), yc, zt + .044), (s * (ex - .002), y1, zt + .006)], .0065, 4), 'M_PintaVerde')
    for i in range(3): p.pon(bm_caja(.200, .015, .010, .002, 1), 'M_Madera', T(.022, .010 + .019 * i, .078), uv=2, desfase=(i * .3, 0))
    for i in range(2): p.pon(bm_caja(.200, .008, .016, .002, 1), 'M_Madera', T(.022, .060, .102 + .022 * i), uv=2, desfase=(i * .4, .3))
    for s in (-1, 1): p.pon(bm_caja(.010, .048, .054, .002, 1), 'M_Hierro', T(.022 + s * .080, .030, .050))
    C.farolito(p, .085, yf - .004, zt - .092, .78); p.pon(bm_tubo([(.085, yf - .004, zt - .016), (.085, yf - .004, zt - .004)], .004, 4), 'M_Hierro')
    # letrero 13 de pie sobre el alero
    M = T(0, y0 + .016, zt + .048) @ R('X', 72); p.pon(bm_caja(.126, .068, .012, .004, 1), 'M_PintaVerde', M); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((a * .056, b * .028, .0075)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for l, v in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[luv].uv = v
    p.pon(bm, 'M_Letrero13', M, uv=None); maceta(p, -.136, -.074, .020, 7, .020); return fin(p, .09, .85, .42)

# ------------------------------------------------------------------ losas
def engrane():
    p = Pieza('Engrane'); nd = 9; R1, R0 = .120, .094; cont = []
    for i in range(nd):
        a = 2 * math.pi * i / nd + math.pi / 2; w = 2 * math.pi / nd
        for r, d in ((R0, -.50), (R0, -.31), (R1, -.17), (R1, .17), (R0, .31)): cont.append((r * math.cos(a + d * w), r * math.sin(a + d * w)))
    p.pon(bm_anillo(cont, [(.001, 0), (0, .004), (0, .019), (.003, .023), (.008, .025)]), 'M_Engrane', uv=1)
    # cara de arriba: corona hasta el hueco, radios y cubo
    nh = len(cont); bm = bmesh.new(); A = [bm.verts.new((x, y, .025)) for x, y in _dentro(cont, .008)]; B = [bm.verts.new((.064 * math.cos(math.atan2(v.co.y, v.co.x)), .064 * math.sin(math.atan2(v.co.y, v.co.x)), .025)) for v in A]; Cc = [bm.verts.new((v.co.x * .94, v.co.y * .94, .010)) for v in B]
    for i in range(nh): j = (i + 1) % nh; bm.faces.new((A[i], A[j], B[j], B[i])); bm.faces.new((B[i], B[j], Cc[j], Cc[i]))
    p.pon(bm, 'M_Engrane', uv=1); p.pon(bm_torno([(.066, .009), (0, .009)], 24), 'M_EngraneOscuro', uv=1, ao=.8)
    for i in range(5): p.pon(bm_caja(.016, .044, .014, .004, 1), 'M_Engrane', rz(72 * i) @ T(0, .042, .015))
    p.pon(bm_torno([(.028, .006), (.028, .026), (.024, .031), (.014, .031), (.011, .028), (.011, .014)], 14), 'M_Engrane', uv=1); p.pon(bm_torno([(.012, .016), (0, .018)], 10), 'M_EngraneOscuro', ao=.6)
    o = p.objeto(35); hornear_ao([o], dist=.04, fuerza=.8, minimo=.45); return [o]
def _dentro(cont, d):
    n = len(cont); E = [Vector((x, y)) for x, y in cont]; o = []
    for i in range(n): a = (E[i] - E[i - 1]).normalized(); b = (E[(i + 1) % n] - E[i]).normalized(); na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x)); m = (na + nb).normalized(); o.append(tuple(E[i] + m * d / max(.3, m.dot(na))))
    return o

def eslabon():
    """dos eslabones a lo largo del norte; repetido cada .25 la cadena sigue sin corte"""
    p = Pieza('Eslabon'); r = .0115; L, w = .165 - 2 * r, .072 - 2 * r; rr = w / 2; pts = []
    for i in range(9): a = math.pi * i / 8; pts.append((rr * math.cos(a), (L / 2 - rr) + rr * math.sin(a)))
    for i in range(9): a = math.pi + math.pi * i / 8; pts.append((rr * math.cos(a), -(L / 2 - rr) + rr * math.sin(a)))
    p.pon(bm_tubo([(a, b, 0) for a, b in pts], r, 7, cerrado=True), 'M_Cadena', T(0, -.0625, .036) @ R('Y', 22), uv=4); p.pon(bm_tubo([(a, b, 0) for a, b in pts], r, 7, cerrado=True), 'M_Cadena', T(0, .0625, .036) @ R('Y', -68), uv=4)
    o = p.objeto(60); hornear_ao([o], dist=.04, fuerza=.8, minimo=.45, suelo=0); return [o]

def losa_t():
    p = Pieza('Losa_Movil_T'); W = .97; R0 = .085; ext = contorno_redondo(W, W, R0, 6); A = C.ALTO_LOSA; H = C.ALTO_MARCO
    u = lambda co, n: ((co.x if abs(n.y) > abs(n.x) else co.y) * 1.4, co.z * 1.4 + .3)
    p.pon(bm_anillo(ext, [(.020, 0), (.008, .004), (.003, .014), (.004, .036), (.010, .040)]), 'M_LosaCanto', uv=u, ao=lambda c: .50 + 10 * min(c.z, .035)); p.pon(bm_anillo(ext, [(.010, .040), (.013, .044), (.005, .050), (.001, .060), (.002, .080)]), 'M_LosaCanto', uv=u, ao=lambda c: .60 if c.z < .046 or c.z > .075 else 1)
    p.pon(bm_anillo(ext, [(.002, .078), (-.003, .081), (-.005, .089), (-.002, .0955), (.004, H), (.017, H), (.0230, .0958), (.0255, .0915), (.0260, .0885)]), 'M_MarcoDoradoHierro', uv=1)
    for k in range(4):                                          # remaches del marco y esquineras
        for x in (-.36, -.12, .12, .36): p.pon(bm_torno([(.0068, 0), (.0058, .0030), (0, .0045)], 6), 'M_MarcoDoradoHierro', rz(90 * k) @ T(x, W / 2 - .0105, H - .0006))
    bm = bmesh.new(); la = bm.loops.layers.float.new('aoM'); aros = [([bm.verts.new((x, y, A)) for x, y in contorno_redondo(W - 2 * d, W - 2 * d, max(.012, R0 - d), 6)], a) for d, a in ((.023, .50), (.040, .78), (.075, 1))]
    for (a, ka), (b, kb) in zip(aros, aros[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a); f = bm.faces.new((a[i], a[j], b[j], b[i]))
            for l, k in zip(f.loops, (ka, ka, kb, kb)): l[la] = k
    f = bm.faces.new(aros[-1][0])
    for l in f.loops: l[la] = 1
    bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_LosaPiedra', uv=C.plana)
    b = bmesh.new(); b.faces.new([b.verts.new((x, y, 0)) for x, y in contorno_redondo(W - .032, W - .032, R0 - .016, 6)][::-1]); p.pon(b, 'M_LosaCanto', uv=1, ao=.4)
    o = p.objeto(); hornear_ao([o], dist=.05, fuerza=.5, suelo=None); return [o]

def losa_grieta():
    """capa a .1215 del suelo: pasa por encima de la via que lleve la losa (bordillo a .118)"""
    p = Pieza('Losa_Grieta'); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); w = .462; q = [bm.verts.new((x, y, .1215)) for x, y in contorno_redondo(2 * w, 2 * w, .06, 4)]; f = bm.faces.new(q)
    for l in f.loops: l[luv].uv = (l.vert.co.x / (2 * w) + .5, l.vert.co.y / (2 * w) + .5)
    bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_Grietas', uv=None); o = p.objeto(); hornear_ao([o]); return [o]

def losa_riel():
    """dos flechas talladas en cada lado, a los costados de la via, que apuntan hacia fuera: esta losa se desliza. Debajo, el riel de hierro en L"""
    p = Pieza('Losa_Riel'); z = C.ALTO_LOSA - .002
    def tri(h, w, r, seg=3):
        P = [Vector((0, h * .62)), Vector((-w, -h * .38)), Vector((w, -h * .38))]; o = []
        for i in range(3):
            q, u, v = P[i], (P[i - 1] - P[i]).normalized(), (P[(i + 1) % 3] - P[i]).normalized(); d = r / math.tan(u.angle(v) / 2); A, B = q + u * d, q + v * d
            for k in range(seg + 1): t = k / seg; o.append(tuple((A * (1 - t) ** 2) + q * (2 * t * (1 - t)) + B * t * t))
        return o
    for k in range(4):
        M = rz(90 * k); c = .4400; e = .262; g = .0130                     # riel: de un costado de la via a la esquina y al otro costado
        cam = [(e, c), (c - .050, c)] + [(c - .050 + .050 * math.sin(math.radians(a)), c - .050 + .050 * math.cos(math.radians(a))) for a in (22, 45, 68)] + [(c, c - .050), (c, e)]
        p.pon(bm_tubo([(x, y, z + .004) for x, y in cam], .0050, 5), 'M_RielPlaca', M, uv=2); p.pon(bm_tubo([(x - (g if i > 1 else 0) * (1 if y < x + .001 else .3), y - (g if i < len(cam) - 2 else 0) * (1 if x < y + .001 else .3), z + .004) for i, (x, y) in enumerate(cam)], .0034, 4), 'M_RielPlaca', M, uv=2)
        for F in (M @ T(.292, .372, z), M @ T(.372, .292, z) @ rz(-90)): p.pon(extruye(tri(.102, .064, .012), .010, .003, .004), 'M_RielPlaca', F); p.pon(extruye(tri(.074, .045, .009), .006, .002, .0105), 'M_RielFlecha', F @ T(0, -.001, 0))
    o = p.objeto(35); hornear_ao([o], dist=.02, fuerza=.5, minimo=.5); return [o]

def hueco():
    """foso embarrado con la huella de la losa que falta; fondo a -.075 (la celda va sin Suelo_Fijo debajo)"""
    p = Pieza('Hueco_Barro'); W = .955; R0 = .075; Z = -.075; rnd = random.Random(6); ext = contorno_redondo(W, W, R0, 6); n = len(ext)
    q = [(x + .010 * ruidof(x * 9, y * 9, 2), y + .010 * ruidof(x * 9, y * 9, 7)) for x, y in ext]; bm = bmesh.new(); A = [bm.verts.new((x, y, 0)) for x, y in q]; E = [bm.verts.new((max(-.5, min(.5, x * 1.4)), max(-.5, min(.5, y * 1.4)), 0)) for x, y in ext]
    for i in range(n): j = (i + 1) % n; f = bm.faces.new((E[i], E[j], A[j], A[i]))
    p.pon(bm, 'M_Hierba', uv=C.plana)
    u = lambda co, nn: ((co.x if abs(nn.y) > abs(nn.x) else co.y) * 1.1, co.z * 1.6 + co.x * .2); p.pon(bm_anillo(q, [(0, 0), (.003, -.005), (.006, -.010)]), 'M_Hierba', uv=C.plana, ao=.8); p.pon(bm_anillo(_dentro(q, .006), [(0, -.010), (.004, -.016), (.010, -.050), (.022, Z + .006)]), 'M_Tierra', uv=u, ao=.85)
    bm = bmesh.new(); la = bm.loops.layers.float.new('aoM'); ar = []; cota = lambda x, y: Z + .007 * ruidof(x * 5, y * 5, 1) - .006 * (ss(.030, .012, abs(abs(x) - .16)) if abs(y) < .36 else 0)
    base = _dentro(q, .028)
    for k, a in ((1, .50), (.95, .72), (.86, .95), (.72, 1), (.56, 1), (.40, 1), (.24, 1), (.10, 1)): ar.append(([bm.verts.new((x * k, y * k, (Z + .006) if k == 1 else cota(x * k, y * k))) for x, y in base], a))
    for (a, ka), (b, kb) in zip(ar, ar[1:]):
        for i in range(n):
            j = (i + 1) % n; f = bm.faces.new((a[i], a[j], b[j], b[i]))
            for l, k in zip(f.loops, (ka, ka, kb, kb)): l[la] = k
    f = bm.faces.new(ar[-1][0])
    for l in f.loops: l[la] = 1
    p.pon(bm, 'M_Lodo', uv=lambda co, nn: (co.x * 1.3, co.y * 1.3))
    for x, y, a, b, s in ((-.17, .10, .15, .085, 1), (.19, -.14, .13, .075, 2), (.06, .27, .08, .045, 3), (-.22, -.24, .07, .05, 4)):
        bm = bmesh.new(); c = [bm.verts.new((x + a * math.cos(6.2832 * i / 18) * (1 + .22 * ruidof(math.cos(6.2832 * i / 18) * 1.6, math.sin(6.2832 * i / 18) * 1.6, s * 3)), y + b * math.sin(6.2832 * i / 18) * (1 + .22 * ruidof(math.sin(6.2832 * i / 18) * 1.6, math.cos(6.2832 * i / 18) * 1.6, s * 5)), Z + .0065)) for i in range(18)]; f = bm.faces.new(c); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_Charco', ao=1)
    for i in range(13):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(.015, .034); d = .40; x, y = max(-.40, min(.40, math.cos(a) * .6)), max(-.40, min(.40, math.sin(a) * .6)); p.pon(bm_roca(r, 500 + i, .75, 1), 'M_Piedra', T(x, y, Z + r * .25) @ rz(rnd.uniform(0, 360)), uv=2)
    for i in range(4): x = (-.36, -.10, .22, .40)[i]; y = .455; p.pon(bm_tubo([(x, y + .01, -.012), (x + .01, y - .010, -.030), (x + .03, y - .016, -.055)], .0045, 4, escala=[1, .8, .3]), 'M_Rama', uv=2)
    for x, y, s in ((-.47, .30, 3), (.46, -.36, 5), (.30, .47, 8), (-.28, -.475, 9)): mata(p, (x, y, 0), .050, 5, s, .5)
    return fin(p, .16, .95, .30, suelo=None)

def hoja_cuaderno():
    """pagina arrancada, arrugada y de pie (mira al sur). Pivote en el centro de la hoja, para que gire y flote"""
    p = Pieza('Hoja'); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); nx, ny = 8, 10; W, H = .202, .26; V = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny; x, z = (u - .5) * W, (v - .5) * H; d = .020 * math.sin(u * 3.4 + v * 1.8) + .012 * ruidof(u * 4, v * 4, 3) + .006 * ruidof(u * 9, v * 9, 8) + .055 * max(0, u + v - 1.55) ** 1.5 + .050 * max(0, (1 - u) + (1 - v) - 1.62) ** 1.5 - .010
            if i == 0: x += .0045 * (1 if j % 2 else -.4)
            if j == ny: z += .003 * math.sin(i * 2.1)
            V.append((bm.verts.new((x, d, z)), (u, v)))
    for j in range(ny):
        for i in range(nx):
            k = j * (nx + 1) + i; q = (V[k], V[k + 1], V[k + nx + 2], V[k + nx + 1]); t = ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))
            for tt in t:
                f = bm.faces.new([q[a][0] for a in tt])
                for l, a in zip(f.loops, tt): l[luv].uv = q[a][1]
    p.pon(bm, 'M_HojaCuaderno', uv=None); o = p.objeto(24); hornear_ao([o], dist=.05, fuerza=.5, minimo=.7); return [o]

# ------------------------------------------------------------------ peaje
def peaje():
    p = Pieza('Peaje'); q = Pieza('Barra', (-.262, -.205, .215)); xL = -.555; xD = .560; zt = .640
    for x, w in ((xL, .440), (xD, .300)): p.pon(bm_caja(w, .46, .034, .006, 1, 2), 'M_Ladrillo', T(x, -.02, .017), uv=lambda co, n: (co.x * 2.2, (co.y if abs(n.z) > .5 else co.z) * 2.2)); p.pon(bm_anillo(contorno_redondo(w + .024, .484, .03, 3), [(0, 0), (.002, .032), (.006, .040), (.022, .040), (.026, .034)]), 'M_Bordillo', T(x, -.02, 0), uv=1.5)
    # caseta
    x0, x1, y0, y1, h = -.720, -.400, -.150, .150, .500; xc = (x0 + x1) / 2; p.pon(bm_caja(x1 - x0, y1 - y0, h - .03, .004, 1, 3), 'M_ParedAmarilla', T(xc, 0, (h + .03) / 2), uv=1.4); p.pon(bm_caja(x1 - x0 + .012, y1 - y0 + .012, .100, .005, 1), 'M_PintaAzul', T(xc, 0, .082)); p.pon(bm_caja(x1 - x0 + .018, y1 - y0 + .018, .014, .004, 1), 'M_PintaBlanca', T(xc, 0, .136))
    ventanita(p, xc - .060, y0 - .004, .190, .130, .170, 'M_PintaBlanca', None, 'M_MaderaOscura'); portal(p, xc + .095, y0 - .004, .036, .098, .270, 'M_PintaAzul')
    M = T(x1 + .004, 0, 0) @ rz(90) @ T(0, 0, 0); g = q_(p, M); bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-.085, -.002, .20), (.085, -.002, .20), (.085, -.002, .39), (-.085, -.002, .39))]); g.pon(bm, 'M_VentanaLuz', uv=lambda co, n: (co.y * 6 + .5, (co.z - .2) * 5)); g.pon(bm_tubo([(-.085, -.004, .20), (.085, -.004, .20), (.085, -.004, .39), (-.085, -.004, .39)], .010, 4, cerrado=True), 'M_PintaBlanca'); g.pon(bm_caja(.21, .050, .014, .004, 1), 'M_MaderaOscura', T(0, -.024, .192), uv=2)
    # columnas del otro lado y techo de teja que cubre la via
    for x, y in ((.500, -.150), (.500, .130), (.640, -.150), (.640, .130)): p.pon(bm_torno([(.034, .034), (.034, .070), (.024, .080), (.021, .10), (.018, zt - .050), (.027, zt - .036), (.030, zt - .022)], 9), 'M_PintaAzul', T(x, y, 0)); 
    for x in (-.700, -.420):
        p.pon(bm_caja(.030, .030, zt - h + .02, .003, 1), 'M_MaderaOscura', T(x, y0 + .03, (zt + h) / 2 - .02), uv=2); p.pon(bm_caja(.030, .030, zt - h + .02, .003, 1), 'M_MaderaOscura', T(x, y1 - .03, (zt + h) / 2 - .02), uv=2)
    for y in (-.150, .130): p.pon(bm_caja(1.50, .034, .036, .005, 1), 'M_MaderaOscura', T(-.03, y, zt - .008), uv=2)
    for i in range(11): p.pon(bm_caja(.020, .40, .020), 'M_MaderaOscura', T(-.74 + 1.42 * i / 10, -.010, zt + .016), uv=2)
    ex, ys, yn, za, yr, zr, xr = .800, -.262, .242, zt + .020, -.010, zt + .170, .640
    tejado(p, (-ex, ys, za), (ex, ys, za), (-xr, yr, zr), (xr, yr, zr), .062, .090, 3); tejado(p, (ex, ys, za), (ex, yn, za), (xr, yr, zr), (xr, yr + .001, zr), .062, .090, 5); tejado(p, (-ex, yn, za), (-ex, ys, za), (-xr, yr + .001, zr), (-xr, yr, zr), .062, .090, 6); tejado(p, (ex, yn, za), (-ex, yn, za), (xr, yr, zr), (-xr, yr, zr), .085, .110, 7)
    cumbrera(p, (-xr, yr, zr + .006), (xr, yr, zr + .006), .032)
    for s in (-1, 1): cumbrera(p, (s * ex, ys, za + .010), (s * xr, yr, zr + .008), .028)
    p.pon(bm_caja(2 * ex - .02, .014, .020, .003, 1), 'M_PintaAzul', T(0, ys + .010, za - .014))
    # letrero sobre el alero, inclinado hacia la camara
    Ml = T(0, ys + .012, za + .078) @ R('X', 70); p.pon(bm_caja(.560, .150, .022, .008, 2), 'M_PintaBlanca', Ml); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((a * .266, b * .0665, .0125)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for l, v in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[luv].uv = v
    p.pon(bm, 'M_LetreroPeaje', Ml, uv=None)
    for s in (-1, 1): p.pon(bm_tubo([(s * .20, ys + .02, za + .010), (s * .20, ys + .035, za + .070)], .008, 4), 'M_Hierro')
    # faroles que cuelgan, base de la talanquera y adornos
    for x in (-.33, .0, .33): p.pon(bm_tubo([(x, -.150, zt - .02), (x, -.150, zt - .05)], .0035, 4), 'M_Hierro'); C.farolito(p, x, -.150, zt - .05 - .098 * 1.3, 1.3)
    p.pon(bm_caja(.062, .070, .150, .006, 1), 'M_PintaRoja', T(-.262, -.205, .110)); p.pon(bm_caja(.076, .084, .020, .005, 1), 'M_Bordillo', T(-.262, -.205, .044), uv=2); p.pon(bm_cilindro(.030, .030, .078, 14, .004), 'M_Cadena', T(-.262, -.205, .215) @ R('X', 90)); p.pon(bm_caja(.10, .11, .034, .006, 1), 'M_Bordillo', T(-.262, -.205, .017), uv=2)
    p.pon(bm_tubo([(.372, -.205, 0), (.372, -.205, .190)], .012, 7), 'M_Hierro'); p.pon(bm_tubo([(.372, -.222, .232), (.372, -.222, .200), (.372, -.188, .200), (.372, -.188, .232)], .007, 4), 'M_Hierro'); p.pon(bm_caja(.06, .06, .024, .005, 1), 'M_Bordillo', T(.372, -.205, .012), uv=2)
    for x, y, r, s in ((-.425, -.215, .036, 3), (-.735, -.205, .036, 5), (.545, -.205, .038, 8), (.665, -.205, .032, 9)): maceta(p, x, y, r, s, .034)
    for x, y, r, s in ((-.80, .12, .12, 4), (.735, .05, .12, 6), (.745, -.17, .09, 8)): mata(p, (x, y, 0), r, 7, s, .6)
    # brazo a rayas
    n = 7; L = .625; w = L / n
    for i in range(n): q.pon(bm_caja(w, .022, .036 - .0012 * i, .003 if i in (0, n - 1) else 0, 1), 'M_PintaRoja' if i % 2 == 0 else 'M_PintaBlanca', T(-.262 + .030 + w * (i + .5), -.205, .215), liso=False)
    q.pon(bm_caja(.085, .030, .052, .005, 1), 'M_Cadena', T(-.262 - .050, -.205, .215)); q.pon(bm_torno([(.014, -.006), (.014, .004), (.008, .012), (0, .014)], 8), 'M_FaroRojo', T(-.262 + L * .80, -.205, .235))
    ob = [p.objeto(40), q.objeto(40)]; hornear_ao([ob[0]], dist=.14, fuerza=.80, minimo=.42, suelo=0); hornear_ao([ob[1]], dist=.03, fuerza=.4, minimo=.6); return ob

PIEZAS = {'Glorieta': glorieta, 'Glorieta_Cierre': cierre, 'Isla_Palma': isla_palma, 'Isla_Fuente': isla_fuente, 'Isla_Farol': isla_farol, 'Isla_Casita_A': isla_casita_a, 'Isla_Casita_B': isla_casita_b, 'Isla_Casita_C': isla_casita_c, 'Paradero': paradero,
          'Engrane': engrane, 'Eslabon': eslabon, 'Losa_Movil_T': losa_t, 'Losa_Grieta': losa_grieta, 'Losa_Riel': losa_riel, 'Hueco_Barro': hueco, 'Hoja': hoja_cuaderno, 'Peaje': peaje}

def hacer(PIEZAS, pref='R13_T2_'):
    import time
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; escribir_json()
    for n, f in PIEZAS.items():
        if arg and n not in arg: continue
        limpiar(); t = time.time(); ob = f(); bpy.context.view_layer.update(); V = [o.matrix_world @ v.co for o in ob for v in o.data.vertices]; exportar(n, ob)
        print(f'R13   {n}: {sum(triangulos(o) for o in ob)} tri  x {min(v.x for v in V):+.3f}..{max(v.x for v in V):+.3f}  y {min(v.y for v in V):+.3f}..{max(v.y for v in V):+.3f}  z {min(v.z for v in V):+.3f}..{max(v.z for v in V):.3f}  radio {max(math.hypot(v.x, v.y) for v in V):.3f}  ({time.time() - t:.0f} s)', flush=True)
        C.coleccion(n, ob); guardar_blend(pref + n)
if __name__ == '__main__': hacer(PIEZAS)
