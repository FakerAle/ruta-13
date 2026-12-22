# -*- coding: utf-8 -*-
"""Iconos de Ruta 3013, con el mismo estudio y acabado que r13_iconos.py: Ruta3013 (1024), Pieza, Registro y Gratis (512).
Uso: Blender -b -P r13_futuro_iconos.py -- [Icono...] [muestras]   ·   la hoja de contacto sale en ArtSource/Renders/muestra_futuro_iconos.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r13_iconos as I, r13_iconos2 as J
from r13_iconos2 import *
import r13_postales as P
I.TMP = os.environ.get('TMPDIR', '/tmp').rstrip('/') + '/r13_ico_f'; TMP = I.TMP
TUR, MAG = '#5FF2E2', '#FF74D6'
def perla(): return im('perla', '#E6E2F8', .10, .20, .9, '#8A7CF0', .10, .6)
def neon(c=TUR, e=2.4): return im('neon' + c + str(e), c, 0, .4, 0, c, e, 0)

# ------------------------------------------------------------------ el medallon de 3013
def _cielo_f():
    """cielo violeta con el hoyo negro y su remolino"""
    n = 900; y, x = np.mgrid[0:n, 0:n] / n; c = mez(C3('#17104E', n, n).copy(), C3('#5A34B8', n, n), sm(.02, .62, y)); c = mez(c, C3('#C86AE0', n, n), sm(.40, .86, y) * .75); rng = np.random.default_rng(5)
    for _ in range(46): a, b = rng.random(2); r = rng.uniform(.0026, .006); c = mez(c, C3('#FFFFFF', n, n), sm(r, r * .4, np.hypot(x - a, y - b * .6)))
    X, Y = x - .50, .335 - y; a = math.radians(-18); Xr = X * math.cos(a) + Y * math.sin(a); Yr = (-X * math.sin(a) + Y * math.cos(a)) / .50; R0 = .128; ro = np.hypot(Xr, Yr) / R0 + 1e-6; th = np.arctan2(Yr, Xr); ph = th + 2.2 * np.log(ro); n1 = P.fr(3 * np.cos(ph) + np.log(ro), 3 * np.sin(ph), 3, 4) * .5 + .5; br = .5 + .5 * np.cos(2 * ph)
    e = sm(1.05, 1.35, ro) * np.exp(-np.maximum(ro - 1.3, 0) / 1.05) * np.clip(.30 + .95 * br * sm(.25, .7, n1), 0, 1.3); q = np.clip((ro - 1.1) / 2.3, 0, 1); co = mez(C3('#F2FFFF', n, n).copy(), C3(TUR, n, n), sm(0, .14, q)); co = mez(co, C3('#F25ADC', n, n), sm(.16, .50, q)); co = mez(co, C3('#7A4CF0', n, n), sm(.5, 1, q))
    r0 = np.hypot(X, Y) / R0; di = sm(1.02, .98, r0); ma = lambda c, k: 1 - (1 - c) * (1 - np.clip(k, 0, 1)[..., None] * co); c = ma(c, e); c = mez(c, C3('#07041A', n, n), di); c = ma(c, e * (Yr < 0) * 1.0); aro = np.exp(-((r0 - 1.05) / .050) ** 2); c = mez(c, C3('#E6FFFC', n, n), np.clip(aro * 1.2, 0, 1)); guardar_png(TMP + '_cielo.png', np.clip(c, 0, 1)); return TMP + '_cielo.png'
def casita(M, k=1.0):
    """casa de balcon de colores sobre su piedra que flota"""
    M = M @ S(k); pa, tu, te = im('pared', '#FFF0D8', 0, .6, .2, '#FFC27A', .20), im('puerta', TURQ, 0, .35, .6), im('teja f', '#F0658C', 0, .45, .4, '#B03070', .14); lu = luz(); malla(bm_torno([(0, -.34), (.10, -.28), (.22, -.12), (.31, -.02), (.31, .02), (.27, .04), (0, .04)], 9), im('roca f', '#4A3A9A', 0, .6, .3, '#6A50E0', .18), M, .012, 2, ang=30); malla(bm_tubo([(.315 * math.cos(a), .315 * math.sin(a), .0) for a in (2 * math.pi * i / 48 for i in range(48))], .016, 8, cerrado=True), neon(), M)
    caja(.36, .30, .30, .012, pa, M @ T(0, 0, .19)); caja(.42, .09, .022, .006, im('viga', '#7A4522', 0, .5, .3, None, .08, .8), M @ T(0, -.17, .19)); [caja(.014, .014, .075, .003, tu, M @ T(-.19 + .076 * i, -.205, .232)) for i in range(6)]; caja(.42, .018, .016, .004, tu, M @ T(0, -.205, .272)); [caja(.075, .02, .085, .006, lu, M @ T(x, -.150, z)) for x in (-.10, .10) for z in (.11, .255)]; caja(.07, .02, .12, .006, tu, M @ T(0, -.150, .10))
    bm = bmesh.new(); V = [bm.verts.new(v) for v in ((-.26, -.27, .335), (.26, -.27, .335), (.26, .22, .335), (-.26, .22, .335), (-.14, -.02, .50), (.14, -.02, .50))]; [bm.faces.new([V[i] for i in f]) for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0))]; malla(bm, te, M, .020, 3)
def palma_l(pts, M, r0=.060, L_=.46, n=9, sem=1):
    """palma de cera con anillos y frondas que alumbran"""
    q = suave([Vector(p) for p in pts], 8); tubo(q, r0, im('tronco f', '#8C86C8', 0, .4, .5, '#5A4CD0', .16), M, 16, False, [1 - .42 * i / (len(q) - 1) for i in range(len(q))]); rnd = random.Random(sem)
    for i in range(3, len(q) - 2, 4): d = (q[i + 1] - q[i - 1]).normalized(); rr = r0 * (1 - .42 * i / (len(q) - 1)) * 1.06; Mq = M @ Matrix.Translation(q[i]) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); malla(bm_tubo([(rr * math.cos(a), rr * math.sin(a), 0) for a in (2 * math.pi * k / 24 for k in range(24))], .011, 6, cerrado=True), neon(TUR, 1.8), Mq)
    hj = im('fronda f', '#128C94', 0, .35, .6, '#0C7C98', .22); c = q[-1]
    for i in range(n):
        a = math.radians(200 - 220 * i / (n - 1) + rnd.uniform(-6, 6)); d = Vector((math.cos(a), math.sin(a), rnd.uniform(-.1, .35))); P_ = [c + d * L_ * t + Vector((0, -L_ * .72 * t * t, 0)) for t in [k / 14 for k in range(15)]]; bm = bmesh.new()
        for j in range(1, 15):
            e = (P_[min(14, j + 1)] - P_[j - 1]).normalized(); no = Vector((-e.y, e.x, 0)).normalized(); la = L_ * .26 * math.sin(math.pi * min(1, .12 + .84 * j / 14)) ** .8
            for s in (-1, 1): g = (no * s * .8 + e * .62).normalized(); w = e * .016; v = [bm.verts.new(p) for p in (P_[j] - w, P_[j] + w, P_[j] + g * la + Vector((0, -la * .22, 0)))]; bm.faces.new(v if s > 0 else v[::-1])
        o = malla(bm, hj, M, ang=180); g = o.modifiers.new('g', 'SOLIDIFY'); g.thickness = .012; tubo(P_, .010, neon(TUR, 1.2), M, 6)
def Ruta3013():
    M = Vf; Ra = 1.0; pe = perla(); placa([circulo(1.16, 96), circulo(Ra - .02, 96)[::-1]], .34, .07, pe, M @ T(0, 0, -.04), 8); malla(bm_tubo([(x, y, .30) for x, y in circulo(1.07, 96)], .030, 10, cerrado=True), neon(TUR, 2.0), M)
    plano(im('cielo f', '#FFFFFF', 0, .7, 0, None, 1.0, 0, _cielo_f()), 2.1, 2.1, M @ T(0, 0, .02), circulo(1.04, 96)); moldes = lambda z, g=.6: placa(circulo(Ra - .005, 96), g, 0, pe, M @ T(0, 0, z), 0)
    def capa(pts, z, g, col, em, f=.28, r=.05): dentro(placa(redondea(pts, r), g, .014, im('c' + col, col, 0, .55, .25, em, f), M @ T(0, 0, z)), moldes(z - .1))
    capa([(-1.2, -1.2), (1.2, -1.2), (1.2, .02), (.92, .10), (.70, -.04), (.44, .07), (.16, -.06), (-.16, .0), (-.46, -.10), (-.78, .05), (-1.2, -.06)], .10, .07, '#4A3AB0', '#7A50E0', .30); capa([(-1.2, -1.2), (1.2, -1.2), (1.2, -.20), (.80, -.06), (.46, -.20), (.08, -.10), (-.34, -.28), (-.72, -.14), (-1.2, -.28)], .16, .08, '#2E2488', '#5238C0', .26, .10); capa([(-1.2, -1.2), (1.2, -1.2), (1.2, -.70), (.70, -.50), (.2, -.66), (-.4, -.52), (-1.2, -.74)], .23, .08, '#1E1866', '#3C2CA0', .24, .14)
    # la carretera sube hasta el hoyo
    eje = [tuple(p.xy) for p in suave([(-.30, -1.15, 0), (-.20, -.86, 0), (.16, -.64, 0), (.40, -.44, 0), (.26, -.24, 0), (-.06, -.12, 0), (-.20, .02, 0), (-.12, .14, 0), (-.02, .24, 0)], 9)]; an = lambda t: .215 * (1 - t) ** 1.25 + .030
    dentro(placa(antih(cinta_pts(eje, lambda t: an(t) + .034 * (1.2 - t))), .10, .012, neon(TUR, 1.5), M @ T(0, 0, .235)), moldes(.15)); dentro(placa(antih(cinta_pts(eje, an)), .115, .008, im('asfalto f', '#17123A', 0, .42, .6, '#3A2A90', .18), M @ T(0, 0, .235)), moldes(.15)); ra = neon('#FFC2EC', 1.6); L = len(eje) - 1
    for i in range(1, 12):
        a, b = 1 - (1 - (i + .12) / 12.5) ** 1.35, 1 - (1 - (i + .62) / 12.5) ** 1.35; seg = [eje[min(L, round(F2.mezcla(a, b, j / 4) * L))] for j in range(5)]; seg = [p for p, q in zip(seg, seg[1:] + [None]) if p != q]
        if len(seg) > 1 and math.hypot(*seg[0]) < .93: placa(antih(cinta_pts(seg, lambda t, a=a: an(a) * .085)), .13, .002, ra, M @ T(0, 0, .235), 2)
    # el bus de siempre, amarillo, con los faros encendidos
    Mb = M @ T(.245, -.400, .40) @ S(1.36); bu = im('bus oro', '#FFB62A', 0, .24, .9, '#F08A00', .20); placa(redondea([(-.185, -.17), (.185, -.17), (.185, .20), (-.185, .20)], .065, 8), .20, .035, bu, Mb @ T(0, 0, -.08)); placa(redondea([(-.187, -.075), (.187, -.075), (.187, -.015), (-.187, -.015)], .01), .205, .010, im('puerta', TURQ, 0, .35, .6), Mb @ T(0, 0, -.076)); vi = im('parabrisas f', '#FF8A4A', 0, .10, 1, '#FF6A2A', .75)
    for s in (-1, 1): placa(redondea([(s * .078 - .064, .035), (s * .078 + .064, .035), (s * .076 + .058, .140), (s * .076 - .058, .140)], .022), .02, .006, vi, Mb @ T(0, 0, .115))
    for k in range(3): placa(redondea([(-.060, -.135 + .026 * k), (.060, -.135 + .026 * k), (.060, -.122 + .026 * k), (-.060, -.122 + .026 * k)], .006), .02, .004, plata(), Mb @ T(0, 0, .125))
    placa(redondea([(-.195, -.185), (.195, -.185), (.195, -.150), (-.195, -.150)], .015), .05, .012, plata(), Mb @ T(0, 0, .10)); placa(redondea([(-.085, .152), (.085, .152), (.085, .190), (-.085, .190)], .012), .02, .005, im('tinta', '#1A1C30', 0, .4, .5), Mb @ T(0, 0, .112)); texto('13', .027, .008, .001, neon('#FFE9B0', 1.6), Mb @ T(0, .171, .134)); sa = im('costal', '#B0703A', 0, .6, .3, '#8A4A1A', .10); [malla(esfera(.062, 20, (1.25, .8, .8)), sa, Mb @ T(x, .235 + y, .02)) for x, y in ((-.095, 0), (.02, .006), (.115, -.004), (-.035, .060))]
    fa = im('faro t', '#FFFFFF', 0, .3, 0, '#FFDC78', 4.0, 0); hz = vaho('haz', J._haz_tex(), 1.3)
    for s in (-1, 1): malla(esfera(.044, 32, (1, 1, .55)), fa, Mb @ T(s * .128, -.110, .130)); plano(hz, .40, .50, Mb @ T(s * .128, -.110, .165) @ R('Z', -14 + s * 12) @ T(0, -.25, 0))
    # la casa que flota, la palma de luz por delante del aro y la valla del ano
    casita(T(.56, -.46, .42) @ R('X', 10) @ R('Z', -18), .86); palma_l([(-.92, -1.02, .34), (-.98, -.50, .38), (-.96, .05, .40), (-.84, .58, .40)], M, .066, .50)
    Mp = M @ T(.40, -.95, .46) @ R('Z', 4); placa(redondea([(-.50, -.215), (.50, -.215), (.50, .215), (-.50, .215)], .085, 8), .11, .03, im('placa f', '#2A1E8C', .0, .24, .9, '#4A34D8', .30), Mp); placa([redondea([(-.465, -.180), (.465, -.180), (.465, .180), (-.465, .180)], .062, 8), redondea([(-.438, -.153), (.438, -.153), (.438, .153), (-.438, .153)], .046, 8)[::-1]], .03, .006, neon(TUR, 1.9), Mp @ T(0, 0, .100)); texto('3013', .225, .06, .012, im('cifra', '#FFD65A', 0, .3, .6, '#FFB020', .95, 0), Mp @ T(0, 0, .095), .70)
    return dict(az=-9, el=5, halo=('#C08AFF', 24, .50), llenado=.90)

# ------------------------------------------------------------------ la parte: capsula con su tuerca adentro
def hexagono(r, n=1): return [(r * math.cos(math.radians(60 * i + 30)), r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
def Pieza_():
    M = R('Y', 24) @ R('X', 0); pe, o_, vi = perla(), oro(), None; vi = bpy.data.materials.new('vidrio capsula'); vi.use_nodes = True; nt = vi.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*lineal(hexa('#8FF4F0')), 1); p.inputs['Roughness'].default_value = .04; p.inputs['Emission Color'].default_value = (*lineal(hexa('#4ADCE8')), 1); p.inputs['Emission Strength'].default_value = .10; p.inputs['Coat Weight'].default_value = 1; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .03; mr.inputs[4].default_value = .55; nt.links.new(lw.outputs['Facing'], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs['Alpha'])
    malla(bm_torno([(.60, -.46), (.62, -.2), (.62, .2), (.60, .46)], 72), vi, M, ang=180); cupula = [(0, .44), (.64, .44), (.69, .46), (.705, .50), (.705, .60), (.69, .64), (.66, .655), (.655, .70)] + [(.655 * math.cos(a), .70 + .50 * math.sin(a)) for a in [math.pi / 2 * i / 20 for i in range(1, 21)]]
    for s in (-1, 1):
        Ms = M if s > 0 else M @ R('X', 180); malla(bm_torno(cupula, 96), pe, Ms, ang=50); malla(bm_tubo([(.672 * math.cos(a), .672 * math.sin(a), .690) for a in (2 * math.pi * i / 96 for i in range(96))], .036, 12, cerrado=True), neon(TUR, 2.0), Ms, ang=180); malla(bm_torno([(0, 1.17), (.19, 1.165), (.21, 1.19), (.19, 1.235), (0, 1.245)], 48), o_, Ms, ang=40)
        [malla(esfera(.046, 20, (1, 1, .5)), o_, Ms @ R('Z', 60 * i) @ T(.700, 0, .550) @ R('Y', 90)) for i in range(6)]
    for i in range(4): malla(bm_cilindro(.026, .026, .94, 16), o_, M @ R('Z', 90 * i + 45) @ T(.615, 0, 0), ang=40)
    Mt = M @ R('Z', -14) @ R('X', 90) @ R('Z', 12); am = im('tuerca', '#FF9A12', .30, .24, .8, '#FF6A00', .34, .7); placa([redondea(hexagono(.515), .05, 6), circulo(.235, 48)[::-1]], .34, .050, am, Mt @ T(0, 0, -.17)); malla(bm_tubo([(.352 * math.cos(a), .352 * math.sin(a), .205) for a in (2 * math.pi * i / 64 for i in range(64))], .026, 10, cerrado=True), im('tuerca clara', '#FFD05A', .2, .25, .8, '#FFA010', .5, 0), Mt); malla(bm_tubo([(.236 * math.cos(a), .236 * math.sin(a), -.14 + .052 * a / 6.283) for a in (2 * math.pi * i / 40 for i in range(221))], .018, 8), orov(), Mt)
    malla(bm_tubo([(1.0 * math.cos(a), .95 * math.sin(a), -1.46) for a in (2 * math.pi * i / 96 for i in range(96))], .030, 10, cerrado=True), neon(TUR, 1.6), T(-.04, 0, .16)); malla(bm_tubo([(.66 * math.cos(a), .62 * math.sin(a), -1.46) for a in (2 * math.pi * i / 72 for i in range(72))], .022, 10, cerrado=True), neon(MAG, 1.3), T(-.04, 0, .16))
    return dict(az=-14, el=13, halo=('#7CF2FF', 22, .34), llenado=.88)

# ------------------------------------------------------------------ el registro: la hoja del libro de los turnos, hecha de luz
def _tex_registro():
    """renglones a mano en luz, el bombillo prendido y la marca del pocillo"""
    n = 1024; W, H = n, int(n * 1.27); y, x = np.mgrid[0:H, 0:W].astype(np.float32); c = mez(C3('#4A36D8', H, W).copy(), C3('#1FA0D0', H, W), sm(0, H, y)); c = mez(c, C3('#7A5AF0', H, W), sm(.5 * W, 0, np.hypot(x - .2 * W, y - .15 * H)) * .5); tinta = np.zeros((H, W), np.float32); rng = random.Random(6)
    def trazo(P_, g, A=None):
        A = tinta if A is None else A; Q = np.array(P_); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); m = int(L[-1] / 2) + 2; s = np.linspace(0, L[-1], m); X_, Y_ = np.interp(s, L, Q[:, 0]), np.interp(s, L, Q[:, 1]); k = int(g * 2) + 2
        for a, b in zip(X_, Y_):
            i, j = int(b), int(a)
            if k < i < H - k and k < j < W - k: sl = np.s_[i - k:i + k, j - k:j + k]; A[sl] = np.maximum(A[sl], sm(g * 1.15, g * .75, np.hypot(x[sl] - a, y[sl] - b)))
    q = leer_png(TEX + '/HojaCuaderno_C.png')[..., 0]; nt_ = q.shape[0]; letra = sm(.50, .30, q)      # la misma letra a mano de la hoja de siempre, ahora en luz
    for y0, y1, v0, v1 in ((.085, .300, .088, .238), (.690, .893, .680, .830)):
        u_, v_ = .150 + (x / W - .085) / .83 * .80, v0 + (y / H - y0) / (y1 - y0) * (v1 - v0); ok = (u_ > .155) & (u_ < .955) & (v_ > v0) & (v_ < v1); a_, b_ = np.clip(v_ * nt_ - .5, 0, nt_ - 1.01), np.clip(u_ * nt_ - .5, 0, nt_ - 1.01); i_, j_ = a_.astype(int), b_.astype(int); fa, fb = a_ - i_, b_ - j_; t_ = (letra[i_, j_] * (1 - fa) * (1 - fb) + letra[i_ + 1, j_] * fa * (1 - fb) + letra[i_, j_ + 1] * (1 - fa) * fb + letra[i_ + 1, j_ + 1] * fa * fb) * ok; tinta = np.maximum(tinta, np.clip(t_ * 1.5, 0, 1))
    am = np.zeros((H, W), np.float32); cx, cy, r = .50 * W, .470 * H, 118; trazo([(cx + r * math.sin(a), cy - r * math.cos(a)) for a in [math.radians(-145 + 290 * i / 50) for i in range(51)]], 9, am); bx = r * math.sin(math.radians(145)); by = cy - r * math.cos(math.radians(145)); [trazo([(cx + s * bx, by), (cx + s * bx * .92, by + 52)], 11, am) for s in (-1, 1)]; [trazo([(cx - 58, by + 60 + 26 * k), (cx + 58, by + 60 + 26 * k)], 10, am) for k in range(2)]; trazo([(cx - 32, by + 46), (cx - 42, cy - 6), (cx - 15, cy + 26), (cx, cy - 10), (cx + 15, cy + 26), (cx + 42, cy - 6), (cx + 32, by + 46)], 8, am); [trazo([(cx + 158 * math.sin(a), cy - 158 * math.cos(a)), (cx + 212 * math.sin(a), cy - 212 * math.cos(a))], 11, am) for a in map(math.radians, (-96, -62, -30, 0, 30, 62, 96))]
    ce = np.zeros((H, W), np.float32); d = np.hypot(x - .78 * W, y - .865 * H); ce = np.exp(-((d - 110) / 9) ** 2) * (.35 + .65 * sm(-.4, .6, np.sin(np.arctan2(y - .865 * H, x - .78 * W) + 1))); bo = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)); c = mez(c, C3('#BFFFF6', H, W), np.exp(-((bo - 26) / 6) ** 2) * .85); c = mez(c, C3('#FF9AE0', H, W), ce * .8); c = mez(c, C3('#FFFFFF', H, W), tinta); c = mez(c, C3('#FFD45A', H, W), sm(330, 60, np.hypot(x - cx, y - cy)) * .34); c = mez(c, C3('#FFE48A', H, W), am); guardar_png(TMP + '_reg.png', np.clip(c, 0, 1)); return TMP + '_reg.png'
def Registro():
    m = im('hoja de luz', '#FFFFFF', 0, .60, .10, None, .86, 0, _tex_registro()); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Alpha'].default_value = .93; n, k, W, H = 30, 40, 1.62, 2.06; bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); z = lambda u, v: .10 * math.sin(v * 5.2 + .6) + .05 * math.sin(u * 4 - 1) + 1.25 * max(0, (u - .60) + (.34 - v)) ** 1.8; V = [[bm.verts.new(((u - .5) * W - .34 * max(0, (u - .60) + (.34 - v)) ** 1.6, (v - .5) * H + .34 * max(0, (u - .60) + (.34 - v)) ** 1.6, z(u, v))) for i in range(n + 1) for u in [i / n]] for j in range(k + 1) for v in [j / k]]
    for j in range(k):
        for i in range(n):
            f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[luv].uv = (a / n, b / k)
    M = Vf @ R('Z', 8); o = malla(bm, m, M, ang=180); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .030; b = o.modifiers.new('s', 'SUBSURF'); b.levels = b.render_levels = 1; zt = z(.5, 1) - .01
    malla(bm_cilindro(.085, .085, 1.84, 40, .02, 3), perla(), M @ T(0, H / 2 + .02, zt) @ R('Y', 90), ang=50); [malla(bm_torno([(0, -.06), (.115, -.06), (.130, -.03), (.130, .03), (.115, .06), (0, .06)], 40), oro(), M @ T(s * .95, H / 2 + .02, zt) @ R('Y', 90), ang=40) for s in (-1, 1)]; [malla(bm_tubo([(.092 * math.cos(a), .092 * math.sin(a), q) for a in (2 * math.pi * i / 36 for i in range(36))], .012, 6, cerrado=True), neon(TUR, 2.2), M @ T(0, H / 2 + .02, zt) @ R('Y', 90)) for q in (-.70, .70)]
    return dict(az=-12, el=7, halo=('#8AA8FF', 22, .40), llenado=.88)

# ------------------------------------------------------------------ gratis: el peaje con la talanquera arriba y su cinta
def Gratis():
    cr, tu, ro, bl = im('muro', '#FFEBCB', 0, .6, .2, '#FFC27A', .16), im('puerta', TURQ, 0, .35, .6), im('rojo peaje', '#F0352E', 0, .28, .8, '#B00C0C', .20), im('blanco', '#FFFFFF', 0, .25, .8, '#FFF3DA', .25); lu = luz(); M = T(-.62, .20, 0)
    caja(1.16, 1.06, .14, .05, im('piso', '#C9B8A8', 0, .6, .2), M @ T(0, 0, .02)); caja(.92, .82, .62, .05, tu, M @ T(0, 0, .38)); caja(1.0, .90, .09, .03, cr, M @ T(0, 0, .70)); caja(.78, .68, .60, .02, lu, M @ T(0, 0, 1.0)); [caja(.11, .11, .70, .03, cr, M @ T(a * .40, b * .35, 1.02)) for a in (-1, 1) for b in (-1, 1)]
    caja(.07, .07, .62, .02, cr, M @ T(0, -.36, 1.02)); caja(.95, .85, .12, .03, cr, M @ T(0, 0, 1.38)); p = Pieza('t'); F2.DET = 2
    for s in (-1, 1): F2.tejado(p, (-.68 * s, -.62 * s, 1.38), (.68 * s, -.62 * s, 1.38), (-.68 * s, 0, 1.82), (.68 * s, 0, 1.82), .17, .24, 3 + s, t0=.80)
    F2.cumbrera(p, (-.70, 0, 1.86), (.70, 0, 1.86), .095, .22); F2.DET = 1; q = p.objeto(50); q.matrix_world = M; q.data.materials.clear(); q.data.materials.append(im('teja', '#FF7A5C', 0, .45, .35, None, .12, .85, 'Teja_C.png', .5))
    caja(.34, .34, .86, .06, im('amarillo', '#FFC22E', .0, .25, .9, '#FF9A10', .16), T(.22, -.62, .42)); malla(bm_cilindro(.15, .15, .30, 36, .03, 3), oro(), T(.22, -.82, .72) @ R('X', 90)); B = T(.22, -.82, .72) @ R('Y', -68); L = 1.74; n = 6
    for i in range(n): caja(L / n + .004, .12, .24, .03 if i in (0, n - 1) else .012, ro if i % 2 == 0 else bl, B @ T(.06 + L / n * (i + .5), 0, 0))
    caja(.34, .18, .32, .05, im('hierro', '#3E4C6E', .80, .32, .5, '#274A7A', .22), B @ T(-.26, 0, 0))
    # la cinta: lazo de dos orejas, nudo y dos puntas sueltas
    ci = im('cinta', MENTA, 0, .28, .7, '#0FA860', .24); C_ = B @ T(.92, -.10, 0) @ R('Y', 68) @ S(.80); w = .115
    def banda(P_, an=lambda t: 1):
        bm = bmesh.new(); V = []; N_ = len(P_)
        for i, q in enumerate(P_): a = w * an(i / (N_ - 1)); V.append((bm.verts.new(q + Vector((0, 0, 0)) - q_lado[i] * a), bm.verts.new(q + q_lado[i] * a)))
        [bm.faces.new((a[0], a[1], b[1], b[0])) for a, b in zip(V, V[1:])]; o = malla(bm, ci, C_, ang=180); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .030; b = o.modifiers.new('b', 'SUBSURF'); b.levels = b.render_levels = 2
    for s in (-1, 1):
        P_ = suave([Vector(v) for v in ((0, -.10, 0), (s * .22, -.22, .16), (s * .48, -.16, .27), (s * .56, -.02, .18), (s * .40, .02, .04), (0, -.04, 0))], 6); q_lado = [Vector((-s * .30, -.10, 1)).normalized() * (.55 + .85 * math.sin(math.pi * i / (len(P_) - 1))) for i in range(len(P_))]; banda(P_)
        P_ = suave([Vector(v) for v in ((0, -.08, -.02), (s * .13, -.15, -.22), (s * .20, -.10, -.46), (s * .31, -.17, -.70))], 6); q_lado = [Vector((1, 0, s * .34)).normalized() * (.60 + .55 * i / (len(P_) - 1)) for i in range(len(P_))]; banda(P_)
    malla(esfera(.135, 32, (1, .85, 1.05)), ci, C_ @ T(0, -.14, 0)); caja(.17, .16, .28, .03, ci, B @ T(.92, .02, 0))
    return dict(az=-15, el=10, halo=('#7CFFC0', 22, .22), llenado=.90)

I.GRANDES['Ruta3013'] = 1024; NUEVOS_F = dict(Ruta3013=Ruta3013, Pieza=Pieza_, Registro=Registro, Gratis=Gratis); I.ICONOS.update(NUEVOS_F)
def hoja_f():
    """hoja de contacto: los cuatro junto a sus vecinos de siempre, en grande y a 64 px"""
    L_ = ['Curva32', 'Ruta3013', 'Hoja', 'Registro', 'Pieza', 'Peaje', 'Gratis']; W = 20 + 276 * len(L_); H = 380; A = np.broadcast_to(hexa('#0B1C44'), (H, W, 3)).copy()
    def red(a, n): k = a.shape[0] // n; q = a[..., 3:]; P_ = (a[..., :3] * q).reshape(n, k, n, k, 3).mean((1, 3)); b = q.reshape(n, k, n, k, 1).mean((1, 3)); return np.dstack([P_ / np.maximum(b, 1e-4), b])
    for i, n in enumerate(L_):
        f = f'{ICO}/{n}.png'
        if os.path.exists(f):
            a = leer_png(f)
            for t, dx, dy in ((256, 0, 0), (64, 96, 272)): r = red(a, t); x, y = 20 + 276 * i + dx, 16 + dy; A[y:y + t, x:x + t] = A[y:y + t, x:x + t] * (1 - r[..., 3:]) + r[..., :3] * r[..., 3:]
    guardar_png(RENDERS + '/muestra_futuro_iconos.png', A)
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; m = 96
    if arg and arg[-1].isdigit(): m = int(arg.pop())
    for n in NUEVOS_F:
        if not arg or n in arg: I.hace(n, m)
    hoja_f()
