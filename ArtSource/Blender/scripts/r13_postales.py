# -*- coding: utf-8 -*-
"""Postales de las diez rutas extra (1440x1052) y lamina final (1290x2796), pintadas con Cycles.
Uso: Blender -b -P r13_postales.py -- [prueba] [revela] [guarda] [X01 X02 ... X10 Final]
  prueba  a 480 px de ancho y pocas muestras, en la carpeta temporal (no toca las buenas)
  revela  no vuelve a dibujar: usa la ultima pasada guardada y solo repite niebla, vapor, lluvia y color
  guarda  ademas deja la escena en ArtSource/Blender/R13_P_<nombre>.blend
  hoja    no dibuja nada: monta ArtSource/Renders/muestra_postales.jpg con las once que haya
Sin nombres hace las once."""
import sys, os
os.environ['R13_TMP'] = os.environ.get('R13_TMP_POSTALES', '/private/tmp/claude-501/s/296821397236/scratchpad/postales')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_materiales import MATERIALES
import r13_laminas as L, r13_iconos as I, r13_fase2 as F2, r13_deco as D, r13_carretera as C
from r13_iconos import im, caja, tubo, malla, une, borron, suave, placa, circulo, redondea
from r13_texturas import sm, mez
from r13_laminas import luz, cielo_luz, hl, hexa
import time
TMP = L.TMP; PRUEBA = REVELA = GUARDA = False; MU = 112
rz = lambda g: R('Z', g)

# colores propios de las postales: solo viven en memoria, el juego no los usa
def _copia(n, base, **k): MATERIALES[n] = dict(MATERIALES[base], **k)
_copia('M_P_Rojo', 'M_AzulColonial', color='#B5301C', brillo=.5); _copia('M_P_Verde', 'M_AzulColonial', color='#1E7A52', brillo=.5); _copia('M_P_Azul', 'M_AzulColonial', color='#1F5FA8', brillo=.5); _copia('M_P_Ocre', 'M_AzulColonial', color='#D98A1E', brillo=.45)
for n, c in (('Rosa', '#E9A08C'), ('Menta', '#A9D6BE'), ('Mostaza', '#F0C068'), ('Cielo', '#A7CBE6'), ('Cal', '#F3EBDD')): _copia('M_P_Muro' + n, 'M_Pared', color=c)
_copia('M_P_TablaClara', 'M_Madera', color='#FFE9C4')

# ------------------------------------------------------------------ ruido y terreno (numpy)
_RT = np.random.default_rng(77).random((256, 256)) * 2 - 1
def rv(x, y, s=0):
    """ruido de valor suave -1..1"""
    x = np.asarray(x, float) + s * 13.7; y = np.asarray(y, float) + s * 7.3; j, i = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - j, y - i; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); q = lambda a, b: _RT[(i + a) % 256, (j + b) % 256]
    return (q(0, 0) * (1 - fx) + q(0, 1) * fx) * (1 - fy) + (q(1, 0) * (1 - fx) + q(1, 1) * fx) * fy
def fr(x, y, s=0, o=4):
    r = 0; g = 1
    for k in range(o): r = r + g * rv(np.asarray(x) * 2 ** k, np.asarray(y) * 2 ** k, s + k * 3); g *= .5
    return r / 1.9
S_ = lambda a, b, x: sm(a, b, np.asarray(x, float))
class Suelo:
    """altura del terreno con las carreteras asentadas: f(x, y) y caminos [(puntos, medio ancho, falda)]"""
    def __init__(s, f): s.f = f; s.c = []
    def camino(s, P, w=.36, falda=.5): s.c.append((np.array([tuple(p) for p in P]), w, falda))
    def dist(s, x, y):
        x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); r = np.full(x.shape, 99.)
        for P, w, fa in s.c: r = np.minimum(r, np.sqrt(((x[..., None] - P[:, 0]) ** 2 + (y[..., None] - P[:, 1]) ** 2).min(-1)))
        return r
    def z(s, x, y):
        x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); z = np.broadcast_to(s.f(x, y), x.shape).astype(float).copy()
        for P, w, fa in s.c: d = (x[..., None] - P[:, 0]) ** 2 + (y[..., None] - P[:, 1]) ** 2; k = d.argmin(-1); q = S_(w + fa, w, np.sqrt(d.min(-1))); z = z * (1 - q) + (P[k, 2] - .022) * q
        return z
    def h(s, x, y): return float(s.z(x, y)[0])
def suelo_malla(su, xs, ys, mat, nombre='suelo'):
    X, Y = np.meshgrid(xs, ys); Z = np.vstack([su.z(X[i], Y[i])[None] for i in range(len(ys))]); n, m = X.shape; V = np.dstack([X, Y, Z]).reshape(-1, 3); q = np.arange(n * m).reshape(n, m); Fa = np.dstack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]]).reshape(-1, 4)
    me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], Fa.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat); return une(bpy.data.objects.new(nombre, me))
def eje(*tr):
    """tramos (desde, hasta, paso) -> coordenadas sin repetir"""
    r = []
    for a, b, p in tr: r += list(np.arange(a, b - 1e-6, p))
    return np.array(r + [tr[-1][1]])
def hijo(nombre):
    """unidad que se siembra por miles (cabe en 1x1, apoyada en z = 0)"""
    if nombre == 'pasto' or nombre == 'pastoseco':
        rnd = random.Random(3); bm = bmesh.new()
        for i in range(46):
            a = rnd.uniform(0, 6.283); r = .42 * math.sqrt(rnd.random()); b = Vector((r * math.cos(a), r * math.sin(a), -.04)); g = rnd.uniform(0, 6.283); d = Vector((math.cos(g), math.sin(g), 0)); l = Vector((-d.y, d.x, 0)) * rnd.uniform(.016, .028); H = rnd.uniform(.35, .85); ca = rnd.uniform(.10, .45); ant = None
            for t in (0, .4, .75, 1): c = b + d * ca * t * t + Vector((0, 0, H * t)); w = 1 - t * .95; q = (bm.verts.new(c - l * w), bm.verts.new(c + l * w)); ant and bm.faces.new((ant[0], ant[1], q[1], q[0])); ant = q
        return malla(bm, L.m_bosque(nombre, *(('#1B4A22', '#7DB84A') if nombre == 'pasto' else ('#4A4A22', '#B9A858')), .6), None, ang=180, nombre=nombre)
    if nombre == 'nube': return L.copa(5, L.m_bosque('nube', '#5E6EC4', '#DDE4FF', .95), 6, 4, .13)
    if nombre == 'mata': p = Pieza('mata'); D.mata(p, (0, 0, 0), .52, 13, 4, .5); return listo(p)
    if nombre == 'flores': p = Pieza('flores'); D.bugambilia(p, (0, 0, .18), .42, 26, 5, 30); return listo(p)
    if nombre == 'cafeto': p = Pieza('cafeto'); D.arbusto(p, (0, 0, 0), .48, .95, 7, 54, 8); return listo(p)
    if nombre == 'piedra': return malla(bm_roca(.5, 12, .7, 3), L.m_piedra('piedra suelta', '#2A3038', '#6F7683', .4), None, ang=50, nombre='piedra')
    if nombre[:-1] in ('copa', 'suave'): k = int(nombre[-1]); return L.copa((4, 14, 24, 31)[k], L.m_bosque('copa %d' % k, *(('#0E3A2B', '#3C8A4A'), ('#154A2E', '#62A64A'), ('#1B5A2E', '#79B84E'), ('#12402F', '#4C9658'))[k]), *((4, 3, .22) if nombre[0] == 'c' else (7, 4, .11)))   # «suave»: copas redondas para los contraluces
def siembra(su, que, n, zona, tam, sem=1, filtro=None, margen=.40, hunde=.04, poder=1.0):
    """reparte n unidades en la zona (x0, x1, y0, y1) lejos de las carreteras; filtro(x, y, z) -> verdadero donde si"""
    r = np.random.default_rng(sem); x = r.uniform(zona[0], zona[1], n); y = zona[2] + (zona[3] - zona[2]) * r.random(n) ** poder; ok = su.dist(x, y) > margen if su.c else np.ones(n, bool); x, y = x[ok], y[ok]; z = np.concatenate([su.z(x[i:i + 4000], y[i:i + 4000]) for i in range(0, len(x), 4000)]) if len(x) else x
    if filtro is not None: ok = np.broadcast_to(filtro(x, y, z), x.shape); x, y, z = x[ok], y[ok], z[ok]
    t = r.uniform(tam[0], tam[1], len(x)); g = r.uniform(0, 6.283, len(x))
    if len(x): L.siembra(f'{que}_{sem}', [((a, b, c - hunde * d), d, e) for a, b, c, d, e in zip(x, y, z, t, g)], hijo(que))
