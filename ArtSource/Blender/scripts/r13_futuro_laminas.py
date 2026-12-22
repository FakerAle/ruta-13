# -*- coding: utf-8 -*-
"""Laminas de Ruta 3013: Futuro_Fondo y Futuro_Frente (1290x2796), Postal_Futuro y Postal_Vuelta (1440x1052).
Uso: Blender -b -P r13_futuro_laminas.py -- [prueba] [revela] [guarda] [Futuro_Fondo Futuro_Frente Futuro Vuelta]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['R13_TMP_POSTALES'] = '/private/tmp/claude-501/s/296821397236/scratchpad/fut/lam'
import r13_postales as P, r13_postales2 as Q2
from r13_postales3 import *
import mathutils.noise as nz
ESF = {}; FUT = False
def lam(f): ESF[f.__name__] = f; return f
NEON = dict(bajo='#B07AE6', medio='#5A44C4', alto='#2A2186', cenit='#0D0A36', nub=('#1E1660', '#5A3EB4', '#D88AE4'), orla='#D79AF0')
TUR, MAG, CAL = '#5FF2E2', '#FF74D6', '#FFB050'

# ------------------------------------------------------------------ plantas del ano 3013
_hp = P.hijo
def hijo_f(n):
    if not FUT: return _hp(n)
    if n == 'pasto': q = P._hijo0('pasto') if hasattr(P, '_hijo0') else _hp('pasto'); q.data.materials[0] = L.m_bosque('pasto f', '#1B1858', '#5A78D0', .55); return q
    if n == 'pastoluz': q = _hp('pasto'); q.data.materials[0] = L.m_bosque('pasto luz', '#2A3A90', '#5AD6D0', .5); return q
    if n == 'piedra': return malla(bm_roca(.5, 12, .7, 3), L.m_piedra('piedra f', '#241C50', '#7A6EC0', .35), None, ang=50, nombre='piedra')
    if n == 'ocobof': return L.copa(24, L.m_bosque('copa magenta', '#5A1E78', '#F07AD0', .6), 4, 3, .24)
    if n[:-1] in ('copa', 'suave'): k = int(n[-1]); return L.copa((4, 14, 24, 31)[k], L.m_bosque('copa f%d' % k, *(('#1A1858', '#4456B8'), ('#1E1C66', '#5268CC'), ('#24206E', '#4A8ACA'), ('#281C68', '#6A58C8'))[k]), 4, 3, .23)
    return _hp(n)
P.hijo = hijo_f

# ------------------------------------------------------------------ materiales y piezas de las laminas
def m_luz(nombre, color, e): return im('luz f ' + nombre, color, 0, .4, 0, color, e, 0)
def m_estrellas(nombre, arch, esc=(.5, .5), fuerza=1.0, tinte='#FFFFFF', rug=.12):
    """textura con luz propia repartida por la posicion (x, y) del objeto"""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes.new, nt.links.new; p = nt.nodes['Principled BSDF']; c = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (*esc, 1); K(c.outputs['Object'], mp.inputs[0]); t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + '/' + arch, check_existing=True); K(mp.outputs[0], t.inputs[0]); q = N('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; q.inputs[7].default_value = (*hl(tinte), 1); K(t.outputs[0], q.inputs[6]); K(q.outputs[2], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = fuerza; p.inputs['Base Color'].default_value = (.01, .008, .03, 1); p.inputs['Roughness'].default_value = rug; return m
def ejes(P_): n = len(P_); t = [(P_[min(i + 1, n - 1)] - P_[max(i - 1, 0)]).normalized() for i in range(n)]; return t, [Vector((-a.y, a.x, 0)).normalized() for a in t]
def via_f(V, w=.30, luz_=2.2, borde=.030, guion=True, color=TUR, sem=1, grueso=0):
    """la carretera de 3013: asfalto casi negro que espejea, bordillo de perla y su hilo de luz; grueso > 0 la deja volar"""
    t, l = ejes(V); n = len(V); bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); A = [[(bm.verts.new(V[i] + l[i] * w * c + Vector((0, 0, .008 * (1 - c * c)))), c * w * 1.5 + .5, i * .075) for c in (-1, -.5, 0, .5, 1)] for i in range(n)]
    for a, b in zip(A, A[1:]):
        for j in range(4):
            q = (a[j], a[j + 1], b[j + 1], b[j]); f = bm.faces.new([v[0] for v in q]); [setattr(lo[u], 'uv', (v[1], v[2])) for lo, v in zip(f.loops, q)]
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    mv = bpy.data.materials.get('via f')
    if not mv: mv = m_asfalto('via f', .36, .05, .62, '#FFFFFF'); [setattr(q, 'image', bpy.data.images.load(TEX + '/ViaFuturo_C.png', check_existing=True)) for q in mv.node_tree.nodes if q.type == 'TEX_IMAGE']; mv.name = 'via f'
    malla(bm, mv, None, ang=180, nombre='via'); pe = im('perla f', '#D9DCF4', .05, .22, .8); lz = m_luz('via' + color, color, luz_); li = m_luz('linea', '#FFC2EC', 1.5)
    for s in (-1, 1): tubo([V[i] + l[i] * s * (w + borde * .55) + Vector((0, 0, .010)) for i in range(0, n, 2)], borde * .62, pe, None, 10); tubo([V[i] + l[i] * s * (w + borde * 1.28) + Vector((0, 0, .002)) for i in range(0, n, 2)], borde * .19, lz, None, 6)
    if guion:
        bm = bmesh.new()
        for i in range(3, n - 6, 8):
            F = [[bm.verts.new(V[k] + l[k] * c + Vector((0, 0, .0120))) for c in (.011, -.011)] for k in range(i, i + 5)]; [bm.faces.new((a[0], a[1], b[1], b[0])) for a, b in zip(F, F[1:])]
        malla(bm, li, None, ang=180, nombre='guion')
    if grueso:
        ba = im('vientre via', '#4A3F96', .2, .35, .5); bm = bmesh.new(); B = [[bm.verts.new(V[i] + l[i] * a * w + Vector((0, 0, -b))) for a, b in ((1.02, .002), (.72, grueso), (-.72, grueso), (-1.02, .002))] for i in range(n)]; [bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])) for a, b in zip(B, B[1:]) for j in range(3)]; bm.normal_update(); malla(bm, ba, None, ang=40, nombre='vientre')
        for s in (-.45, .45): tubo([V[i] + l[i] * s * w + Vector((0, 0, -grueso - .004)) for i in range(0, n, 3)], .010, m_luz('vientre', '#8A7BFF', 2.4), None, 6)
    return t, l
def parte(n, sub, M):
    """solo los objetos de la pieza cuyo nombre empieza por «sub»"""
    with bpy.data.libraries.load(f'{BLEND}/R13_T2_{n}.blend') as (a, b): b.objects = [q for q in a.objects if q.startswith(sub)]
    r = []
    for o in b.objects: une(o); bpy.context.view_layer.update(); o.matrix_world = M @ o.matrix_basis; r.append(o)
    return r
def islote_f(M, r=.5, sem=1, h=.75):
    """piedra que flota, con su raiz hacia abajo y cristales"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts:
        c = v.co.copy(); k = max(0, -c.z); rr = (1 - .72 * k ** .8) * (1 + .16 * nz.noise(c * 2.2 + Vector((sem, 0, 0))) + .10 * nz.noise(c * 5 + Vector((0, sem, 0)))); v.co = Vector((c.x * rr * r, c.y * rr * r, (min(c.z, .06) * .5 if c.z > 0 else c.z * h * (1 + .5 * nz.noise(c * 3.4 + Vector((0, 0, sem)))))))
    malla(bm, L.m_piedra('roca f', '#1E1746', '#6E5FBE', .4), M, ang=35, nombre='islote'); rnd = random.Random(sem)
    for i in range(5): a = rnd.uniform(0, 6.28); q = r * rnd.uniform(.35, .7); cristal_f(M @ T(q * math.cos(a), q * math.sin(a), -h * rnd.uniform(.28, .5)) @ R('X', 180 + rnd.uniform(-25, 25)), rnd.uniform(.10, .22) * r * 2, (TUR, MAG)[i % 2])
def cristal_f(M, h=.2, color=TUR, e=.9):
    k = h * .20; malla(bm_torno([(0, 0), (k, h * .06), (k * 1.08, h * .62), (0, h)][::-1], 6), im('cristal f' + color, color, 0, .06, .6, color, e, .2), M, ang=20, nombre='cristal')
def racimo_f(x, y, z, k=1, sem=1, color=TUR):
    rnd = random.Random(sem); [cristal_f(T(x + rnd.uniform(-.10, .10) * k, y + rnd.uniform(-.07, .07) * k, z - .02) @ rz(rnd.uniform(0, 360)) @ R('X', rnd.uniform(6, 34)), k * rnd.uniform(.14, .40), color if i % 4 else (MAG if color == TUR else TUR)) for i in range(7)]; luz('POINT', (x, y - .16 * k, z + .20 * k), .55 * k, color, .06)

