# -*- coding: utf-8 -*-
"""Rugido: el dinosaurio que lleva pasajeros en la barriga. Cuerpo fundido de una sola piel, hocico abierto, cresta coral de la cabeza a la cola y faros en cascaron de huevo."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota3 import *
PI_, TE, CR, CO, SO, BO, LE, VN = 'M_RuPiel', 'M_RuTeal', 'M_RuCrema', 'M_RuCoral', 'M_RuSol', 'M_RuBoca', 'M_RuLengua', 'M_Rugido'
def huevo(C_, e, k=1, u=28, v=18, M=None):
    """elipsoide mas cuadrado cuanto menor sea k"""
    b = esfera(1, u, v); q = lambda a: math.copysign(abs(a) ** k, a)
    for w in b.verts: w.co = Vector((q(w.co.x) * e[0], q(w.co.y) * e[1], q(w.co.z) * e[2]))
    b.transform(T(*C_) @ (M or Matrix())); return b
COLA = suave([(0, -.280, .300), (0, -.375, .296), (0, -.438, .340), (.004, -.468, .420), (.020, -.464, .505), (.058, -.424, .564), (.104, -.372, .574)], 8)
def rcola(t): return float(np.interp(t, (0, .16, .36, .55, .75, .92, 1), (.135, .112, .076, .052, .034, .020, .012)))
def cascaron(o, p, M, r, n, sem, mat=CR, pico=.016):
    """media cascara rota mirando a +Z"""
    D = o.D; m = o.n(2, 5, 8); bm = bmesh.new(); rnd = random.Random(sem); A = []; nn = n; pc = 8; q_ = nn // pc; al = [.65 + .6 * rnd.random() for _ in range(pc)]; bo = [(abs((i % q_) / q_ * 2 - 1) * 2 - .9) * pico * al[(i + q_ // 2) // q_ % pc] for i in range(nn)]
    for rr, sg in ((r, 1), (r * .90, -1)) if D else ((r, 1),):
        F_ = [[bm.verts.new((rr * math.sin(g) * math.cos(a), rr * math.sin(g) * math.sin(a), -rr * 1.12 * math.cos(g) + (bo[i] if j == m else 0))) for i, a in enumerate(PI2 * i / nn for i in range(nn))] for j, g in enumerate(math.radians(8 + 84 * j / m) for j in range(m + 1))]
        for a, b in zip(F_, F_[1:]): [bm.faces.new((a[i], a[(i + 1) % nn], b[(i + 1) % nn], b[i])) for i in range(nn)]
        bm.faces.new(F_[0]); A.append(F_[-1])
    if D: [bm.faces.new((A[0][i], A[0][(i + 1) % nn], A[1][(i + 1) % nn], A[1][i])) for i in range(nn)]
    else: B_ = [bm.verts.new((v.co.x * .84, v.co.y * .84, v.co.z - .020)) for v in A[0]]; [bm.faces.new((A[0][i], A[0][(i + 1) % nn], B_[(i + 1) % nn], B_[i])) for i in range(nn)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); p.pon(bm, mat, M)

def Rugido(o):
    C, V, F, E, D = o.C, o.V, o.F, o.E, o.D
    # ---- piel: barriga, cuello, cabeza, muslos y cola en una sola malla
    B = [huevo((0, .010, .205), (.168, .330, .122), .80), huevo((0, -.060, .300), (.182, .355, .182), .74), huevo((0, .230, .298), (.174, .215, .168), .80), huevo((0, .290, .430), (.128, .120, .120)), huevo((0, .330, .535), (.140, .128, .100), .86), huevo((0, .425, .488), (.128, .104, .060), .80)]
    B += [huevo((s * .048, .508, .538), (.026, .024, .020)) for s in (-1, 1)] + [huevo((s * .140, -.272, .192), (.066, .168, .132), .74) for s in (-1, 1)] + [huevo((s * .140, .298, .176), (.060, .164, .116), .74) for s in (-1, 1)] + [huevo((s * .086, .372, .592), (.058, .052, .050)) for s in (-1, 1)] + [capsula(COLA, [rcola(i / (len(COLA) - 1)) for i in range(len(COLA))], 18, 4)]
    bm = fundir(o, B, (1450, 10800, 22000), .0062, 7); ms = ['M_Caucho', PI_, CR]; lm = bm.faces.layers.int.new('mat')
    if D:
        for f in bm.faces: f[lm] = 1; f.material_index = 1
        bm = o.resta(bm, ms, [(T(sg * .155, y, RR) @ R('Y', 90), bm_cilindro(.1035, .1035, .115, o.n(0, 40, 64))) for y in (YD, YT) for sg in (-1, 1)])
    zc = .196; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zc), plane_no=(0, 0, 1)); Q = o.Q = Forma(bm)
    fm = lambda f: 'M_Caucho' if D and f.material_index == 0 else CR if f.calc_center_median().z < zc else PI_
    C.pon(bm, fm, uv=1, ao=lambda c: .80 + .20 * min(1, max(0, (c.z - .07) / .10)), sin_filo=True, conservar=bool(D)); g, h, te = Q.frente, Q.atras, Q.techo; cuenta(o, 'piel')
    for s in (-1, 1):
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        for y0 in (YD, YT): o.paso(TE if D else TE, s, y0, per=[(.1015, -.006), (.1020, .005), (.1060, .0105), (.1120, .0110), (.1175, .0070), (.1200, -.003)], g0=7, g1=173)
        # ventanas ovaladas con pasajeros
        for i, (y, z, w, al) in enumerate(((.146, .352, .112, .112), (.018, .360, .122, .120), (-.112, .358, .114, .112), (-.228, .380, .090, .086))):
            n = o.n(10, 28, 44); ct = [(w / 2 * math.copysign(abs(math.cos(a)) ** .82, math.cos(a)), al / 2 * math.copysign(abs(math.sin(a)) ** .82, math.sin(a))) for a in (PI2 * k / n for k in range(n))]; q = (i + (0 if s > 0 else 4)) if i < 3 else (3 if s > 0 else 2); tx, ty = (q % 4) * 512 + 256, 244 + 460 * (q // 4); k = 400 / .120 * (.120 / al)
            o.parche(V, f, y, z, w, al, 0, VN, lambda a, b, y=y, z=z, tx=tx, ty=ty, k=k, s=s: ((tx + s * (a - y) * k) / 2048, 1 - (ty - (b - z) * k) / 1024), cont=ct, nu=o.n(0, 5, 7), nv=o.n(0, 5, 7), n0=(1, 1), d=.0016); o.marco(C, f, y, z, w, al, 0, o.n(.0075, .0082), (CO, SO)[i % 2], .0018, n=o.n(0, 7, 10), cont=[(a * 1.05, b * 1.05) for a, b in ct])
    # linea de la panza
    L = []
    for i in range(o.n(30, 90, 160)):
        a = PI2 * i / o.n(30, 90, 160); d = Vector((math.sin(a) * .30, math.cos(a) * .75, 0)).normalized(); h_ = Q.a.ray_cast(Vector((0, 0, zc)) + d * 1.2, -d)[0]; h_ and L.append(h_ + d * .0005)
    if len(L) > 8: C.pon(bm_tubo(L, o.n(.0060, .0052), o.n(3, 6, 8), cerrado=True), CO, sin_filo=True, fantasma=True)
    # pecho crema con arrugas
    ct = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in ((-.088, -.095), (0, -.100), (.088, -.095), (.102, 0), (.082, .080), (0, .108), (-.082, .080), (-.102, 0), (-.088, -.095))], o.n(1, 4, 7))][:-1]; o.parche(C, g, 0, .290, .204, .208, 0, CR, None, cont=ct, nu=o.n(0, 10, 14), nv=o.n(0, 10, 14), n0=(4, 3), d=.0034)
    if D: [C.pon(bm_tubo([g(w * k / 8, z - .004 * (1 - (k / 8) ** 2), .0040) for k in range(-8, 9)], .0017, 4), 'M_RuSol', sin_filo=True, fantasma=True) for z, w in ((.350, .080), (.322, .092), (.228, .092))]
    cuenta(o, 'costados')
    # ---- hocico: boca abierta, dientes, lengua, quijada
    Mj = T(0, .322, .398) @ R('X', -13); jw = fundir(o, [huevo((0, .078, -.016), (.112, .112, .030), .84, M=None), huevo((0, .0, -.010), (.104, .060, .034), .9)], (150, 1300, 2600), .0052, 5); bmesh.ops.bisect_plane(jw, geom=jw.verts[:] + jw.edges[:] + jw.faces[:], plane_co=(0, 0, -.016), plane_no=(0, 0, 1)); C.pon(jw, lambda q: CR if q.calc_center_median().z < -.016 else PI_, Mj, sin_filo=True)
    C.pon(huevo((0, .400, .418), (.104, .102, .040), .86, o.n(12, 26, 40), o.n(7, 14, 22)), BO, sin_filo=True); L = suave([(0, .380, .398), (.002, .440, .404), (.006, .492, .398), (.010, .520, .380)], o.n(1, 4, 7)); b = bm_tubo(L, 1, o.n(6, 12, 20), escala=[float(np.interp(i / (len(L) - 1), (0, .6, .9, 1), (.052, .050, .038, .018))) for i in range(len(L))]); [setattr(v, 'co', Vector((v.co.x, v.co.y, float(np.interp(v.co.y, [q.y for q in L], [q.z for q in L])) + (v.co.z - float(np.interp(v.co.y, [q.y for q in L], [q.z for q in L]))) * .30))) for v in b.verts]; C.pon(b, LE, sin_filo=True)
    ds = lambda a, rx, ry, y0: (rx * math.sin(a), y0 + ry * math.cos(a))
    for k in range(o.n(5, 9, 9)):
        a = math.radians(-74 + 148 * k / o.n(4, 8, 8)); x, y = ds(a, .112, .090, .424); r = .0125 if k % 2 == 0 else .0098; C.pon(bm_torno([(r, .004), (r * .92, -.006), (r * .55, -.020), (0, -.027 if k % 2 == 0 else -.021)] if D else [(r * 1.2, .004), (0, -.028)], o.n(4, 10, 16)), CR, T(x, y, .4510 - .006 * math.cos(a)) @ R('X', 4), sin_filo=True)
    for k in range(o.n(4, 6, 6)):
        a = math.radians(-62 + 124 * k / o.n(3, 5, 5)); x, y = ds(a, .094, .094, .078); r = .0105; C.pon(bm_torno([(r, -.004), (r * .9, .006), (r * .5, .017), (0, .023)] if D else [(r * 1.2, -.004), (0, .023)], o.n(4, 10, 16)), CR, Mj @ T(x, y, .008), sin_filo=True)
    for s in (-1, 1):
        bola(o, C, NO_, (s * .040, .5285, .5360), .0090, (1, .6, .8), R('Z', -s * 20), n=(4, 9, 16))
        ojo(o, C, (s * .0880, .4040, .6060), (s * .30, 1, .10), .0510, 'M_RuIris', mira=(-s * 8, -2), ai=40, ap=27, parp=PI_, cierre=.02, plano=.95, n=(9, 20, 34)); D and C.pon(bm_tubo([(s * (.0880 + .052 * math.cos(q)) - s * .004, .418 - .030 * abs(math.cos(q)), .6100 + .052 * math.sin(q)) for q in (math.radians(150 - 120 * i / 8) for i in range(9))], 1, 6, escala=[.0030 + .0035 * math.sin(math.pi * i / 8) for i in range(9)]), TE, sin_filo=True)
    cuenta(o, 'cabeza')
    # ---- cresta
    Pl = [(-.5, -.10), (-.52, .22), (-.40, .70), (-.16, 1.0), (.04, .96), (.22, .62), (.46, .24), (.5, -.10)]
    def pua(P, t_, n_, w, hh, gr=.016, doble=True):
        y_ = Vector(n_).normalized(); x_ = (Vector(t_) - y_ * Vector(t_).dot(y_)).normalized(); z_ = x_.cross(y_); M = Matrix.Translation(Vector(P)) @ Matrix((x_, y_, z_)).transposed().to_4x4(); placa_c(o, E, M, [(a * w, b * hh) for a, b in Pl], gr, CO, gr * .36, (1, 3, 6))
        if D or doble: placa_c(o, E, M, [(a * w * .60, b * hh * .62) for a, b in Pl], gr * o.n(1.6, 1.34), SO, .002, (1, 2, 5))
    for i, (y, w, hh) in enumerate(((.385, .058, .052), (.330, .078, .078), (.268, .090, .098), (.196, .100, .112), (.118, .108, .122), (.036, .112, .126), (-.048, .110, .122), (-.130, .104, .112), (-.208, .094, .098), (-.278, .078, .080))):
        sx = (1, -1)[i % 2] * (.020 if i < 2 else .034); P = te(sx, y, -.008); n_ = te(sx, y, .03) - te(sx, y, 0); n_ = Vector((0, n_.y * .4 - .006, n_.length)).normalized(); pua(P, (0, 1, 0), R('Y', (1, -1)[i % 2] * (24 if i < 2 else 31)) @ n_, w, hh, o.n(.020, .016))
    N_ = len(COLA)
    for t, w, hh in ((.30, .060, .052), (.45, .052, .046), (.60, .044, .040), (.75, .034, .032), (.88, .026, .022)):
        i = int(t * (N_ - 1)); T_ = (COLA[i + 1] - COLA[i - 1]).normalized(); fuera = Vector((0, -T_.z, T_.y)); fuera = fuera if fuera.y < 0 or t > .8 else -fuera; fuera = Vector((0, -1, .25)) if t < .7 else Vector((.1, -.35, 1)); fuera = (fuera - T_ * fuera.dot(T_)).normalized(); pua(COLA[i] + fuera * (rcola(t) - .004), -T_, fuera, w, hh, .013, False)
    cuenta(o, 'cresta')
    # ---- faros en cascaron, defensa y letrero en las manitos
    n = o.n(10, 26, 44)
    for s in (-1, 1): M = T(s * .1185, .4920, .177) @ R('Z', -s * 4) @ R('X', -90); cascaron(o, C, M @ R('Z', 20 * s), .0545, o.n(16, 24, 48), 3 + s, pico=.0125); F.pon(bm_torno([(.0440, -.004), (.0400, .0085), (.029, .0165), (.0145, .0205), (0, .0215)] if D else [(.0450, -.002), (.029, .0165), (0, .0215)], n), 'M_Faro', M, sin_filo=True); D and [bola(o, C, CO if k % 2 else TE, M @ Vector((.0520 * math.cos(a) * math.sin(b_), .0520 * math.sin(a) * math.sin(b_), -.0590 * math.cos(b_))), q, (1, 1, .5), None, n=(0, 8, 14), fantasma=True) for k, (a, b_, q) in enumerate(((.2, 1.1, .0120), (1.5, 1.25, .0090), (2.7, 1.0, .0125), (4.0, 1.2, .0100), (5.2, .95, .0110)))]
    o.parachoque(1, .100, .508, CO, tope=SO, k=.95); o.parachoque(-1, .104, .470, CO, tope=SO, k=.95)
    Ms = T(0, .4760, .2560) @ R('X', 90 - 6) @ R('Y', 180); o.letrero(Ms, .150, .062, .022, SO, CR, r=.018)
    for s in (-1, 1):
        L = brazo(o, C, PI_, [(s * .128, .395, .318), (s * .140, .448, .286), (s * .098, .492, .262)], [.0230, .0185, .0150], (6, 11, 18), (1, 5, 9)); Mh = Matrix.Translation(L[-1] + Vector((-s * .010, .004, 0))) @ R('Z', s * 90) @ R('Y', 0) @ R('X', 90); mano(o, C, T(s * .088, .4985, .2580) @ Matrix(((0, -s, 0, 0), (0, 0, -1, 0), (1, 0, 0, 0), (0, 0, 0, 1))), .0300, PI_, 3, .42, .35, 0, una=None)
        o.luz(h(s * .120, .232), normal(h, s * .120, .232), .0190, 'M_FaroRojo', SO); o.luz(h(s * .120, .180), normal(h, s * .120, .180), .0150, 'M_FaroNaranja', SO)
    C.pon(bm_caja(.24, .80, .030), 'M_Hierro', T(0, -.01, .060), ao=.4); D and [C.pon(bm_tubo([(-.14, y, RR), (.14, y, RR)], .012, 8), 'M_Hierro', ao=.5) for y in (YD, YT)]
    cuenta(o, 'defensas')
    return o.ruedas(rin=SO, banda=CR, tapa=CO, radios=o.n(0, 5, 5))
NO_ = 'M_Pupila'
BUSES['Rugido'] = Rugido
if __name__ == '__main__': principal()