def arboleda(su, n, zona, tam, sem=1, filtro=None, margen=.55, poder=1.0, que='copa'):
    for k in range(4): siembra(su, '%s%d' % (que, k), n // 4, zona, tam, sem * 10 + k, filtro, margen, .10, poder)
def surcos(su, cx, cy, radios, a0, a1, kx=1, ky=1, tam=.13, paso=.085, filtro=None, sem=1, que='copa2'):
    """cafetal en surcos por curvas de nivel alrededor de (cx, cy)"""
    rnd = random.Random(sem); X, Y = [], []
    for r in radios:
        n = int(math.radians(a1 - a0) * r / paso)
        for i in range(n): a = math.radians(a0 + (a1 - a0) * i / n); X.append(cx + kx * r * math.cos(a) + rnd.uniform(-.012, .012)); Y.append(cy + ky * r * math.sin(a) + rnd.uniform(-.012, .012))
    x, y = np.array(X), np.array(Y); ok = su.dist(x, y) > .5; x, y = x[ok], y[ok]; z = su.z(x, y)
    if filtro is not None: ok = filtro(x, y, z); x, y, z = x[ok], y[ok], z[ok]
    L.siembra('surcos%d' % sem, [((a, b, c - .012), rnd.uniform(.85, 1.15) * tam, rnd.random() * 6.28) for a, b, c in zip(x, y, z)], hijo(que))

# ------------------------------------------------------------------ piezas sueltas
def listo(p, ang=40):
    """malla final; el color por vertice es el sombreado puesto a mano (la oclusion la calcula Cycles)"""
    o = p.objeto(ang); me = o.data; n = len(me.loops); a, b = np.ones(n, np.float32), np.ones(n, np.float32)
    if 'aoM' in me.attributes: me.attributes['aoM'].data.foreach_get('value', a)
    if 'alfaV' in me.attributes: me.attributes['alfaV'].data.foreach_get('value', b)
    ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0; a = .45 + .55 * np.clip(a, 0, 1); ca.data.foreach_set('color_srgb', np.stack([a, a, a, b], 1).ravel().astype(np.float32)); me.update(); return o
def trae_uno(blend, nombre, M):
    with bpy.data.libraries.load(f'{BLEND}/{blend}.blend') as (a, b): b.objects = [n for n in a.objects if n == nombre]
    o = une(b.objects[0]); o.matrix_world = M; return o
def camino(pts, n=10, cota=None):
    """puntos de control -> eje de la via cada .05; si cota es un Suelo, la altura sale del terreno ya suavizada"""
    P = suave([Vector(p if len(p) == 3 else (*p, 0)) for p in pts], n); s = [0]
    for a, b in zip(P, P[1:]): s.append(s[-1] + (b - a).length)
    m = int(s[-1] / .05); Q = []; k = 0
    for i in range(m + 1):
        t = s[-1] * i / m
        while k < len(s) - 2 and s[k + 1] < t: k += 1
        Q.append(P[k].lerp(P[k + 1], (t - s[k]) / max(1e-6, s[k + 1] - s[k])))
    if cota is not None:
        z = np.array([float(np.asarray(cota.f(np.array([q.x]), np.array([q.y])))[0]) for q in Q]); w = 15; e = np.pad(z, w, 'edge'); z = np.convolve(e, np.ones(2 * w + 1) / (2 * w + 1), 'valid')
        for q, v in zip(Q, z): q.z = v
    return Q
def m_asfalto(nombre='asfalto', seco=.50, mojado=.07, charcos=.5, color='#FFFFFF'):
    m = im(nombre, color, 0, .5, 0, tex='Asfalto_C.png', ao=.5); nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Emission Strength'].default_value = 0; c = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 4; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .62 - .24 * charcos; r.inputs[2].default_value = .72 - .24 * charcos; r.inputs[3].default_value = seco; r.inputs[4].default_value = mojado; nt.links.new(c.outputs['Object'], n.inputs[0]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs['Roughness']); return m
def carretera(P, w=.31, guion=True, borde=True, vieja=0, charcos=.5, sem=1, mat=None):
    """asfalto combado, bordillo de piedras sueltas y linea de puntos, sobre el eje P"""
    rnd = random.Random(sem); n = len(P); t = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]; l = [Vector((-a.y, a.x, 0)).normalized() for a in t]; bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); A = []
    for i in range(n): k = w * (1 + vieja * .07 * float(rv(i * .31, 1, sem))); A.append([(bm.verts.new(P[i] + l[i] * k * c + Vector((0, 0, .010 * (1 - c * c) + vieja * .006 * float(rv(i * .4, c * 2, sem + 5))))), c * w * 1.5 + .5, i * .05 * 1.5) for c in (-1, -.7, -.35, 0, .35, .7, 1)])
    for a, b in zip(A, A[1:]):
        for j in range(6):
            q = (a[j + 1], a[j], b[j], b[j + 1]) if False else (a[j], a[j + 1], b[j + 1], b[j]); f = bm.faces.new([v[0] for v in q])
            for lo, v in zip(f.loops, q): lo[u].uv = (v[1], v[2])
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    malla(bm, mat or m_asfalto(charcos=charcos), None, ang=180, nombre='via'); p = Pieza('bordes'); hay = False
    if borde:
        for s in (-1, 1):
            i = 0.
            while i < n - 2:
                k = int(i); lg = rnd.uniform(.055, .10)
                if not (vieja and rnd.random() < .22): M = Matrix.Translation(P[k] + l[k] * s * (w + .022) + Vector((0, 0, .004))) @ Matrix.Rotation(math.atan2(t[k].y, t[k].x) + rnd.uniform(-.05, .05) * (1 + 2 * vieja), 4, 'Z') @ R('Y', -math.degrees(math.asin(max(-1, min(1, t[k].z))))); p.pon(bm_caja(lg * .94, .044 * rnd.uniform(.85, 1.15), .046 * rnd.uniform(.8, 1.2), .008, 1), 'M_Bordillo', M, uv=1.2, ao=rnd.uniform(.75, 1), desfase=(rnd.random(), rnd.random())); hay = True
                i += lg / .05
    if guion:
        i = 3
        while i < n - 5:
            if not (vieja and rnd.random() < .35):
                bm = bmesh.new(); V = [[bm.verts.new(P[k] + l[k] * c + Vector((0, 0, .0145))) for c in (-.0085, .0085)] for k in range(i, i + 4)]
                for a, b in zip(V, V[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
                bm.normal_update(); bm.faces[:][0].normal.z < 0 and bmesh.ops.reverse_faces(bm, faces=bm.faces); p.pon(bm, 'M_LineaVia', uv=1); hay = True
            i += 7
    if hay: listo(p)
    return t, l
def mojon(x, y, z, giro=0, k=1): M = T(x, y, z) @ rz(giro) @ S(k); caja(.045, .045, .20, .006, im('poste', '#E9E3D4', 0, .5, .2), M @ T(0, 0, .09)); caja(.047, .047, .045, .006, im('banda', '#B8331E', 0, .5, .2), M @ T(0, 0, .155))
def palma(n, x, y, z, e=1, g=0): I.trae('R13_F2_Palma_Cera_' + n, T(x, y, z - .04) @ rz(g) @ S(e))
def farol_pie(x, y, z, e=1, k=3.2, g=0, color='#FF9A3C'): I.trae('R13_F2_Farol', T(x, y, z) @ rz(g) @ S(e)); luz('POINT', (x, y - .055 * e, z + .80 * e), k, color, .03)
def ventana_apagada(o):
    v = im('vidrio noche', '#0B1A30', 0, .12, 1, '#1B3E78', .10)
    for i, m in enumerate(o.data.materials):
        if m and m.name == 'M_VentanaLuz': o.data.materials[i] = v
    return o
def chambrana(p, x0, x1, y, z, alto=.15, mat='M_P_Rojo', celda=.15):
    """baranda cafetera: pasamanos, cruces y rombos"""
    n = max(1, round((x1 - x0) / celda)); d = (x1 - x0) / n
    p.pon(bm_caja(x1 - x0, .026, .016, .003, 1), mat, T((x0 + x1) / 2, y, z + alto)); p.pon(bm_caja(x1 - x0, .016, .012), mat, T((x0 + x1) / 2, y, z + .018))
    for i in range(n + 1): p.pon(bm_caja(.013, .013, alto), mat, T(x0 + d * i, y, z + alto / 2))
    for i in range(n):
        a, b = x0 + d * i, x0 + d * (i + 1); m = (a + b) / 2; zm = z + .018 + (alto - .018) / 2
        for q in (((a, z + .02), (b, z + alto)), ((b, z + .02), (a, z + alto))): p.pon(bm_tubo([(q[0][0], y, q[0][1]), (q[1][0], y, q[1][1])], .0052, 4), mat)
        p.pon(bm_tubo([(m - d * .24, y - .003, zm), (m, y - .003, zm + alto * .26), (m + d * .24, y - .003, zm), (m, y - .003, zm - alto * .26)], .0048, 4, cerrado=True), mat)
def casa(M, ancho=1.7, pisos=2, mat='M_P_Rojo', sem=1, oscuras=(), chimenea=.42, k=4.0, muro='M_P_MuroCal', zocalo='M_ZocaloRojo', faroles=None, color='#FF9A3C', det=1, flores=True):
    """finca cafetera: corredor con chambranas, tejas de barro y faroles. oscuras = (piso, indice de ventana) sin luz. Devuelve puntos utiles ya en el mundo"""
    F2.DET = det; p, po = Pieza('Casa'), Pieza('CasaOscura'); hay = False; a = ancho / 2; y0, y1, yc = -.12, .46, -.42; hp = .50; zs = .06; H = zs + pisos * hp; rnd = random.Random(sem); pts = {'faroles': [], 'ventanas': []}
    p.pon(bm_caja(ancho + .26, 1.06, .10, .01, 1, 8), 'M_Ladrillo', T(0, 0, .012), uv=lambda co, n: (co.x * 2, (co.y if abs(n.z) > .5 else co.z) * 2)); p.pon(bm_anillo(contorno_redondo(ancho + .30, 1.10, .04, 3), [(-.006, -.10), (0, .05), (.006, .070), (.03, .070), (.036, .062)]), 'M_Bordillo', uv=1)
    p.pon(bm_caja(ancho, y1 - y0, H, 0, 1, 9), muro, T(0, (y0 + y1) / 2, H / 2), uv=1.2); p.pon(bm_caja(ancho + .014, y1 - y0 + .014, .13, .005, 1, 5), zocalo, T(0, (y0 + y1) / 2, zs + .064), uv=1.2)
    for f in range(pisos):
        z = zs + f * hp; xs = [-a * .74, -a * .40, a * .40, a * .74] if ancho > 1.5 else [-a * .62, a * .62]
        F2.puerta_doble(p, 0, y0 - .010, z + .004, .21, .385)
        for i, x in enumerate(xs):
            q = po if (f, i) in oscuras else p; hay |= q is po; F2.ventanal(q, x, y0 - .006, z + .135, .165, .235); pts['ventanas'].append(M @ Vector((x, y0, z + .25)))
            for s in (-1, 1): p.pon(bm_caja(.066, .012, .205, .003, 1), mat, T(x + s * .142, y0 - .020, z + .235) @ rz(s * 14)); [p.pon(bm_caja(.050, .016, .008), mat, T(x + s * .142, y0 - .023, z + .16 + .03 * j) @ rz(s * 14), ao=.6) for j in range(6)]
        col = [-a, -a / 3, a / 3, a]
        for x in col: F2.columna(p, x, yc, z, z + hp - .045, .020, .09, mat)
        p.pon(bm_caja(ancho + .10, .040, .040, .005, 1), 'M_MaderaOscura', T(0, yc, z + hp - .026), uv=2)
        if f: 
            p.pon(bm_caja(ancho + .12, .36, .030, .004, 1), 'M_Madera', T(0, -.285, z - .012), uv=2); [p.pon(bm_caja(.024, .39, .026), 'M_MaderaOscura', T(-a + ancho * i / 12, -.285, z - .038), uv=2) for i in range(13)]; chambrana(p, -a, a, yc, z, .155, mat)
        else: chambrana(p, -a, -a / 3, yc, z, .15, mat); chambrana(p, a / 3, a, yc, z, .15, mat)
        for s in ((-1, 1) if faroles is None else faroles): xf = s * a * .66; zl = F2.farol_colgante(p, xf, yc + .02, z + hp - .045, 1.35, .035); q = M @ Vector((xf, yc - .045, zl - .03)); pts['faroles'].append(q); luz('POINT', q, k, color, .025)
        luz('AREA', M @ Vector((0, -.27, z + hp - .06)), k * .7, color, .5 * M.to_scale().x, mira=M @ Vector((0, -.27, z)))
    ex, ys, yn, za, yr, zr, xr = a + .17, -.57, .60, H + .03, .015, H + .34, max(.08, a - .46)
    F2.tejado(p, (-ex, ys, za), (ex, ys, za), (-xr, yr, zr), (xr, yr, zr), sem=3); F2.tejado(p, (ex, ys, za), (ex, yn, za), (xr, yr, zr), (xr, yr + .001, zr), sem=5); F2.tejado(p, (-ex, yn, za), (-ex, ys, za), (-xr, yr + .001, zr), (-xr, yr, zr), sem=6); F2.tejado(p, (ex, yn, za), (-ex, yn, za), (xr, yr, zr), (-xr, yr, zr), sem=4)
    F2.cumbrera(p, (-xr, yr, zr + .006), (xr, yr, zr + .006), .036)
    for s in (-1, 1): F2.cumbrera(p, (s * ex, ys, za + .012), (s * xr, yr, zr + .010), .032); F2.cumbrera(p, (s * ex, yn, za + .012), (s * xr, yr, zr + .010), .032)
    p.pon(bm_caja(2 * ex - .02, .016, .024, .003, 1), 'M_MaderaOscura', T(0, ys + .012, za - .014), uv=2); [p.pon(bm_caja(.020, .17, .022), 'M_MaderaOscura', T(-ex + .04 + (2 * ex - .08) * i / 14, ys + .09, za - .012), uv=2) for i in range(15)]
    if chimenea is not None: p.pon(bm_caja(.13, .12, .30, .006, 1), muro, T(a * chimenea, .20, H + .34), uv=1.4); p.pon(bm_caja(.17, .16, .026, .006, 1), 'M_Teja', T(a * chimenea, .20, H + .495), uv=2); p.pon(bm_caja(.08, .07, .03), 'M_Hierro', T(a * chimenea, .20, H + .51), ao=.4); pts['humo'] = M @ Vector((a * chimenea, .20, H + .53))
    if flores:
        for i, x in enumerate((-a * .86, -a * .50, a * .50, a * .86)): D.maceta(p, x, -.50, rnd.uniform(.040, .055), sem + i, zs)
        for i in range(6): D.bugambilia(p, (a + .04 + rnd.uniform(-.03, .03), -.44 + rnd.uniform(-.04, .04), zs + .10 + i * H * .16), .09 + .02 * (i % 3), 12, sem * 7 + i, 12)
        if pisos > 1: [D.maceta(p, x, yc + .05, .034, sem + 9 + i, zs + hp + .004) for i, x in enumerate((-a * .55, a * .20, a * .60))]
    F2.banca(p, -a * .52, -.24, zs, 0, .30); listo(p).matrix_world = M
    if hay: ventana_apagada(listo(po)).matrix_world = M
    F2.DET = 1; return pts
def guirnalda(A, B, comba, n, color='#FF9E36', r=.016, e=3.2):
    """cable con bombillos entre dos puntos"""
    A, B = Vector(A), Vector(B); P = [A.lerp(B, i / 24) - Vector((0, 0, comba * 4 * (i / 24) * (1 - i / 24))) for i in range(25)]; tubo(P, .0035, im('cable', '#15161A', 0, .6, 0), None, 4); lu = im('bombillo' + color, color, 0, .4, 0, color, e, 0); so = im('socket', '#23211F', 0, .6, 0)
    for i in range(n): t = (i + .5) / n; q = A.lerp(B, t) - Vector((0, 0, comba * 4 * t * (1 - t))); malla(I.esfera(r, 12, (1, 1, 1.25)), lu, T(*q) @ T(0, 0, -.030), ang=180); caja(.012, .012, .018, .002, so, T(*q) @ T(0, 0, -.008))
def luciernagas(n, zona, sem=2, r=(.005, .010), color='#D9FF6A', e=14):
    rnd = random.Random(sem); lu = im('luciernaga', color, 0, .4, 0, color, e, 0)
    for _ in range(n): q = [rnd.uniform(zona[k], zona[k + 1]) for k in (0, 2, 4)]; malla(I.esfera(rnd.uniform(*r), 8), lu, T(*q), ang=180)
def m_rio(nombre='rio', color='#0B3550', rug=.06, escala=(3.2, 1.1), fuerza=.6, espuma=.0, dist=.035):
    """agua honda que refleja: onda estirada a favor de la corriente y vetas claras"""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes.new, nt.links.new; p = nt.nodes['Principled BSDF']; c = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (*escala, 1); K(c.outputs['Object'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .55; n.inputs['Distortion'].default_value = .8; K(mp.outputs[0], n.inputs[0]); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = fuerza; b.inputs['Distance'].default_value = dist; K(n.outputs[0], b.inputs['Height']); K(b.outputs[0], p.inputs['Normal'])
    r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .60 - espuma * .12; r.color_ramp.elements[0].color = (*hl(color), 1); r.color_ramp.elements[1].position = .74 - espuma * .10; r.color_ramp.elements[1].color = (*(hl('#BFE3F5') if espuma else hl(color) * 1.6), 1); K(n.outputs[0], r.inputs[0]); K(r.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rug; p.inputs['Specular IOR Level'].default_value = .9; p.inputs['IOR'].default_value = 1.45; return m
def lamina_agua(x0, x1, y0, y1, z, mat): bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5); return malla(bm, mat, T((x0 + x1) / 2, (y0 + y1) / 2, z) @ Matrix.Diagonal((x1 - x0, y1 - y0, 1, 1)), ang=180, nombre='agua')
def solo_reflejo(o): o.visible_camera = False; o.visible_shadow = False; o.visible_diffuse = False; return o
def luna_reflejo(p, r, e, color='#DCE9FF'): return solo_reflejo(malla(I.esfera(r, 24), im('luna reflejo', color, 0, .5, 0, color, e, 0), T(*p), ang=180))
def balde(M):
    """balde de lata y garrafa para el radiador"""
    la = im('lata', '#AEB9C8', .9, .30, .2); malla(bm_torno([(.030, 0), (.040, .062), (.043, .064), (.043, .068), (.038, .066), (.029, .006), (0, .006)], 24), la, M); tubo(suave([(-.041, 0, .060), (-.030, .006, .098), (0, .010, .112), (.030, .006, .098), (.041, 0, .060)], 6), .0026, im('alambre', '#59616E', .9, .4, 0), M, 6); malla(bm_torno([(0, .052), (.037, .052)][::-1], 24), L.m_agua('agua balde'), M)

# ------------------------------------------------------------------ camara y cielo
def difumina(a, r):
    """desenfoque sin filo oscuro en la orilla"""
    k = int(r * 3) + 2; p = np.pad(a, [(k, k), (k, k)] + [(0, 0)] * (a.ndim - 2), 'edge').astype(np.float32); return borron(p, r)[k:-k, k:-k]
CAM = {}
def cam(p, az=0, fov=40, hor=.5, incl=None, foco=None, f=4, desliza=0):
    """sin incl la camara no se ladea: el horizonte se coloca con el descentrado y las paredes quedan a plomo"""
    s = bpy.context.scene; d = bpy.data.cameras.new('cam'); o = une(bpy.data.objects.new('cam', d)); s.camera = o; o.matrix_world = T(*p) @ rz(az) @ R('X', 90 + (incl or 0)); d.sensor_fit = 'VERTICAL'; d.sensor_height = 24; d.lens = 12 / math.tan(math.radians(fov) / 2); d.clip_end = 500; d.clip_start = .01; k = d.lens / 24
    if incl is None: d.shift_y = .5 - hor
    d.shift_x = desliza
    if foco: d.dof.use_dof = True; d.dof.focus_distance = foco; d.dof.aperture_fstop = f
    CAM.update(M=np.array(o.matrix_world), k=k, sy=d.shift_y, sx=desliza, hor=.5 - d.shift_y - math.tan(math.radians(incl or 0)) * k); return o
def rayos(h, w):
    """direccion del mundo por pixel, con componente 1 hacia el frente de la camara"""
    v, u = np.mgrid[0:h, 0:w].astype(np.float32); u = (u + .5) / w; v = 1 - (v + .5) / h; q = np.dstack([((u - .5) * w / h + CAM['sx']) / CAM['k'], (v - .5 + CAM['sy']) / CAM['k'], -np.ones_like(u)]); return q @ CAM['M'][:3, :3].T
def px(v): u, w = L.punto(v); return u, w
AZUL = dict(bajo='#4680CC', medio='#2058AC', alto='#123C8A', cenit='#071C4C', nub=('#0D2860', '#2E62AE', '#7FB0EA'), orla='#79ABE8')
def cielo(hor, sem, pal=AZUL, luna=None, estrellas=80, cubre=0, via=None, orla=1.0):
    """cielo nocturno pintado (lineal). luna = (u, v, radio en altos); via = (u, v, angulo, ancho) de la lactea; cubre -.2..+.2"""
    h, w = int(L.H * L.ESC), int(L.W * L.ESC); y, x = np.mgrid[0:h, 0:w].astype(np.float32); v = 1 - y / h; u = x / w; t = np.clip((v - hor) / max(.05, 1 - hor), 0, 1); K = lambda q: np.broadcast_to(hexa(q), (h, w, 3))
    c = mez(K(pal['bajo']).copy(), K(pal['medio']), sm(0, .30, t)); c = mez(c, K(pal['alto']), sm(.2, .62, t)); c = mez(c, K(pal['cenit']), sm(.55, 1, t)); n = L.nube(h, w, sem, 1.75, 2.1) * .80 + (1 - np.abs(2 * L.nube(h, w, sem + 9, 3.0, 2.1) - 1)) * .20; n = difumina(n, .0055 * h); d = sm(.42 - cubre, .64 - cubre, n); k = max(1, int(.016 * h)); lz = np.clip((n - n[np.minimum(np.arange(h) + k, h - 1)][:, np.minimum(np.arange(w) + k // 2, w - 1)]) * -5.2 + .42, 0, 1); lz = difumina(lz, .003 * h)
    if via: co, si = math.cos(math.radians(via[2])), math.sin(math.radians(via[2])); dx, dy = (u - via[0]) * w / h, v - via[1]; q = -dx * si + dy * co; g = np.exp(-(q / via[3]) ** 2); r1, r2 = L.nube(h, w, sem + 40, 4, 1.2), L.nube(h, w, sem + 60, 9, 1.1); g2 = g * np.clip(.25 + 1.3 * (r1 - .35), 0, 1.2) * (1 - .75 * np.exp(-(q / (via[3] * .22)) ** 2) * sm(.42, .62, r2)); c = c + g2[..., None] * hexa('#8FA8FF') * .62 + (g2 * sm(.5, .8, r2))[..., None] * hexa('#FFB0E0') * .28
    else: g = 0
    rng = np.random.default_rng(sem); esc = h / 1052
    for i in range(estrellas):
        a, b = rng.random(2); b = hor + (1 - hor) * (.10 + .90 * b)
        if via and i % 2: s = rng.uniform(-1.2, 1.2); q = rng.normal() * via[3] * .7; a = via[0] + (s * co - q * si) * h / w; b = via[1] + s * si + q * co
        r = rng.choice([.7, .9, 1.2, 1.9], p=[.45, .35, .15, .05]) * 1.15 * max(esc, .45); ii, jj = int((1 - b) * h), int(a * w)
        if not (4 < ii < h - 4 and 4 < jj < w - 4) or b < hor: continue
        q = int(r * 5) + 1; sl = np.s_[max(0, ii - q):ii + q, max(0, jj - q):jj + q]; dd = np.hypot(y[sl] - ii, x[sl] - jj); c[sl] = np.clip(c[sl] + (sm(r * 1.5, r * .3, dd) * rng.uniform(.45, 1) + np.exp(-(dd / (r * 2.4)) ** 2) * .22)[..., None] * hexa(('#FFFFFF', '#DDE8FF', '#FFE9D0')[i % 3]), 0, 1)
    A, B, Cn = pal['nub']; nb = mez(K(A).copy(), K(B), sm(.12, .58, lz)); nb = mez(nb, K(Cn), sm(.55, 1.0, lz) * (1 - d * .45)); nb = mez(nb, K(pal['bajo']), sm(.5, 0, t) * .45); de = d * (.90 - .45 * sm(.75, .15, t))
    if luna:
        r = np.hypot((u - luna[0]) * w / h, v - luna[1]); dis = sm(luna[2] * 1.02, luna[2] * .97, r); cr = .90 + .10 * (L.nube(h, w, 3, 14, 1) > .5) * .6; man = L.fbm(h, w, 8, 1.1 / luna[2] * .28, 4, ax=1); cr = 1 - .22 * sm(.46, .62, man); c = mez(c, K('#F4F1E4') * cr[..., None], dis); hl_ = np.exp(-(r / (luna[2] * 3.2)) ** 1.4); nb = np.clip(nb + hl_[..., None] * hexa('#CFE0FF') * .42 * (.35 + lz[..., None]), 0, 1); c = np.clip(c + (hl_ * .40 * (1 - dis))[..., None] * hexa('#BCD4FF'), 0, 1); de = de * (1 - .55 * dis)
    c = mez(c, nb, de); c = mez(c, K(pal['orla']), sm(.26, 0, t) * .45 * orla); return L.dec(np.clip(c, 0, 1)).astype(np.float32)

# ------------------------------------------------------------------ pasada y revelado
def dibuja(nombre, rebotes=6, mu=None):
    f = f'{TMP}/pase_{nombre}{"_p" if PRUEBA else ""}.npz'
    if REVELA and os.path.exists(f): a = np.load(f); return a['c'], a['z']
    c, z = L.pase(nombre, mu or MU, rebotes=rebotes); np.savez(f, c=c, z=z); return c, z
def mundo(z): h, w = z.shape; return CAM['M'][:3, 3] + rayos(h, w) * np.minimum(z, 400)[..., None]
def compon(c, z, ce, bruma=(6, 40, .85, '#2F64B8'), baja=()):
    """niebla por distancia y bancos a ras de suelo; devuelve color lineal sobre el cielo.
    baja = [(cota, espesor, densidad, color, desde, hasta, semilla, escala)]"""
    rgb, a = L.separa(c); h, w = z.shape; z = np.where(z > 400, 400, z); m = np.pad(z, 1, 'edge'); m = np.stack([m[1 + i:h + 1 + i, 1 + j:w + 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); z = np.where(a[..., 0] < .995, m.min(0), np.median(m, 0)); P = mundo(z); rgb = L.niebla(rgb, z, (1 - np.exp(-np.maximum(z - bruma[0], 0) / bruma[1])) * bruma[2], hl(bruma[3]))
    for z0, esp, den, col, d0, d1, sem, e in baja: n = sm(.28, .70, L.nube(h, w, sem, e, 2.8)); rgb = L.niebla(rgb, z, np.clip(den * np.exp(-np.maximum(P[..., 2] - z0, 0) / esp) * sm(d0, d1, z) * (.35 + .85 * n), 0, .96), hl(col))
    return rgb * a + ce * (1 - a), rgb * a
def lejos_suave(rgb, z, corte, r):
    """desenfoca lo que esta mas lejos que corte sin que el primer plano se riegue sobre el fondo (la camara se deja nitida: asi la profundidad no sale con dientes)"""
    h, w = z.shape; m = np.pad(z, 1, 'edge'); cerca = (np.stack([m[1 + i:h + 1 + i, 1 + j:w + 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)]).min(0) < corte).astype(np.float32); l = 1 - cerca; b = difumina(rgb * l[..., None], r * h) / np.maximum(difumina(l, r * h), 1e-3)[..., None]; return rgb * cerca[..., None] + b * l[..., None]
def halo(rgb, v, r, color, k, cola=.25):
    """resplandor aditivo en un punto del mundo (v de 3) o de la lamina (v de 2)"""
    h, w = rgb.shape[:2]; u, q = px(v) if len(v) == 3 else v; y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((x / w - u) * w / h, 1 - y / h - q); return rgb + ((np.exp(-(d / r) ** 2) + cola * np.exp(-d / (r * 1.8))) * k)[..., None] * hl(color)
def haz(rgb, A, B, r0, r1, color, k, caida=1.3, sem=3):
    """cono de luz en la bruma entre dos puntos del mundo; r0 y r1 en altos de lamina"""
    h, w = rgb.shape[:2]; a, b = (np.array(px(q)) if len(q) == 3 else np.array(q) for q in (A, B)); e = np.array([w / h, 1]); a, b = a * e, b * e; y, x = np.mgrid[0:h, 0:w].astype(np.float32); X = np.dstack([x / h, 1 - y / h]) - a; d = b - a; l = np.linalg.norm(d); d = d / l; t = (X @ d) / l; s = np.abs(X @ np.array([-d[1], d[0]])); r = r0 + (r1 - r0) * np.clip(t, 0, 1); g = np.exp(-(s / np.maximum(r, 1e-4)) ** 2 * 1.6) * sm(-.01, .03, t) * np.clip(1 - t, 0, 1) ** caida * (.6 + .8 * L.nube(h, w, sem, 5, 2)); return rgb + (g * k)[..., None] * hl(color)
def vapor(rgb, v, alto, ancho, sem, color, k, deriva=0, frio=None, z=None, zmin=0, abre=1.9):
    """humo o vapor que sube desde un punto, deshilachado"""
    h, w = rgb.shape[:2]; u, q = px(v) if len(v) == 3 else v; y, x = np.mgrid[0:h, 0:w].astype(np.float32); t = ((1 - y / h) - q) / alto; n1 = L.nube(h, w, sem, 2.2 / alto * .5, 1); n2 = L.nube(h, w, sem + 5, 5 / alto * .5, .8); tt = np.clip(t, 0, 1); dx = ((x / w - u) * w / h - deriva * alto * tt ** 1.4 - (n1 - .5) * ancho * 3.4 * tt) / (ancho * (.35 + abre * tt)); g = np.exp(-dx ** 2 * 1.5) * sm(-.02, .06, t) * (1 - sm(.45, 1, t)) * np.clip((n2 - .30) * 2.4, 0, 1.3) * k
    if z is not None: g = g * (z > zmin)
    g = np.clip(g, 0, .92)[..., None]; co = hl(color) if frio is None else hl(color) * (1 - tt[..., None]) + hl(frio) * tt[..., None]; return rgb * (1 - g) + co * g
def destello(rgb, z, zagua, um, ancho, k, esc=(.9, .16), ymin=-99, sem=5, color='#CFE2FF', base=.12):
    """camino de la luna sobre el agua: escamas de luz en la perspectiva del plano, solo donde se ve el agua"""
    h, w = z.shape; D_ = rayos(h, w); t = np.where(D_[..., 2] < -2e-3, (zagua - CAM['M'][2, 3]) / np.minimum(D_[..., 2], -2e-3), 1e6); X = CAM['M'][:3, 3] + D_ * np.minimum(t, 400)[..., None]; u = np.mgrid[0:h, 0:w][1] / w; g = sm(.10, .52, fr(X[..., 0] * esc[0], X[..., 1] * esc[1], sem, 4)) * (np.exp(-((u - um) / ancho) ** 2) + base) * (np.abs(z - t) < .03 * t + .03) * (X[..., 1] > ymin); return rgb + (g * k)[..., None] * hl(color)
def lluvia(j, sem=3, n=900, largo=.055, pend=.16, k=.30, grueso=1.0):
    """hilos de agua que se encienden cerca de la luz (sobre la imagen ya revelada)"""
    h, w = j.shape[:2]; rng = np.random.default_rng(sem); s = np.zeros((h, w), np.float32); lu = difumina(j, .035 * h).max(-1)
    for capa, (m, l, f) in enumerate(((n, largo, .55), (n // 3, largo * 2.1, 1))):
        p = np.zeros((h, w), np.float32); p[rng.integers(0, h, m), rng.integers(0, w, m)] = rng.uniform(.4, 1, m); L_ = max(3, int(l * h)); a = np.zeros_like(p)
        for i in range(L_): a += np.roll(np.roll(p, i, 0), -int(i * pend), 1) * math.sin(math.pi * (i + .5) / L_)
        s += borron(a, max(.35, .55 * grueso * h / 1052 * (1 + capa))) * f * max(1, h / 1052 * 1.2)
    return np.clip(j + (np.clip(s, 0, 1) * k * (.25 + 1.25 * lu))[..., None] * np.array([.86, .93, 1.0]), 0, 1)
def vineta(j, k=.20, centro=(.5, .5)): h, w = j.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.hypot((x / w - centro[0]) * 1.15, y / h - 1 + centro[1]); return j * (1 - k * sm(.42, .85, d))[..., None]
def acaba(nombre, rgb, luz_, brillo=1.0, corte=1.0, sat=1.12, con=1.07, gan=1.0, radios=((.003, .40), (.011, .28), (.036, .20)), mas=None, vi=.18, centro=(.5, .5)):
    """suma el resplandor de las luces, revela y guarda"""
    j = L.grado(rgb + L.brillo(luz_, corte, radios, brillo), sat, con, gan)
    if mas: j = mas(j)
    j = vineta(j, vi, centro); r = f'{TMP}/{nombre}.png' if PRUEBA else f'{L.LAM}/Postal_{nombre}.png'; guardar_png(r, np.clip(j, 0, 1)); print('R13 postal', nombre, j.shape, r, flush=True); return j
def noche(a='#16305E', b='#3F78CC', f=.62, sol=1.15, de=(-.55, -.62, -.62), c='#8FBCFF'): cielo_luz(a, b, f); return luz('SUN', (0, 0, 0), sol, c, .10, mira=de)
def bus(M, faros=10, vidrio=2.2, modelo='R13_BusFino'):
    o0 = set(bpy.context.scene.objects); I.trae(modelo, M); I.faros_vidrio(vidrio)
    if faros: L.faros_bus(M, faros)
    return [o for o in bpy.context.scene.objects if o not in o0]
def rumbo(dx, dy): return math.degrees(math.atan2(-dx, dy))                                                           # giro del bus para que mire hacia (dx, dy)

# ------------------------------------------------------------------ fondos comunes
def lejanias(x, y, s=0, k=1.0): return k * (4.6 * np.exp(-((y - 25) / 5.5) ** 2) * (.72 + .62 * fr(x * .13, y * .10, s)) + 10.2 * np.exp(-((y - 45) / 9.5) ** 2) * (.80 + .50 * fr(x * .062, y * .03, s + 4)))
def terreno(su, y0=-4.2, cerca=6.0, sem=1, c=('#1C4A2C', '#3F7F3A'), ancho=.64, base=2.2, n=150, fino=.10):
    """malla en abanico: fina cerca de la camara y ancha a lo lejos"""
    ys = eje((y0, cerca, fino), (cerca, 16, .34), (16, 56, .8)); us = np.linspace(-1, 1, n); X = np.array([us * (base + ancho * max(0, y - y0)) for y in ys]); Z = np.vstack([su.z(X[i], np.full(n, ys[i]))[None] for i in range(len(ys))]); V = np.dstack([X, np.repeat(ys[:, None], n, 1), Z]).reshape(-1, 3); m = len(ys); q = np.arange(n * m).reshape(m, n); Fa = np.dstack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]]).reshape(-1, 4)
    me = bpy.data.meshes.new('terreno'); me.from_pydata(V.tolist(), [], Fa.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(L.m_bosque('terreno%d' % sem, *c)); return une(bpy.data.objects.new('terreno', me))
def bosque_lejos(su, n=9000, desde=6, hasta=52, sem=5, filtro=None, ancho=.62, tam=(.28, .52), margen=.7, que='copa'):
    r = np.random.default_rng(sem); y = desde + (hasta - desde) * r.random(n) ** 1.6; x = r.uniform(-1, 1, n) * (ancho * (y + 3.2) + .8); ok = su.dist(x, y) > margen if su.c else np.ones(n, bool); x, y = x[ok], y[ok]; z = su.z(x, y)
    if filtro is not None: ok = np.broadcast_to(filtro(x, y, z), x.shape); x, y, z = x[ok], y[ok], z[ok]
    t = r.uniform(*tam, len(x)) * (.8 + .026 * y); g = r.uniform(0, 6.28, len(x)); k = r.integers(0, 4, len(x))
    for i in range(4): q = k == i; L.siembra('lejos%d_%d' % (sem, i), [((a, b, c - .07), d, e) for a, b, c, d, e in zip(x[q], y[q], z[q], t[q], g[q])], hijo('%s%d' % (que, i)))
def rama_marco(B, az, L_, alza, sem, n=5, hoja=.12, r=.005, esparce=40):
    """rama de cafe en primer plano, para enmarcar"""
    F2.DET = 2; p = Pieza('Rama'); rnd = random.Random(sem)
    for i in range(n): F2.rama_cafe(p, Vector(B) + Vector((rnd.uniform(-.04, .04), rnd.uniform(-.05, .05), rnd.uniform(-.03, .03))), az + rnd.uniform(-esparce, esparce), L_ * rnd.uniform(.8, 1.15), alza + rnd.uniform(-.3, .3), .5, 4, hoja * rnd.uniform(.85, 1.1), sem * 9 + i, (2, 1, 0)[i % 3], nf=5, clara=.5, ao0=.6, r=r)
    F2.DET = 1; return listo(p, 60)
def rocas(su, sem, lista, mat=None):
    m = mat or L.m_piedra('penasco', '#2B3440', '#7C8794', .30)
    for i, (x, y, r, a) in enumerate(lista): malla(bm_roca(r, sem + i, a, 3), m, T(x, y, su.h(x, y) + r * a * .18) @ rz(i * 47), ang=45, nombre='roca')
def luces_en(uvs, r=.03, e=30, color='#FFB648', cerca=.10):
    """ventanitas lejanas: cada una se apoya en lo que se ve en ese punto (u, v) de la lamina, para que no floten ni las tape un arbol"""
    lu = im('luz lejana' + color, '#FFD080', 0, .5, 0, color, e, 0); sc = bpy.context.scene; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); M = CAM['M']; o = Vector(M[:3, 3].tolist())
    for u, v in uvs:
        d = Vector((M[:3, :3] @ np.array([((u - .5) * L.W / L.H + CAM['sx']) / CAM['k'], (v - .5 + CAM['sy']) / CAM['k'], -1])).tolist()).normalized(); ok, p, *_ = sc.ray_cast(dg, o + d * .5, d)
        if ok: q = p - d * (cerca + r); malla(I.esfera(r * (q - o).length / 10, 10), lu, T(*q), ang=180)
def mueve(fn, M, *a, **k):
    o0 = set(bpy.context.scene.objects); r = fn(*a, **k); bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o not in o0 and o.parent is None: o.matrix_world = M @ o.matrix_world
    return r

# ------------------------------------------------------------------ X01 · La cascada: luna sobre el salto, bus con vapor en la trompa y el balde al lado
def X01():
    cam((0, -3.0, .60), fov=45, hor=.285); cx = .62; orilla = lambda y: -.20 + .22 * np.sin(y * 1.3 + .4) - .10 * S_(-1.2, -2.6, y)
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); la = np.maximum(0, np.abs(x - cx) - 1.5); z = .07 + .045 * fr(x * 1.7, y * 1.7, 2); z = z + (.9 + .5 * fr(x * .8, y * .8, 6)) * S_(.8, 2.6, y + 1.1 * la - .5) * S_(.1, .9, la + .05); z = z + 4.5 * S_(4.0, 6.0, y + 1.4 * la) * (1 + .12 * fr(x, y, 3)) ; z = z - .34 * S_(0, .34, x - orilla(y)) * S_(2.5, 1.5, y) * S_(2.9, 2.5, x); return z + lejanias(x, y, 1)
    su = Suelo(f); V = camino([(-5.2, -.25), (-3.0, -.10), (-1.65, .02), (-.80, -.42), (-.66, -1.35), (-1.05, -2.6), (-1.6, -4.2)], cota=su); su.camino(V, .40, .45); terreno(su, sem=1, c=('#1E4A30', '#3E7A3E')); carretera(V, .33, vieja=.6, charcos=.75)
    noche('#122A58', '#3F78CC', .50, 1.5, (-.30, -.62, -.72)); luz('AREA', (1.9, .6, 4.6), 150, '#9CC6FF', 1.6, mira=(.6, 3.6, 2.2)); luz('AREA', (-.6, 1.6, 3.4), 60, '#6FA8FF', 1.4, mira=(.6, 3.4, 2.4)); luz('AREA', (-2.4, -2.6, 1.6), 26, '#FFB870', 1.0, mira=(-.8, -.2, .2))
    I.trae('R13_F2_Risco_Cascada', T(cx, 3.2, -.10) @ S(1.92)); lamina_agua(-1.2, 4.4, -4.4, 1.9, -.045, m_rio('poza', '#0D4560', .05, (2.2, 1.3), .55, .45)); MBu = T(-.74, -.24, .085) @ rz(rumbo(.72, -.60)); bus(MBu, 9); balde(T(-.16, -.86, .085) @ S(1.5) @ rz(30)); I.trae('R13_F2_Roca_Grande', T(2.05, 1.15, -.05) @ rz(60) @ S(1.1))
    rocas(su, 20, [(orilla(y) + dx, y, r, .62) for y, dx, r in ((-1.72, .05, .13), (-1.34, .10, .085), (-1.0, .02, .07), (-.62, .10, .10), (-.22, .05, .075), (.18, .10, .12), (.62, .06, .09), (1.02, .10, .14), (1.40, .0, .11), (-1.9, .34, .06), (-.1, .55, .07), (.9, .70, .09))] + [(1.75, -.55, .20, .6), (1.45, .25, .13, .6), (1.15, -1.45, .10, .5), (.62, .30, .10, .5), (2.3, -.2, .25, .7)])
    siembra(su, 'piedra', 420, (-2.4, 1.2, -2.6, 2.4), (.02, .055), 3, lambda x, y, z: np.abs(x - orilla(y)) < .40, .42); siembra(su, 'pasto', 2400, (-4, 4, -2.4, 5), (.07, .15), 4, lambda x, y, z: (z > .03), .44); siembra(su, 'mata', 170, (-4, 4.2, -1.6, 4.2), (.16, .38), 5, lambda x, y, z: (z > .05) & ((x < -1.75) | (x > 1.9) | (y > 1.7)), .55); arboleda(su, 1100, (-6, 6.5, 1.6, 8), (.35, .75), 6, lambda x, y, z: (z > .25) & (np.abs(x - cx) > 1.55 + .5 * (y < 3)) | (y > 5.0), .6)
    palma('A', -1.75, 2.1, su.h(-1.75, 2.1), .62, 20); palma('B', -2.2, 2.5, su.h(-2.2, 2.5), .72, 100); palma('C', 2.75, 2.3, su.h(2.75, 2.3), .66, 60); rama_marco((1.62, -1.75, .10), 130, .42, 1.1, 5, 7, .13); bosque_lejos(su, 3500, 8, 50)
    c, z = dibuja('X01'); ce = cielo(.285, 8, luna=(.17, .86, .040), cubre=-.02); rgb, so = compon(c, z, ce, (6.5, 30, .75, '#3A74C4'), [(.0, .55, .55, '#8DBBEA', 4.2, 6.2, 5, 3.0), (3.6, 1.2, .35, '#8FBCF0', 6.6, 9, 8, 3.0)])
    pie = (cx, 3.0, .12); rgb = vapor(rgb, pie, .34, .17, 4, '#BFE0FA', .62, .10, z=z, zmin=5.0, abre=1.2); rgb = vapor(rgb, (cx - .1, 3.2, 1.9), .20, .12, 9, '#C9E4FB', .40, .2, z=z, zmin=5.4); B = MBu @ Vector((0, .42, .30)); rgb = vapor(rgb, tuple(B), .30, .028, 12, '#FFE3BC', .46, .34, '#A9C8EE'); rgb = halo(rgb, pie, .16, '#9CCBF6', .16); q = MBu @ Vector((0, .52, .177)); rgb = haz(rgb, tuple(q), tuple(MBu @ Vector((0, 1.9, .10))), .012, .10, '#FFD79A', .34)
    acaba('X01', rgb, so, .95)

# ------------------------------------------------------------------ X02 · La finca de las luces: guirnaldas, luciernagas y el bus parado en el porton
def X02():
    cam((-.16, -3.25, 1.02), fov=42, hor=.47); H0 = .66
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); d = np.hypot((x - .55) / 1.55, (y - 2.75) / 1.25); z = .02 + .05 * fr(x * 1.2, y * 1.2, 2) + H0 * S_(1.75, .68, d); z = z + 1.7 * S_(4.6, 8.5, y) * (1 + .4 * fr(x * .4, y * .3, 8)) * S_(-1.5, 3.5, x + 1.5); return z + lejanias(x, y, 3)
    su = Suelo(f); V = camino([(-1.10, -4.2), (-.92, -2.0), (-.86, -.5), (-1.12, .75), (-2.0, 1.7), (-4.0, 2.4)], cota=su); su.camino(V, .38, .40); W = camino([(-.88, .10), (-.15, .16), (.75, .46), (1.10, .98), (.66, 1.55), (.55, 1.95)], cota=su); su.camino(W, .12, .25); terreno(su, sem=2); carretera(V, .31, charcos=.6, sem=4); carretera(W, .10, guion=False, borde=True, sem=8, mat=L.m_piedra('sendero', '#6A4A30', '#B58A5A', .6))
    noche('#14285A', '#3566BC', .50, .95, (.55, -.55, -.60)); luz('AREA', (-2.2, -2.6, 2.0), 22, '#FFBE80', 1.2, mira=(-.7, -.6, .2)); M = T(.55, 2.55, H0 + .03) @ rz(-8) @ S(1.22); q = casa(M, 1.7, 2, 'M_P_Rojo', 3, oscuras=((1, 3),), k=5.5, det=2); kb = min(range(len(V)), key=lambda i: abs(V[i].y + .10)); db = (V[kb + 4] - V[kb - 4]).normalized(); bus(T(*V[kb]) @ rz(rumbo(db.x, db.y)), 9)
    for i in range(4, len(W) - 4, 8):                                         # farolitos del sendero
        for s in (-1, 1): d = (W[i + 1] - W[i]).normalized(); a = W[i] + Vector((-d.y, d.x, 0)) * s * .17; p = Pieza('f'); p.pon(bm_caja(.026, .026, .10, .004, 1), 'M_MaderaOscura', T(a.x, a.y, a.z + .04)); C.farolito(p, a.x, a.y, a.z + .088, .80); listo(p); luz('POINT', (a.x, a.y - .035, a.z + .17), .30, '#FF9A3C', .02)
    e = lambda x, y, z: M @ Vector((x, y, z)); pos = [e(-1.25, -1.0, 0), e(1.35, -.95, 0)]
    for v in pos: v.z = su.h(v.x, v.y); tubo([v, v + Vector((0, 0, .80))], .016, im('palo', '#5A3B22', 0, .7, 0), None, 8)
    A, B = [v + Vector((0, 0, .78)) for v in pos]
    for a, b, k, n in ((e(-.98, -.55, 1.09), A, .10, 7), (e(.98, -.55, 1.09), B, .10, 7), (A, B, .20, 17), (e(0, -.56, 1.10), A, .12, 10), (e(0, -.56, 1.10), B, .12, 10)): guirnalda(a, b, k, n)
    luz('AREA', e(0, -.9, .75), 6, '#FFB050', .9, mira=e(0, -.9, 0)); surcos(su, .55, 2.75, [.92 + .125 * i for i in range(8)], 170, 372, 1.55, 1.25, .16, .085, lambda x, y, z: y < 3.2, 3); siembra(su, 'pasto', 2600, (-4, 4, -2.6, 4), (.06, .13), 4, None, .36); siembra(su, 'cafeto', 34, (-3.4, 3.6, -1.3, .6), (.30, .46), 7, lambda x, y, z: (np.abs(x + 1.0) > .75) & (z < .35), .55)
    I.trae('R13_F2_Cerca', T(-1.62, -.35, su.h(-1.62, -.35)) @ rz(86)); I.trae('R13_F2_Cerca', T(.02, -1.02, su.h(.02, -1.02)) @ rz(-12)); I.trae('R13_F2_Cerca', T(1.00, -1.22, su.h(1.00, -1.22)) @ rz(-10)); trae_uno('R13_Deco', 'Deco_Arbol', T(-1.25, 2.3, su.h(-1.25, 2.3)) @ S(1.9)); trae_uno('R13_Deco', 'Deco_Arbol', T(2.35, 2.9, su.h(2.35, 2.9)) @ rz(80) @ S(2.1)); palma('A', -1.62, 3.5, su.h(-1.62, 3.5), .78, 10); palma('C', -2.35, 4.4, su.h(-2.35, 4.4), .80, 60); palma('B', 2.75, 4.0, su.h(2.75, 4.0), .80, 110)
    arboleda(su, 900, (-7, 7, 4.4, 9), (.35, .7), 6, None, .6); bosque_lejos(su, 7000, 8, 50); luciernagas(34, (-1.9, 1.9, -1.5, 1.2, .12, .95), 2); rama_marco((1.12, -2.05, .12), 120, .40, 1.2, 4, 7, .12)
    c, z = dibuja('X02'); ce = cielo(.47, 21, cubre=-.04, estrellas=220); rgb, so = compon(c, z, ce, (6.5, 34, .85, '#2C5CB0'), [(.0, .35, .60, '#5F95DC', 5.4, 8.5, 5, 3.2), (1.0, .9, .65, '#5588D4', 9, 16, 9, 3.2)])
    rgb = halo(rgb, tuple(e(0, -.6, .6)), .26, '#FFA548', .20); rgb = vapor(rgb, tuple(q['humo']), .26, .022, 6, '#C9B8B0', .55, -.35, '#7FA6DC'); acaba('X02', rgb, so, 1.15, .9)

# ------------------------------------------------------------------ X03 · Cuarenta y dos tablas: la diecinueve esta floja
def X03():
    cam((-.10, -2.78, .60), fov=48, hor=.60, az=-1.5); n, paso, w, y0 = 42, .11, .43, -2.35; yf = y0 + n * paso; com = lambda y: -.07 * (1 - ((y - (y0 + yf) / 2) / 2.31) ** 2)
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); e = yf + .10 + .22 * fr(x * .9, 1, 4) * S_(.3, 1.2, np.abs(x)); z = -1.75 + 1.72 * S_(e - .75, e, y) + .06 * fr(x * 2, y * 2, 3) * S_(.4, .9, np.abs(x)); z = z + (1.5 + .8 * fr(x * .5, y * .5, 7)) * S_(yf + .4, yf + 3.6, y + .6 * np.maximum(0, np.abs(x) - .9)) * S_(.45, 2.0, np.abs(x)); return z + lejanias(x, y, 6, .8)
    su = Suelo(f); V = camino([(0, yf + .02), (0, yf + 1.2), (.25, yf + 2.3), (1.3, yf + 3.6), (3.2, yf + 4.6)], cota=su)
    for v in V: v.z = max(v.z, -.02)
    su.camino(V, .42, .5); terreno(su, 1.2, 6, sem=3, c=('#243C34', '#3E6B40'), base=5.0); carretera(V, .33, charcos=.7)
    p = Pieza('Puente'); rnd = random.Random(5)
    for i in range(n):                                                         # cuarenta y dos, contadas
        y = y0 + paso * (i + .5); v = rnd.random(); M = T(rnd.uniform(-.014, .014), y, com(y)) @ rz(rnd.uniform(-.9, .9)) @ R('Y', rnd.uniform(-.5, .5)); floja = i == 18
        if floja: M = T(.05, y + .012, com(y) + .046) @ rz(6.5) @ R('Y', -6.0) @ R('X', 12)
        p.pon(bm_caja(2 * w + rnd.uniform(0, .05), paso - .014, .030, .006, 1, 3), 'M_P_TablaClara' if floja else 'M_Madera', M, uv=lambda co, nn, v=v, i=i, y=y: (co.x * 1.1 + v, ((i * 5) % 6 + .5) / 6 + (co.y - y) * 1.3 + co.z * .5), ao=1 if floja else rnd.uniform(.45, .95))
        for s in (-1, 1):
            for d in (-.022, .022):
                if floja and s < 0: p.pon(bm_cilindro(.005, .005, .030, 8), 'M_Hierro', M @ T(s * .33, d, .030)) ; continue
                p.pon(bm_cilindro(.0055, .0055, .004, 8), 'M_Hierro', M @ T(s * .33, d, .0165))
    for x in (-.36, 0, .36): p.pon(bm_tubo([(x, y0 - .1 + .33 * i, com(y0 + .33 * i) - .050) for i in range(16)], .034, 6), 'M_MaderaOscura', uv=2)
    ys = [y0 + .08 + (yf - y0 - .16) * i / 8 for i in range(9)]; fa = []
    for s in (-1, 1):
        x = s * (w + .015)
        for i, y in enumerate(ys):
            p.pon(bm_caja(.052, .052, .50, .008, 1, 2), 'M_MaderaOscura', T(x, y, com(y) + .17) @ R('Y', s * rnd.uniform(-1, 2)), uv=lambda co, nn: (co.z * 2, (co.x + co.y) * 2)); p.pon(bm_caja(.066, .066, .022, .006, 1), 'M_Madera', T(x, y, com(y) + .428), uv=2)
            if (i + (s > 0)) % 2 == 1: C.farolito(p, x, y, com(y) + .440, 1.45); fa.append((x - s * .07, y - .03, com(y) + .50))
            if 0 < i < 8: [p.pon(bm_tubo([(x, y, com(y)), (x + s * .05, y + .02 * q, -2.0)], .034, 6), 'M_MaderaOscura', uv=2, ao=.8) for q in (1,)]; p.pon(bm_tubo([(x, y, -.1), (-x, y, -1.2)], .020, 5), 'M_MaderaOscura', uv=2, ao=.7)
        for z, r in ((.36, .024), (.19, .016)): p.pon(bm_tubo([(x, y0 - .05 + (yf - y0 + .1) * i / 18, com(y0 + (yf - y0) * i / 18) + z) for i in range(19)], r, 6), 'M_Madera', uv=lambda co, nn: (co.y * 1.5, .25 + co.x + co.z), ao=.9)
    listo(p); [luz('POINT', q, 1.5 if q[1] < 0 else 2.2, '#FF9A3C', .03) for q in fa]; lamina_agua(-14, 14, -6, yf + .2, -1.42, m_rio('rio hondo', '#0A3145', .05, (1.0, 2.6), .7, .55)); luna_reflejo((-9, 30, 15), 3.2, 14)
    noche('#122A58', '#3C74C8', .52, 1.0, (.45, -.55, -.62)); luz('AREA', (.6, -3.4, 1.9), 13, '#FFC890', .9, mira=(0, -1.4, 0)); luz('SPOT', (.5, -1.6, 1.9), 26, '#FFE6C0', .1, mira=(.02, y0 + 18.5 * paso, 0), cono=22); MBu = T(.02, yf + .98, .02) @ rz(180); bus(MBu, 7, 2.2); luz('AREA', MBu @ Vector((-.35, 1.5, .95)), 7, '#FFE2B8', .5, mira=MBu @ Vector((0, .45, .30))); rocas(su, 60, [(-1.1, yf - .2, .30, .8), (1.15, yf - .25, .34, .8), (-2.2, yf - .3, .42, .8), (2.5, yf - .2, .36, .7), (-.75, yf + .25, .13, .7), (.78, yf + .30, .15, .7)])
    for i, (x, y, r) in enumerate(((-1.4, .2, .22), (1.9, .9, .28), (2.6, -.1, .20), (-2.6, 1.0, .26), (-1.0, 1.4, .18))): malla(bm_roca(r, 90 + i, .7, 3), L.m_piedra('penasco', '#2B3440', '#7C8794', .30), T(x, y, -1.42), ang=45)
    siembra(su, 'pasto', 1500, (-4, 4, yf - .1, yf + 3.5), (.08, .17), 4, None, .42); siembra(su, 'mata', 130, (-4, 4, yf - .35, yf + 2.6), (.18, .42), 5, None, .50); arboleda(su, 3400, (-6, 6, yf + .3, yf + 6), (.28, .58), 6, lambda x, y, z: np.abs(x) > .75, .55, que='suave'); palma('A', -1.45, yf + .9, su.h(-1.45, yf + .9), .52, 30); palma('C', 1.75, yf + 1.2, su.h(1.75, yf + 1.2), .55, 120); bosque_lejos(su, 4500, yf + 6, 50, que='suave')
    c, z = dibuja('X03', rebotes=7); ce = cielo(.60, 31, luna=(.185, .885, .038)); rgb, so = compon(c, z, ce, (5.9, 13, .86, '#3C74C6'), [(-1.4, .55, .75, '#6FA2E2', 3.0, 5.6, 5, 2.6), (.0, .6, .45, '#7FB0EA', 6.6, 9.5, 9, 3.0)])
    for s in (-1, 1): q = MBu @ Vector((s * .1185, .505, .177)); rgb = haz(rgb, tuple(q), tuple(MBu @ Vector((s * .34, 2.6, .10))), .012, .12, '#FFE0A8', .13, 1.8, 3 + s); rgb = halo(rgb, tuple(q), .030, '#FFD890', .45)
    rgb = halo(rgb, tuple(MBu @ Vector((0, .5, .25))), .16, '#FFC070', .10); acaba('X03', rgb, so, 1.05)

# ------------------------------------------------------------------ X04 · La plaza: pan recien salido, lluvia fina y la iglesia
def iglesia(M, k=5):
    p = Pieza('Iglesia'); zs = .12; mu = 'M_P_MuroCal'; oc = 'M_P_Ocre'
    for i in range(3): p.pon(bm_caja(1.5 - .12 * i, .44 - .10 * i, .04, .008, 1), 'M_Piedra', T(0, -.10 + .03 * i, .02 + .04 * i), uv=1.2)
    p.pon(bm_caja(1.56, 2.2, 1.38, 0, 1, 10), mu, T(0, 1.12, .69), uv=1.0); p.pon(bm_caja(1.60, 2.24, .16, .006, 1, 5), 'M_Piedra', T(0, 1.12, .18), uv=1.2); F2.DET = 1
    F2.tejado(p, (-.86, -.04, 1.40), (-.86, 2.3, 1.40), (0, -.04, 1.92), (0, 2.3, 1.92), sem=3, ancho=.075, largo=.11); F2.tejado(p, (.86, 2.3, 1.40), (.86, -.04, 1.40), (0, 2.3, 1.92), (0, -.04, 1.92), sem=4, ancho=.075, largo=.11)
    bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-.80, 0, 1.36), (.80, 0, 1.36), (.80, 0, 1.46), (.40, 0, 1.74), (-.40, 0, 1.74), (-.80, 0, 1.46))]); bmesh.ops.triangulate(bm, faces=bm.faces); p.pon(bm, mu, uv=1.0); tw, yt = .56, -.14
    p.pon(bm_caja(tw, .50, 2.30, 0, 1, 12), mu, T(0, yt + .25, 1.15), uv=1.0)
    for z, g in ((1.16, .05), (1.72, .06), (2.30, .08)): p.pon(bm_caja(tw + g, .50 + g, .045, .010, 2), oc, T(0, yt + .25, z)); p.pon(bm_caja(tw + g * .5, .50 + g * .5, .03, .006, 1), 'M_Bordillo', T(0, yt + .25, z - .036), uv=1)
    for s in (-1, 1): p.pon(bm_caja(.05, .03, 2.2, .006, 1, 4), oc, T(s * (tw / 2 - .02), yt - .008, 1.20)); p.pon(bm_caja(.06, .03, 1.24, .006, 1, 4), oc, T(s * .76, -.008, .74)); D.ventana_arco(p, s * .52, -.006, .52, .17, .42); F2.moldura_arco(p, s * .52, -.004, .52, .215, .445, .016, oc)
    F2.puerta_doble(p, 0, yt - .010, zs, .32, .62); F2.moldura_arco(p, 0, yt - .008, zs, .42, .69, .026, oc); D.ventana_arco(p, 0, yt - .006, 1.86, .24, .34); F2.moldura_arco(p, 0, yt - .004, 1.86, .285, .365, .017, oc)
    Mr = T(0, yt - .012, 1.44) @ R('X', 90); p.pon(bm_torno([(.135, -.006), (.135, .012), (.118, .022), (.110, .012)], 40), oc, Mr); bm = bmesh.new(); bm.faces.new([bm.verts.new((.112 * math.cos(2 * math.pi * i / 40), .112 * math.sin(2 * math.pi * i / 40), .012)) for i in range(40)]); p.pon(bm, 'M_Reloj', Mr)
    for i in range(12): p.pon(bm_caja(.007, .018, .004), 'M_Hierro', Mr @ rz(30 * i) @ T(0, .094, .014))
    for a, l, g in ((-34, .082, .009), (62, .058, .012)): p.pon(bm_caja(g, l, .004), 'M_Hierro', Mr @ rz(a) @ T(0, l * .42, .018))
    cu = [(.40, 0), (.385, .05), (.33, .14), (.22, .27), (.10, .40), (.035, .50), (.03, .56), (0, .57)]; p.pon(bm_torno(cu[::-1], 4), 'M_Teja', T(0, yt + .25, 2.32) @ rz(45), uv=2, liso=False); p.pon(bm_caja(.018, .018, .26), 'M_Hierro', T(0, yt + .25, 3.0)); p.pon(bm_caja(.12, .018, .018), 'M_Hierro', T(0, yt + .25, 3.04)); o = listo(p); o.matrix_world = M
    luz('POINT', M @ Vector((0, yt - .20, .75)), k, '#FFA048', .05); luz('POINT', M @ Vector((0, yt - .16, 1.95)), k * .35, '#FFB050', .04); luz('AREA', M @ Vector((0, -1.5, .12)), k * 2.2, '#FFB060', .5, mira=M @ Vector((0, 0, 1.5))); return o
def fachada(p, x0, an, H, muro, mat, sem, pisos=2, tienda=False):
    """casa de plaza en fila: frente en y = 0 mirando al sur, balcon corrido y alero"""
    x1 = x0 + an; xm = (x0 + x1) / 2; y1 = .75; rnd = random.Random(sem); lu = []
    if tienda:                                                               # vitrina abierta de panaderia
        a, b, z0, z1 = x0 + .12, x0 + .70, .20, .62
        for q in ((x0, a, 0, H), (b, x1, 0, H), (a, b, 0, z0), (a, b, z1, H)): p.pon(bm_caja(q[1] - q[0], y1, q[3] - q[2], 0, 1, 4), muro, T((q[0] + q[1]) / 2, y1 / 2, (q[2] + q[3]) / 2), uv=1.2)
        p.pon(bm_caja(b - a, .02, z1 - z0), 'M_P_MuroMostaza', T((a + b) / 2, .24, (z0 + z1) / 2)); [p.pon(bm_caja(b - a, .20, .014, .003, 1), 'M_Madera', T((a + b) / 2, .12, z), uv=2) for z in (z0 + .005, z0 + .145, z0 + .285)]; p.pon(bm_caja(b - a + .08, .07, .03, .006, 1), 'M_Madera', T((a + b) / 2, -.02, z0 - .005), uv=2); [p.pon(bm_caja(.03, .04, z1 - z0 + .04, .004, 1), mat, T(x, -.008, (z0 + z1) / 2)) for x in (a - .01, b + .01)]; p.pon(bm_caja(b - a + .05, .04, .03, .004, 1), mat, T((a + b) / 2, -.008, z1 + .01))
        n = 9; w = (b - a + .16) / n
        for i in range(n): bm = bmesh.new(); xa = a - .08 + w * i; V = [(xa, 0, z1 + .13), (xa + w, 0, z1 + .13), (xa + w, -.24, z1 + .02), (xa, -.24, z1 + .02), (xa + w, -.245, z1 - .025), (xa + w / 2, -.245, z1 - .045), (xa, -.245, z1 - .025)]; v = [bm.verts.new(q) for q in V]; bm.faces.new(v[:4]); bm.faces.new((v[3], v[2], v[4], v[5], v[6])); p.pon(bm, mat if i % 2 else 'M_P_MuroCal', liso=False)
        lu.append((a, b, z0, z1)); F2.puerta_doble(p, x0 + an - .30, -.010, .03, .24, .50)
    else:
        p.pon(bm_caja(an, y1, H, 0, 1, 8), muro, T(xm, y1 / 2, H / 2), uv=1.2); F2.puerta_doble(p, xm - an * .16, -.010, .03, .24, .50); F2.ventanal(p, xm + an * .24, -.006, .20, .20, .30)
    p.pon(bm_caja(an - .004, .03, .13, .004, 1, 4), 'M_ZocaloRojo' if sem % 2 else 'M_P_Azul', T(xm, -.002, .065), uv=1.2)
    if tienda and pisos > 1:                                                 # la panaderia lleva toldo, no balcon
        for i in (-1, 1): F2.ventanal(p, xm + i * an * .23, -.006, H * .70, .18, .25); [p.pon(bm_caja(.065, .012, .22, .003, 1), mat, T(xm + i * an * .23 + s * .142, -.018, H * .70 + .115)) for s in (-1, 1)]
    elif pisos > 1:
        z = H * .54; p.pon(bm_caja(an - .06, .20, .026, .004, 1), 'M_Madera', T(xm, -.10, z), uv=2); [p.pon(bm_caja(.024, .20, .024), 'M_MaderaOscura', T(x0 + .08 + (an - .16) * i / 6, -.10, z - .024), uv=2) for i in range(7)]; chambrana(p, x0 + .04, x1 - .04, -.185, z + .012, .15, mat, .13)
        for i in (-1, 1): F2.puerta_doble(p, xm + i * an * .23, -.010, z + .02, .19, .36); [p.pon(bm_caja(.07, .012, .30, .003, 1), mat, T(xm + i * an * .23 + s * .155, -.018, z + .19)) for s in (-1, 1)]
        for i in range(3): D.maceta(p, x0 + an * (.2 + .3 * i), -.14, .034, sem * 3 + i, z + .014)
    F2.DET = 1; F2.tejado(p, (x0 - .02, -.26, H - .01), (x1 + .02, -.26, H - .01), (x0 - .02, .36, H + .27), (x1 + .02, .36, H + .27), sem=sem); F2.tejado(p, (x1 + .02, .95, H - .01), (x0 - .02, .95, H - .01), (x1 + .02, .361, H + .27), (x0 - .02, .361, H + .27), sem=sem + 1, ancho=.09, largo=.14); F2.cumbrera(p, (x0 - .02, .36, H + .275), (x1 + .02, .36, H + .275), .034); p.pon(bm_caja(an + .02, .016, .022, .003, 1), 'M_MaderaOscura', T(xm, -.245, H - .026), uv=2); [p.pon(bm_caja(.02, .26, .02), 'M_MaderaOscura', T(x0 + .04 + (an - .08) * i / 8, -.12, H - .010), uv=2) for i in range(9)]; return lu
def pan(M, r=.05, largo=1.0, sem=1, cortes=3):
    """mogolla o pan largo, dorado, con cortes claros y harina"""
    m = bpy.data.materials.get('pan')
    if not m:
        m = bpy.data.materials.new('pan'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); K(g.outputs['Normal'], s.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 5; c = N('ShaderNodeTexCoord'); K(c.outputs['Object'], n.inputs[0]); a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; K(s.outputs[2], a.inputs[0]); a.inputs[1].default_value = .42; K(n.outputs[0], a.inputs[2]); q = N('ShaderNodeValToRGB'); q.color_ramp.elements[0].position = .30; q.color_ramp.elements[0].color = (*hl('#F2C37A'), 1); q.color_ramp.elements[1].position = .95; q.color_ramp.elements[1].color = (*hl('#A8521A'), 1); x = q.color_ramp.elements.new(.62); x.color = (*hl('#DE8E38'), 1); K(a.outputs[0], q.inputs[0]); K(q.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42; b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .25; b.inputs['Subsurface Weight'].default_value = .15; b.inputs['Subsurface Radius'].default_value = (.02, .01, .005)
    import mathutils.noise as nz; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=1)
    for v in bm.verts:
        c = v.co; x = c.x; h = max(0, c.z); co = 0
        for i in range(cortes): d = x * largo - (i - (cortes - 1) / 2) * (2 * largo / (cortes + .6)) - c.y * .35; co += math.exp(-(d / .085) ** 2)
        z = c.z * (.74 if c.z > 0 else .42) - co * .13 * h + .05 * nz.noise(c * 1.7 + Vector((sem, 0, 0))); v.co = Vector((x * largo, c.y, z)) * r
    return malla(bm, m, M, ang=180, nombre='pan')
def pano(M, r=.5, sem=2, color='#F4EFE6', raya='#C23A2A', caida=.35, n=72):
    """servilleta con pliegues y orilla de color"""
    m = im('pano' + color, color, 0, .8, 0, ao=.4); m2 = im('pano' + raya, raya, 0, .8, 0, ao=.4); bm = bmesh.new(); V = []
    for j in range(n + 1):
        f = []
        for i in range(n + 1): u, v = 2 * i / n - 1, 2 * j / n - 1; d = max(0, max(abs(u), abs(v)) - .52); a = math.atan2(v, u); z = -caida * d ** 1.2 * 2 + .05 * math.sin(a * 9 + sem) * d * 1.6 + .018 * float(rv(u * 3, v * 3, sem)); k = 1 - .30 * d; f.append(bm.verts.new((u * r * k, v * r * k, z * r * 1.6)))
        V.append(f)
    for j in range(n):
        for i in range(n): g = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])); e = min(i, j, n - 1 - i, n - 1 - j); g.material_index = int(e in (4, 5, 8))
    o = malla(bm, [m, m2], M, ang=180, nombre='pano'); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = r * .018; return o
def X04():
    cam((0, -3.05, .50), fov=44, hor=.44); noche('#142450', '#2F5CB0', .52, .55, (-.4, -.5, -.7)); L.empedrado(-3.4, 3.6, -3.2, 3.2, math.radians(14), sem=3, c=('#232936', '#565C6C'), nivel=-.0030, amp=.016); caja(16, 16, .02, 0, im('plaza lejos', '#20242C', 0, .5, .3), T(0, 11.1, -.02)); iglesia(T(.86, 2.95, 0) @ rz(-6) @ S(1.02), 7)
    # fila izquierda: la panaderia primero
    MF = T(-1.22, .08, 0) @ rz(56); p = Pieza('Fila'); fachada(p, -1.60, 1.28, 1.04, 'M_P_MuroMenta', 'M_P_Ocre', 6); lu = fachada(p, -.30, 1.16, 1.12, 'M_P_MuroMostaza', 'M_P_Rojo', 3, 2, True); fachada(p, .88, 1.12, 1.04, 'M_P_MuroCielo', 'M_P_Verde', 4); p.pon(bm_caja(3.7, .34, .05, .012, 1, 10), 'M_Piedra', T(.22, -.12, .012), uv=1.2); listo(p).matrix_world = MF; a, b, z0, z1 = lu[0]
    luz('AREA', MF @ Vector(((a + b) / 2, .02, z1 - .02)), 3.4, '#FFC070', .30, mira=MF @ Vector(((a + b) / 2, .14, z0))); luz('AREA', MF @ Vector(((a + b) / 2, -.05, z0 + .24)), 7, '#FFB358', .42, mira=MF @ Vector(((a + b) / 2, -1.5, 0))); luz('POINT', MF @ Vector((.62, -.22, .50)), 3.5, '#FF9A3C', .04); luz('POINT', MF @ Vector((1.5, -.30, .48)), 2.2, '#FF9A3C', .04); luz('POINT', MF @ Vector((-.95, -.30, .48)), 1.6, '#FF9A3C', .04); luz('AREA', MF @ Vector((.10, -1.0, 1.05)), 5, '#FFD9A8', .4, mira=MF @ Vector((.10, -.12, .70))); rnd = random.Random(4)
    for z in (z0 + .012, z0 + .152, z0 + .292):
        for i in range(8): pan(MF @ T(a + .045 + (b - a - .09) * i / 7, .10 + rnd.uniform(-.02, .02), z + .016) @ rz(rnd.uniform(-20, 20) + 90 * (z > z0 + .1)), .032, 1.0 + .7 * (z > z0 + .1), i, 2)
    # fila derecha, en penumbra
    MD = T(3.05, 1.35, 0) @ rz(-66); p = Pieza('Fila2'); fachada(p, -1.3, 1.1, 1.10, 'M_P_MuroCal', 'M_P_Verde', 8); fachada(p, -.18, 1.05, 1.0, 'M_P_MuroRosa', 'M_P_Azul', 9); fachada(p, .89, 1.1, 1.14, 'M_P_MuroMostaza', 'M_P_Rojo', 10); fachada(p, 2.0, 1.1, 1.02, 'M_P_MuroCielo', 'M_P_Ocre', 12); p.pon(bm_caja(5, .34, .05, .012, 1, 10), 'M_Piedra', T(.6, -.12, .012), uv=1.2); listo(p).matrix_world = MD; [luz('POINT', MD @ Vector((x, -.30, .48)), 2.0, '#FF9A3C', .04) for x in (-.8, .4, 1.5)]
    MBu = T(.36, .70, 0) @ rz(rumbo(-.50, -.87)); bus(MBu, 8); farol_pie(1.42, 1.05, 0, 1.05, 4.5, 20); farol_pie(.06, 2.0, 0, 1.0, 3.5, 60)
    # banca de piedra con el canasto de pan tibio
    Bq = T(.52, -1.62, 0) @ rz(-12); pi = im('banca piedra', '#A79F95', 0, .45, .4, tex='Piedra_C.png', escala=3, ao=.8); p = Pieza('Banca'); p.pon(bm_caja(.98, .30, .050, .012, 2, 4), 'M_Piedra', T(0, 0, .215), uv=1.6); [p.pon(bm_caja(.10, .24, .20, .012, 2, 2), 'M_Piedra', T(s * .36, 0, .095), uv=1.6) for s in (-1, 1)]; listo(p).matrix_world = Bq; Mc = Bq @ T(-.10, -.01, .242); mueve(I.canasto, Mc @ S(.128), .62, .70, .98, 7, 30); pano(Mc @ T(0, 0, .078) @ rz(22), .155, 2, caida=.42)
    for i, (x, y, z, g, l, r) in enumerate(((-.040, -.030, .090, 25, 1.0, .047), (.050, -.035, .092, -30, 1.0, .046), (.005, .045, .094, 80, 1.0, .048), (-.070, .040, .092, 10, 1.0, .042), (.080, .035, .090, 130, 1.0, .043), (.005, -.002, .132, -12, 1.35, .044), (.02, .05, .140, 18, 1.5, .036))): pan(Mc @ T(x, y, z) @ rz(g) @ R('Y', (i % 3 - 1) * 9), r, l, i + 3, 3 if l > 1.1 else 2)
    luz('SPOT', (-.35, -2.75, 1.25), 24, '#FFCF98', .10, mira=Mc @ Vector((.03, 0, .06)), cono=30); bosque = Suelo(lambda x, y: lejanias(x, y, 9, 1.0) + 1.6 * S_(7, 12, y)); terreno(bosque, 6.5, 8, sem=4); bosque_lejos(bosque, 5000, 8, 50)
    c, z = dibuja('X04', rebotes=7); ce = cielo(.44, 41, cubre=.10, estrellas=0); rgb, so = compon(c, z, ce, (5.0, 16, .72, '#2E5AAC'), [(.0, .7, .40, '#5C8CD2', 4.6, 8, 5, 3.2)]); rgb = halo(rgb, tuple(MF @ Vector(((a + b) / 2, -.1, .42))), .20, '#FFAA50', .20); rgb = halo(rgb, (.86, 2.6, 1.0), .20, '#FFA54A', .10); rgb = vapor(rgb, tuple(Mc @ Vector((0, 0, .16))), .30, .034, 12, '#FFE2BC', .55, .12, '#B8CDEA')
    acaba('X04', rgb, so, 1.0, mas=lambda j: lluvia(j, 5, 950, .050, .14, .34))
# ------------------------------------------------------------------ X05 · Los dos caminos: una carretera pasa por encima de la otra
def X05():
    cam((.0, -4.95, 2.80), fov=42, hor=.80); MP = T(.05, 1.55, 0) @ rz(-15); zd = 1.30
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); xl = (x - .05) * .966 - (y - 1.55) * .259; yl = (x - .05) * .259 + (y - 1.55) * .966; lado = S_(.85, 1.75, np.abs(xl)); z = .04 * fr(x * 1.4, y * 1.4, 2) + lado * (1.16 * np.exp(-(yl / .82) ** 2)); z = z + (.9 + .6 * fr(x * .45, y * .4, 5)) * S_(1.4, 4.2, x - .35 * y) * S_(-1, 2, y); de = S_(-.06, .14, x / np.maximum(y, 1)); return z + lejanias(x, y, 12, 1.0) * de + 1.5 * S_(6, 11, y) * de * (1 + .5 * fr(x * .3, y * .3, 4)) - .7 * S_(9, 16, y) * (1 - de)
    su = Suelo(f); e = lambda x: MP @ Vector((x, 0, zd)); AR = camino([(6.5, .2, 1.75), (3.9, .30, 1.55), tuple(e(1.75)), tuple(e(.6)), tuple(e(-.6)), tuple(e(-1.75)), (-3.0, 3.05, 1.12), (-3.55, 5.0, .75), (-4.2, 7.6, .25), (-7.2, 11.5, -.30), (-10, 15.5, -.55)], 12); AB = camino([(-2.0, -4.4, .02), (-1.30, -2.2, .02), (-.72, -.55, .02), (-.02, 1.35, .02), (.55, 2.7, .02), (1.60, 4.6, .12), (2.35, 6.2, .30), (2.80, 7.2, .42)], 12)
    su.camino([v for v in AR if (MP.inverted() @ v).x < -1.45], .40, .55); su.camino([v for v in AR if (MP.inverted() @ v).x > 1.45], .40, .55); su.camino(AB, .40, .40); terreno(su, sem=5); carretera(AR, .31, charcos=.05, sem=2, mat=m_asfalto('asfalto seco', .62, .40, .1)); carretera(AB, .31, charcos=.75, sem=3)
    # puente de piedra: nucleo con arco, sillares de verdad y dovelas
    r0, zs, an, gr = .60, .42, 1.95, .80; arco = [(r0 * math.cos(math.pi * i / 24), zs + r0 * math.sin(math.pi * i / 24)) for i in range(25)]; cont = [(-an, -.4), (-r0, -.4)] + arco[::-1] + [(r0, -.4), (an, -.4), (an, zd - .02), (-an, zd - .02)]; placa(cont, gr, .004, im('mortero', '#4A4038', 0, .8, .1, tex='Piedra_C.png', escala=2), MP @ T(0, gr / 2, 0) @ R('X', 90)); p = Pieza('Arco'); rnd = random.Random(8); h = .105
    for s in (-1, 1):
        for j in range(17):
            z = -.35 + h * (j + .5); x = -an - rnd.uniform(0, .1)
            if z > zd - .04: continue
            while x < an:
                lg = rnd.uniform(.15, .27); xm = x + lg / 2; q = max(abs(xm) - lg * .5, 0); lib = (q < r0 + .02) if z < zs else math.hypot(q, z - zs) < r0 + .135
                if not lib: p.pon(bm_caja(lg * .965, .05, h * .93, .010, 1), 'M_Piedra', T(xm, s * (gr / 2 + .004 + rnd.uniform(0, .010)), z), uv=1.5, ao=rnd.uniform(.62, 1), desfase=(rnd.random(), rnd.random()))
                x += lg
        for i in range(19): a = math.pi * (i + .5) / 19; p.pon(bm_caja(.145, .075, .094, .010, 1), 'M_Bordillo', T((r0 + .068) * math.cos(a), s * (gr / 2 + .012), zs + (r0 + .068) * math.sin(a)) @ R('Y', -math.degrees(a)), uv=1.6, ao=rnd.uniform(.8, 1))
        for i in range(8): p.pon(bm_caja(.10, .07, .095, .010, 1), 'M_Bordillo', T((1 if i % 2 else -1) * (r0 + .045), s * (gr / 2 + .010), -.02 + .105 * (i // 2)), uv=1.6, ao=.9)
        p.pon(bm_caja(2 * an + .1, .10, .045, .010, 1, 12), 'M_Bordillo', T(0, s * (gr / 2 + .02), zd + .01), uv=1.2)
        for i in range(26): p.pon(bm_caja(.145, .075, .08, .010, 1), 'M_Piedra', T(-an + .08 + .15 * i, s * (gr / 2 + .015), zd + .062), uv=1.6, ao=rnd.uniform(.7, 1), desfase=(rnd.random(), 0))
        p.pon(bm_caja(2 * an + .1, .10, .030, .008, 1, 12), 'M_Bordillo', T(0, s * (gr / 2 + .015), zd + .115), uv=1.2)
        for x in (-1.55, -.52, .52, 1.55): p.pon(bm_caja(.13, .13, .30, .010, 1), 'M_Piedra', T(x, s * (gr / 2 + .02), zd + .12), uv=1.6); p.pon(bm_caja(.155, .155, .035, .010, 1), 'M_Bordillo', T(x, s * (gr / 2 + .02), zd + .285), uv=1.5); C.farolito(p, x, s * (gr / 2 + .02), zd + .300, 1.5); luz('POINT', MP @ Vector((x, s * (gr / 2 + .02 - s * .10) - .06, zd + .40)), 2.3, '#FF9A3C', .03)
    listo(p).matrix_world = MP; V = Pieza('Verde')
    for i, (x, z, r) in enumerate(((-1.5, .95, .20), (-1.2, 1.05, .16), (1.45, 1.0, .22), (1.05, .75, .13), (-.95, .25, .14), (1.2, .30, .18), (-1.45, .45, .20))): D.mata(V, (x, -gr / 2 - .05, z), r, 9, 30 + i, .5)
    listo(V).matrix_world = MP
    noche('#14285A', '#3C74C8', .70, 1.9, (.55, -.35, -.70)); luz('AREA', (-1.9, -3.2, 2.6), 60, '#FFC890', 1.0, mira=(-.3, .4, .4)); luz('AREA', (2.2, -3.0, 3.4), 60, '#8FBCFF', 1.6, mira=(.2, 1.0, .8)); k = min(range(len(AB)), key=lambda i: abs(AB[i].y - .20)); d = (AB[k + 4] - AB[k - 4]).normalized(); MBu = T(AB[k].x, AB[k].y, AB[k].z + .008) @ rz(rumbo(d.x, d.y)); bus(MBu, 16); luz('POINT', MP @ Vector((0, 0, .75)), 2.5, '#FFB060', .1)
    # poste con dos flechas: la del mar lleva olas, la de la casa una casita. Sin letras
    px_, py_ = 1.12, .10; zp = su.h(px_, py_); M0 = T(px_, py_, zp); ta = L.madera('flecha', '#7A4A24', '#C48A4E', 0, 1.4, .5, .3); po = L.madera('poste flecha', '#4A2A16', '#7E5230', 2, 1.2, .6, .2); malla(bm_tubo([(0, 0, -.1), (.006, 0, .55), (0, 0, 1.16)], .030, 12, escala=[1.15, 1, .9]), po, M0); bl = im('pintura flecha', '#F6EBD2', 0, .6, .1, '#F6EBD2', .06)
    for z, g, s, co in ((1.00, 12, -1, '#2E77C8'), (.76, -14, 1, '#E0641E')):
        M = M0 @ T(0, -.030, z) @ rz(g) @ R('X', 90); fl = [(-.13, -.085), (.30, -.085), (.415, 0), (.30, .085), (-.13, .085)]; fl = [(s * x, y) for x, y in fl]; fl = fl if s > 0 else fl[::-1]; placa(redondea(fl, .012, 4), .030, .006, ta, M); dentro_ = [(s * x, y) for x, y in ((-.112, -.066), (.290, -.066), (.385, 0), (.290, .066), (-.112, .066))]; dentro_ = dentro_ if s > 0 else dentro_[::-1]; placa(dentro_, .010, .003, im('placa' + co, co, 0, .5, .3, None, .08), M @ T(0, 0, .024))
        if s < 0: [tubo(suave([(-.27 + .052 * i, y + (.014 if i % 2 else -.014), .038) for i in range(7)], 5), .0075, bl, M, 8) for y in (-.028, .006, .040)]
        else: placa([(.02, -.045), (.16, -.045), (.16, .010), (.185, .010), (.09, .060), (-.005, .010), (.02, .010)], .008, .002, bl, M @ T(0, 0, .033)); placa([(.070, -.045), (.108, -.045), (.108, -.008), (.070, -.008)], .004, .001, im('ventanita', '#FFC860', 0, .5, 0, '#FFB030', 1.2, 0), M @ T(0, 0, .040))
        for x in (-.03, .03): malla(bm_torno([(0, 0), (.009, 0), (.007, .005), (0, .006)][::-1], 12), im('clavo f', '#2A2420', .8, .4, .1), M @ T(x, .07, .030))
    luz('SPOT', (.55, -2.3, 2.3), 34, '#FFD09A', .1, mira=(px_, py_, zp + .80), cono=28); siembra(su, 'piedra', 12, (px_ - .12, px_ + .12, py_ - .12, py_ + .12), (.05, .09), 8, None, .0, .3)
    lamina_agua(-90, 4, 13, 260, -.62, m_rio('mar', '#1A5590', .14, (.5, 2.2), .55, 0, .06)); luna_reflejo((-19.5, 60, 9.5), 2.4, 20); lej = lambda x, y, z: np.abs((x - .05) * .259 + (y - 1.55) * .966) > .50; siembra(su, 'pasto', 9000, (-4.2, 4.2, -1.2, 5), (.09, .20), 4, lej, .42); siembra(su, 'mata', 190, (-4, 4.5, -1.4, 4), (.16, .34), 5, lambda x, y, z: lej(x, y, z) & ((np.abs(x) > 1.3) | (y > 2.4)), .52); siembra(su, 'flores', 90, (-3.4, 3.6, -1.0, 2.6), (.10, .24), 18, lambda x, y, z: lej(x, y, z) & (np.hypot(x - 1.12, y - .1) > .35), .50, .1); siembra(su, 'cafeto', 46, (-3.6, -1.35, -.8, .9), (.24, .38), 19, lej, .62); siembra(su, 'cafeto', 70, (1.75, 5, -1.2, 3.2), (.30, .46), 9, lej, .62); arboleda(su, 1500, (-7, 8, 2.4, 11), (.35, .75), 6, lambda x, y, z: (z > -.15) & ((x > .9) | (x < -1.5)), .72); bosque_lejos(su, 7000, 10, 50, filtro=lambda x, y, z: z > -.4)
    palma('A', -2.05, 3.0, su.h(-2.05, 3.0), .62, 10); palma('C', 2.75, 2.8, su.h(2.75, 2.8), .72, 70); palma('B', 3.4, 3.8, su.h(3.4, 3.8), .72, 130); luces_en([(.600, .800), (.645, .850), (.660, .775), (.705, .880), (.742, .815), (.785, .900), (.815, .845), (.862, .925), (.900, .860), (.935, .905), (.955, .820), (.690, .730)], .012, 14)
    casa(T(3.05, 7.6, su.h(3.05, 7.6)) @ rz(-18) @ S(.85), 1.4, 1, 'M_P_Rojo', 6, k=5, flores=False); z_ = {}
    c, z = dibuja('X05'); ce = cielo(.80, 52, luna=(.215, .915, .034), cubre=-.06); rgb, so = compon(c, z, ce, (8, 36, .80, '#3468BC'), [(.0, .40, .50, '#6F9FE0', 7.5, 11, 5, 3.0), (1.2, 1.0, .55, '#6596DC', 13, 21, 9, 3.0)])
    rgb = destello(rgb, z, -.62, .215, .075, .95, ymin=12, base=.16)
    q = MBu @ Vector((0, .52, .17)); rgb = haz(rgb, tuple(q), tuple(MBu @ Vector((.05, 2.3, .12))), .015, .085, '#FFD590', .30); rgb = halo(rgb, (3.05, 7.4, su.h(3.05, 7.6) + .35), .060, '#FFA040', .40); acaba('X05', rgb, so, 1.05)

# ------------------------------------------------------------------ X06 · El cerro de la antena: sobre el mar de nubes, sin radio
def mar_nubes(rgb, z, zc, esc, sem, claro, oscuro, hacia=(.5, .4), denso=1.6, cubre=.0):
    h, w = z.shape; D_ = rayos(h, w); cz = CAM['M'][2, 3]; t = np.where(D_[..., 2] < -2e-3, (zc - cz) / np.minimum(D_[..., 2], -2e-3), 1e6); X = CAM['M'][:3, 3] + D_ * np.minimum(t, 400)[..., None]; x, y = X[..., 0] / esc, X[..., 1] / esc; bo = lambda u, v: 1 - 1.9 * np.abs(fr(u + .5 * fr(u * .7, v * .7, sem + 9, 2), v + .5 * fr(u * .7, v * .7, sem + 4, 2), sem, 4)); a = bo(x, y); b = bo(x + hacia[0] * .13, y + hacia[1] * .13); lz = np.clip(.34 + (a - b) * 1.5 + (a - .55) * .55, 0, 1); le = np.exp(-np.maximum(t - 6, 0) / 34); lz = lz * le + .58 * (1 - le); co = hl(oscuro) * (1 - lz[..., None]) + hl(claro) * lz[..., None]; al = np.clip(1 - np.exp(-np.maximum(np.minimum(z, 400) - t, 0) * denso), 0, 1) * sm(.05 - cubre, .40 - cubre, a) * (t < 399); al = np.where(t > 30, 1 - (1 - al) * .3, al) * (D_[..., 2] < -2e-3) * (z > t); al = al * sm(0, 1, (t - 3.2) / 3); return rgb * (1 - al[..., None]) + co * al[..., None], al
def antena(M, H=2.7):
    """torre de celosia triangular pintada a franjas, con platos y baliza"""
    ro, bl, hi = im('torre roja', '#C8321E', .2, .45, .3), im('torre blanca', '#EDE9E0', .2, .45, .3), im('hierro torre', '#39404C', .7, .45, .2); n = 12; R_ = lambda z: .30 * (1 - z / H) ** .9 + .035; E = lambda z, i: Vector((R_(z) * math.cos(2.0944 * i + .5), R_(z) * math.sin(2.0944 * i + .5), z))
    for k in range(n):
        z0, z1 = H * (1 - (1 - k / n) ** 1.0), H * (k + 1) / n; m = ro if (k // 2) % 2 == 0 else bl
        for i in range(3): tubo([E(z0, i), E(z1, i)], .013 * (1 - .4 * k / n), m, M, 8); tubo([E(z0, i), E(z1, (i + 1) % 3)], .006, m, M, 6); tubo([E(z0, (i + 1) % 3), E(z1, i)], .006, m, M, 6); tubo([E(z1, i), E(z1, (i + 1) % 3)], .007, m, M, 6)
    for i in range(3): caja(.14, .14, .06, .008, im('zapata', '#8D8A86', 0, .7, .1, tex='Concreto_C.png', escala=3), M @ T(*E(0, i)) @ T(0, 0, -.01))
    for z, g, r in ((H * .62, 205, .17), (H * .74, 330, .13), (H * .50, 262, .11)):
        Q = M @ T(0, 0, z) @ rz(g) @ T(0, R_(z) + .07, 0) @ R('X', -84); malla(bm_torno([(r * math.sin(a), r * .42 * (1 - math.cos(a)) * 1.9) for a in (1.15 * i / 10 for i in range(11))][::-1] + [(r * math.sin(a) * .98, r * .42 * (1 - math.cos(a)) * 1.9 + .006) for a in (1.15 * i / 10 for i in range(11))], 36), bl, Q, ang=180); tubo([(0, 0, 0), (0, 0, r * .75)], .006, hi, Q, 6); malla(bm_torno([(0, 0), (.018, 0), (.018, .03), (0, .03)][::-1], 12), hi, Q @ T(0, 0, r * .72)); tubo([(0, 0, 0), (0, 0, -.07)], .012, hi, Q, 8)
    tubo([(0, 0, H - .05), (0, 0, H + .28)], .008, hi, M, 8); malla(I.esfera(.034, 20), im('baliza', '#FF3A22', 0, .3, .5, '#FF2410', 12, 0), M @ T(0, 0, H + .05)); malla(I.esfera(.016, 14), im('baliza', '#FF3A22', 0, .3, .5, '#FF2410', 12, 0), M @ T(.0, 0, H + .29)); malla(I.esfera(.018, 14), im('baliza', '#FF3A22', 0, .3, .5, '#FF2410', 12, 0), M @ T(*(E(H * .5, 1) * 1.0)))
    for i in range(3): a = 2.0944 * i + .5; tubo([(R_(H * .78) * math.cos(a), R_(H * .78) * math.sin(a), H * .78), (1.25 * math.cos(a), 1.25 * math.sin(a), -.25)], .0028, hi, M, 5)
    luz('POINT', M @ Vector((-.02, -.10, H + .06)), 9, '#FF2A14', .04); return M @ Vector((0, 0, H + .05))
def X06():
    cam((.05, -3.05, 1.18), fov=47, hor=.36); A = Vector((.62, 2.15, 0))
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); d = np.hypot((x - .35) / 1.72, (y - 1.75) / 1.10); z = -1.6 + 2.72 * np.exp(-(d / 1.58) ** 2.9) * (1 + .05 * fr(x * 1.5, y * 1.5, 2)); z = z + .10 * fr(x * 1.8, y * 1.8, 4) * S_(.5, 1.4, d) + 1.75 * S_(-1.0, -3.6, y + .5 * x); return np.maximum(z, -1.6) + lejanias(x, y, 22, .72)
    su = Suelo(f); V = camino([(-3.2, -2.6), (-1.75, -1.35), (-1.15, -.15), (-1.30, .75), (-.72, 1.50), (.0, 1.78)], cota=su); su.camino(V, .34, .45); cima = su.h(.45, 2.0); su.camino([Vector((.45 + .55 * math.cos(a), 2.0 + .30 * math.sin(a), cima)) for a in np.linspace(0, 6.28, 30)] + [Vector((.45 + x, 2.0, cima)) for x in (-.3, 0, .3)], .30, .40); terreno(su, sem=6, c=('#1B4038', '#3C6E48')); carretera(V, .27, vieja=.8, charcos=.35, sem=5)
    noche('#1A2460', '#3A55B8', .48, 1.35, (-.62, -.45, -.62), '#A6B8FF'); luz('AREA', (-2.4, -2.8, 2.6), 150, '#9DB2FF', 1.8, mira=(0, .6, .7)); A.z = su.h(A.x, A.y); ba = antena(T(*A) @ rz(15), 2.16)
    # caseta del guarda
    p = Pieza('Caseta'); p.pon(bm_caja(.62, .46, .40, 0, 1, 5), 'M_P_MuroCal', T(0, 0, .20), uv=1.3); p.pon(bm_caja(.64, .48, .09, .004, 1, 3), 'M_P_Azul', T(0, 0, .05), uv=1.3); F2.tejado(p, (-.38, -.32, .40), (.38, -.32, .40), (-.38, 0, .56), (.38, 0, .56), sem=3); F2.tejado(p, (.38, .32, .40), (-.38, .32, .40), (.38, .001, .56), (-.38, .001, .56), sem=4); F2.cumbrera(p, (-.38, 0, .565), (.38, 0, .565), .030)
    bm = bmesh.new(); [bm.faces.new([bm.verts.new((x, y, z)) for y, z in ((-.23, .40), (.23, .40), (0, .545))]) for x in (-.31, .31)]; p.pon(bm, 'M_P_MuroCal', uv=1.3); F2.puerta_doble(p, -.13, -.238, .0, .17, .31); F2.ventanal(p, .14, -.236, .13, .15, .20); zl = F2.farol_colgante(p, .0, -.30, .42, 1.1, .03); MC = T(1.30, 1.88, su.h(1.30, 1.88) - .015) @ rz(-14); listo(p).matrix_world = MC; luz('POINT', MC @ Vector((0, -.36, zl - .03)), 4.2, '#FF9A3C', .03)
    MBu = T(-.36, 1.56, su.h(-.36, 1.56) + .012) @ rz(rumbo(-.80, -.62)) @ R('X', 0); bus(MBu, 8); mate = L.m_piedra('roca cerro', '#252C40', '#5E6788', .75); mate.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0; mate.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .25; rocas(su, 40, [(-.5, .35, .16, .7), (.25, .55, .22, .7), (1.0, .9, .18, .7), (1.7, .7, .26, .7), (-1.9, .2, .24, .7), (.6, .0, .12, .6), (2.1, 1.4, .22, .8), (-.1, .9, .10, .6), (.9, -.75, .16, .6), (-.15, -1.2, .12, .6)], mate); siembra(su, 'mata', 60, (-1.3, 2.2, -1.6, .9), (.12, .26), 16, None, .42)
    siembra(su, 'pastoseco', 2600, (-3.6, 3.6, -2.6, 3), (.08, .17), 4, lambda x, y, z: z > -1.3, .34); siembra(su, 'pasto', 7000, (-3.6, 3.6, -2.6, 3), (.08, .17), 5, lambda x, y, z: z > -1.3, .34); siembra(su, 'flores', 34, (-1.6, 2.4, -1.3, 1.2), (.08, .17), 21, lambda x, y, z: z > -1.0, .40, .1); siembra(su, 'mata', 46, (-3, 3, -2.0, 1.2), (.14, .28), 6, None, .5); bosque_lejos(su, 5200, 6, 50, filtro=lambda x, y, z: z > -1.5); r = np.random.default_rng(12); n = 2600; y = 2.9 + 30 * r.random(n) ** 1.7; x = r.uniform(-1, 1, n) * (.66 * (y + 3.05) + .8); ok = (np.hypot((x - .35) / 2.60, (y - 1.75) / 1.75) > 1.0); x, y = x[ok], y[ok]; t_ = r.uniform(.7, 1.5, len(x)) * (.62 + .055 * y); L.siembra('nubes', [((a, b, -1.02 - .42 * c + .40 * float(rv(a * .35, b * .35, 5)) - .012 * b), c, r.uniform(0, 6.28)) for a, b, c in zip(x, y, t_)], hijo('nube')); y = r.uniform(-1.2, 3.0, 260); x = np.where(r.random(260) < .5, r.uniform(-4.2, -1.9, 260), r.uniform(2.3, 4.6, 260)); L.siembra('nubes2', [((a, b, -1.15 + .22 * float(rv(a * .6, b * .6, 8))), c, r.uniform(0, 6.28)) for a, b, c in zip(x, y, r.uniform(.5, .95, 260))], hijo('nube')); F = [(-.62, 1.05), (.1, 1.12), (.75, 1.15), (1.4, 1.2)]
    for a in F: mojon(a[0], a[1], su.h(*a), 10, .85)
    c, z = dibuja('X06'); ce = cielo(.36, 61, dict(bajo='#5B6FCB', medio='#3346A8', alto='#1B2A78', cenit='#0A1240', nub=('#141C58', '#3A4BA6', '#7E90E0'), orla='#8C9BE6'), estrellas=380, cubre=-.22, via=(.36, .72, 58, .13)); rgb, so = compon(c, z, ce, (7, 26, .80, '#4658B8'), [(-.55, .30, .80, '#8E9DEA', 5.5, 12, 5, 3.0), (-.3, .9, .80, '#8797E6', 12, 22, 9, 3.0)]); rgb, al = mar_nubes(rgb, z, -1.0, 2.6, 3, '#A9B5F4', '#3C4BA6', (-.6, .3), 1.2, .40); so = so * (1 - al[..., None])
    rgb = halo(rgb, tuple(ba), .062, '#FF2A14', .32, .26); rgb = halo(rgb, tuple(A + Vector((0, 0, 1.08))), .02, '#FF2A14', .25); acaba('X06', rgb, so, 1.1, sat=1.14)

# ------------------------------------------------------------------ X07 · El farol azul: prendido toda la noche en el porton
def X07():
    cam((-.04, -2.10, .70), fov=35, hor=.46); P0 = Vector((-.46, -.42, 0)); Q0 = Vector((-.135, -.46, .665))
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); z = .03 * fr(x * 1.6, y * 1.6, 2) + .62 * S_(.5, 3.3, y) * (1 + .2 * fr(x * .6, y * .6, 3)); z = z + 1.1 * S_(3.6, 8, y) * (1 + .6 * fr(x * .35, y * .3, 8)) * S_(-4, 3, -x); return z + lejanias(x, y, 33, .85)
    su = Suelo(f); W = camino([(.42, -2.4), (.30, -.9), (.62, .3), (.42, 1.4), (.78, 2.3), (.80, 2.75)], cota=su); su.camino(W, .16, .3); terreno(su, sem=7, fino=.08); carretera(W, .15, guion=False, borde=True, sem=8, mat=L.m_piedra('sendero', '#5A4434', '#A88A66', .55)); P0.z = su.h(P0.x, P0.y)
    noche('#101F4C', '#2E5AB0', .46, .80, (.60, -.45, -.62)); az = '#2E7BFF'; po = L.madera('poste', '#4A2A16', '#86572F', 2, 1.6, .55, .25); hi = im('hierro forjado', '#23211F', .75, .42, .25)
    malla(bm_tubo([P0 + Vector((0, 0, -.1)), P0 + Vector((.006, 0, .5)), P0 + Vector((0, 0, 1.02))], .045, 14, escala=[1.1, 1, .95]), po); malla(bm_torno([(.058, 0), (.058, .016), (.034, .05), (0, .066)][::-1], 20), hi, T(P0.x, P0.y, P0.z + 1.00)); [malla(bm_torno([(.050, 0), (.054, .004), (.054, .026), (.050, .030)], 24), hi, T(P0.x, P0.y, P0.z + z)) for z in (.26, .84)]
    g = Vector((P0.x, P0.y - .0, .93)); tubo(suave([g, g + Vector((.12, -.01, .045)), g + Vector((.25, -.03, .04)), Q0 + Vector((0, 0, .30)), Q0 + Vector((.028, 0, .262)), Q0 + Vector((.010, 0, .236))], 8), .0095, hi, None, 12); tubo(suave([g + Vector((.01, 0, -.17)), g + Vector((.10, -.01, -.13)), g + Vector((.17, -.02, -.02)), g + Vector((.22, -.025, .04))], 8), .0070, hi, None, 10)
    tubo(suave([g + Vector((.055, -.01, -.05)) + Vector((math.cos(a) * r, 0, math.sin(a) * r)) for a, r in ((i * .5, .040 - .0022 * i) for i in range(15))], 4), .0052, hi, None, 8)
    # el farol: hierro, seis vidrios azules y la llama adentro
    v = bpy.data.materials.new('vidrio azul'); v.use_nodes = True; nt = v.node_tree; N, K = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; tc = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Object'], s.inputs[0]); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (0, 0, .02); mp.inputs['Scale'].default_value = (.9, .9, 1.15); K(tc.outputs['Object'], mp.inputs[0]); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; r = N('ShaderNodeValToRGB'); K(lw.outputs['Facing'], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (*hl('#9CCBFF'), 1); e[0].position = .0; e[1].color = (*hl('#0B3FD0'), 1); e[1].position = .75; x_ = e.new(.22); x_.color = (*hl('#2F7BFF'), 1); K(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .80; b.inputs['Base Color'].default_value = (*hl('#1E5BE0'), 1); b.inputs['Roughness'].default_value = .12
    F = T(*Q0); k = 1.0; malla(bm_torno([(.050, -.092), (.072, .050)], 6), v, F @ rz(0), ang=25, nombre='vidrio'); malla(bm_torno([(0, -.118), (.020, -.116), (.026, -.108), (.056, -.104), (.060, -.096), (.054, -.088), (0, -.088)][::-1], 6), hi, F, ang=25)
    malla(bm_torno([(0, .050), (.078, .050), (.086, .056), (.086, .064), (.070, .074), (.044, .110), (.036, .116), (.036, .134), (.046, .138), (.040, .150), (.016, .170), (.010, .178), (0, .178)][::-1], 6), hi, F, ang=25); tubo([Q0 + Vector((.016 * math.cos(a), 0, .192 + .016 * math.sin(a))) for a in np.linspace(0, 6.28, 20)][:-1], .0042, hi, None, 8, True); [tubo([Q0 + Vector((0, .0, .208)), Q0 + Vector((0, 0, .240))], .0036, hi, None, 8)]
    for i in range(6): a = math.pi * i / 3; tubo([Q0 + Vector((.0505 * math.cos(a), .0505 * math.sin(a), -.094)), Q0 + Vector((.0735 * math.cos(a), .0735 * math.sin(a), .052))], .0050, hi, None, 8); a2 = a + math.pi / 6; tubo([Q0 + Vector((.053 * math.cos(a2), .053 * math.sin(a2), -.094)), Q0 + Vector((.0655 * math.cos(a2), .0655 * math.sin(a2), .052))], .0022, hi, None, 6)
    luz('POINT', Q0 + Vector((.03, -.16, -.02)), 2.6, az, .05); luz('POINT', Q0 + Vector((.16, .06, -.04)), 2.8, az, .05); luz('POINT', Q0 + Vector((-.14, .02, -.04)), 1.4, az, .04); luz('SPOT', Q0 + Vector((0, 0, -.13)), 7, az, .05, mira=Q0 + Vector((.05, .0, -1)), cono=150)
    # porton de madera entreabierto, cerca y bugambilia
    for x in (.92,): malla(bm_tubo([(x, -.30, -.1), (x, -.30, .74)], .040, 14), po)
    p = Pieza('Porton'); [p.pon(bm_caja(.46, .020, .050, .005, 1, 3), 'M_Madera', T(.23, 0, z), uv=2, desfase=(z, 0)) for z in (.10, .25, .40, .54)]; [p.pon(bm_caja(.048, .030, .56, .005, 1, 3), 'M_Madera', T(x, -.006, .31), uv=2) for x in (.02, .44)]; p.pon(bm_caja(.60, .018, .044, .005, 1, 3), 'M_Madera', T(.23, -.020, .32) @ R('Y', -44), uv=2); listo(p).matrix_world = T(.88, -.30, .02) @ rz(132)
    for x0 in (-1.46, -2.46): I.trae('R13_F2_Cerca', T(x0 + .50, -.36, su.h(x0 + .5, -.36)) @ S(1, 1, 1.35))
    for x0 in (1.42, 2.42): I.trae('R13_F2_Cerca', T(x0, -.26, su.h(x0, -.26)) @ S(1, 1, 1.35))
    p = Pieza('Bugambilia'); rnd = random.Random(7); [D.bugambilia(p, (P0.x + rnd.uniform(-.07, .05), P0.y - .02 + rnd.uniform(-.04, .04), P0.z + .06 + .095 * i), .075 + .03 * math.sin(i * 1.3) ** 2, 15, 40 + i, 16) for i in range(9)]; [D.bugambilia(p, (P0.x - .13 - .12 * i, P0.y + .03, .40 + .05 * math.sin(i * 2)), .10, 14, 60 + i, 16) for i in range(5)]; listo(p); I.trae('R13_F2_Roca_Grande', T(-1.05, .55, su.h(-1.05, .55) - .05) @ S(.6))
    M = T(.82, 3.35, su.h(.82, 3.2)) @ rz(-5) @ S(.98); q = casa(M, 1.55, 1, 'M_P_Azul', 4, oscuras=((0, 0), (0, 1), (0, 2)), k=.0, faroles=(), chimenea=-.5); luz('POINT', M @ Vector((.57, -.30, .34)), 1.4, '#FFA040', .04); siembra(su, 'pasto', 6500, (-2.6, 2.6, -1.4, 3.6), (.05, .11), 4, None, .18, hunde=.02); siembra(su, 'mata', 60, (-2.4, 2.4, -.6, 2.6), (.10, .24), 6, None, .34); siembra(su, 'cafeto', 70, (-3.2, 3.4, .3, 3.6), (.26, .40), 9, lambda x, y, z: (np.abs(x - .8) > 1.05) | (y < 2.2), .42)
    arboleda(su, 900, (-6, 6, 4.2, 9), (.35, .7), 6, None, .6); bosque_lejos(su, 6000, 8, 50); palma('A', -.62, 5.2, su.h(-.62, 5.2), .50, 10); palma('B', -1.25, 5.8, su.h(-1.25, 5.8), .55, 100); palma('C', 2.05, 4.9, su.h(2.05, 4.9), .50, 200); luces_en([(.275, .655), (.315, .600), (.345, .668), (.385, .615), (.415, .650), (.445, .590), (.298, .555), (.372, .560), (.470, .640), (.045, .640), (.090, .590), (.030, .570), (.962, .640), (.935, .590)], .017, 12)
    c, z = dibuja('X07'); ce = cielo(.46, 71, cubre=.0, estrellas=150); rgb, so = compon(c, z, ce, (5.2, 24, .84, '#2A55A8'), [(.35, .5, .55, '#5584CC', 4.8, 8, 5, 3.0), (1.6, 1.0, .5, '#5A8AD6', 10, 18, 9, 3.2)]); so = lejos_suave(so, z, 2.9, .0032); rgb = lejos_suave(rgb, z, 2.9, .0026); rgb = halo(rgb, tuple(Q0), .110, '#3A86FF', .30, .5); rgb = halo(rgb, tuple(Q0), .30, '#1F55E0', .14, .4); acaba('X07', rgb, so, 1.0, 1.05, sat=1.12)

# ------------------------------------------------------------------ X08 · La carretera vieja: las curvas vistas desde arriba y, al fondo, las ventanas de la terminal
def X08():
    cam((.0, -5.1, 6.3), fov=42, incl=-31.5); am = lambda t: 1.55 + .035 * t
    def f(x, y): x, y = np.asarray(x, float), np.asarray(y, float); z = 3.0 * (1 - S_(-4.6, 9.6, y)) + .16 * fr(x * .8, y * .8, 2) * S_(.2, 1.5, np.abs(x) - .3); z = z + (1.9 + .9 * fr(x * .5, y * .4, 7)) * S_(2.3, 4.8, np.abs(x) - .05 * y) * S_(12.5, 8.5, y); return z + lejanias(x, y + 1.5, 44, .95) * S_(13, 18, y) + .05 * fr(x * 2, y * 2, 5)
    su = Suelo(f); T_ = np.linspace(-1.2, 24.5, 110); V = camino([(am(t) * math.sin(t + .9) * (1 if t < 22 else max(0, 1 - (t - 22) / 2.5)) + .25 * math.sin(t * .37), -2.55 + .455 * t) for t in T_], 4, su); su.camino(V, .30, .30); terreno(su, -4.2, 10, sem=8, fino=.09, base=3.4, ancho=.52); t, l = carretera(V, .235, vieja=1.0, charcos=.6, sem=6); noche('#14285A', '#3B70C4', .52, 1.35, (.62, -.30, -.62))
    for i in range(6, len(V) - 6, 9):                                           # mojones por el lado de afuera de cada curva
        cu = t[i - 5].x * t[i + 5].y - t[i - 5].y * t[i + 5].x
        if abs(cu) > .10: q = V[i] - l[i] * math.copysign(.335, cu); mojon(q.x, q.y, q.z - .02, math.degrees(math.atan2(t[i].y, t[i].x)), .85)
    k = min(range(len(V)), key=lambda i: (V[i].x + .35) ** 2 + (V[i].y - .55) ** 2); d = t[k]; s = 1 if d.x < 0 else 1; incl = math.degrees(math.asin(d.z)); MBu = T(*V[k]) @ T(0, 0, .012) @ rz(rumbo(d.x, d.y)) @ R('X', incl); bus(MBu, 16)
    zt = 0; MTe = T(.55, 10.9, su.h(.55, 10.9) + .01) @ rz(-12) @ S(1.5); I.trae('R13_L_Terminal', MTe); [luz('POINT', MTe @ Vector((s * .52, -.47, .60)), 22, '#FF9A3C', .05) for s in (-1, 1)]; luz('AREA', MTe @ Vector((0, -.9, .9)), 40, '#FFA850', 1.4, mira=MTe @ Vector((0, -.7, 0))); caja(5.2, 2.4, .05, .01, im('plaza', '#3A3F4C', 0, .35, .6, tex='Adoquin_C.png', escala=14), T(.45, 10.4, su.h(.5, 10.2) - .01) @ rz(-12)); r = random.Random(5); cs = bpy.data.objects
    with bpy.data.libraries.load(f'{BLEND}/R13_Deco.blend') as (a, b): b.objects = ['Deco_Casita']
    cas = b.objects[0]; me = cas.data
    for i, (x, y, g) in enumerate(((-2.1, 10.6, 30), (-3.0, 11.9, 12), (-1.35, 12.8, 5), (2.85, 11.3, -35), (3.7, 12.4, -20), (2.0, 13.2, -8), (-4.2, 10.4, 38), (4.9, 10.9, -42), (.4, 13.8, 0), (-2.6, 14.2, 10))): o = une(bpy.data.objects.new('casita', me)); Mq = T(x, y, su.h(x, y)) @ rz(g) @ S(1.35); o.matrix_world = Mq; luz('POINT', Mq @ Vector((.13, -.22, .28)), 5, '#FF9A3C', .03)
    lu = im('luz lejana', '#FFD080', 0, .5, 0, '#FFB648', 13, 0); [malla(I.esfera(.040, 8), lu, T(x, y, su.h(x, y) + r.uniform(.2, .45)), ang=180) for x, y in ((r.uniform(-7, 7), r.uniform(10.5, 17)) for _ in range(40))]
    siembra(su, 'pasto', 8500, (-5, 5, -3.2, 7), (.07, .14), 4, None, .30); siembra(su, 'piedra', 500, (-3, 3, -3, 7), (.02, .09), 3, lambda x, y, z: su.dist(x, y) < .52, .29, .25); siembra(su, 'mata', 220, (-4, 4, -3, 6), (.14, .30), 5, None, .42); siembra(su, 'cafeto', 190, (-4, 4, -2.4, 7), (.24, .40), 9, None, .46); arboleda(su, 1700, (-8, 8, -2.6, 10), (.35, .70), 6, lambda x, y, z: np.abs(x) > 2.25 + .04 * y, .55); arboleda(su, 90, (-2.2, 2.2, -2.2, 8.5), (.22, .34), 7, None, .55); bosque_lejos(su, 8000, 13.5, 52, filtro=lambda x, y, z: True)
    for n, x, y, e, g in (('A', -2.45, -.4, .50, 10), ('C', 2.65, 1.4, .52, 60), ('B', -2.85, 3.6, .55, 110), ('A', 3.2, 5.2, .6, 20), ('C', -3.3, 7.0, .6, 200)): palma(n, x, y, su.h(x, y), e, g)
    for i in range(8, len(V) - 8):                                              # un farol por fuera de cada curva: dibujan la S
        if abs(V[i].x) > 1.2 and abs(V[i].x) >= max(abs(V[i - 1].x), abs(V[i + 1].x)): x, y = V[i].x + math.copysign(.40, V[i].x), V[i].y; farol_pie(x, y, su.h(x, y), .62, 3.4, 40 * i)
    c, z = dibuja('X08'); ho = CAM['hor']; ce = cielo(ho, 81, cubre=.04, estrellas=60); rgb, so = compon(c, z, ce, (9, 46, .82, '#3567BA'), [(.0, .50, .42, '#6C9CDE', 9.5, 14, 5, 3.0), (.4, 1.1, .60, '#6F9FE2', 15, 22, 9, 3.2)])
    q = MBu @ Vector((0, .52, .17)); rgb = haz(rgb, tuple(q), tuple(MBu @ Vector((0, 2.1, .02))), .010, .070, '#FFD590', .34); rgb = halo(rgb, tuple(MTe @ Vector((0, -.4, .5))), .075, '#FFA040', .26); rgb = halo(rgb, tuple(MTe @ Vector((0, -.4, .5))), .22, '#FF9A40', .09); acaba('X08', rgb, so, 1.05, .95)

# ------------------------------------------------------------------ X09 · El paso del rio: el bus espera en la orilla; el planchon y la otra orilla prendidos
def X09():
    cam((-.15, -3.25, 1.12), fov=42, hor=.665); za = -.11; yb = lambda x: -.28 - 1.35 * S_(-.35, .75, x) + .07 * np.sin(x * 4.2); yl = lambda x: 4.15 + .22 * np.sin(x * .9 + 1) + .10 * np.sin(x * 2.3)
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); ca = .075 + .035 * fr(x * 1.8, y * 1.8, 2) - .55 * S_(-.10, .34, y - yb(x)); le = S_(-.35, .30, y - yl(x)); z = ca * (1 - S_(2, 3, y)) + S_(2, 3, y) * (-.5 + .62 * le); z = z + (.85 + .6 * fr(x * .4, y * .35, 6)) * S_(5.6, 9.5, y) + .05 * fr(x * 2, y * 2, 3) * le; return z + lejanias(x, y, 55, .50)
    su = Suelo(f); V = camino([(-2.2, -4.2, .09), (-1.45, -2.4, .085), (-.98, -1.1, .07), (-.80, -.38, .035), (-.74, .05, -.10)], 12); su.camino(V, .36, .4); U = camino([(.88, 3.95, -.02), (1.0, 4.6, .12), (1.5, 5.6, .20), (3.2, 6.8, .7)], 12); su.camino(U, .3, .5); terreno(su, sem=9, c=('#23432E', '#3F6E3C')); carretera(V[:-9], .31, vieja=.9, charcos=.8, sem=7); ag = m_rio('rio crecido', '#0A2E4C', .05, (.8, 3.8), .9, .75, .05); lamina_agua(-30, 30, -5, 6.2, za, ag); luna_reflejo((-4.6, 62, 12.6), 2.4, 60)
    noche('#142A5C', '#3C74C8', .52, 1.20, (.35, -.70, -.55)); luz('AREA', (-2.2, -3.2, 1.9), 15, '#FFBE80', .9, mira=(-.9, -.8, .2)); MBu = T(-.83, -.66, .072) @ rz(rumbo(.30, 1)); bus(MBu, 9)
    # planchon con su cable
    p = Pieza('Planchon'); w = .52; rnd = random.Random(2)
    for i in range(13): p.pon(bm_caja(2 * w, .094, .030, .005, 1, 3), 'M_Madera', T(rnd.uniform(-.01, .01), -.60 + .10 * i, .085), uv=lambda co, n, i=i: (co.x * 1.1 + i * .37, ((i * 5) % 6 + .5) / 6 + co.z), ao=rnd.uniform(.7, 1))
    for x in (-.40, -.13, .13, .40): malla_ = p.pon(bm_tubo([(x, -.72, .040), (x, -.66, .020), (x, .66, .020), (x, .72, .040)], .062, 10, escala=[.8, 1, 1, .8]), 'M_P_Rojo' if abs(x) > .3 else 'M_P_Azul')
    for s in (-1, 1): chambrana(p, -.62, .62, 0, .10, .17, 'M_P_Ocre', .155) if False else None; [p.pon(bm_caja(.030, .030, .24, .004, 1), 'M_MaderaOscura', T(s * .49, y, .21), uv=2) for y in (-.56, -.19, .19, .56)]; p.pon(bm_tubo([(s * .49, -.60, .32), (s * .49, .60, .32)], .014, 6), 'M_Madera', uv=2); p.pon(bm_tubo([(s * .49, -.60, .20), (s * .49, .60, .20)], .010, 6), 'M_Madera', uv=2)
    C.farolito(p, -.49, -.56, .335, 1.6); C.farolito(p, .49, .56, .335, 1.6); MPl = T(.52, 1.45, za + .0) @ rz(-14); listo(p).matrix_world = MPl; [luz('POINT', MPl @ Vector(q), 3.2, '#FF9A3C', .03) for q in ((-.49, -.64, .40), (.49, .48, .40))]; hi = im('cable rio', '#20242C', .6, .5, .1); po = L.madera('torre rio', '#4A2A16', '#7E5230', 2, 1.2, .6, .2); To = [(2.35, -1.55), (1.62, 4.75)]; zt = 1.30
    for j, (x, y) in enumerate(To):
        h0 = su.h(x, y); [tubo([(x + s * .16, y, h0 - .3), (x + s * .035, y, zt)], .030, po, None, 10) for s in (-1, 1)]; [tubo([(x - .13 + .045 * i, y, h0 + .18 + .28 * i), (x + .13 - .045 * i, y, h0 + .18 + .28 * i)], .016, po, None, 8) for i in range(3)]; malla(bm_cilindro(.05, .05, .03, 20), hi, T(x, y, zt - .02) @ R('X', 90))
    a, b = Vector((*To[0], zt)), Vector((*To[1], zt)); tubo([a.lerp(b, i / 30) - Vector((0, 0, .95 * (i / 30) * (1 - i / 30))) for i in range(31)], .0085, hi, None, 6); m_ = a.lerp(b, .52) - Vector((0, 0, .95 * .52 * .48)); [tubo([m_, MPl @ Vector(q)], .0045, hi, None, 5) for q in ((.49, -.56, .32), (.49, .56, .32))]
    # otra orilla: muelle, farol y casas prendidas
    p = Pieza('Muelle'); [p.pon(bm_caja(.60, .085, .026, .004, 1), 'M_Madera', T(0, -.42 + .09 * i, .12), uv=2, ao=rnd.uniform(.7, 1)) for i in range(10)]; [p.pon(bm_cilindro(.026, .026, .60, 10), 'M_MaderaOscura', T(s * .28, y, .0)) for s in (-1, 1) for y in (-.40, 0, .38)]; C.farolito(p, -.28, -.40, .300, 1.8); C.farolito(p, .28, -.40, .300, 1.8); Mm = T(.90, 3.80, za + .04) @ rz(-8); listo(p).matrix_world = Mm; [luz('POINT', Mm @ Vector((s * .28, -.50, .36)), 4, '#FF9A3C', .03) for s in (-1, 1)]
    casa(T(2.30, 5.55, su.h(2.30, 5.3) - .02) @ rz(-16) @ S(1.05), 1.55, 2, 'M_P_Verde', 5, oscuras=((1, 0),), k=7); casa(T(-.55, 6.1, su.h(-.55, 5.9) - .02) @ rz(10) @ S(.92), 1.4, 1, 'M_P_Rojo', 8, k=6, flores=False); farol_pie(1.55, 4.55, su.h(1.55, 4.55), .75, 5)
    orp = [(-1.75, .10, .16), (-1.45, -.10, .11), (-1.98, -.25, .20), (-.40, -.50, .10), (-.22, -.78, .14), (.06, -1.15, .10), (.26, -1.55, .14), (-.34, -.95, .06), (.45, -1.75, .10), (-1.30, .16, .07), (.30, -.75, .12), (.95, -.85, .17), (1.35, .2, .12)]; rocas(su, 70, [(x, y, r, .62) for x, y, r in orp[:10]], L.m_piedra('penasco orilla', '#252E38', '#667080', .42)); pm = L.m_piedra('penasco mojado', '#1E2630', '#566070', .42); [malla(bm_roca(r, 81 + i, .6, 3), pm, T(x, y, za + r * .05) @ rz(60 * i), ang=45) for i, (x, y, r) in enumerate(orp[10:])]
    tr = L.madera('tronco', '#3A2414', '#6E4A2C', 0, 1.5, .5, .3); malla(bm_tubo([(-.5, 0, 0), (-.1, .03, .02), (.3, 0, .01), (.62, .05, .05)], .052, 12, escala=[1, 1.05, .9, .5]), tr, T(1.35, .75, za - .005) @ rz(24)); siembra(su, 'piedra', 420, (-2.6, .9, -2.4, .4), (.02, .06), 3, lambda x, y, z: np.abs(y - yb(x)) < .42, .36); siembra(su, 'pasto', 2600, (-3.6, .6, -2.4, .3), (.07, .15), 4, lambda x, y, z: z > .02, .38); siembra(su, 'mata', 46, (-3.4, -1.45, -2.0, .2), (.18, .38), 5, lambda x, y, z: z > 0, .46); siembra(su, 'pasto', 2200, (-6, 7, 4, 6.4), (.10, .20), 6, lambda x, y, z: z > .0, .35); arboleda(su, 2600, (-8, 9, 4.5, 10), (.36, .74), 7, lambda x, y, z: (z > .02) & (np.abs(x - 2.1) > 1.15 * (y < 6.4)) & (np.abs(x + .55) > .95 * (y < 6.9)), .5, que='suave'); bosque_lejos(su, 6500, 9.5, 50, que='suave')
    palma('A', .55, 5.6, su.h(.55, 5.6), .74, 30); palma('C', 1.05, 6.6, su.h(1.05, 6.6), .80, 130); palma('B', 3.55, 5.4, su.h(3.55, 5.4), .85, 220); palma('A', -2.9, 5.6, su.h(-2.9, 5.6), .62, 10); rama_marco((1.20, -2.10, .10), 125, .38, 1.1, 24, 5, .12)
    c, z = dibuja('X09', rebotes=7); ce = cielo(.665, 92, luna=(.425, .905, .034), cubre=.0, estrellas=90); rgb, so = compon(c, z, ce, (8.5, 34, .82, '#3567BA'), [(-.05, .28, .50, '#7FAEE6', 5.2, 8.0, 5, 3.4), (.4, .8, .55, '#6C9CDE', 9.5, 14, 9, 3.2)]); rgb = destello(rgb, z, -.11, .425, .050, .60, (2.6, 7.0), base=.05); rgb = halo(rgb, (2.2, 5.2, .6), .12, '#FFA040', .16); acaba('X09', rgb, so, 1.05)

# ------------------------------------------------------------------ X10 · La ultima curva: primera luz del dia, humo en la cocina
ALBA = dict(bajo='#FFB684', medio='#EE8C92', alto='#7A78C4', cenit='#2A4696', nub=('#5C4C90', '#D98098', '#FFD2A6'), orla='#FFD9A4')
def X10():
    cam((.10, -3.15, .86), fov=42, hor=.50)
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); d = np.hypot((x + .80) / 1.7, (y - 3.45) / 1.25); z = .04 * fr(x * 1.3, y * 1.3, 2) + .52 * S_(1.55, .70, d); z = z + (1.5 + .5 * fr(x * .6, y * .5, 5)) * S_(1.75, 4.0, x + .10 * y) * S_(-2.5, .5, y); z = z - 1.3 * S_(-1.1, -3.0, x + .22 * np.maximum(0, y)) * S_(6.5, 2, y); return z + lejanias(x, y, 66, .78) - .9 * S_(5, 9, y) * S_(2, -1, x)
    su = Suelo(f); V = camino([(-.95, -4.4), (-.62, -2.6), (.08, -1.25), (.98, -.35), (1.32, .65), (.92, 1.62), (.05, 2.12), (-.75, 2.32), (-1.9, 2.5), (-3.6, 3.2)], cota=su); su.camino(V, .38, .42); terreno(su, sem=10, c=('#2A4A2C', '#5E8A3C')); t, l = carretera(V, .32, charcos=.7, sem=9)
    cielo_luz('#E79C8C', '#5C80D4', .62); luz('SUN', (0, 0, 0), 2.1, '#FFB27C', .06, mira=(.42, -.86, -.20)); luz('SUN', (0, 0, 0), .35, '#8FB4FF', .3, mira=(-.4, .6, -.7)); luz('AREA', (-.6, -3.6, 2.2), 10, '#FFD2A0', 1.2, mira=(.4, -.4, .2)); M = T(-.82, 3.45, su.h(-.82, 3.3) + .01) @ rz(7) @ S(1.18); q = casa(M, 1.75, 1, 'M_P_Rojo', 11, k=3.2, det=2, chimenea=.62); luz('AREA', M @ Vector((.64, -.20, .33)), 3, '#FFA040', .2, mira=M @ Vector((.64, -1.2, 0)))
    k = min(range(len(V)), key=lambda i: (V[i].x - .86) ** 2 + (V[i].y + .46) ** 2); d = t[k]; MBu = T(V[k].x, V[k].y, V[k].z + .008) @ rz(rumbo(d.x, d.y)); bus(MBu, 9)
    for i in range(20, len(V) - 30, 7):
        cu = t[i - 5].x * t[i + 5].y - t[i - 5].y * t[i + 5].x
        if abs(cu) > .10 and V[i].y > -1.6: s = V[i] - l[i] * math.copysign(.43, cu); mojon(s.x, s.y, su.h(s.x, s.y), math.degrees(math.atan2(t[i].y, t[i].x)), 1.0)
    surcos(su, 4.6, 1.0, [1.1 + .16 * i for i in range(16)], 95, 265, 1.0, 1.25, .18, .10, lambda x, y, z: (z > .10) & (x > 1.6), 4); siembra(su, 'pasto', 4200, (-4, 4, -2.6, 5), (.07, .14), 4, None, .38); siembra(su, 'flores', 70, (-2.2, 2.2, -1.6, 2.9), (.10, .22), 8, lambda x, y, z: z > -.2, .46, .1); siembra(su, 'mata', 90, (-3.6, 3.6, -1.6, 4.4), (.14, .30), 5, lambda x, y, z: (np.hypot(x + .8, y - 3.4) > 1.2), .5); siembra(su, 'cafeto', 60, (-2.6, 3.2, -1.2, 2.2), (.26, .40), 9, lambda x, y, z: z > -.25, .62); arboleda(su, 1000, (-8, 8, 4.5, 10), (.35, .75), 6, lambda x, y, z: (np.abs(x + .8) > 1.5) | (y > 5.6), .6); bosque_lejos(su, 6500, 9, 50)
    trae_uno('R13_Deco', 'Deco_Arbol', T(-2.35, 3.2, su.h(-2.35, 3.2)) @ S(2.0)); trae_uno('R13_Deco', 'Deco_Arbol', T(.78, 4.1, su.h(.78, 4.1)) @ rz(90) @ S(1.9)); palma('A', -2.9, 4.6, su.h(-2.9, 4.6), .9, 30); palma('C', 1.75, 4.7, su.h(1.75, 4.7), .9, 130); palma('B', 2.5, 3.7, su.h(2.5, 3.7), .8, 220); palma('A', -3.5, 6.4, su.h(-3.5, 6.4), 1, 100); I.trae('R13_F2_Cerca', T(-1.95, 1.75, su.h(-1.95, 1.75)) @ rz(10)); rama_marco((1.50, -1.75, .16), 125, .40, 1.1, 34, 6, .12)
    c, z = dibuja('X10'); ce = cielo(.50, 101, ALBA, estrellas=26, cubre=.0, orla=1.4); rgb, so = compon(c, z, ce, (6.8, 26, .88, '#D99AA4'), [(-.9, .55, .70, '#F3B9A4', 5.2, 8.5, 5, 3.0), (.2, 1.0, .62, '#FFC6A0', 9, 16, 9, 3.2)]); rgb = halo(rgb, (.245, .535), .24, '#FFC27A', .26, .22); rgb = halo(rgb, tuple(M @ Vector((.6, -.3, .35))), .050, '#FFA040', .30); rgb = vapor(rgb, tuple(q['humo']), .34, .020, 6, '#F6D9CC', .80, .42, '#FFE6D2', abre=2.4); acaba('X10', rgb, so, .9, 1.1, sat=1.16, con=1.16, vi=.12)