# ------------------------------------------------------------------ el hoyo negro y el rio de estrellas (pintados en el cielo)
def muestra_(a, yy, xx): h, w = a.shape[:2]; yy = np.clip(yy, 0, h - 1.001); xx = np.clip(xx, 0, w - 1.001); i, j = yy.astype(int), xx.astype(int); fy, fx = (yy - i)[..., None], (xx - j)[..., None]; return (a[i, j] * (1 - fx) + a[i, j + 1] * fx) * (1 - fy) + (a[i + 1, j] * (1 - fx) + a[i + 1, j + 1] * fx) * fy
def hoyo(ce, u, v, r, giro=-18, incl=.40, k=1.0, sem=3, alcance=3.4, vueltas=2.6):
    """hoyo negro con remolino: dobla el cielo de alrededor, disco de luz en espiral y un aro fino. r en altos de lamina"""
    h, w = ce.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); X = (x / w - u) * w / h; Y = 1 - y / h - v; r0 = np.hypot(X, Y) + 1e-6; s = 1 - np.exp(-(r0 / (r * 4.5)) ** 2); f = np.clip(1 - (1.35 * r / r0) ** 2 * (1 - s), -1.5, 1); c = muestra_(ce, (1 - v - Y * f) * h, (u + X * f * h / w) * w); c = c * (1 - .55 * np.exp(-(r0 / (r * 2.4)) ** 2))[..., None]
    a = math.radians(giro); Xr = X * math.cos(a) + Y * math.sin(a); Yr = (-X * math.sin(a) + Y * math.cos(a)) / incl; ro = np.hypot(Xr, Yr) + 1e-6; th = np.arctan2(Yr, Xr); ph = th + vueltas * np.log(ro / r); lr = np.log(ro / r)
    n1 = fr(3.2 * np.cos(ph) + lr * .7, 3.2 * np.sin(ph), sem, 4) * .5 + .5; n2 = fr(11 * np.cos(ph) + lr * 1.2, 11 * np.sin(ph), sem + 5, 3) * .5 + .5; br = .5 + .5 * np.cos(2 * ph + 2 * fr(Xr / r, Yr / r, sem + 8, 2)); e = sm(1.10, 1.42, ro / r) * np.exp(-np.maximum(ro / r - 1.35, 0) / (alcance * .30)) * sm(alcance * 1.9, alcance * .8, ro / r); d = e * np.clip(.16 + .75 * br * sm(.28, .72, n1) + .85 * sm(.50, .80, n2) * n1, 0, 1.8) * (1 + .35 * np.cos(th - 2.6))
    q = np.clip((ro / r - 1.1) / (alcance * .75), 0, 1)[..., None]; col = hl('#F2FFFF') * (1 - sm(0, .16, q)) + hl(TUR) * sm(0, .16, q) * (1 - sm(.18, .46, q)) + hl('#E860E0') * sm(.18, .46, q) * (1 - sm(.55, 1, q)) + hl('#5A3CE0') * sm(.55, 1, q); lu = (d * k)[..., None] * col * 1.7
    di = sm(r * 1.015, r * .975, r0); frente = (Yr < 0).astype(np.float32); bi = np.maximum(1 - di, frente); aro = np.exp(-((r0 - r * 1.045) / (r * .030)) ** 2) + .30 * np.exp(-((r0 - r * 1.08) / (r * .13)) ** 2) * (1 - di); c = c * (1 - di[..., None]) + hl('#05030F') * di[..., None]; return c + lu * bi[..., None] + (aro * k)[..., None] * hl('#BFFFF8') * 1.15
def cinta(ce, pts, a0, a1, k=1.0, sem=4, nest=420):
    """el rio de estrellas que sube: cinta luminosa por los puntos (u, v), ancho a0 -> a1 en altos de lamina"""
    h, w = ce.shape[:2]; m = 3; H_, W_ = h // m + 1, w // m + 1; S0 = np.array([tuple(q)[:2] for q in suave([Vector((a * w / h, b, 0)) for a, b in pts], 24)]); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S0, axis=0).T))]); T_ = l / l[-1]; y, x = np.mgrid[0:H_, 0:W_].astype(np.float32); X = np.dstack([(x * m) / h, 1 - y * m / h]); D2 = np.full((H_, W_), 1e9, np.float32); K_ = np.zeros((H_, W_), int)
    for i, q in enumerate(S0): d = (X[..., 0] - q[0]) ** 2 + (X[..., 1] - q[1]) ** 2; me = d < D2; D2[me] = d[me]; K_[me] = i
    t = T_[K_]; tg = np.gradient(S0, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); no = np.stack([-tg[:, 1], tg[:, 0]], 1)[K_]; s = ((X - S0[K_]) * no).sum(-1); s = difumina(s, 1.2); an = a0 + (a1 - a0) * t ** .8; z = s / an; lo = t * l[-1]
    n1 = fr(z * 3.2 + 1.4 * np.sin(lo * 16 + z), lo * 10, sem, 4) * .5 + .5; n2 = fr(z * 7 + 2 * np.sin(lo * 12), lo * 13, sem + 6, 3) * .5 + .5; g = np.exp(-(z * 1.15) ** 2) * np.clip(.16 + 1.05 * sm(.36, .74, n1) + .6 * sm(.55, .8, n2), 0, 1.6) * sm(1.02, .90, t); cu = np.clip(.5 + .5 * np.sin(z * 2.4 + lo * 9 + 2 * n1), 0, 1)[..., None]; lu = (g * k)[..., None] * (hl('#3E86FF') * (1 - cu) + hl('#D85CF0') * cu + hl(TUR) * sm(.62, .85, n2)[..., None] * .6)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); lu = muestra_(difumina(lu.astype(np.float32), .9), yy / m, xx / m); c = ce * (1 - np.clip(lu.max(-1, keepdims=True) * .35, 0, .5)) + lu; rng = np.random.default_rng(sem); esc = h / 2796
    for _ in range(nest):
        i = rng.integers(0, len(S0)); q = S0[i] + np.array([-tg[i, 1], tg[i, 0]]) * rng.normal() * .62 * (a0 + (a1 - a0) * T_[i] ** .8); r = rng.choice([1.2, 1.8, 2.8, 4.4], p=[.45, .33, .17, .05]) * max(esc, .4); ii, jj = int((1 - q[1]) * h), int(q[0] * h); n = int(r * 4) + 2
        if not (n < ii < h - n and n < jj < w - n): continue
        sl = np.s_[ii - n:ii + n, jj - n:jj + n]; dd = np.hypot(yy[sl] - ii, xx[sl] - jj); c[sl] += (np.exp(-(dd / (r * .6)) ** 2) * rng.uniform(.5, 1.6) + np.exp(-(dd / (r * 1.7)) ** 2) * .22)[..., None] * hl(('#FFFFFF', '#BFF6FF', '#FFD0F4')[rng.integers(0, 3)])
    return c.astype(np.float32)
def estrellas_lago(rgb, z, cota, n=1500, sem=8, k=1.0):
    """estrellas que flotan en el lago de vacio: puntos sobre el plano z = cota, solo donde se ve el lago"""
    h, w = z.shape; rng = np.random.default_rng(sem); V = CAM['M']; Vi = np.linalg.inv(V); esc = h / 2796; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); c = rgb.copy()
    for _ in range(n):
        p = np.array([rng.uniform(-3.4, 3.4), rng.uniform(-.4, 3.2), cota, 1]); q = Vi @ p; u = q[0] / -q[2] * CAM['k'] - CAM['sx']; v = q[1] / -q[2] * CAM['k'] - CAM['sy']; i, j = int((.5 - v) * h), int(.5 * w + u * h); r = rng.choice([1.3, 2.0, 3.0, 4.6], p=[.5, .3, .15, .05]) * max(esc, .4); m = int(r * 4) + 2
        if not (m < i < h - m and m < j < w - m) or abs(z[i, j] + q[2]) > .12: continue
        sl = np.s_[i - m:i + m, j - m:j + m]; dd = np.hypot((yy[sl] - i) * 1.25, xx[sl] - j); c[sl] += ((np.exp(-(dd / (r * .6)) ** 2) * rng.uniform(.3, 1.4) + np.exp(-(dd / (r * 1.8)) ** 2) * .2) * (np.abs(z[sl] + q[2]) < .4))[..., None] * hl(('#FFFFFF', '#AEEBFF', '#FFC4F2')[rng.integers(0, 3)]) * k
    return c
def autos(V, l, n, sem=2, alza=.02, e=5):
    """puntos de luz que van y vienen por una carretera que vuela"""
    rnd = random.Random(sem); lu = (m_luz('ida', '#FFE6B0', e), m_luz('vuelta', '#FF5A8A', e))
    for i in range(n): k = rnd.randrange(4, len(V) - 4); s = rnd.choice((-1, 1)); malla(I.esfera(.016, 10), lu[s > 0], Matrix.Translation(V[k] + l[k] * s * .14 + Vector((0, 0, alza + .03))), ang=180)
def letrero(M, t='3013', an=.62, al=.25):
    """valla de luz a la orilla de la carretera"""
    mh = bpy.data.materials.get('vidrio letrero')
    if not mh: mh = bpy.data.materials.new('vidrio letrero'); mh.use_nodes = True; q = mh.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (*hl('#1A1660'), 1); q.inputs['Alpha'].default_value = .62; q.inputs['Emission Color'].default_value = (*hl('#3A4CD8'), 1); q.inputs['Emission Strength'].default_value = .35; q.inputs['Roughness'].default_value = .1
    pe = im('perla f', '#D9DCF4', .05, .22, .8); caja(an, .012, al, .006, mh, M @ T(0, 0, .62)); R_ = [(-an / 2, 0, .62 - al / 2), (an / 2, 0, .62 - al / 2), (an / 2, 0, .62 + al / 2), (-an / 2, 0, .62 + al / 2)]; tubo(R_, .0065, m_luz('marco', TUR, 2.6), M, 8, True); I.texto(t, al * .58, .004, .001, m_luz('letra', '#FFC860', 1.5), M @ T(0, -.012, .62) @ R('X', 90)); [caja(.020, .020, .50, .006, pe, M @ T(s * an * .38, .008, .24)) for s in (-1, 1)]; luz('AREA', M @ Vector((0, -.25, .62)), 1.2, '#8FE8FF', .3, mira=M @ Vector((0, -.6, 0)))

# ------------------------------------------------------------------ Futuro_Fondo · el bus cruza el puente de luz; arriba, la terminal que sigue abierta
def orillas(x): x = np.asarray(x, float); return -.10 + .16 * np.sin(x * 1.3 + .6) - .05 * np.abs(x), 2.75 + .22 * np.sin(x * .9 + 1.0) + .10 * x      # la de aca y la de alla del lago de estrellas
def f_futuro(x, y, s=61):
    x, y = np.asarray(x, float), np.asarray(y, float); z = .04 * fr(x * 1.3, y * 1.3, 2) + .10 * S_(-3, 0, y) + 1.08 * S_(2.6, 4.7, y) + 1.2 * S_(6.0, 9.5, y); z = z + (.9 + .5 * fr(x * .6, y * .5, 6)) * (S_(1.5, 3.8, x - .05 * y) + S_(-1.5, -3.8, x + .05 * y)) * S_(1.8, 4.0, y) * S_(11, 7, y); a, b = orillas(x); z = z - .9 * S_(a - .10, a + .22, y) * S_(b + .12, b - .25, y); return z + lejanias(x, y, s, .85) * S_(10, 16, y)
@lam
def Futuro_Fondo():
    global FUT; FUT = True; cam((0, -4.7, 1.32), fov=50, hor=.535); su = Suelo(f_futuro)
    V = camino([(.86, -6.4, .10), (.60, -4.0, .12), (.12, -2.3, .13), (-.42, -.9, .18), (-.50, .20, .24), (-.18, 1.25, .34), (.42, 2.05, .48), (.80, 2.85, .70), (.55, 3.65, .98), (.18, 4.25, 1.12), (.10, 4.75, 1.14)])
    su.camino([p for p in V if p.y < orillas(p.x)[0] - .16], .36, .42); su.camino([p for p in V if p.y > orillas(p.x)[1] + .16], .36, .42); terreno(su, -5.4, 7, sem=12, c=('#1A1656', '#4A50B4'), fino=.07); t, l = via_f(V, .29)
    k0 = [i for i, p in enumerate(V) if orillas(p.x)[0] - .12 < p.y < orillas(p.x)[1] + .12]; B = V[k0[0]:k0[-1] + 1]; tb, lb = ejes(B); pe = im('perla f', '#D9DCF4', .05, .22, .8)
    for s in (-1, 1):
        tubo([B[i] + lb[i] * s * .345 + Vector((0, 0, .15 + .05 * math.sin(math.pi * i / (len(B) - 1)))) for i in range(0, len(B), 2)], .011, m_luz('baranda', TUR, 2.2), None, 8); [tubo([B[i] + lb[i] * s * .345 - Vector((0, 0, .02)), B[i] + lb[i] * s * .345 + Vector((0, 0, .15 + .05 * math.sin(math.pi * i / (len(B) - 1))))], .010, pe, None, 8) for i in range(0, len(B), 5)]
        tubo([B[i] + lb[i] * s * .20 + Vector((0, 0, -.03 - .10 * math.sin(math.pi * i / (len(B) - 1)))) for i in range(0, len(B), 2)], .028, m_luz('arco', '#6FA8FF', 2.6), None, 8)
    caja(18, 4.4, .01, 0, m_estrellas('vacio', 'Vacio_C.png', (.30, .22), 5.5, rug=.22), T(0, 1.4, -.06)); [luz('AREA', (x, 1.3, .02), 5, c, 1.0, mira=(x, 1.3, 3)) for x, c in ((-1.6, '#B060FF'), (0, '#50A8FF'), (1.7, '#E060E0'))]; rnd = random.Random(9)
    for i in range(11): x, y = rnd.uniform(-2.2, 2.4), rnd.uniform(.25, 2.5); abs(x) > .75 and islote_f(T(x, y, rnd.uniform(.02, .34)), rnd.uniform(.06, .15), 30 + i, .16)
    cielo_luz('#34247E', '#8E80F4', .60); luz('SUN', (0, 0, 0), 1.35, '#C2B4FF', .10, mira=(-.42, -.62, -.62)); luz('AREA', (-3.2, -1.5, 2.2), 34, MAG, 1.4, mira=(0, .5, .2)); luz('AREA', (3.0, -2.5, 1.8), 22, '#6FE8FF', 1.2, mira=(0, -1, 0))
    Mt = T(.08, 5.65, su.h(.08, 5.2) + .02) @ rz(-3) @ S(1.22); pieza('Terminal_F', Mt); [luz('POINT', Mt @ Vector((s * .52, -.62, .48)), 5, '#FF9A40', .05) for s in (-1, 1)]; luz('AREA', Mt @ Vector((0, -1.0, 1.1)), 16, '#FFB060', .8, mira=Mt @ Vector((0, -.4, 0))); emite('M_VentanaLuz', '#FF9A30', 1.0)
    # el nocturno de siempre, con sus faros, sobre el puente
    k = min(range(len(V)), key=lambda i: abs(V[i].y - .86)); d = -t[k]; MBu = T(V[k].x, V[k].y, V[k].z + .012) @ rz(rumbo(d.x, d.y)) @ R('X', math.degrees(math.asin(max(-1, min(1, d.z)))) * .8) @ S(1.16); bus(MBu, 12, 2.4); luz('AREA', MBu @ Vector((.2, 1.3, .9)), 7, '#FFD9B0', .6, mira=MBu @ Vector((0, .2, .2)))
    for n, x, y, e, g in (('A', -1.42, -.62, 1.15, 20), ('B', 1.50, -.35, 1.12, 130), ('A', 1.95, 3.5, 1.35, 60), ('B', -2.1, 4.3, 1.45, 200), ('B', 2.1, 5.6, 1.5, 10)): pieza('Palma_Luz_%s_F' % n, T(x, y, su.h(x, y) - .03) @ rz(g) @ S(e))
    for n, x, y, z, e, g in (('Isla_Casita_F', -1.62, 3.9, 2.45, 1.45, 14), ('Isla_Casita_C_F', 2.15, 7.2, 3.6, 2.2, -16), ('Isla_Casita_B_F', -3.0, 9.5, 5.2, 3.2, 12)): M = T(x, y, z) @ rz(g) @ S(e); pieza(n, M); islote_f(M @ T(0, 0, -.02), .30, int(x * 7) % 17 + 3, .38); luz('POINT', M @ Vector((0, -.45, .25)), 2.2 * e, '#FFA048', .05)
    pieza('Torre_F', T(-2.9, 8.4, su.h(-2.9, 8.4)) @ rz(16) @ S(1.6)); pieza('Torre_F', T(3.3, 9.0, su.h(3.3, 9.0)) @ rz(-10) @ S(1.6))
    for x, y, e, g in ((1.08, -1.55, .92, 10), (-1.15, 3.55, 1.0, 40), (1.45, 4.1, 1.2, 0), (-2.4, 5.4, 1.6, 90), (1.75, 6.9, 1.7, 30)): pieza('Deco_Cupula_F', T(x, y, su.h(x, y) - .01) @ rz(g) @ S(e)); luz('POINT', (x, y - .1, su.h(x, y) + .16 * e), .9 * e, '#FFC880', .05)
    for x, y, e, g in ((-1.02, -1.95, .95, 0), (-1.0, -.55, .8, 90), (.42, -.62, .85, 200), (1.12, -.62, .8, 30), (.30, -2.95, .75, 120)): pieza('Deco_Cafeto_F', T(x, y, su.h(x, y) - .02) @ rz(g) @ S(e))
    for i, (x, y, e, c) in enumerate(((-1.06, -1.10, .8, MAG), (.78, -.80, .8, TUR), (1.10, -2.45, .65, MAG), (-.62, -2.85, .65, TUR), (1.3, 3.15, .9, MAG), (-.35, 3.1, .8, TUR))): racimo_f(x, y, su.h(x, y), e, i + 3, c)
    letrero(T(.60, -.50, su.h(.60, -.50)) @ rz(-10) @ S(.72))
    # la otra carretera, la que vuela, con su trancon
    Vv = camino([(-6.5, 12.5, 2.7), (-3.6, 11.0, 3.5), (-.8, 10.0, 3.95), (2.0, 9.6, 3.75), (4.2, 10.4, 3.1), (6.5, 12, 2.9)]); tv, lv = via_f(Vv, .34, 3.4, .05, False, MAG, grueso=.16); autos(Vv, lv, 46, e=9); pe2 = im('pilar f', '#6A5EC0', .1, .4, .3); rnd = random.Random(4)
    for i in range(9): j = 40 + i * 24; s = rnd.choice((-1, 1)); dd = tv[j] * s; parte('Deco_Dron_F', 'Dron', Matrix.Translation(Vv[j] + lv[j] * s * .15 + Vector((0, 0, .02))) @ rz(math.degrees(math.atan2(dd.x, -dd.y))) @ S(1.3))
    for x, y, z, g, e in ((-1.02, 1.9, 1.25, 35, 1.4), (1.22, 4.0, 2.30, -50, 1.5)): parte('Deco_Dron_F', 'Dron', T(x, y, z) @ rz(g) @ S(e))
    siembra(su, 'pasto', 5200, (-2.6, 2.6, -4.2, 4.5), (.07, .16), 4, lambda x, y, z: z > -.2, .36); siembra(su, 'pastoluz', 260, (-2.4, 2.4, -4.0, 3.5), (.05, .10), 14, lambda x, y, z: z > -.1, .36); siembra(su, 'piedra', 380, (-2, 2, -4, 4), (.02, .07), 3, lambda x, y, z: (su.dist(x, y) < .60) & (z > -.2), .34, .25); arboleda(su, 1000, (-7, 7, 5.2, 11), (.30, .62), 6, lambda x, y, z: (np.abs(x - .1) > 1.75) | (y > 7.2), .6); siembra(su, 'ocobof', 60, (-5, 5, 4.6, 10), (.35, .6), 33, lambda x, y, z: np.abs(x - .1) > 1.8, .6); bosque_lejos(su, 7000, 11.5, 52)
    luciernagas(60, (-1.8, 1.8, -1.6, 4, .25, 1.5), 6, (.0028, .0065), '#8FF6FF', 7)
    c, z = dibuja('Futuro_Fondo', mu=40 if P.PRUEBA else 96); hu, hv, hr = .60, .812, .050; ce = cielo(.535, 133, NEON, estrellas=170, cubre=-.05, orla=1.1, via=(.40, .86, 52, .085)); ce = hoyo(ce, hu, hv, hr, -20, .40, 1.0)
    rgb, so = compon(c, z, ce, (6.4, 19, .84, '#6E58CE'), [(.10, .30, .34, '#8C7CE8', 7.0, 9.0, 5, 3.0), (1.1, .40, .30, '#B48AF0', 9.0, 11, 9, 3.2), (2.8, 1.4, .58, '#A98CF0', 13, 22, 17, 2.6)]); rgb = estrellas_lago(rgb, z, -.055)
    ri = cinta(np.zeros_like(rgb), [(.30, .335), (.12, .375), (.06, .455), (.16, .53), (.27, .60), (.22, .675), (.24, .735), (.36, .775), (.50, .795)], .030, .014, 1.0); lej = difumina((z > 7.4).astype(np.float32), .001 * z.shape[0])[..., None]; rgb = rgb * (1 - np.clip(ri.max(-1, keepdims=True) * .4, 0, .6) * lej) + ri * lej
    for s in (-1, 1): q = MBu @ Vector((s * .1185, .54, .18)); rgb = haz(rgb, tuple(q), tuple(MBu @ Vector((s * .34, 2.3, -.04))), .006, .050, '#FFE2A4', .30, 1.1, 3 + s); rgb = halo(rgb, tuple(q), .014, '#FFE6B0', .85, .35)
    rgb = halo(rgb, tuple(Mt @ Vector((0, -.6, .45))), .060, '#FFA040', .16); rgb = halo(rgb, (hu, hv), .16, '#B880FF', .14); h, w = z.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); ne = sm(hr * .985, hr * .93, np.hypot((x / w - hu) * w / h, 1 - y / h - hv)) * (z > 400); fr_ = np.clip(rgb.max(-1) * 1.6 - .10, 0, 1); rgb = rgb * (1 - .86 * ne * (1 - fr_))[..., None]; acaba_l('Futuro_Fondo', rgb, so, 1.0, 1.0, sat=1.12, con=1.10, vi=.08)
    if not P.PRUEBA: print('R13 puntos', {a: tuple(round(q, 3) for q in px(tuple(b))) for a, b in dict(faro_izq=MBu @ Vector((.1185, .54, .18)), faro_der=MBu @ Vector((-.1185, .54, .18)), letrero13=Mt @ Vector((0, 0, 1.32)), puerta=Mt @ Vector((0, -.5, .3)), valla=Vector((.62, .10, su.h(.62, .10) + .63))).items()}, 'hoyo', (hu, hv, hr * L.H / L.W), flush=True)