# ------------------------------------------------------------------ Final · La terminal, 02:07: dos cafes en la baranda, el sombrero y el bus quieto
def m_peltre(nombre, base, pinta, cuanto=.5):
    m = im(nombre, base, 0, .16, .9, ao=.5); nt = m.node_tree; N, K = nt.nodes.new, nt.links.new; p = nt.nodes['Principled BSDF']; v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 95; c = N('ShaderNodeTexCoord'); K(c.outputs['Object'], v.inputs['Vector']); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; K(c.outputs['Object'], n.inputs[0]); r = N('ShaderNodeMapRange'); r.inputs[1].default_value = .16 + .10 * cuanto; r.inputs[2].default_value = .10 + .10 * cuanto; K(v.outputs['Distance'], r.inputs[0]); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; K(r.outputs[0], mu.inputs[0]); r2 = N('ShaderNodeMapRange'); r2.inputs[1].default_value = .46; r2.inputs[2].default_value = .52; K(n.outputs[0], r2.inputs[0]); K(r2.outputs[0], mu.inputs[1]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; K(mu.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*hl(base), 1); x.inputs[7].default_value = (*hl(pinta), 1); K(x.outputs[2], p.inputs['Base Color']); p.inputs['Emission Strength'].default_value = 0; return m
def taza(M, base, pinta, borde, r=.043, h=.088):
    m = m_peltre('peltre' + base, base, pinta); b = im('borde' + borde, borde, 0, .18, .9); g = r * .93; malla(bm_torno([(0, .004), (g * .86, .004), (g * .95, .012), (r, h * .5), (r * 1.02, h), (r * .955, h), (r * .93, h * .5), (g * .88, .016), (0, .016)], 64), m, M); tubo([(r * .99 * math.cos(a), r * .99 * math.sin(a), h) for a in (2 * math.pi * i / 64 for i in range(64))], .0030, b, M, 12, True); tubo([(g * .90 * math.cos(a), g * .90 * math.sin(a), .006) for a in (2 * math.pi * i / 48 for i in range(48))], .0035, b, M, 10, True)
    tubo(suave([(r * .95, 0, h * .80), (r * 1.30, 0, h * .86), (r * 1.72, 0, h * .70), (r * 1.72, 0, h * .42), (r * 1.36, 0, h * .24), (r * .95, 0, h * .26)], 8), .0058, m, M @ S(1, 1, 1), 14); ca = bpy.data.materials.get('tinto')
    if not ca: ca = im('tinto', '#1B0A04', 0, .05, 1, '#3A1606', .05, 0)
    malla(bm_torno([(0, 0), (r * .92, 0), (r * .945, .0022)][::-1], 64), ca, M @ T(0, 0, h * .84), ang=180); tubo([(r * .925 * math.cos(a), r * .925 * math.sin(a), h * .842) for a in (2 * math.pi * i / 48 for i in range(48))], .0016, im('espuma cafe', '#B4733A', 0, .5, .2), M, 8, True)
def sombrero(M, r=.165):
    """sombrero aguadeno: paja clara, copa hundida y cinta negra"""
    m = bpy.data.materials.new('paja'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes.new, nt.links.new; p = nt.nodes['Principled BSDF']; u = N('ShaderNodeUVMap'); u.uv_map = 'UVMap'; w1, w2 = N('ShaderNodeTexWave'), N('ShaderNodeTexWave'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 1); K(u.outputs[0], mp.inputs[0]); w1.bands_direction, w2.bands_direction = 'X', 'Y'; w1.inputs['Scale'].default_value = 26; w2.inputs['Scale'].default_value = 26; K(mp.outputs[0], w1.inputs[0]); K(mp.outputs[0], w2.inputs[0]); mx = N('ShaderNodeMath'); mx.operation = 'MAXIMUM'; K(w1.outputs['Fac'], mx.inputs[0]); K(w2.outputs['Fac'], mx.inputs[1]); q = N('ShaderNodeValToRGB'); q.color_ramp.elements[0].color = (*hl('#B99254'), 1); q.color_ramp.elements[1].color = (*hl('#F3E0B4'), 1); K(mx.outputs[0], q.inputs[0]); K(q.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .62; b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = .0015; K(mx.outputs[0], b.inputs['Height']); K(b.outputs[0], p.inputs['Normal'])
    def forma(per, nombre, mat, n=96):
        bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); A = []; s = 0; ant = None
        for rr, z in per:
            s += math.hypot(rr - ant[0], z - ant[1]) if ant else 0; ant = (rr, z); fi = []
            for i in range(n):
                a = 2 * math.pi * i / n; x, y = rr * math.cos(a) * .90, rr * math.sin(a) * 1.06; zz = z
                if rr > r * .52: e = (rr - r * .52) / (r * .48); zz += r * .20 * e ** 2 * math.cos(a) ** 2 - r * .10 * e ** 2 * math.sin(a) ** 2
                if z > r * .40: zz -= r * .22 * math.exp(-(x / (r * .13)) ** 2) * min(1, (z - r * .40) / (r * .2)) * (1 if rr < r * .40 else .4)
                fi.append((bm.verts.new((x, y, zz)), a * r * .6, s))
            A.append(fi)
        for a, c in zip(A, A[1:]):
            for i in range(n):
                j = (i + 1) % n; f = bm.faces.new((a[i][0], a[j][0], c[j][0], c[i][0]))
                for lo, (uu, vv) in zip(f.loops, ((i, a[i][2]), (i + 1, a[i][2]), (i + 1, c[i][2]), (i, c[i][2]))): lo[uv].uv = (uu * 2 * math.pi / n * r * 4, vv * 4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = malla(bm, mat, M, ang=180, nombre=nombre); g = o.modifiers.new('g', 'SOLIDIFY'); g.thickness = .0030; return o
    forma([(r, 0), (r * .94, .000), (r * .85, .001), (r * .75, .002), (r * .65, .003), (r * .56, .005), (r * .51, .010), (r * .495, r * .10), (r * .49, r * .25), (r * .475, r * .42), (r * .45, r * .55), (r * .40, r * .63), (r * .30, r * .66), (r * .18, r * .67), (r * .06, r * .67), (.0005, r * .67)], 'sombrero', m); forma([(r * .512, .012), (r * .508, r * .08), (r * .505, r * .19), (r * .500, r * .205)], 'cinta', im('cinta negra', '#17120F', 0, .5, .3))
def llaves(M):
    la, ac, cu = im('laton llave', '#D9A440', .95, .25, .2), im('acero llave', '#B9BFC8', .95, .25, .2), im('cuero llave', '#8A4A22', 0, .5, .3, tex='Cuero_C.png', escala=4); tubo([(.022 * math.cos(a), .022 * math.sin(a), .004) for a in (2 * math.pi * i / 40 for i in range(40))], .0017, ac, M, 8, True)
    for g, m, l in ((-28, la, .062), (6, ac, .055)):
        Q = M @ rz(g) @ T(0, -.022, .004) @ R('X', 4); placa([circulo(.0135, 30, 0, -.013), circulo(.0050, 20, 0, -.006)], .0026, .0007, m, Q, 3); placa([(-.0032, -.024), (-.0032, -.024 - l * .75), (0, -.024 - l * .82), (.0032, -.024 - l * .75), (.0032, -.024 - l * .62), (.0068, -.024 - l * .60), (.0068, -.024 - l * .52), (.0032, -.024 - l * .50), (.0032, -.024 - l * .42), (.0060, -.024 - l * .40), (.0060, -.024 - l * .34), (.0032, -.024 - l * .32), (.0032, -.024)][::-1], .0022, .0005, m, Q, 2)
    Q = M @ rz(150) @ T(0, -.020, .003); placa([redondea([(-.013, -.062), (.013, -.062), (.016, -.010), (.007, .004), (-.007, .004), (-.016, -.010)], .005, 5)], .0040, .0012, cu, Q, 3)
def Final():
    h, w = int(L.H * L.ESC), int(L.W * L.ESC); hor = .585; vv = 1 - np.mgrid[0:h, 0:w][0] / h
    # 1. la plaza y el bus quieto, un poco fuera de foco
    cam((.0, -6.35, .98), fov=46, hor=hor); L.luces_noche_(); luz('AREA', (1.6, 4.2, 4.0), 90, '#7FB0FF', 2.0, mira=(0, .8, .6)); L.empedrado(-2.3, 2.3, -4.7, 3.0, math.radians(16), sem=3); MTe = T(-.10, 1.45, 0) @ rz(16); I.trae('R13_L_Terminal', MTe)
    for s in (-1, 1): luz('POINT', MTe @ Vector((s * .52, -.46, .62)), 4.5, '#FF9A3C', .02)
    luz('AREA', MTe @ Vector((.0, -.32, .72)), 3.2, '#FFA552', .6, mira=MTe @ Vector((0, -.30, 0))); luz('POINT', MTe @ Vector((0, -.62, .55)), 2.2, '#FFA04A', .05); MBu = T(.20, -.28, 0) @ rz(rumbo(-.80, -.58)); bus(MBu, 0, .55); su = Suelo(lambda x, y: .03 + lejanias(x, y, 77, .52) + (.55 + .35 * fr(np.asarray(x) * .5, np.asarray(y) * .4, 4)) * S_(4.5, 8.5, np.asarray(y, float))); terreno(su, 2.6, 6, sem=11); arboleda(su, 620, (-4, 4, 3.3, 8), (.28, .55), 6, None); bosque_lejos(su, 4500, 7, 50, ancho=.30); palma('A', -1.02, 3.3, .02, .62, 20); palma('C', -.66, 4.2, .05, .60, 100); palma('B', 1.22, 3.4, .02, .60, 200); farol_pie(.98, .55, 0, .95, 4.5, 30)
    c, z = dibuja('Final_a'); ce = cielo(hor, 111, luna=(.70, .715, .0150), cubre=-.02, estrellas=150); fo, so = compon(c, z, ce, (7.6, 24, .84, '#2F64B8'), [(.0, .45, .50, '#6A9ADE', 8.0, 11.5, 5, 4.5), (.8, 1.1, .50, '#6A9ADE', 14, 22, 9, 4.5)]); fo = halo(fo, tuple(MTe @ Vector((0, -.5, .5))), .085, '#FFA040', .16); fo = fo + L.brillo(so, 1.0, ((.0025, .40), (.009, .28), (.030, .20)), 1.0); fo = difumina(fo, .0016 * h) * (1 - .66 * sm(.36, .24, vv))[..., None]
    # 2. el corredor: baranda, dos cafes, sombrero y llaves
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    cz = 1.50; cam((0, -1.25, cz), fov=46, hor=hor, foco=1.22, f=9); zb = cz - .252; cielo_luz('#2A2030', '#4A78C8', .42); luz('AREA', (-.55, -.75, 2.35), 15, '#FFC48A', .28, mira=(-.02, .0, zb)); luz('AREA', (.35, .75, 2.05), 13, '#6FA4FF', .7, mira=(0, 0, zb + .03)); luz('AREA', (-.5, .9, 1.65), 5, '#FFB060', .5, mira=(0, 0, zb + .05)); luz('AREA', (.5, -1.2, 1.35), 2.2, '#FFD2A0', .5, mira=(.05, 0, zb - .1))
    ba = L.desgaste('baranda', '#1C6B4C', '#8A5C36', .34, .45, .012, .40, esc=16); ro = L.desgaste('baranda roja', '#A82E1C', '#8A5C36', .36, .40, .010, .36, esc=18); pm = L.madera('pasamanos', '#5A2E16', '#A8683A', 0, 1.1, .26, .8, .5); caja(1.8, .175, .036, .010, pm, T(0, .0, zb - .018)); caja(1.8, .07, .040, .008, ba, T(0, .01, zb - .058)); zi = zb - .40
    for z_ in (zi, zi - .34): caja(1.8, .06, .036, .007, ba, T(0, .01, z_))
    for k in range(-3, 4):
        x0, x1 = k * .235 - .1175, k * .235 + .1175; caja(.040, .040, .80, .006, ba, T(x0, .01, zb - .43)); za_, zb_ = zi + .018, zb - .078; xm, zm = (x0 + x1) / 2, (za_ + zb_) / 2
        for q in (((x0 + .02, za_), (x1 - .02, zb_)), ((x1 - .02, za_), (x0 + .02, zb_))): tubo([(q[0][0], .012, q[0][1]), (q[1][0], .012, q[1][1])], .0105, ro, None, 4)
        tubo([(xm, -.004, zm + .085), (xm + .062, -.004, zm), (xm, -.004, zm - .085), (xm - .062, -.004, zm)], .0095, ro, None, 4, True)
    caja(2.4, .03, 1.2, 0, im('sombra corredor', '#141019', 0, .8, 0), T(0, .16, zi - .62))
    taza(T(-.088, -.012, zb) @ rz(206), '#F1EEE4', '#2A56A8', '#1D4FA8'); taza(T(.030, .008, zb) @ rz(-24), '#1F56B0', '#F1EEE4', '#F4EFE2'); sombrero(T(.205, .030, zb + .006) @ rz(18), .120); llaves(T(-.172, -.040, zb) @ rz(35)); ta = im('alero', '#3A2015', 0, .7, .1, tex='Madera_C.png', escala=2); zt = cz + .43 * .86
    for i in range(7): caja(.030, .9, .034, .004, ta, T(-.36 + .12 * i, .10, zt + .03) @ R('X', -13))
    caja(2, 1.0, .010, 0, im('tablas alero', '#2A170F', 0, .8, .1, tex='Madera_C.png', escala=3), T(0, .10, zt + .055) @ R('X', -13)); caja(2, .036, .040, .005, ta, T(0, -.12, zt + .010)); col = L.desgaste('columna', '#1C6B4C', '#8A5C36', .34, .45, .012, .40, esc=12); caja(.075, .075, 2.4, .010, col, T(-.278, .02, cz - .1))
    c2, z2 = dibuja('Final_b', 7, None if PRUEBA else 144); a = np.clip(c2[..., 3:], 0, 1); rgb = fo * (1 - a) + c2[..., :3]; f2 = .36 / 1.061 / 1.0
    for x, s, dv in ((-.088, 5, .10), (.030, 15, -.06)): rgb = vapor(rgb, (x, 0, zb + .085), .105, .0125, s, '#FFE9CF', .62, dv, '#BFD2F2', abre=1.7)
    j = L.grado(rgb + L.brillo(c2 * np.array([1, 1, 1, 1]), 1.2, ((.002, .3), (.008, .2)), .6), 1.10, 1.06); osc = 1 - .34 * sm(.28, .04, vv) - .22 * sm(.86, 1.0, vv); j = j * osc[..., None]; r = f'{TMP}/Final.png' if PRUEBA else f'{L.LAM}/Postal_Final.png'; guardar_png(r, np.clip(j, 0, 1)); print('R13 postal Final', j.shape, r, flush=True)

# ------------------------------------------------------------------ entrada
ESCENAS = {k: globals()[k] for k in ('X01', 'X02', 'X03', 'X04', 'X05', 'X06', 'X07', 'X08', 'X09', 'X10', 'Final') if k in globals()}
def hace(n):
    global MU
    t = time.time(); limpiar(); CAM.clear(); F2.DET = 1; L.W, L.H = (1290, 2796) if n == 'Final' else (1440, 1052); L.ASP = L.W / L.H; L.ESC = (480 if n != 'Final' else 360) / L.W if PRUEBA else 1.0; L.PRUEBA = PRUEBA; MU = 40 if PRUEBA else 112; ESCENAS[n]()
    if GUARDA: guardar_blend('R13_P_' + n)
    print('R13 hecha', n, f'{time.time() - t:.0f} s', flush=True)
def hoja():
    """hoja de contacto: las diez apaisadas en tres columnas y la final, entera, a la derecha"""
    raiz = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); g, w, h = 14, 620, 453; alto = 4 * h + 3 * g; fw = round(alto * 1290 / 2796); H, W = alto + 2 * g, 3 * (w + g) + fw + 2 * g
    A = np.zeros((H, W, 4), 'f4'); A[:] = (16 / 255, 24 / 255, 48 / 255, 1)
    for i, n in enumerate(['X%02d' % k for k in range(1, 11)] + ['Final']):
        f = os.path.join(raiz, 'Assets/Ruta13/Art/Laminas/Postal_%s.png' % n)
        if not os.path.exists(f): print('R13 falta', f, flush=True); continue
        m = bpy.data.images.load(f, check_existing=False); tw, th = (fw, alto) if n == 'Final' else (w, h); m.scale(tw, th); a = np.empty(tw * th * 4, 'f4'); m.pixels.foreach_get(a); bpy.data.images.remove(m)
        x, y = (g + 3 * (w + g), g) if n == 'Final' else (g + i % 3 * (w + g), g + i // 3 * (h + g)); A[y:y + th, x:x + tw] = a.reshape(th, tw, 4)[::-1]
    s = os.path.join(raiz, 'ArtSource/Renders/muestra_postales.jpg'); im_ = bpy.data.images.new('R13_Hoja', W, H); im_.pixels.foreach_set(A[::-1].ravel()); im_.filepath_raw = s; im_.file_format = 'JPEG'; im_.save(quality=90); print('R13 hoja', s, flush=True)
if __name__ == '__main__':
    import traceback
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if 'hoja' in arg: hoja(); sys.exit()
    PRUEBA, REVELA, GUARDA = 'prueba' in arg, 'revela' in arg, 'guarda' in arg; cu = [n for n in ESCENAS if n.lower() in [a.lower().replace('postal_', '') for a in arg]] or list(ESCENAS); mal = []
    for n in cu:
        try: hace(n)
        except Exception: traceback.print_exc(); mal.append(n); print('R13 MAL', n, flush=True)
    print('R13 postales listas:', len(cu) - len(mal), 'mal:', mal, flush=True)