# ------------------------------------------------------------------ Futuro_Frente · palma de luz arriba, cafe de 3013 a los lados y cristales abajo, sobre transparente
def fronda_f(B, d, largo, cae, sem, ancho=.11, n=26, lado=Vector((0, 1, 0))):
    """hoja de palma de cera que alumbra por el nervio"""
    rnd = random.Random(sem); d = Vector(d).normalized(); B = Vector(B); C_ = lambda u: B + d * largo * u + Vector((0, 0, -cae * largo * u * u)); ver = im('palma f', '#173C78', 0, .40, .3, '#1C7C98', .12); ner = m_luz('nervio', '#4FC8CC', .9); tubo([C_(i / 14) - lado * .003 for i in range(15)], .0022, ner, None, 6, escala=[1.3 - .9 * i / 14 for i in range(15)]); bm = bmesh.new()
    for i in range(n):
        u = .10 + .89 * i / (n - 1); c = C_(u); e = (C_(min(1, u + .02)) - C_(u - .02)).normalized(); s0 = e.cross(lado).normalized(); la = ancho * (math.sin(math.pi * min(1, u * .86 + .10)) ** .7) * rnd.uniform(.9, 1.1)
        for s in (-1, 1):
            g = (s0 * s * .80 + e * .62 + lado * rnd.uniform(-.25, .25)).normalized(); w = e * .0062; pu = [c + g * la * k + Vector((0, 0, -la * .35 * k * k)) for k in (0, .35, .7, 1)]; an = (.5, 1, .75, .02); V = [(bm.verts.new(q - w * a), bm.verts.new(q + w * a + lado * .002)) for q, a in zip(pu, an)]; [bm.faces.new((a[0], a[1], b[1], b[0])) for a, b in zip(V, V[1:])]
    malla(bm, ver, None, ang=180, nombre='fronda')
@lam
def Futuro_Frente():
    import r13_futuro as FF
    L.camara((0, -3.47, .42), 46, .5, foco=1.05, f=12); cielo_luz('#241C66', '#7C74EE', .80); luz('AREA', (.5, -2.0, 1.4), 20, '#B9A8FF', .8, mira=(0, -2.45, .4)); luz('AREA', (0, -3.9, .5), 2.6, '#A8B4FF', 1.0, mira=(0, -2.45, .3)); luz('AREA', (-.5, -2.1, .2), 5, MAG, .4, mira=(0, -2.45, .2)); luz('AREA', (.45, -2.1, .1), 4, TUR, .4, mira=(.1, -2.45, .2))
    for B, d, la, ca, s in (((.285, -2.42, .875), (-1, .05, -.02), .185, .50, 1), ((.280, -2.46, .835), (-.50, 0, -.80), .18, .30, 2), ((.25, -2.36, .905), (-1, 0, .05), .185, .42, 5), ((-.285, -2.44, .875), (1, .05, -.02), .20, .50, 3), ((-.275, -2.40, .84), (.55, 0, -.80), .18, .30, 4)): fronda_f(B, d, la, ca, s, .062, 24)
    F2.DET = 2; FF.F3['M_HojaCafe'] = 'M_HojaCafeFuturo'; p = FF.Fut('Rama'); rnd = random.Random(7)
    for B, az, n, L_, al, ho, sem in (((-.245, -2.44, .02), 25, 4, .17, .55, .082, 1), ((.255, -2.46, -.02), 155, 4, .18, .60, .086, 2), ):
        for i in range(n): F2.rama_cafe(p, Vector(B) + Vector((rnd.uniform(-.03, .03), rnd.uniform(-.04, .04), rnd.uniform(-.02, .03))), az + rnd.uniform(-35, 35), L_ * rnd.uniform(.8, 1.15), al + rnd.uniform(-.25, .3), .5, 4, ho * rnd.uniform(.85, 1.1), sem * 9 + i, (2, 1, 1)[i % 3], nf=5, clara=.5, ao0=.6, r=.0045)
    F2.DET = 1; o = p.objeto(60)
    hornear_ao([o], dist=.05, fuerza=.8, minimo=.40, suelo=None, rayos=24)
    for x, z, h, g, c in ((-.175, -.050, .12, -14, '#38B8C8'), (-.140, -.055, .08, 12, '#C048B0'), (.170, -.055, .12, 10, '#C048B0'), (.138, -.055, .085, -12, '#38B8C8'), (.198, -.050, .10, 24, '#38B8C8')): cristal_f(T(x, -2.40, z) @ R('Y', g), h, c, .16)
    c, _ = L.pase('frente_f', 40 if P.PRUEBA else 128); rgb, a = L.separa(c); j = L.grado(rgb, 1.10, 1.06, .95); guardar_png(f'{P.TMP}/Futuro_Frente.png' if P.PRUEBA else f'{L.LAM}/Futuro_Frente.png', np.dstack([j, a])); print('R13 lamina Futuro_Frente', flush=True)

# ------------------------------------------------------------------ Postal_Futuro · el bus sale del hoyo a la noche de siempre, con la terminal encendida
REM = {}
def remolino_2d(rgb, so, z):
    """el aro y el remolino del portal, pintados en la lamina sobre su plano (dentro de Cycles la niebla les dejaba bordes a escalones) y tapados por lo que va delante"""
    h, w = z.shape; s = REM['s']; M = REM['M']; A = []; n = REM['al'].shape[0]
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): u, v = px(tuple(M @ Vector((a * s, 0, b * s)))); A += [[u, v, 1, 0, 0, 0, -a * u, -a * v, a], [0, 0, 0, u, v, 1, -b * u, -b * v, b]]
    A = np.array(A); H = np.append(np.linalg.solve(A[:, :8], A[:, 8]), 1).reshape(3, 3); y, x = np.mgrid[0:h, 0:w].astype(np.float32); U = np.dstack([(x + .5) / w, 1 - (y + .5) / h, np.ones_like(x)]) @ H.T; X, Y = U[..., 0] / U[..., 2], U[..., 1] / U[..., 2]; ok = (np.abs(X) < .999) & (np.abs(Y) < .999)
    Mn = np.array(M); Pw = X[..., None] * s * Mn[:3, 0] + Y[..., None] * s * Mn[:3, 2] + Mn[:3, 3]; r = P.rayos(h, w); d = ((Pw - CAM['M'][:3, 3]) * r).sum(-1) / (r * r).sum(-1); m = difumina((ok & (z > d - .03)).astype(np.float32), .7); i, j = (1 - Y) / 2 * n - .5, (X + 1) / 2 * n - .5
    al = muestra_(REM['al'][..., None].astype(np.float32), i, j) * m[..., None]; c = muestra_(REM['rgb'].astype(np.float32), i, j); return rgb * (1 - al) + c * al, so + c * al
def portal(M, r, n=1100):
    """hoyo negro de pie, visto de frente: plano con luz propia y alfa. Local: mira a -Y"""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); X = (x + .5) / n * 2 - 1; Y = 1 - (y + .5) / n * 2; R0 = .50; ro = np.hypot(X, Y) / R0 + 1e-5; th = np.arctan2(Y, X); lr = np.log(ro); ph = th + 2.3 * lr; n1 = fr(3 * np.cos(ph) + lr, 3 * np.sin(ph), 4, 4) * .5 + .5; n2 = fr(12 * np.cos(ph) + lr, 12 * np.sin(ph), 9, 3) * .5 + .5; br = .5 + .5 * np.cos(3 * ph + 2 * fr(X * 2, Y * 2, 5, 2)); fu = sm(1.0, 1.06, ro) * np.exp(-np.maximum(ro - 1.04, 0) / .36) * sm(1.98, 1.35, ro) * np.clip(.10 + .85 * br * sm(.30, .72, n1) + .7 * sm(.52, .8, n2), 0, 1.7)
    q = np.clip((ro - 1) / .85, 0, 1)[..., None]; co = hl('#EAFFFF') * (1 - sm(0, .10, q)) + hl(TUR) * sm(0, .10, q) * (1 - sm(.14, .42, q)) + hl('#F060E4') * sm(.14, .42, q) * (1 - sm(.5, 1, q)) + hl('#6A48F0') * sm(.5, 1, q); de_ = sm(1.0, .97, ro); sw = np.clip(sm(.34, .80, n1) * br + .5 * sm(.6, .85, n2), 0, 1.3) * sm(.12, .95, ro); ad = (hl('#2A1A86') * .20 + hl('#7A4CF0') * (sw * .62)[..., None] + hl(TUR) * (sw * sm(.72, 1, ro) * .8)[..., None]) * sm(.04, .60, ro)[..., None]
    aro = np.exp(-((ro - 1.015) / .022) ** 2); rgb = co * fu[..., None] * 1.5 + ad * de_[..., None] + hl('#D8FFFA') * aro[..., None] * 1.5; rng = np.random.default_rng(3)
    for _ in range(420):
        a, b = rng.uniform(0, 6.283), rng.uniform(.10, .93) * R0; i, j = int((1 - b * math.sin(a)) / 2 * n), int((1 + b * math.cos(a)) / 2 * n); s = rng.choice([1.0, 1.6, 2.6]); sl = np.s_[i - 8:i + 8, j - 8:j + 8]; rgb[sl] += np.exp(-(np.hypot(y[sl] - i, x[sl] - j) / s) ** 2)[..., None] * rng.uniform(.4, 1.4)
    al = np.clip(np.maximum(de_, np.maximum(aro, fu * 1.1)), 0, 1); f = P.TMP + '/portal.exr'; g = bpy.data.images.new('portal', n, n, alpha=True, float_buffer=True); g.pixels.foreach_set(np.dstack([rgb, al]).astype(np.float32)[::-1].ravel()); g.filepath_raw = f; g.file_format = 'OPEN_EXR'; g.save(); g.pack(); REM.update(rgb=rgb * 1.25, al=al * sm(.975, .995, ro), M=M.copy(), s=r / R0)
    m = bpy.data.materials.new('portal'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); t = N('ShaderNodeTexImage'); t.image = g; e = N('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.25; tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); K(t.outputs[0], e.inputs[0]); lp = N('ShaderNodeLightPath'); gq = N('ShaderNodeNewGeometry'); tc = N('ShaderNodeTexCoord'); di = N('ShaderNodeVectorMath'); di.operation = 'LENGTH'; K(tc.outputs['Object'], di.inputs[0]); lt = N('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = r * 1.004; K(di.outputs['Value'], lt.inputs[0]); mi = N('ShaderNodeMix'); K(lp.outputs['Is Camera Ray'], mi.inputs[0]); K(t.outputs[1], mi.inputs[2]); K(lt.outputs[0], mi.inputs[3]); K(mi.outputs[0], mx.inputs[0]); K(tr.outputs[0], mx.inputs[1]); K(e.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0]); s = r / R0; bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); fa = bm.faces.new([bm.verts.new((a * s, 0, b * s)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); [setattr(lo[u], 'uv', q_) for lo, q_ in zip(fa.loops, ((0, 0), (1, 0), (1, 1), (0, 1)))]; return malla(bm, m, M, ang=180, nombre='portal')
def tuerca(M, r=.075, h=.052):
    """la tuerca de trece, lo unico que vuelve de 3013"""
    me = im('tuerca', '#E0B060', .85, .28, .5, '#FFB040', .10, ao=.6); bm = bmesh.new(); n = 48; A = []
    for k, (z, f, q) in enumerate(((0, .93, .56), (.006, 1, .50), (h - .006, 1, .50), (h, .93, .56))):
        A.append([[bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)) for a in (2 * math.pi * i / n for i in range(n)) for rr in [r * f * (math.cos(math.pi / 6) / math.cos((a + math.pi / 6) % (math.pi / 3) - math.pi / 6)) if o_ else r * q]] for o_ in (1, 0)])
    for a, b in zip(A, A[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[0][i], a[0][j], b[0][j], b[0][i])); bm.faces.new((a[1][j], a[1][i], b[1][i], b[1][j]))
    for a, s in ((A[0], 1), (A[-1], 0)):
        for i in range(n): j = (i + 1) % n; v = (a[0][i], a[1][i], a[1][j], a[0][j]); bm.faces.new(v if s else v[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); malla(bm, me, M, ang=30, nombre='tuerca'); [tubo([(r * .50 * math.cos(a), r * .50 * math.sin(a), h * (.1 + .8 * k / 5) + h * .13 * a / 6.283) for a in (2 * math.pi * i / 24 for i in range(25))], .0026, me, M, 5) for k in range(5)]
def f_noche(x, y, s=77): x, y = np.asarray(x, float), np.asarray(y, float); z = .035 * fr(x * 1.4, y * 1.4, 2) + (.9 + .5 * fr(x * .5, y * .4, 6)) * S_(-1.5, -3.6, x + .25 * y) * S_(-1, 2, y) + .9 * S_(4.6, 8.5, y) + 0 * x; return z + lejanias(x, y, s, .62) * S_(9, 15, y)
@lam
def Futuro():
    cam((.10, -3.15, .72), fov=44, hor=.47); su = Suelo(f_noche); V = camino([(-1.95, 3.6), (-1.45, 2.35), (-.98, 1.30), (-.52, .42), (.06, -.42), (.60, -1.35), (.95, -2.3), (1.1, -3.6)], cota=su); su.camino(V, .37, .40); terreno(su, -3.6, 7, sem=15, c=('#17432A', '#3F7F3A'), fino=.07); t, l = carretera(V, .31, charcos=.95, sem=6)
    noche('#16305E', '#3F78CC', .50, .95, (-.35, -.62, -.62)); kp = min(range(len(V)), key=lambda i: abs(V[i].y - .62)); d = t[kp]; R0 = .70; Mp = T(V[kp].x, V[kp].y, V[kp].z + .50) @ rz(math.degrees(math.atan2(d.x, -d.y)) * .72); portal(Mp, R0)
    c0 = Mp.translation; n_ = (Mp.to_3x3() @ Vector((0, -1, 0))).normalized(); luz('AREA', c0 + n_ * .30 + Vector((0, 0, .35)), 8, '#8A7BFF', .9, mira=c0 + n_ * 2 - Vector((0, 0, .5))); luz('AREA', c0 + n_ * .25 - Vector((0, 0, .2)), 7, TUR, .7, mira=c0 + n_ * 1.6 - Vector((0, 0, .55))); luz('POINT', c0 + n_ * .12 + Vector((-.62, 0, .10)), 2.4, MAG, .10); luz('POINT', c0 + n_ * .12 + Vector((.60, 0, .05)), 5, TUR, .10)
    kb = min(range(len(V)), key=lambda i: abs(V[i].y - .13)); d = t[kb]; MBu = T(V[kb].x, V[kb].y, V[kb].z + .012) @ rz(rumbo(d.x, d.y)) @ S(1.16); bus(MBu, 12, 2.4); luz('AREA', MBu @ Vector((.7, 1.3, 1.0)), 15, '#FFD9A8', .6, mira=MBu @ Vector((0, .2, .2)))
    Mt = T(1.28, 2.25, su.h(1.28, 2.0) + .01) @ rz(-13) @ S(1.02); I.trae('R13_L_Terminal', Mt); [luz('POINT', Mt @ Vector((s * .52, -.46, .62)), 4.5, '#FF9A3C', .02) for s in (-1, 1)]; luz('AREA', Mt @ Vector((0, -.32, .72)), 3.2, '#FFA552', .6, mira=Mt @ Vector((0, -.30, 0))); luz('AREA', Mt @ Vector((0, -1.3, 1.1)), 6, '#FFB868', .9, mira=Mt @ Vector((0, -.2, .3)))
    farol_pie(.40, 1.75, su.h(.40, 1.75), 1.0, 4.5, 30); farol_pie(1.95, .55, su.h(1.95, .55), 1.0, 4.0, 10)
    for n, x, y, e, g in (('A', -1.92, .30, .95, 20), ('B', 2.75, 2.9, 1.0, 200), ('C', .25, 4.4, .95, 100), ('A', .62, 5.0, .9, 60), ('B', -2.9, 3.2, 1.05, 0)): palma(n, x, y, su.h(x, y), e, g)
    for x, y, e, g in ((-.98, -.62, .80, 30), (-1.45, -.10, .9, 100), (1.42, -.75, .80, 0), (1.75, -.15, .9, 60)): I.trae('R13_F2_Cafeto_Grande', T(x, y, su.h(x, y) - .02) @ rz(g) @ S(e * .55)) if os.path.exists(BLEND + '/R13_F2_Cafeto_Grande.blend') else None
    tuerca(T(.40, -.70, su.h(.22, -.70) + .034) @ rz(14) @ R('X', 10), .062, .046); luz('SPOT', (.05, -1.6, .95), 3.6, '#FFD090', .05, mira=(.40, -.70, .05), cono=16); luz('POINT', (.30, -.82, .20), .55, '#FFD9A0', .02)
    siembra(su, 'pasto', 5200, (-3.2, 3.2, -2.9, 4.6), (.07, .15), 4, None, .37); siembra(su, 'flores', 46, (-2.6, 2.6, -2.1, 2.5), (.09, .18), 8, None, .5, .1); arboleda(su, 1000, (-8, 8, 4.2, 10), (.35, .72), 6, None, .6); bosque_lejos(su, 6500, 10.5, 50)
    for i in range(10, len(V) - 12, 13): q = V[i] + l[i] * .43; mojon(q.x, q.y, su.h(q.x, q.y) - .02, math.degrees(math.atan2(t[i].y, t[i].x)), .8) if V[i].y < .3 else None
    rnd = random.Random(5); [malla(I.esfera(rnd.uniform(.003, .0085), 8), m_luz('polvo' + c, c, 7), T(*(c0 + n_ * rnd.uniform(.05, 1.5) + Vector((rnd.gauss(0, .55), rnd.gauss(0, .2), rnd.uniform(-.42, .75))))), ang=180) for c in (TUR, MAG, '#FFFFFF') for _ in range(34)]
    c, z = dibuja('Futuro', rebotes=7); ce = cielo(.47, 222, luna=(.655, .845, .036), estrellas=150, cubre=-.04); rgb, so = compon(c, z, ce, (6.0, 22, .82, '#2F64B8'), [(.0, .45, .46, '#6A9ADE', 5.0, 8.5, 5, 3.0), (.9, 1.0, .52, '#6A9ADE', 9, 15, 9, 3.2)]); rgb, so = remolino_2d(rgb, so, z); u0, v0 = px(tuple(c0)); rgb = halo(rgb, (u0, v0), .34, '#8A5CFF', .22, .3); rgb = halo(rgb, (u0, v0), .60, '#3C8CFF', .05, .2)
    for s in (-1, 1): q = MBu @ Vector((s * .1185, .54, .18)); rgb = haz(rgb, tuple(q), tuple(MBu @ Vector((s * .40, 2.2, -.03))), .010, .085, '#FFE2A4', .34, 1.1, 3 + s); rgb = halo(rgb, tuple(q), .026, '#FFE6B0', .75, .35)
    rgb = halo(rgb, tuple(Mt @ Vector((0, -.5, .5))), .16, '#FFA040', .15); acaba('Futuro', rgb, so, 1.0, 1.0, sat=1.12, con=1.09, vi=.14)

# ------------------------------------------------------------------ Postal_Vuelta · el nocturno al amanecer frente al pueblo que volvio al mapa
ALBA = dict(bajo='#FFE0A0', medio='#FFB08A', alto='#9FA4DC', cenit='#3F62B4', nub=('#7A78B8', '#F2A0A0', '#FFEBC4'), orla='#FFF0C8')
def gallo(M):
    """el gallo de Eusebio, cantando a las cinco en punto"""
    bl = im('gallo cuerpo', '#C8501C', 0, .55, .2, ao=.6); cl = im('gallo cuello', '#F2A62C', 0, .5, .2, ao=.5); co = im('gallo cola', '#0F5A50', 0, .3, .6, ao=.4); ro = im('gallo cresta', '#E02418', 0, .4, .4); am = im('gallo pico', '#FFC43A', 0, .4, .4); ne = im('gallo ojo', '#101010', 0, .2, .8)
    malla(I.esfera(.045, 24, (1.25, .82, .95)), bl, M @ T(0, 0, .085) @ R('Y', -22), ang=180); tubo(suave([(.030, 0, .100), (.052, 0, .135), (.060, 0, .172), (.066, 0, .190)], 5), .026, cl, M, 16, escala=[1.25 - .65 * i / 15 for i in range(16)]); malla(I.esfera(.0195, 20), cl, M @ T(.068, 0, .196), ang=180)
    for a, s in ((.082, 20), (.086, -14)): malla(bm_torno([(0, 0), (.0075, 0), (0, .026)][::-1], 10), am, M @ T(a, 0, .203 if s > 0 else .196) @ R('Y', 90 - s), ang=60)
    for i in range(4): malla(I.esfera(.0085, 12, (1, .45, 1.3)), ro, M @ T(.052 + .010 * i, 0, .216 + .004 * math.sin(i * 1.1)), ang=180)
    malla(I.esfera(.008, 12, (.8, .5, 1.5)), ro, M @ T(.082, 0, .182), ang=180); [malla(I.esfera(.0032, 10), ne, M @ T(.075, s * .0165, .201), ang=180) for s in (-1, 1)]
    for i in range(7): a = (i - 3) * .0065; k = i / 6; tubo(suave([(-.040, a, .100), (-.070, a * 1.6, .150 + .03 * k), (-.104 - .012 * k, a * 2.2, .160 + .018 * k), (-.128 - .010 * k, a * 2.6, .128 + .02 * k), (-.130, a * 2.8, .100 + .03 * k)], 5), .0078, (co, bl)[i % 3 == 1], M, 8, escala=[.5 + 1.0 * math.sin(math.pi * min(1, j / 20 * .9 + .1)) for j in range(21)])
    for s in (-1, 1): malla(I.esfera(.030, 18, (1.2, .30, .75)), im('gallo ala', '#8A2E12', 0, .5, .2, ao=.5), M @ T(-.004, s * .034, .090) @ R('Y', -16), ang=180); tubo([(.004, s * .016, .055), (.006, s * .017, 0)], .0042, am, M, 8); [tubo([(.006, s * .017, .003), (.006 + .020 * math.cos(b), s * .017 + .020 * math.sin(b), .002)], .0030, am, M, 6) for b in (-.6, 0, .6, math.pi)]
def guacal(M, a=.168, f=.130, h=.168):
    """cajon de tablas de los del mercado, puesto boca abajo"""
    r = random.Random(12); co = ('#B97E48', '#A86E3C', '#C68C54', '#9C6436'); md = lambda: im('guacal' + (c := r.choice(co)), c, 0, .75, .1, ao=.75); ti = im('clavo', '#4A4650', .6, .4, .3); caja(a - .02, f - .02, h - .02, 0, im('guacal hondo', '#4A2A18', 0, .8, 0), M @ T(0, 0, h / 2 - .004))
    for k in range(4): z = h * (k + .5) / 4; [caja(a, .009, h / 4 - .007, .0022, md(), M @ T(0, s * f / 2, z) @ R('Y', r.uniform(-.8, .8))) for s in (-1, 1)]; [caja(.009, f, h / 4 - .007, .0022, md(), M @ T(s * a / 2, 0, z) @ R('X', r.uniform(-.8, .8))) for s in (-1, 1)]
    for k in range(4): caja(a + .010, f / 4 - .004, .009, .0022, md(), M @ T(0, f * ((k + .5) / 4 - .5), h + .002) @ rz(r.uniform(-.7, .7)))
    for s in (-1, 1):
        for q in (-1, 1): caja(.020, .007, h - .004, .002, md(), M @ T(s * (a / 2 - .012), q * (f / 2 + .007), h / 2)); [malla(I.esfera(.0024, 8, (1, .5, 1)), ti, M @ T(s * (a / 2 - .012), q * (f / 2 + .0108), h * (k + .5) / 4), ang=180) for k in range(4)]
def maleta(M, c='#8A4A24', an=.10, al=.072, pr=.034): q = im('maleta' + c, c, 0, .45, .35, ao=.6); caja(an, pr, al, .008, q, M @ T(0, 0, al / 2)); [caja(.008, pr + .003, al + .002, .002, im('correa', '#E0B878', 0, .5, .2), M @ T(s * an * .28, 0, al / 2)) for s in (-1, 1)]; tubo([(-.018, 0, al), (-.014, 0, al + .016), (.014, 0, al + .016), (.018, 0, al)], .0032, im('asa', '#2A1A12', 0, .5, .2), M, 8)
def acordeon(M):
    ro = im('acordeon', '#C01E2A', 0, .25, .8, ao=.5); bl = im('teclas', '#F6F0E2', 0, .3, .6); fu = im('fuelle', '#2A2A34', 0, .6, .1, ao=.8); [caja(.030, .042, .082, .006, ro, M @ T(s * .042, 0, 0)) for s in (-1, 1)]; [caja(.007, .038 - .004 * (i % 2), .074 - .005 * (i % 2), .001, fu, M @ T(-.024 + .0069 * i, 0, 0)) for i in range(8)]; [caja(.010, .006, .0075, .001, bl, M @ T(.050, -.022, -.030 + .0105 * i)) for i in range(7)]
def velo(M, h=.30):
    """velo y ramo de Marlen"""
    m = bpy.data.materials.get('tul')
    if not m: m = bpy.data.materials.new('tul'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (1, .97, .94, 1); q.inputs['Alpha'].default_value = .62; q.inputs['Roughness'].default_value = .8; q.inputs['Emission Color'].default_value = (1, .86, .74, 1); q.inputs['Emission Strength'].default_value = .10
    bm = bmesh.new(); V = []
    for j in range(15):
        u = j / 14; z = h * 1.02 - h * .93 * u ** 1.15; r = .058 + .060 * u ** .8 if j else .020; V.append([bm.verts.new(((r + .006 * u * math.sin(i * 1.7)) * math.cos(a), (r * .95 + .006 * u * math.sin(i * 1.7)) * math.sin(a) + .016 * u, z)) for i in range(25) for a in [math.radians(12 + 156 * i / 24)]])
    for a, b in zip(V, V[1:]): [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for i in range(24)]
    malla(bm, m, M, ang=180, nombre='velo'); rnd = random.Random(4); [malla(I.esfera(rnd.uniform(.007, .011), 10), im('azahar' + c, c, 0, .6, .1, c, .1), M @ T(*q), ang=180) for c, q in [(('#FFF6EA', '#FFC0D8')[i % 2], (.052 * math.cos(a), .052 * math.sin(a) * .95, h * .965)) for i, a in enumerate([math.radians(-160 + 320 * k / 14) for k in range(15)])]]
def ramo(M): rnd = random.Random(8); [malla(I.esfera(rnd.uniform(.010, .015), 10), im('flor' + c, c, 0, .6, .1, c, .08), M @ T(rnd.gauss(0, .014), rnd.gauss(0, .010), rnd.gauss(0, .012)), ang=180) for c in ('#FFFFFF', '#FF8AB4', '#FFD45A') for _ in range(5)]; tubo([(0, 0, -.045), (0, 0, 0)], .007, im('tallo', '#2E6A34', 0, .6, 0), M, 8)
def f_pueblo(x, y, s=91): x, y = np.asarray(x, float), np.asarray(y, float); z = .02 * fr(x * 1.4, y * 1.4, 2) - .09 * S_(5.4, 4.8, y) + 1.2 * S_(5.6, 10, y); return z + lejanias(x, y, s, .55) * S_(8, 14, y)
@lam
def Vuelta():
    cam((.02, -3.20, .92), fov=44, hor=.565); su = Suelo(f_pueblo); terreno(su, -3.8, 5.5, sem=21, c=('#3C5A36', '#9AA84E'), fino=.09, base=3.0); us, vs = .335, .790; xs = (us - .5) * L.ASP / CAM['k']
    L.empedrado(-3.6, 3.6, -3.3, 3.4, math.radians(12), sem=5, c=('#5A4A48', '#A08C7C'), nivel=-.0030, amp=.014, fuera=None); caja(16, 10, .02, 0, im('plaza lejos', '#7A6A60', 0, .7, .1), T(0, 7.2, -.02))
    cielo_luz('#FFD0AC', '#8AA0E0', .82); sol(2.7, '#FFC27C', .05, (-xs - .20, -1, -.30)); luz('SUN', (0, 0, 0), .62, '#FFE0CC', .5, mira=(.2, .9, -.6)); luz('AREA', (-.2, -3.1, 2.0), 20, '#FFE6D0', 1.4, mira=(.1, -.4, .2))
    iglesia(T(.48, 3.35, 0) @ rz(-5) @ S(.98), 3)
    MF = T(-2.02, 1.15, 0) @ rz(58); p = Pieza('Fila'); fachada(p, -1.75, 1.14, 1.02, 'M_P_MuroCielo', 'M_P_Rojo', 5); fachada(p, -.59, 1.10, 1.12, 'M_P_MuroMostaza', 'M_P_Azul', 6); fachada(p, .53, 1.08, 1.0, 'M_P_MuroRosa', 'M_P_Verde', 7); fachada(p, 1.63, 1.10, 1.10, 'M_P_MuroMenta', 'M_P_Ocre', 8); p.pon(bm_caja(4.7, .34, .05, .012, 1, 10), 'M_Piedra', T(.45, -.12, .012), uv=1.2); listo(p).matrix_world = MF
    MD = T(2.45, 1.55, 0) @ rz(-60); p = Pieza('Fila2'); fachada(p, -1.75, 1.10, 1.10, 'M_P_MuroMenta', 'M_P_Rojo', 12); fachada(p, -.63, 1.08, 1.0, 'M_P_MuroCal', 'M_P_Azul', 9); fachada(p, .47, 1.12, 1.14, 'M_P_MuroMostaza', 'M_P_Verde', 10); fachada(p, 1.61, 1.10, 1.04, 'M_P_MuroRosa', 'M_P_Ocre', 13); p.pon(bm_caja(4.7, .34, .05, .012, 1, 10), 'M_Piedra', T(.45, -.12, .012), uv=1.2); listo(p).matrix_world = MD
    # la luz azul de la mama de Jairo
    qa = MD @ Vector((-.98, -.20, .50)); malla(bm_torno([(0, 0), (.034, .010), (.030, .085), (0, .10)][::-1], 8), m_luz('azul', '#3C9CFF', 5), T(*(qa - Vector((0, 0, .05)))), ang=30); caja(.060, .060, .014, .003, im('tapa farol', '#1A1C24', .6, .4, .3), T(*(qa + Vector((0, 0, .058))))); luz('POINT', qa - Vector((0, .06, 0)), 2.0, '#3C9CFF', .04)
    MBu = T(-1.02, .10, .022) @ rz(rumbo(.80, -.60)) @ S(1.10); pieza('Bus_Abandonado', MBu); emite('M_VidrioSucio', '#FFC878', .80); lu = im('faro viejo', '#FFE9B0', 0, .3, 0, '#FFDF9A', 9, 0); [malla(I.esfera(.030, 16), lu, MBu @ T(s * .1185, .535, .180), ang=180) for s in (-1, 1)]
    Mr = MBu @ T(.2275, -.052, .300); pi_, ru, so_ = im('piel ruben', '#A8683E', 0, .55, .1, ao=.4), im('ruana ruben', '#8C3A2C', 0, .8, 0, ao=.4), im('pelo ruben', '#2A1A14', 0, .6, .1); malla(I.esfera(.036, 20, (.22, 1, .92)), ru, Mr @ T(0, 0, .026), ang=180); malla(I.esfera(.020, 20, (.36, .92, 1.08)), pi_, Mr @ T(.002, 0, .074), ang=180); malla(I.esfera(.021, 20, (.36, 1, .62)), so_, Mr @ T(.001, 0, .090), ang=180); malla(I.esfera(.007, 12, (.5, 1.5, .5)), so_, Mr @ T(.008, .001, .066), ang=180)      # Ruben, en la ventana: no se baja
    G = lambda n, x, y, dx, dy, to=None, br=None, k=1.0, z=.024: gente(n, T(x, y, z) @ rz(mira_a(dx, dy)) @ S(k), to, br); Mp_ = lambda x, y, dx, dy, z=.024: T(x, y, z) @ rz(mira_a(dx, dy))
    q = MBu @ Vector((.272, .27, .055)); v = (MBu.to_3x3() @ Vector((1, .10, 0))).normalized(); G('Campesino', q.x, q.y, v.x, v.y, None, ('Y', 112), z=q.z)                                      # Casimiro, en el estribo
    G('Abuela', .30, .55, .35, 1, (.28, 1, 1.1)); G('Abuela', .50, .52, .10, 1, (.28, 1, 1.1))                                             # Transito y Visitacion
    G('Senora', .34, -.98, .25, -1, (.5, 0, 1.32)); M = Mp_(.34, -.98, .25, -1); velo(M @ T(0, .012, 0), .335); ramo(M @ T(0, -.085, .150))                              # Marlen, de novia
    G('Senora', .62, -.80, -.35, -1, (.88, 1, 1)); M = Mp_(.62, -.80, -.35, -1); caja(.150, .100, .050, .006, im('caja vestido', '#F4E3C8', 0, .6, .1, ao=.6), M @ T(0, -.100, .150)); caja(.154, .014, .052, .003, im('cinta', '#E0447A', 0, .4, .4), M @ T(0, -.100, .150))   # Rosalba y la caja
    G('Musico', -.20, -.92, -.10, -1, (.60, 1, 1.05)); acordeon(Mp_(-.20, -.92, -.10, -1) @ T(0, -.108, .140))                                   # Crispulo
    G('Enfermera', 1.00, .02, .20, -.9, (.95, 1, 1)); maleta(Mp_(1.00, .02, .20, -.9) @ T(-.105, 0, .030), '#5A2A1C')                                  # Benilda, partera
    G('Nino', 1.00, 1.30, .50, .80, (.14, 1, 1), ('Y', 118)); G('Campesino', 1.44, .44, .35, -.9, (.62, .7, 1.1)); Mo = Mp_(1.44, .44, .35, -.9); tubo([(-.13, 0, 0), (.13, 0, 0)], .016, im('mapa', '#F4E6C4', 0, .7, .1), Mo @ T(.09, -.02, .17) @ R('Y', 24), 16); maleta(Mo @ T(-.11, 0, .03), '#4A3A6A')                                  # Jairo corre a la luz azul; el profesor
    G('Campesino', .10, -.28, .45, -.75, (.30, .9, .85)); tubo([(-.10, 0, 0), (.10, 0, 0)], .042, im('tula', '#4E5E34', 0, .7, .1, ao=.5), Mp_(.10, -.28, .45, -.75) @ T(0, .085, .200) @ R('Y', 28), 18)                  # Arcadio, con su tula
    G('Campesino', .98, -.52, .30, -1, (.13, .9, 1.05), ('Y', 118))                                                          # Eusebio, oyendo a su gallo
    G('Campesino', .02, 1.50, .25, 1, (.56, 1, .9)); saca_c = Mp_(.02, 1.50, .25, 1); caja(.11, .05, .085, .014, im('saca cartero', '#8A5A2C', 0, .6, .2, ao=.6), saca_c @ T(.085, .01, .115))                                                                  # Plutarco, tocando puertas
    # el palo de guayabas y el gallo
    ar = pieza('Arbol_Seco_A', T(1.98, -.05, 0) @ rz(200) @ S(1.25)); florece(ar, 170, 45, (.09, .16), .50); guacal(T(1.02, -1.02, .010) @ rz(17)); gallo(T(1.02, -1.02, .178) @ rz(205) @ S(.98))
    ar = pieza('Arbol_Seco_C', T(-1.75, -.62, 0) @ rz(60) @ S(1.25)); florece(ar, 150, 46, (.09, .16), .50); ar = pieza('Arbol_Seco_B', T(-.62, 2.55, 0) @ rz(30) @ S(1.30)); florece(ar, 160, 47, (.09, .17), .45)
    pa = [(-1.35, 1.75, 1.16), (1.95, 1.55, 1.16)]; e = [(a + Vector((0, 0, 0))) for a in map(Vector, pa)]
    for a, b, k, n in ((Vector((-1.42, 1.35, 1.12)), Vector((.18, 3.05, 1.62)), .16, 14), (Vector((.80, 3.02, 1.62)), Vector((2.05, 1.55, 1.12)), .14, 12)):
        for i in range(n):
            t_ = (i + .5) / n; q = a.lerp(b, t_) - Vector((0, 0, k * 4 * t_ * (1 - t_))); bm = bmesh.new(); bm.faces.new([bm.verts.new(v_) for v_ in ((-.044, 0, 0), (.044, 0, 0), (.004, -.012, -.095))]); c = ('#F01E82', '#FFC81E', '#10BEBE', '#FF6A14', '#FFF8EA')[i % 5]; malla(bm, im('banderin' + c, c, 0, .7, 0, c, .16), T(*q) @ rz(math.degrees(math.atan2(b.y - a.y, b.x - a.x))), ang=180)
        tubo([a.lerp(b, i / 20) - Vector((0, 0, k * 4 * (i / 20) * (1 - i / 20))) for i in range(21)], .0028, im('cable', '#3A2A2A', 0, .6, 0), None, 4)
    siembra(su, 'mata', 60, (-3.4, 3.4, 3.6, 6), (.2, .4), 5, None, .5); arboleda(su, 1300, (-9, 9, 5.2, 11), (.40, .80), 6, None, .6); bosque_lejos(su, 6500, 10.5, 50)
    for s_ in (-1, 1): palma('AB'[s_ > 0], s_ * 1.55 + .5, 5.6, su.h(s_ * 1.55 + .5, 5.6), 1.15, 40 * s_)
    c, z = dibuja('Vuelta', rebotes=7); ce = cielo(.565, 418, ALBA, estrellas=0, cubre=-.03, orla=1.5); h, w = z.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((x / w - us) * w / h, 1 - y / h - vs); di = sm(.0385, .0345, r)[..., None]; ce = ce * (1 - di) + hl('#FFEFB4') * 1.7 * di
    rgb, so = compon(c, z, ce, (6.4, 20, .78, '#FFCFA4'), [(.0, .6, .34, '#FFE0B4', 4.6, 8, 5, 3.0), (1.6, 1.2, .56, '#FFE2B8', 8.5, 14, 9, 3.2)])
    for a, k_ in ((-112, .09), (-96, .12), (-80, .10), (-64, .12), (-48, .08)): b = math.radians(a); rgb = haz(rgb, (us, vs), (us + .62 * math.cos(b), vs + .62 * math.sin(b)), .010, .085, '#FFDFA6', k_, 1.0, 30 - a)
    rgb = halo(rgb, (us, vs), .13, '#FFD490', .50, .32); rgb = halo(rgb, tuple(qa), .026, '#4AA8FF', .40, .25); acaba('Vuelta', rgb, so, .8, 1.15, sat=1.12, con=1.10, vi=.10)

def hace_f(n):
    global FUT
    t = time.time(); limpiar(); CAM.clear(); Q2.MA.clear(); FUT = False; Q2.OSCURO = False; F2.DET = 1; v = n.startswith('Futuro_'); L.W, L.H = (1290, 2796) if v else (1440, 1052); L.ASP = L.W / L.H; L.ESC = (430 if v else int(os.environ.get('R13_ANCHO', 640))) / L.W if P.PRUEBA else 1.0; L.PRUEBA = P.PRUEBA; P.MU = 40 if P.PRUEBA else 112; ESF[n]()
    if P.GUARDA: guardar_blend('R13_P_' + n)
    print('R13 hecha', n, f'{time.time() - t:.0f} s', flush=True)
if __name__ == '__main__':
    import traceback
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; P.PRUEBA, P.REVELA, P.GUARDA = 'prueba' in a, 'revela' in a, 'guarda' in a
    for n in [q for q in ESF if q in a] or list(ESF):
        try: hace_f(n)
        except Exception: traceback.print_exc(); print('R13 MAL', n, flush=True)
