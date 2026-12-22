# -*- coding: utf-8 -*-
"""Laminas de las pantallas (Radio, Inicio, Garaje): 1290x2796 por capas, pintadas con Cycles.
Uso: Blender -b -P r13_laminas.py -- [prueba] inicio radio_fondo radio_ventana radio_mesa garaje
Con «prueba» salen a un tercio de tamano en la carpeta temporal, para revisar sin tocar las buenas."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
import r13_iconos as I, r13_fase2 as F2
from r13_iconos import im, caja, tubo, malla, une, borron, suave
from r13_texturas import sm, mez
import mathutils.noise as nz
import json
W, H = 1290, 2796; ASP = W / H; LAM = ARTE + '/Laminas'; TMP = os.environ.get('R13_TMP', '/private/tmp/claude-501/s/296821397236/scratchpad/ruta13') + '/lam'; ESC = 1.0; MU = 144; PRUEBA = False
os.makedirs(TMP, exist_ok=True); os.makedirs(LAM, exist_ok=True)
enc = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-8), 1 / 2.4) - .055); dec = lambda x: np.where(x <= .04045, x / 12.92, np.power((np.maximum(x, 0) + .055) / 1.055, 2.4))
hl = lambda h: np.array(lineal(hexa(h)))
PTS = {}

# ------------------------------------------------------------------ camara, luces y pasadas
def camara(p, fov, horizonte=.5, desliza=0, foco=None, f=4):
    """mira al frente (+Y) sin inclinarse: las verticales quedan verticales y el horizonte se coloca con el descentrado"""
    s = bpy.context.scene; d = bpy.data.cameras.new('cam'); o = une(bpy.data.objects.new('cam', d)); s.camera = o; o.matrix_world = T(*p) @ R('X', 90); d.sensor_fit = 'VERTICAL'; d.sensor_height = 24; d.lens = 12 / math.tan(math.radians(fov) / 2); d.shift_y = .5 - horizonte; d.shift_x = desliza; d.clip_end = 500; d.clip_start = .01
    if foco: d.dof.use_dof = True; d.dof.focus_distance = foco; d.dof.aperture_fstop = f
    return o
def punto(v):
    """donde cae un punto 3D en la lamina, 0..1 desde abajo a la izquierda"""
    from bpy_extras.object_utils import world_to_camera_view as w; s = bpy.context.scene; medida(); bpy.context.view_layer.update(); q = w(s, s.camera, Vector(v)); return round(q.x, 4), round(q.y, 4)
def medida(): r = bpy.context.scene.render; r.resolution_x = int(W * ESC); r.resolution_y = int(H * ESC); r.resolution_percentage = 100
def luz(tipo, p, e, c, t=.1, mira=None, cono=None, nombre='luz'):
    L = bpy.data.lights.new(nombre, tipo); L.energy = e; L.color = tuple(hl(c)) if isinstance(c, str) else c
    if tipo == 'AREA': L.size = t
    elif tipo == 'SUN': L.angle = t
    else: L.shadow_soft_size = t
    if cono: L.spot_size = math.radians(cono); L.spot_blend = .9
    o = une(bpy.data.objects.new(nombre, L)); p = Vector(p); o.matrix_world = Matrix.Translation(p) @ ((p - Vector(mira)).to_track_quat('Z', 'Y').to_matrix().to_4x4() if mira is not None else Matrix()); return o
def cielo_luz(abajo, arriba, fuerza):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes['Background']; t = nt.nodes.new('ShaderNodeTexCoord'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*hl(abajo), 1); r.color_ramp.elements[1].color = (*hl(arriba), 1); r.color_ramp.elements[1].position = .6; nt.links.new(t.outputs['Generated'], x.inputs[0]); nt.links.new(x.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = fuerza
def pase(nombre, muestras=None, transparente=True, rebotes=6):
    """dibuja y devuelve color lineal premultiplicado (h, w, 4) y profundidad; fila 0 = arriba"""
    s = bpy.context.scene; medida(); s.render.engine = 'CYCLES'; gpu(); c = s.cycles; c.samples = muestras or MU; c.use_denoising = True; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.max_bounces = rebotes; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 4; c.sample_clamp_direct = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = .5
    s.render.film_transparent = transparente; s.view_settings.view_transform = 'Standard'; bpy.context.view_layer.use_pass_z = True; s.use_nodes = True; nt = s.node_tree; nt.nodes.clear(); rl = nt.nodes.new('CompositorNodeRLayers'); fo = nt.nodes.new('CompositorNodeOutputFile'); fo.base_path = TMP; fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '32'; fo.format.color_mode = 'RGBA'; fo.file_slots.clear(); fo.file_slots.new(nombre + '_c'); fo.file_slots.new(nombre + '_z'); nt.links.new(rl.outputs['Image'], fo.inputs[0]); nt.links.new(rl.outputs['Depth'], fo.inputs[1]); co = nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs['Image'], co.inputs[0])
    s.frame_set(1); bpy.ops.render.render(); r = []
    for k in 'cz':
        f = f'{TMP}/{nombre}_{k}0001.exr'; g = bpy.data.images.load(f); w, h = g.size; a = np.empty(w * h * 4, np.float32); g.pixels.foreach_get(a); bpy.data.images.remove(g); os.remove(f); r.append(a.reshape(h, w, 4)[::-1].copy())
    print('R13 pase', nombre, r[0].shape, flush=True); return r[0], r[1][..., 0]
def oculta(objs, v=False):
    """lo quita de la vista directa pero sigue dando luz y reflejo"""
    for o in objs: o.visible_camera = v
def apaga(objs, v=True):
    for o in objs: o.hide_render = v

# ------------------------------------------------------------------ revelado
def tono(x): return np.where(x < .55, x, .55 + .45 * (1 - np.exp(-(np.maximum(x, .55) - .55) / .45)))
def grado(c, sat=1.10, con=1.06, gan=1.0):
    """c lineal sin premultiplicar -> pantalla 0..1"""
    c = enc(tono(np.maximum(c, 0) * gan)); g = (c @ np.array([.3, .59, .11]))[..., None]; c = g + (c - g) * sat; return np.clip((c - .42) * con + .42, 0, 1)
def brillo(c, corte=.95, radios=((.004, .55), (.014, .35), (.05, .22)), k=1.0):
    m = np.maximum(c[..., :3].max(-1, keepdims=True), 1e-4); e = np.maximum(c[..., :3], 0) * np.clip((m - corte) / m, 0, 1); e = np.minimum(e, 3.0); n = c.shape[0]; s = np.zeros_like(e)
    for r, p in radios: s += borron(e, r * n) * p * k
    return np.maximum(s, 0).astype(np.float32)
def separa(c): a = np.clip(c[..., 3:], 0, 1); return np.where(a > 1e-4, c[..., :3] / np.maximum(a, 1e-4), 0), a
def suma_halo(rgb, a, h):
    """pega un resplandor (lineal, aditivo) en una capa con alfa"""
    ah = np.clip(h.max(-1, keepdims=True) * 1.15, 0, .85); hc = h / np.maximum(ah, 1e-4); at = a + ah * (1 - a); return np.where(at > 1e-4, (rgb * a + h * a + hc * ah * (1 - a)) / np.maximum(at, 1e-4), 0), at
def niebla(rgb, z, f, col): f = np.clip(f, 0, 1)[..., None]; return rgb * (1 - f) + col * f
def sobre(fondo, capa):
    """compone en lineal, como la interfaz de Unity. Entradas en pantalla (0..1)"""
    a = capa[..., 3:]; return enc(dec(fondo[..., :3]) * (1 - a) + dec(capa[..., :3]) * a)
def matiz(A, B, umbral=.006):
    """capa minima que convierte A en B (lineal): sirve para reflejo y luz del bus sobre el piso"""
    A, B = np.clip(A, 0, 1), np.clip(B, 0, 1); d = B - A; a = np.where(d > 0, d / np.maximum(1 - A, 1e-3), -d / np.maximum(A, 1e-3)).max(-1); m = np.abs(d).max(-1); a = np.clip(a * sm(umbral, umbral * 4, m) * 1.02, 0, 1)[..., None]; return np.clip(A + d / np.maximum(a, 1e-3), 0, 1), a
def dilata(c, a, n=10):
    """mete color fuera del borde para que no salgan halos al reducir"""
    c = c * (a > .06); m = (a > .06).astype(np.float32)
    for r in (1.5, 4, 12): b = borron(c * m, r); w = np.maximum(borron(m[..., 0], r)[..., None], 1e-5); q = b / w; c = np.where(m > .5, c, np.where(w > 2e-3, q, c)); m = np.maximum(m, (w > 2e-3).astype(np.float32))
    return np.clip(c, 0, 1)
def guarda(nombre, c, a=None):
    r = (TMP if PRUEBA else LAM) + f'/{nombre}.png'
    if a is None: guardar_png(r, np.clip(c, 0, 1))
    else: guardar_png(r, np.dstack([dilata(c, a), np.clip(a, 0, 1)]))
    print('R13 lamina', nombre, flush=True); return np.dstack([np.clip(c, 0, 1), np.ones(c.shape[:2]) if a is None else np.clip(a[..., 0], 0, 1)])
def ruido2(h, w, beta, sem, fmin=1, fmax=1e9, ax=1, ay=1):
    """ruido fractal rectangular 0..1; ax > 1 lo tiende a lo ancho"""
    rng = np.random.default_rng(sem); fy = np.fft.fftfreq(h)[:, None] * h * ay; fx = np.fft.rfftfreq(w)[None] * h / ax; f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1; m = f ** (-beta / 2) * (f >= fmin) * (f <= fmax); m[0, 0] = 0; z = np.fft.irfft2(m * np.exp(2j * np.pi * rng.random(f.shape)), s=(h, w)); z = (z - z.mean()) / z.std(); return np.clip(.5 + z * .21, 0, 1)

# ------------------------------------------------------------------ cielo pintado
def fbm(h, w, sem, f0, oct=6, gan=.52, ax=1.8, dx=None, dy=None):
    """ruido de valor suave por octavas (con deformacion): nubes y bruma"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = x / h * f0 / ax * 2; v = y / h * f0 * 2; s = np.zeros((h, w), np.float32); g = 1; t = 0
    if dx is not None: u = u + dx; v = v + dy
    rng = np.random.default_rng(sem)
    for _ in range(oct):
        T_ = rng.random((256, 256)).astype(np.float32); i, j = np.floor(v).astype(int), np.floor(u).astype(int); fy, fx = v - i, u - j; fy = fy ** 3 * (fy * (fy * 6 - 15) + 10); fx = fx ** 3 * (fx * (fx * 6 - 15) + 10); q = lambda a, b: T_[(i + a) % 256, (j + b) % 256]
        s += g * ((q(0, 0) * (1 - fx) + q(0, 1) * fx) * (1 - fy) + (q(1, 0) * (1 - fx) + q(1, 1) * fx) * fy); t += g; g *= gan; u = u * 2.03 + 17.1; v = v * 2.03 + 9.7
    return s / t
def nube(h, w, sem, f0=2.2, ax=1.9): a = fbm(h, w, sem + 50, f0 * .9, 3, ax=ax) - .5; b = fbm(h, w, sem + 70, f0 * .9, 3, ax=ax) - .5; return fbm(h, w, sem, f0, 7, .50, ax, a * .9, b * .9)
def cielo(hor=.5, sem=5, arriba='#071C4C'):
    """noche de nubarrones azules con la luna detras: bordes claros, panza oscura"""
    h, w = int(H * ESC), int(W * ESC); y, x = np.mgrid[0:h, 0:w].astype(np.float32); v = 1 - y / h; t = np.clip((v - hor) / (1 - hor), 0, 1); C = lambda q: np.broadcast_to(hexa(q), (h, w, 3))
    c = mez(C('#4680CC').copy(), C('#2058AC'), sm(0, .30, t)); c = mez(c, C('#123C8A'), sm(.2, .62, t)); c = mez(c, C(arriba), sm(.55, 1.0, t)); n = nube(h, w, sem, 2.6, 1.7) * .72 + (1 - np.abs(2 * nube(h, w, sem + 9, 4.6, 1.7) - 1)) * .28; d = sm(.40, .66, n); k = max(1, int(.010 * h)); lz = np.clip((n - n[np.minimum(np.arange(h) + k, h - 1)][:, np.minimum(np.arange(w) + k // 2, w - 1)]) * -7.5 + .42, 0, 1); lz = borron(lz, 1.2 * ESC)
    rng = np.random.default_rng(sem)
    for _ in range(70):
        a, b = rng.random(2); b = hor + (1 - hor) * (.35 + .65 * b); r = rng.uniform(.9, 2.1) * ESC * 1.6; i, j = int((1 - b) * h), int(a * w); q = int(r * 4) + 1; sl = np.s_[max(0, i - q):i + q, max(0, j - q):j + q]; c[sl] = mez(c[sl], np.broadcast_to(hexa('#FFFFFF'), c[sl].shape), sm(r * 1.5, r * .3, np.hypot(y[sl] - i, x[sl] - j)) * rng.uniform(.4, 1))
    nb = mez(C('#0D2860').copy(), C('#2E62AE'), sm(.12, .58, lz)); nb = mez(nb, C('#7FB0EA'), sm(.55, 1.0, lz) * (1 - d * .45)); nb = mez(nb, C('#5B93DA'), sm(.5, 0, t) * .45); c = mez(c, nb, d * (.90 - .45 * sm(.75, .15, t))); c = mez(c, C('#79ABE8'), sm(.26, 0, t) * .45); return np.clip(c, 0, 1)

# ------------------------------------------------------------------ el mundo: plaza, terminal, montanas
def f_monte(x, y):
    """altura del terreno lejano: valle al centro-izquierda, ladera a la derecha"""
    n = lambda a, b, o=0: nz.noise(Vector((a, b, o))); r = 0
    r += 1.55 * sm_(3.2, 9.0, y) * sm_(17, 10, y) * sm_(-.2, 3.4, x + (y - 4) * .10) * (1 + .5 * n(x * .5, y * .4, 1))                       # ladera cercana a la derecha
    r += 1.1 * sm_(4.0, 10, y) * sm_(19, 12, y) * sm_(-.4, -3.0, x) * (1 + .5 * n(x * .6, y * .4, 4))                                        # loma detras de la terminal
    r += 5.4 * math.exp(-((y - 27) / 5.0) ** 2) * (.55 + .55 * sm_(-6, 5, x)) * (1 + .55 * n(x * .22, y * .2, 7))
    r += 10.5 * math.exp(-((y - 46) / 10) ** 2) * (.78 + .5 * n(x * .10 + 3, y * .05, 2)) * (1 + .18 * n(x * .4, y * .3, 9))
    return max(0, r) + (.10 * n(x * 2.2, y * 2.2, 3) + .05 * n(x * 5, y * 5, 5)) * sm_(3, 6, y)
def sm_(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def m_bosque(nombre, c1, c2, rug=.75):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; i = nt.nodes.new('ShaderNodeObjectInfo'); g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*hl(c1), 1); r.color_ramp.elements[1].color = (*hl(c2), 1); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; b = nt.nodes.new('ShaderNodeMath'); b.operation = 'MULTIPLY_ADD'; b.inputs[1].default_value = .35; L = nt.links.new
    L(g.outputs['Normal'], s.inputs[0]); L(s.outputs[2], a.inputs[0]); a.inputs[1].default_value = .30; L(i.outputs['Random'], b.inputs[0]); L(n.outputs[0], b.inputs[2]); ad = nt.nodes.new('ShaderNodeMath'); L(b.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = -.35; L(ad.outputs[0], a.inputs[2]); L(a.outputs[0], r.inputs[0]); L(r.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rug; p.inputs['Specular IOR Level'].default_value = .25; return m
def siembra(nombre, puntos, hijo, mundo=None):
    """instancia «hijo» en cada (posicion, tamano, giro) con una malla de caras: miles de arboles sin peso"""
    v, f = [], []
    for (x, y, z), t, g in puntos:
        k = len(v); v += [(x + t / 2 * math.cos(g + a) * 1.41421, y + t / 2 * math.sin(g + a) * 1.41421, z) for a in (.7854, 2.3562, 3.927, 5.4978)]; f.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new(nombre); me.from_pydata(v, [], f); o = une(bpy.data.objects.new(nombre, me)); o.instance_type = 'FACES'; o.use_instance_faces_scale = True; o.instance_faces_scale = 1; o.show_instancer_for_render = False; hijo.parent = o; hijo.matrix_world = Matrix(); return o
def copa(sem, mat, n=4, sub=3, rug=.22):
    rnd = random.Random(sem); bm = bmesh.new()
    for i in range(n):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=rnd.uniform(.30, .46)); q = Vector((rnd.uniform(-.26, .26), rnd.uniform(-.26, .26), rnd.uniform(.25, .72)))
        for v in b.verts: d = v.co.normalized(); v.co = v.co * (1 + rug * nz.noise(d * 3.1 + q * 9) + rug * .9 * nz.noise(d * 8 + q * 5)); v.co.z *= .92; v.co += q
        me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    return malla(bm, mat, None, ang=180, nombre='copa')
def montanas():
    """terreno con bosque, cafetales en surcos, palmas de cera y viaducto roto"""
    o0 = set(bpy.context.scene.objects); bm = bmesh.new(); G = []
    ys = [2.6 + .16 * i for i in range(46)] + [10.0 + .42 * i for i in range(28)] + [21.8 + .8 * i for i in range(46)]
    for y in ys:
        an = 1.9 + y * .30; G.append([bm.verts.new((x, y, f_monte(x, y) - .02)) for x in (-an + 2 * an * k / 90 for k in range(91))])
    for a, b in zip(G, G[1:]):
        for k in range(90): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    malla(bm, m_bosque('suelo monte', '#1C4A2C', '#3F7F3A'), None, ang=180, nombre='terreno')
    rnd = random.Random(9); osc, med, cla = m_bosque('bosque a', '#0E3A2B', '#3C8A4A'), m_bosque('bosque b', '#154A2E', '#62A64A'), m_bosque('cafetal', '#1B5A2E', '#79B84E'); L = [[], [], [], []]
    for _ in range(15500):                                      # bosque: mas apretado y pequeno a lo lejos
        y = 4.2 + 50 * rnd.random() ** 1.5; an = .30 * (y + 3.5) + .8; x = rnd.uniform(-an, an); z = f_monte(x, y)
        if y < 9 and x > .4 and z < 1.5: continue                # ahi van los surcos de cafe
        if y < 5.2 and abs(x - .9) < .9: continue
        L[rnd.randrange(2)].append(((x, y, z - .06), rnd.uniform(.26, .50) * (.8 + .02 * y), rnd.random() * 6.3))
    for i in range(26):                                          # surcos de cafetal en la ladera derecha
        for k in range(130):
            x = .35 + 5.2 * k / 130; y = 3.9 + .215 * i + .25 * math.sin(x * 1.1 + i * .05); z = f_monte(x, y)
            if .03 < z < 1.9: L[2].append(((x + rnd.uniform(-.01, .01), y, z - .03), rnd.uniform(.10, .135), rnd.random() * 6.3))
    for k, (m, s) in enumerate(((osc, 4), (med, 14), (cla, 24))): siembra(f'siembra{k}', L[k], copa(s, m))
    for n, x, y, e, g in (('A', -1.15, 6.2, .95, 20), ('B', -.62, 8.4, .98, 100), ('C', -1.72, 8.8, 1.02, 200), ('A', -.42, 11.5, .95, 260), ('B', 2.42, 7.6, .92, 310), ('C', 3.3, 11.4, .95, 80), ('A', -2.6, 12.5, 1.0, 150), ('B', -1.2, 14, 1.0, 10)): I.trae('R13_F2_Palma_Cera_' + n, T(x, y, f_monte(x, y) - .05) @ R('Z', g) @ S(e))
    I.trae('R13_F2_Puente_Roto', T(1.72, 17.2, 1.78) @ R('Z', -6) @ S(1.42))
    luz('POINT', (2.8, 16.6, 4.15), 25, '#FF2A14', .05); return [o for o in bpy.context.scene.objects if o not in o0]

def m_agua(nombre='charco', rug=.035, onda=.012, esc=26):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; s = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.62, .68, .76, 1); g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = rug; g.inputs[0].default_value = (.95, .97, 1, 1); fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.55; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = 3; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = onda; c = nt.nodes.new('ShaderNodeTexCoord')
    L(c.outputs['Object'], n.inputs[0]); L(n.outputs[0], b.inputs['Height']); L(b.outputs[0], g.inputs['Normal']); L(b.outputs[0], fr.inputs['Normal']); L(fr.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(g.outputs[0], mx.inputs[2]); L(mx.outputs[0], s.inputs[0]); return m
def m_piedra(nombre, c1, c2, rug=.34):
    m = m_bosque(nombre, c1, c2, rug); nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Specular IOR Level'].default_value = .6; p.inputs['Coat Weight'].default_value = .5; p.inputs['Coat Roughness'].default_value = .16; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5; n.inputs['Detail'].default_value = 6; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .05; nt.links.new(n.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal']); return m
def empedrado(x0, x1, y0, y1, giro=0, paso=(.046, .034), sem=3, fuera=None, c=('#1E2530', '#4A4F5C'), nivel=-.0020, amp=.012, zona=1):
    """adoquines de verdad, cada uno con su inclinacion, y una lamina de agua que llena los charcos"""
    rnd = random.Random(sem); mat = m_piedra(f'adoquin{sem}', *c); L = [[], [], [], []]; cg, sg = math.cos(giro), math.sin(giro); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; R_ = math.hypot(x1 - x0, y1 - y0) / 2; nx, ny = int(2 * R_ / paso[0]), int(2 * R_ / paso[1]); V = [[], [], [], []]
    piezas = []
    for k in range(4):
        bm = bm_caja(paso[0] * .93, paso[1] * .92, .030, .010, 3, 1); q = random.Random(k)
        for v in bm.verts: v.co += Vector((nz.noise(v.co * 40 + Vector((k * 7, 0, 0))), nz.noise(v.co * 40 + Vector((0, k * 7, 5))), 0)) * .0035; v.co.z += .004 * (1 - (v.co.x / paso[0] * 1.6) ** 2 - (v.co.y / paso[1] * 1.6) ** 2) * (v.co.z > 0)
        piezas.append(malla(bm, mat, None, ang=180, nombre=f'adoquin{k}'))
    for j in range(ny):
        for i in range(nx):
            a = -R_ + (i + .5 * (j % 2)) * paso[0]; b = -R_ + j * paso[1]; a += .006 * math.sin(b * 9 + j); x, y = cx + a * cg - b * sg, cy + a * sg + b * cg
            if not (x0 < x < x1 and y0 < y < y1) or (fuera and fuera(x, y)): continue
            L[rnd.randrange(4)].append((x, y, -.0165 + rnd.uniform(-.0022, .0022) + amp * .6 * (nz.noise(Vector((x * 1.4, y * 1.4, 2))) ), giro + rnd.uniform(-.035, .035), rnd.uniform(-.045, .045), rnd.uniform(-.045, .045)))
    for k in range(4):
        v, f = [], []
        for x, y, z, g, a, b in L[k]: M = T(x, y, z) @ Matrix.Rotation(g, 4, 'Z') @ Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(b, 4, 'Y'); n = len(v); v += [M @ Vector(q) for q in ((-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0))]; f.append((n, n + 1, n + 2, n + 3))
        if not f: continue
        me = bpy.data.meshes.new('piso'); me.from_pydata(v, [], f); o = une(bpy.data.objects.new(f'piso{k}', me)); o.instance_type = 'FACES'; o.show_instancer_for_render = False; piezas[k].parent = o; piezas[k].matrix_world = Matrix()
    t = im('tierra piso' + str(sem), '#15171C', 0, .6, 0, ao=0); caja(x1 - x0 + 2 * zona, y1 - y0 + 2 * zona, .01, 0, t, T(cx, cy, -.026)); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5); malla(bm, m_agua(f'charco{sem}'), T(cx, cy, nivel) @ Matrix.Diagonal((x1 - x0, y1 - y0, 1, 1)), ang=180, nombre='charco')

MT = T(-1.02, 1.12, 0) @ R('Z', 47)
def plaza(terminal=True):
    """terminal a la izquierda, plaza empedrada, carretera que se va y baranda"""
    o0 = set(bpy.context.scene.objects); r = BLEND + '/R13_L_Terminal.blend'
    if terminal:
        if not os.path.exists(r): raise RuntimeError('falta R13_L_Terminal: corre la tarea «piezas»')
        I.trae('R13_L_Terminal', MT)
        for s in (-1, 1): p = MT @ Vector((s * .520, -.400, .637)); luz('POINT', p, 5.0, '#FF9A3C', .020, nombre='farol')
        luz('POINT', MT @ Vector((0, -.40, .66)), 1.3, '#FFA04A', .05, nombre='farol'); luz('AREA', MT @ Vector((.10, -.30, .72)), 2.2, '#FFA552', .5, mira=MT @ Vector((.1, -.28, 0)), nombre='farol')
    empedrado(-2.6, 2.6, -4.75, 3.1, math.radians(20), sem=3)
    con = im('bordillo', '#8E96A4', 0, .55, .2, tex='Concreto_C.png', escala=3)
    P = [(.42, 3.2), (.50, 2.4), (.72, 1.85), (1.1, 1.5), (1.7, 1.28), (2.8, 1.15)]; F = [Vector((x, y, .012)) for x, y in P]
    tubo(F, .030, con, None, 4); bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, .022)) for x, y in P] + [bm.verts.new((3.2, 4.2, .022)), bm.verts.new((.4, 4.2, .022))]); malla(bm, m_bosque('pasto', '#1A4A28', '#3F8A3C'), None, ang=180, nombre='pasto')
    rnd = random.Random(5); cl = m_bosque('mata cerca', '#1B5A30', '#6FB84E', .5); Q = []
    for _ in range(260):
        x, y = rnd.uniform(.55, 3), rnd.uniform(1.5, 4.4)
        if y > 1.35 + 1.9 * math.exp(-(x - .42) * 2.6) + .10: Q.append(((x, y, .0), rnd.uniform(.10, .30), rnd.random() * 6.3))
    siembra('matas', Q, copa(33, cl, 5, 3, .4))
    for i in range(7): x = .62 + .34 * i; y = 1.40 + 1.75 * math.exp(-(x - .42) * 2.6) + .03; caja(.045, .045, .20, .006, im('poste', '#E9E3D4', 0, .5, .2), T(x, y, .10)); caja(.047, .047, .045, .006, im('banda', '#B8331E', 0, .5, .2), T(x, y, .165))
    for i in range(5): y = 2.2 + .5 * i; x = -.02 - .05 * i; Q = None
    return [o for o in bpy.context.scene.objects if o not in o0]
def luces_noche_(bus=True):
    cielo_luz('#16305E', '#3F78CC', .62); luz('SUN', (0, 0, 0), 1.15, '#8FBCFF', .10, mira=(-.55, -.62, -.62)); luz('AREA', (2.6, -2.6, 2.4), 26, '#7FB0FF', 2.2, mira=(.2, 0, .3)); luz('AREA', (-1.7, -3.0, 1.5), 95, '#FFB870', 1.2, mira=(.15, 0, .28)); luz('AREA', (1.4, -3.4, .9), 34, '#FFC890', 1.2, mira=(.35, 0, .3))
def piezas():
    """terminal en alto detalle para las laminas"""
    limpiar(); F2.DET = 2; o = F2.terminal(atras=True); import r13_carretera as Q_
    print('R13 terminal alta', triangulos(o[0] if isinstance(o, (list, tuple)) else o)); guardar_blend('R13_L_Terminal')

# ------------------------------------------------------------------ INICIO
MB = T(.205, -.33, 0) @ R('Z', 151)
FOCO_BUS = [(-.1185, .505, .177), (.1185, .505, .177)]
def faros_bus(M, e=9, alcance=1, focos=None, color='#FFDB95'):
    for q in focos or FOCO_BUS: p = M @ Vector(q); d = (M @ Vector((q[0] * 1.5, q[1] + 1.2, .0))); luz('SPOT', M @ Vector((q[0], q[1] + .03, q[2])), e, color, .02, mira=d, cono=62, nombre='haz')
def bus(modelo, M):
    o0 = set(bpy.context.scene.objects); I.trae(modelo, M); I.faros_vidrio(2.2); return [o for o in bpy.context.scene.objects if o not in o0]
def baliza(donde):
    PTS[f'{donde} baliza del viaducto'] = {'Inicio': (.8649, .6992), 'Radio': (.8295, .8304)}[donde]      # medido en las laminas finales
def compon_inicio(cual='Ruta13', alto=None):
    j = None
    for n in ('Inicio_Cielo', 'Inicio_Montanas', 'Inicio_Terminal', 'Inicio_Bus_' + cual, 'Inicio_Frente'):
        r = f'{TMP if PRUEBA else LAM}/{n}.png'; q = leer_png(r if os.path.exists(r) else f'{LAM}/{n}.png')
        if j is not None and q.shape[0] != j.shape[0]: k = round(q.shape[0] / j.shape[0]); q = q[::k, ::k][:j.shape[0], :j.shape[1]] if k > 1 else q
        j = q if j is None else sobre(j, q)
    guardar_png((TMP if cual != 'Ruta13' else RENDERS) + ('/prueba' if PRUEBA else '/muestra') + f'_inicio{"" if cual == "Ruta13" else "_" + cual}.png', red(j)); print('R13 inicio compuesto', cual, flush=True)
FOCOS = {}                                                 # faros de cada bus si no van donde los del Ruta 13
def inicio(modelo='R13_BusFino', solo_bus=False):
    cual = modelo.replace('R13_Bus_', '').replace('_Fino', '') if 'R13_Bus_' in modelo else 'Ruta13'
    limpiar(); camara((0, -3.47, .42), 46, .5); h, w = int(H * ESC), int(W * ESC); luces_noche_(); CN = hl('#2F64B8'); y, x = np.mgrid[0:h, 0:w]; v = 1 - y / h
    ce = cielo(.5); monte = [] if solo_bus else montanas(); baliza('Inicio'); pl = plaza(); b = bus(modelo, MB)
    for q, n in zip(FOCOS.get(cual, FOCO_BUS), ('faro del bus derecho', 'faro del bus izquierdo')): PTS['Inicio ' + n + ('' if cual == 'Ruta13' else ' ' + cual)] = punto(MB @ Vector(q))
    for k, s in enumerate((-1, 1)): PTS[f'Inicio farol {k + 1}'] = punto(MT @ Vector((s * .520, -.400, .637)))
    PTS['Inicio puerta terminal'] = punto(MT @ Vector((0, -.25, .33))); PTS['Inicio ventana 1'] = punto(MT @ Vector((-.715, -.25, .42))); PTS['Inicio ventana 2'] = punto(MT @ Vector((.715, -.25, .42))); PTS['Inicio letrero 13'] = punto(MB @ Vector((0, .47, .515)))
    if not solo_bus:
        guarda('Inicio_Cielo', ce)
        # montanas
        apaga(b); apaga(pl); c, z = pase('montes'); rgb, a = separa(c); z = np.where(z > 400, 60, z); zw = .42 + (v - .5) * 2 * math.tan(math.radians(23)) * z; n = sm(.30, .70, nube(h, w, 21, 4.5, 2.8))
        f = 1 - np.exp(-np.maximum(z - 7, 0) / 46); baja = (sm(7, 12, z) * .8 + sm(13, 17.5, z) * .9 + sm(19.5, 24, z) * 1.0) * np.exp(-np.maximum(zw, 0) / (.55 + z * .028)) * (.40 + .80 * n); rgb = niebla(rgb, z, f * .86 + .16 * sm(20.5, 25, z) + .10 * sm(31, 43, z), CN); rgb = niebla(rgb, z, np.clip(baja, 0, .9), hl('#5E95DE')); ha = brillo(c * np.array([1, .25, .2, 1]) * (c[..., :1] > c[..., 2:3] * 4), .8, ((.004, .5), (.016, .35)), 1.2); rgb, a = suma_halo(rgb, a, ha)
        im_ = grado(rgb, 1.08); bo = sm(.30, .66, nube(h, w, 31, 5, 3.2)) * np.exp(-((v - .545) / .030) ** 2) * .55; im2 = im_ * (1 - bo[..., None]) + hexa('#86B4EE') * bo[..., None]; a2 = a + bo[..., None] * .75 * (1 - a); L1 = guarda('Inicio_Montanas', im2, a2); apaga(pl, False); apaga(monte)
        for o in bpy.context.scene.objects:
            if o.name.startswith('Beacon'): o.hide_render = True
    else: apaga(b)
    cache = f'{TMP}/plaza_{ESC}_{MU}.npz'                   # la plaza sin bus es la misma para toda la flota
    if solo_bus and os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(BLEND + '/R13_L_Terminal.blend'): q = np.load(cache); c, z = q['c'], q['z']
    else: c, z = pase('plaza'); np.savez(cache, c=c, z=z)
    A = np.clip(tono(separa(c)[0]), 0, 1); rgb, a = separa(c); rgb = niebla(rgb, z, (1 - np.exp(-np.maximum(z - 5.2, 0) / 9)) * .75, CN * .8); base = rgb; ab = a; ha = brillo(c, 1.1, ((.003, .40), (.011, .28), (.034, .20)), .9); r2, a2 = suma_halo(rgb, a, ha)
    if not solo_bus: L2 = guarda('Inicio_Terminal', grado(r2), a2)
    # bus: figura + lo que cambia en el piso (reflejo, luz de los faros)
    apaga(b, False); faros_bus(MB, 8, focos=FOCOS.get(cual), color='#8CFFC8' if cual == 'Espanto' else '#FFDB95'); oculta(b); c2, z2 = pase('piso_bus'); q, _ = separa(c2); q = niebla(q, z, (1 - np.exp(-np.maximum(z - 5.2, 0) / 9)) * .75, CN * .8); Bd, Ad = dec(grado(q)), dec(grado(base)); rm, am = matiz(Ad, Bd, .007); ym = np.linspace(1, 0, h)[:, None]; am = am * sm(.0, .5, ab) * sm(.455, .425, np.broadcast_to(ym, (h, w)))[..., None]
    oculta(b, True)
    for o in pl: o.visible_camera = False
    c3, _ = pase('bus'); rb, abu = separa(c3); rb = dec(grado(rb, 1.12)); at = abu + am * (1 - abu); rt = np.where(at > 1e-4, (rb * abu + rm * am * (1 - abu)) / np.maximum(at, 1e-4), 0); ha = brillo(c3, 1.3, ((.003, .30), (.012, .22), (.040, .16)), .9); rt, at = suma_halo(rt, at, ha); nom = 'Inicio_Bus_' + cual; L3 = guarda(nom, enc(np.clip(rt, 0, 1)), at)
    if solo_bus: return
    L4 = inicio_frente(); j = ce
    for q in (L1, L2, L3, L4): j = sobre(j, q)
    guardar_png(RENDERS + ('/prueba' if PRUEBA else '/muestra') + '_inicio.png', red(j)); print('R13 inicio compuesto', flush=True)
def nieblas(c, z, v, hor, camz, cn, monte):
    """bruma del paisaje entero en una sola pasada (Radio): lejana, de valle y a ras de suelo"""
    h, w = z.shape; rgb, a = separa(c); z = np.where(z > 400, 60, z); n = sm(.30, .70, nube(h, w, 21, 4.5, 2.8)); zw = camz + (v - hor) * 2 * math.tan(math.radians(23)) * z; f = 1 - np.exp(-np.maximum(z - 9.5, 0) / 46); rgb = niebla(rgb, z, f * .86 + .16 * sm(23, 28, z) + .10 * sm(34, 46, z), cn)
    baja = (sm(9.5, 14.5, z) * .8 + sm(15.5, 20, z) * .9 + sm(22, 26.5, z) * 1.0) * np.exp(-np.maximum(zw, 0) / (.55 + z * .028)) * (.40 + .80 * n); return niebla(rgb, z, np.clip(baja, 0, .9), hl('#5E95DE')), a, n
def radio_fondo():
    """lo que se ve por la ventana: plaza mojada, terminal, bus con los faros encendidos, cordillera y viaducto"""
    limpiar(); cz, hor = .46, .655; camara((-.035, -5.95, cz), 46, hor); h, w = int(H * ESC), int(W * ESC); v = 1 - np.mgrid[0:h, 0:w][0] / h; luces_noche_(); ce = cielo(hor, 12); montanas(); baliza('Radio'); plaza(); bus('R13_BusFino', MB); faros_bus(MB, 10)
    rnd = random.Random(4); F2.DET = 2; p = Pieza('Mata')
    for i in range(16): F2.rama_cafe(p, Vector((-.43 + rnd.uniform(-.13, .13), -3.75 + rnd.uniform(-.12, .10), .0)), rnd.uniform(-20, 200), rnd.uniform(.16, .23), rnd.uniform(1.0, 2.0), .6, 4, rnd.uniform(.095, .125), 70 + i, racimos=(2, 0)[i % 2], nf=5, clara=.5, ao0=.5, r=.004)
    hornear_ao([p.objeto(60)], dist=.08, fuerza=.8, minimo=.3, rayos=32); luz('AREA', (-.2, -4.4, .9), 9, '#FFE0B0', .5, mira=(-.45, -3.75, .12))
    for q, n in zip(FOCO_BUS, ('faro del bus derecho', 'faro del bus izquierdo')): PTS['Radio ' + n] = punto(MB @ Vector(q))
    for k, s in enumerate((-1, 1)): PTS[f'Radio farol {k + 1}'] = punto(MT @ Vector((s * .520, -.400, .637)))
    c, z = pase('radio_fondo'); rgb, a, n = nieblas(c, z, v, hor, cz, hl('#2F64B8'), None); rgb = rgb * a + dec(ce) * (1 - a); e = np.clip(c[..., :3], 0, None); rgb += brillo(np.where(z[..., None] < 30, e, 0), 1.15, ((.0025, .40), (.009, .28), (.030, .20)), 1.0)
    bo = sm(.30, .66, nube(h, w, 31, 5, 3.2)) * np.exp(-((v - hor - .045) / .028) ** 2) * .40 * (z > 12); j = grado(rgb, 1.10) * (1 - bo[..., None]) + hexa('#86B4EE') * bo[..., None]; guarda('Radio_Fondo', j)
# ------------------------------------------------------------------ RADIO: interior de la caseta. En el plano y = 0, 1 unidad = 1000 px de lamina
DC, ZC = 3.6, 1.75
def cam_interior(foco=None): return camara((.645, -DC, ZC), math.degrees(2 * math.atan(H / 2000 / DC)), ZC / (H / 1000), foco=foco, f=16)
def desgaste(nombre, color, base, rug=.38, capa=.3, radio=.010, cuanto=.5, metal=0, suciedad=.35, esc=14, metal_base=0):
    """pintura vieja: los cantos saltados dejan ver el material de abajo y hay mugre en los rincones"""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry'); bv = N('ShaderNodeBevel'); bv.samples = 8; bv.inputs[0].default_value = radio; d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(g.outputs['Normal'], d.inputs[0]); L(bv.outputs[0], d.inputs[1]); c = N('ShaderNodeTexCoord')
    n1 = N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = esc; n1.inputs['Detail'].default_value = 8; n1.inputs['Roughness'].default_value = .68; L(c.outputs['Object'], n1.inputs[0]); n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = esc * .35; n2.inputs['Detail'].default_value = 5; L(c.outputs['Object'], n2.inputs[0])
    e = N('ShaderNodeMath'); e.operation = 'MULTIPLY_ADD'; L(d.outputs['Value'], e.inputs[0]); e.inputs[1].default_value = -4; e.inputs[2].default_value = 4; q = N('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = 2.6; L(n1.outputs[0], q.inputs[0]); L(e.outputs[0], q.inputs[2]); r = N('ShaderNodeMapRange'); r.inputs[1].default_value = 2.05 - cuanto * .55; r.inputs[2].default_value = 2.13 - cuanto * .55; L(q.outputs[0], r.inputs[0])
    col = N('ShaderNodeMix'); col.data_type = 'RGBA'; col.inputs[6].default_value = (*hl(color), 1); col.inputs[7].default_value = (*(hl(color) * .45), 1); sr = N('ShaderNodeMapRange'); sr.inputs[1].default_value = .45; sr.inputs[2].default_value = .75; sr.inputs[4].default_value = suciedad; L(n2.outputs[0], sr.inputs[0]); L(sr.outputs[0], col.inputs[0]); ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .05; ao.samples = 8; mu = N('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = .75; L(col.outputs[2], mu.inputs[6]); L(ao.outputs['Color'], mu.inputs[7])
    f = N('ShaderNodeMix'); f.data_type = 'RGBA'; L(r.outputs[0], f.inputs[0]); L(mu.outputs[2], f.inputs[6]); f.inputs[7].default_value = (*hl(base), 1); L(f.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rug; p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = capa; p.inputs['Coat Roughness'].default_value = .12
    if metal_base: L(r.outputs[0], p.inputs['Metallic'])
    b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .35; b.inputs['Distance'].default_value = .004; b.invert = True; L(r.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal']); return m
def madera(nombre, c1, c2, eje=0, esc=1.0, rug=.30, capa=.6, hondo=.5):
    """veta larga con poros y barniz gastado"""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes['Principled BSDF']; c = N('ShaderNodeTexCoord'); oi = N('ShaderNodeObjectInfo'); mp = N('ShaderNodeMapping'); k = [16 * esc] * 3; k[eje] = 1.1 * esc; mp.inputs['Scale'].default_value = k; L(c.outputs['Object'], mp.inputs[0]); L(oi.outputs['Random'], mp.inputs['Location']) if False else None
    n = N('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 7; n.inputs['Distortion'].default_value = 1.1; n.inputs['Roughness'].default_value = .62; L(mp.outputs[0], n.inputs['Vector']); mw = N('ShaderNodeMath'); mw.operation = 'MULTIPLY'; mw.inputs[1].default_value = 40; L(oi.outputs['Random'], mw.inputs[0]); L(mw.outputs[0], n.inputs['W'])
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 7; n2.inputs['Detail'].default_value = 3; k2 = N('ShaderNodeMapping'); kk = [60 * esc] * 3; kk[eje] = 2.2 * esc; k2.inputs['Scale'].default_value = kk; L(c.outputs['Object'], k2.inputs[0]); L(k2.outputs[0], n2.inputs[0]); n2.inputs['Scale'].default_value = 1
    r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .34; r.color_ramp.elements[0].color = (*hl(c1), 1); r.color_ramp.elements[1].position = .66; r.color_ramp.elements[1].color = (*hl(c2), 1); L(n.outputs[0], r.inputs[0]); po = N('ShaderNodeMapRange'); po.inputs[1].default_value = .36; po.inputs[2].default_value = .48; po.inputs[3].default_value = .45; L(n2.outputs[0], po.inputs[0]); mu = N('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = hondo; L(r.outputs[0], mu.inputs[6]); L(po.outputs[0], mu.inputs[7]); L(mu.outputs[2], p.inputs['Base Color'])
    rr = N('ShaderNodeMapRange'); rr.inputs[3].default_value = rug * .65; rr.inputs[4].default_value = rug * 1.5; L(n.outputs[0], rr.inputs[0]); L(rr.outputs[0], p.inputs['Roughness']); p.inputs['Coat Weight'].default_value = capa; p.inputs['Coat Roughness'].default_value = .10; b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .003; L(po.outputs[0], b.inputs['Height']); L(b.outputs[0], p.inputs['Normal']); return m
def luces_interior():
    """lampara calida arriba a la izquierda, noche azul por la ventana y el ambar de la radio"""
    cielo_luz('#3A2416', '#4A3A38', .55); luz('AREA', (-1.1, -2.3, 2.7), 135, '#FFCB94', .6, mira=(.7, 0, 1.1)); luz('AREA', (.9, 1.6, 2.5), 70, '#5F9CFF', 1.5, mira=(.65, 0, 1.15)); luz('AREA', (2.3, -1.9, 1.9), 36, '#FFE0BC', .9, mira=(.9, 0, 1.1)); luz('AREA', (-.9, 1.0, 1.9), 26, '#6FA8FF', .8, mira=(.2, -.1, 1.1)); luz('AREA', (.6, -3.2, .5), 8, '#FFC890', 1.2, mira=(.8, 0, 1.15)).visible_glossy = False
def radio_ventana():
    """marco de ventana de finca: madera verde gastada, vidrios abiertos (alfa) y la pared de tabla hasta la mesa"""
    limpiar(); cam_interior(); ve = desgaste('verde viejo', '#164F49', '#8A5C36', .40, .35, .026, .50, esc=15); ve2 = desgaste('verde hondo', '#113D38', '#7A5230', .42, .3, .018, .45, esc=18); pa = madera('tabla pared', '#4A2815', '#94572F', 0, .9, .40, .35); cielo_luz('#241A18', '#2E3850', .55)
    luz('AREA', (-.9, -2.4, 3.0), 92, '#FFCB96', .8, mira=(.5, 0, 1.6)); luz('AREA', (2.0, -1.8, 1.6), 26, '#FFC58A', .8, mira=(1.0, 0, 1.8)); luz('AREA', (1.2, 2.2, 2.9), 130, '#5F9CFF', 1.6, mira=(.5, 0, 1.9)); luz('AREA', (-.8, 1.4, 2.0), 60, '#5F9CFF', .8, mira=(.1, 0, 1.9)); luz('POINT', (.95, -.35, 1.28), .9, '#FF9A2A', .05)
    Z0, Z1 = 1.385, 2.90
    def larguero(x, w, z0, z1, y=0, d=.11, m=None): caja(w, d, z1 - z0, .010, m or ve, T(x, y, (z0 + z1) / 2))
    def travesano(z, h, x0, x1, y=0, d=.11, m=None): caja(x1 - x0, d, h, .010, m or ve, T((x0 + x1) / 2, y, z))
    larguero(.095, .105, Z0, Z1, -.01, .15); larguero(1.275, .085, Z0, Z1, -.01, .15); larguero(-.06, .06, Z0, Z1); larguero(.026, .034, Z0, Z1, .01, .07, ve2)              # jambas
    travesano(Z0 - .005, .085, -.2, 1.5, -.01, .144); travesano(2.505, .062, .14, 1.24, 0, .11); travesano(1.96, .030, -.10, .05, .01, .07, ve2); larguero(.70, .040, 2.53, Z1, .005, .085)
    for x, s in ((.153, 1), (1.228, -1)): larguero(x, .014, Z0 + .04, Z1, .012, .05, ve2)                                                            # junquillos del vidrio
    travesano(Z0 + .043, .014, .14, 1.24, .012, .05, ve2); travesano(2.468, .014, .14, 1.24, .012, .05, ve2); travesano(2.541, .012, .14, 1.24, .012, .05, ve2)
    caja(1.9, .26, .036, .012, ve, T(.645, -.11, Z0 - .066)); caja(1.9, .05, .050, .010, ve2, T(.645, -.12, Z0 - .108))                              # alfeizar
    for i in range(3): caja(1.9, .05, .098, .008, pa, T(.645 + .1 * i, .015, 1.215 - .104 * i))
    for x, z in ((.095, 1.47), (.095, 2.42), (1.275, 1.47), (1.275, 2.42)): malla(bm_torno([(.012, 0), (.011, .004), (.006, .007), (0, .0075)], 16), im('clavo', '#3B3230', .7, .5, .1), T(x, -.086, z) @ R('X', 90))
    # falleba de hierro y gotas sobre la madera
    hi = im('hierro viejo', '#39312C', .8, .45, .2); malla(bm_caja(.030, .012, .105), hi, T(.112, -.092, 1.72), .005); tubo(suave([(.112, -.100, 1.72), (.112, -.135, 1.72), (.112, -.140, 1.700), (.112, -.140, 1.655)], 5), .0075, hi, None, 14); malla(I.esfera(.012, 20), hi, T(.112, -.140, 1.648))
    c, z = pase('ventana', rebotes=5); rgb, a = separa(c); guarda('Radio_Ventana', grado(rgb, 1.10, gan=1.0), a)

def radio_mesa():
    """mesa barnizada con la radio azul, el microfono de cable rizado y la taza de peltre. El reloj va apagado: la hora la escribe el juego"""
    limpiar(); cam_interior(); luces_interior(); az, azp = desgaste('azul radio', '#164A9E', '#B0A088', .32, .5, .026, .44, esc=24), desgaste('azul panel', '#143C82', '#A09480', .36, .4, .010, .34, esc=30); ne = im('baquelita', '#20222A', 0, .30, .5, ao=.5); ca = im('caucho', '#0E0E11', 0, .7, .1); hi = desgaste('chapa', '#3C414E', '#B0A492', .40, .2, .010, .42, .45, esc=30); cr = im('acero', '#C9CCD2', 1, .24, .3); la = im('laton', '#C98A3A', 1, .28, .3)
    ZM = .955; X0 = .365; LX, LZ, LY = .895, .435, .34; zb = ZM + .020; Vf = I.Vf; Mx = lambda x, z, y=0: T(X0 + x, -y, zb + z) @ Vf
    from r13_iconos import placa, redondea, circulo, suave as sv
    # mesa: cuatro tablones y canto
    ta = madera('mesa', '#3E1D0E', '#96532A', 0, .75, .20, .9, .45); y0 = -.40
    for i in range(5): d = .262; caja(2.4, d - .003, .05, .006, ta, T(.645 + .07 * (i % 3), y0 + d * (i + .5), ZM - .025))
    caja(2.4, .045, .085, .016, ta, T(.60, y0 - .014, ZM - .036)); fr = madera('frente mesa', '#24100A', '#54291A', 0, .55, .42, .35, .5)
    for i in range(6): caja(2.4, .04, .205, .006, fr, T(.645 + .06 * (i % 2), y0 + .03, ZM - .185 - .209 * i))
    # cuerpo de la radio
    cont = redondea([(0, 0), (LX, 0), (LX, LZ), (0, LZ)], .052, 10); placa(cont, LY, .016, az, Mx(0, 0, -LY)); dentro = redondea([(.022, .020), (LX - .022, .020), (LX - .022, LZ - .020), (.022, LZ - .020)], .040, 10); placa([cont, dentro], .026, .008, az, Mx(0, 0, 0)); placa(dentro, .010, .002, azp, Mx(0, 0, 0))
    for x in (.09, LX - .09): malla(bm_torno([(0, 0), (.034, 0), (.036, .006), (.032, .024), (0, .024)], 28), ca, T(X0 + x, .05, ZM - .003))
    # altavoz: placa atornillada con persianas en el circulo
    px, pz, pw, ph = .045, .048, .295, .340; placa(redondea([(px, pz), (px + pw, pz), (px + pw, pz + ph), (px, pz + ph)], .016, 6), .018, .004, hi, Mx(0, 0, .008)); cx, cz_ = px + pw / 2, pz + ph / 2; rr = .128; placa(circulo(rr, 72, cx, cz_), .004, .001, im('fondo altavoz', '#07080B', 0, .8, 0), Mx(0, 0, .0255))
    placa([circulo(rr + .008, 72, cx, cz_), circulo(rr - .002, 72, cx, cz_)], .010, .003, hi, Mx(0, 0, .022))
    for i in range(11):
        z = cz_ - rr + 2 * rr * (i + .5) / 11; a = math.sqrt(max(0, rr * rr - (z - cz_) ** 2)) - .006
        if a > .02: caja(2 * a, .004, .0185, .0015, hi, T(X0 + cx, -.034, zb + z) @ R('X', -32))
    for x in (px + .022, px + pw - .022):
        for z in (pz + .022, pz + ph - .022): M = Mx(x, z, .026); malla(bm_torno([(.0125, 0), (.012, .004), (.008, .0062), (0, .0066)], 20), cr, M); malla(bm_caja(.019, .0030, .003), ca, M @ T(0, 0, .0056) @ R('Z', 30 + 70 * (x * 9 + z * 5)))
    # pantalla de la hora (apagada)
    sx, sz, sw, sh = .530, .318, .305, .106; placa([redondea([(sx - sw / 2 - .020, sz - sh / 2 - .020), (sx + sw / 2 + .020, sz - sh / 2 - .020), (sx + sw / 2 + .020, sz + sh / 2 + .020), (sx - sw / 2 - .020, sz + sh / 2 + .020)], .020, 8), redondea([(sx - sw / 2, sz - sh / 2), (sx + sw / 2, sz - sh / 2), (sx + sw / 2, sz + sh / 2), (sx - sw / 2, sz + sh / 2)], .010, 8)], .020, .006, ne, Mx(0, 0, .009))
    vi = im('vidrio hora', '#0B0402', 0, .10, 1, '#FF7A10', .020); placa(redondea([(sx - sw / 2, sz - sh / 2), (sx + sw / 2, sz - sh / 2), (sx + sw / 2, sz + sh / 2), (sx - sw / 2, sz + sh / 2)], .010, 8), .004, .001, vi, Mx(0, 0, .010)); q_ = luz('AREA', (X0 + sx, -.05, zb + sz), .55, '#FF8A1E', .16, mira=(X0 + sx, -1, zb + sz - .55)); q_.visible_glossy = False; q_.visible_camera = False
    lx, lz = .785, .318; placa([circulo(.030, 40, lx, lz), circulo(.020, 40, lx, lz)], .012, .004, cr, Mx(0, 0, .009)); malla(bm_torno([(.020, 0), (.017, .010), (.010, .0165), (0, .0185)], 30), im('led', '#FFB73A', 0, .2, 1, '#FF9A1A', 9, 0), Mx(lx, lz, .010)); luz('POINT', (X0 + lx, -.07, zb + lz), .08, '#FF9A1E', .01).visible_glossy = False
    # perillas de metal cepillado con su escala
    bl = im('marcas', '#E8E2D0', 0, .5, .1, '#E8E2D0', .10)
    for kx, gi in ((.475, 38), (.725, -52)):
        kz = .135; M = Mx(kx, kz, .009)
        for i in range(13): a = math.radians(-135 + 270 * i / 12); malla(bm_caja(.0035, .016 if i % 3 == 0 else .010, .0015), bl, M @ R('Z', -math.degrees(a)) @ T(0, .088, .001))
        malla(bm_torno([(0, 0), (.066, 0), (.067, .006), (.060, .012), (.056, .012)], 56), ne, M); b = bm_torno([(.056, .010), (.055, .030), (.050, .036), (.047, .036)], 72)
        for v in b.verts:
            q = v.co.xy.length
            if q > .0545 and round(math.atan2(v.co.y, v.co.x) / 6.28318 * 72) % 2: v.co.x *= .955; v.co.y *= .955
        malla(b, ne, M, ang=25); malla(bm_torno([(.0475, .030), (.0470, .052), (.0435, .056), (.040, .0548), (0, .0548)], 64), im('perilla', '#D8B08A', 1, .26, .2), M); malla(bm_caja(.005, .024, .002), im('raya', '#FF9A2A', 0, .4, .3, '#FF8A1E', .7), M @ R('Z', gi) @ T(0, .030, .0552))
    caja(.150, .004, .020, .002, la, T(X0 + .600, -.013, zb + .226)); I.texto('RUTA 13', .012, .002, .0004, ne, Mx(.600, .226, .0155), .115, 1.1)
    # asa
    tubo(sv([(X0 + .255, .16, zb + LZ - .004), (X0 + .255, .16, zb + LZ + .014), (X0 + .262, .16, zb + LZ + .032), (X0 + .280, .16, zb + LZ + .042), (X0 + .32, .16, zb + LZ + .045), (X0 + .45, .16, zb + LZ + .046), (X0 + .575, .16, zb + LZ + .045), (X0 + .615, .16, zb + LZ + .042), (X0 + .633, .16, zb + LZ + .032), (X0 + .640, .16, zb + LZ + .014), (X0 + .640, .16, zb + LZ - .004)], 6), .014, ne, None, 18)
    # microfono de mano recostado en la radio, con rejilla y cable rizado
    Mm = T(.250, -.135, ZM + .132) @ R('Z', -14) @ R('Y', 24) @ R('X', 72); cm = redondea([(-.056, -.105), (.056, -.105), (.068, .020), (.064, .105), (-.064, .105), (-.068, .020)], .032, 8); placa(cm, .058, .016, ne, Mm @ T(0, 0, -.030), 7); placa(redondea([(-.047, -.006), (.047, -.006), (.045, .088), (-.045, .088)], .018, 6), .006, .002, hi, Mm @ T(0, 0, .0265))
    for i in range(6): placa(redondea([(-.036, -.0035), (.036, -.0035), (.036, .0035), (-.036, .0035)], .0033, 5), .003, .0008, im('ranura', '#050506', 0, .9, 0), Mm @ T(0, .008 + .0135 * i, .0310))
    caja(.016, .100, .030, .006, hi, Mm @ T(-.071, -.015, .0)); malla(bm_torno([(.015, 0), (.016, .010), (.013, .030), (.010, .042), (0, .042)], 24), ca, Mm @ T(0, -.100, 0) @ R('X', 90))
    a = Mm @ Vector((0, -.146, 0)); P = sv([a, a + Vector((-.004, -.016, -.020)), Vector((.205, -.245, ZM + .026)), Vector((.115, -.262, ZM + .023)), Vector((.070, -.200, ZM + .023)), Vector((.095, -.100, ZM + .023)), Vector((.190, .010, ZM + .023)), Vector((.290, .075, ZM + .030)), Vector((X0 + .01, .120, ZM + .075))], 30); LG = [0]
    for q, r in zip(P, P[1:]): LG.append(LG[-1] + (r - q).length)
    Q = []; vueltas = 46; tot = LG[-1]; n = vueltas * 12; j = 0; up = Vector((0, 0, 1))
    for i in range(n + 1):
        l = tot * i / n
        while j < len(P) - 2 and LG[j + 1] < l: j += 1
        t = (l - LG[j]) / max(1e-6, LG[j + 1] - LG[j]); c_ = P[j].lerp(P[j + 1], t); d = (P[j + 1] - P[j]).normalized(); u = d.cross(up).normalized(); w = u.cross(d); g = 6.28318 * vueltas * i / n; rz_ = .0175 * sm_(0, .06, i / n) * sm_(1, .95, i / n) + .001; Q.append(c_ + (u * math.cos(g) + w * math.sin(g)) * rz_)
    tubo(Q, .0062, ca, None, 8)
    # taza de peltre desportillada, con cafe
    pe = desgaste('peltre', '#F3E8D2', '#1B1F2B', .24, .8, .012, .20, .22, esc=13); bo = im('borde azul', '#16305E', 0, .2, .8); Mt = T(.062, .045, ZM); malla(bm_torno([(0, .004), (.088, .004), (.100, .014), (.104, .045), (.104, .185), (.106, .200), (.101, .202), (.097, .188), (.097, .030), (0, .022)], 64), pe, Mt); tubo([(.1045 * math.cos(6.28318 * i / 64), .1045 * math.sin(6.28318 * i / 64), .200) for i in range(64)], .0062, bo, Mt, 12, True); malla(bm_torno([(.0975, .150), (0, .152)], 48), im('cafe', '#2A1006', 0, .12, 1), Mt)
    tubo(sv([(.098, 0, .165), (.135, 0, .170), (.168, 0, .145), (.172, 0, .105), (.152, 0, .062), (.100, 0, .048)], 9), .0125, pe, Mt @ R('Z', -18), 18)
    PTS['Radio pantalla de la hora (centro)'] = punto((X0 + sx, -.014, zb + sz)); PTS['Radio pantalla de la hora (tamano util)'] = (round(sw * .90 / 1.29, 4), round(sh * .80 / 2.796, 4)); PTS['Radio led'] = punto((X0 + lx, -.024, zb + lz)); PTS['Radio perilla izquierda'] = punto((X0 + .475, -.06, zb + .135)); PTS['Radio perilla derecha'] = punto((X0 + .725, -.06, zb + .135)); PTS['Radio altavoz (centro)'] = punto((X0 + cx, -.03, zb + cz_)); PTS['Radio microfono'] = punto((.25, -.135, ZM + .13)); PTS['Radio canto de la mesa'] = punto((.645, y0, ZM))
    c, z = pase('mesa', int(MU * 1.4), rebotes=7); rgb, a = separa(c); ha = brillo(c, 1.2, ((.003, .5), (.010, .35), (.026, .25)), .9); rgb, a = suma_halo(rgb, a, ha); y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]; v = 1 - y / a.shape[0]; rgb = rgb * (1 - .45 * sm(.27, .05, v))[..., None]; guarda('Radio_Mesa', grado(rgb, 1.10), a)
def radio():
    """junta las tres para revisar contra el concepto"""
    d = TMP if PRUEBA else LAM; q = [leer_png(f'{d}/{n}.png') for n in ('Radio_Fondo', 'Radio_Ventana', 'Radio_Mesa')]; j = q[0][..., :3]
    for c in q[1:]: j = sobre(j, c)
    guardar_png(RENDERS + ('/prueba' if PRUEBA else '/muestra') + '_radio.png', red(j)); print('R13 radio compuesta', flush=True)
# ------------------------------------------------------------------ GARAJE: taller nocturno con tarima. Camara identica a la de PantGaraje.cs
def grupo(f, M):
    """lo que dibuje f() se mueve entero con M"""
    o0 = set(bpy.context.scene.objects); f(); bpy.context.view_layer.update()
    for o in bpy.context.scene.objects:
        if o not in o0 and o.parent is None: o.matrix_world = M @ o.matrix_world
def llanta(M, r=.125, g=.075, mat=None):
    n = 48; bm = bm_torno([(r * .58, -g * .42), (r * .70, -g * .50), (r * .90, -g * .46), (r, -g * .30), (r, -g * .10), (r * .975, -g * .085), (r * .975, g * .085), (r, g * .10), (r, g * .30), (r * .90, g * .46), (r * .70, g * .50), (r * .58, g * .42), (r * .52, 0), (r * .58, -g * .42)], n)
    for v in bm.verts:
        if math.hypot(v.co.x, v.co.y) > r * .985 and round(math.atan2(v.co.y, v.co.x) / 6.28318 * n) % 2: v.co.x *= .955; v.co.y *= .955
    return malla(bm, mat or im('llanta', '#1B1C20', 0, .62, .15), M, ang=32)
def garaje():
    limpiar(); s_ = bpy.context.scene; fv = 24; d = 1.36 / (2 * math.tan(math.radians(fv / 2)) * ASP); p = Vector((0, -d, .30 + d * .20)); cd = bpy.data.cameras.new('cam'); cam = une(bpy.data.objects.new('cam', cd)); s_.camera = cam; cam.matrix_world = Matrix.Translation(p) @ (p - Vector((0, 0, .02))).to_track_quat('Z', 'Y').to_matrix().to_4x4(); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 12 / math.tan(math.radians(fv / 2)); cd.clip_end = 200; medida()
    Vf, placa, redondea, circulo = I.Vf, I.placa, I.redondea, I.circulo; ZS = -.060; YP = 1.60
    cielo_luz('#22180F', '#2A3350', .50)
    # ---- piso de cemento gastado en losas, con manchas de agua
    LO = .40; mats = [desgaste(f'cemento{k}', c1, '#3A3C44', .46, .22, .020, .42, .80, esc=3.2 + k) for k, c1 in enumerate(('#6A625C', '#5C5856', '#746A60'))]; rl = random.Random(2)
    for j in range(14):
        for i in range(-3, 4):
            y = -3.75 + LO * j
            if y < YP - .02: caja(LO - .004, LO - .004, .05, .007, mats[rl.randrange(3)], T(LO * i + LO / 2 * (j % 2), y, ZS - .025 + rl.uniform(-.0015, .0015)) @ R('X', rl.uniform(-.25, .25)) @ R('Y', rl.uniform(-.25, .25)))
    # ---- tarima giratoria
    br = im('bronce', '#C98A2E', 1, .26, .4, ao=.5); osc = im('acero oscuro', '#2A2E38', .85, .34, .3, ao=.5); RT = .640
    malla(bm_torno([(0, ZS), (RT + .050, ZS), (RT + .052, ZS + .010), (RT + .040, ZS + .018), (RT + .030, ZS + .020)], 160), osc); malla(bm_torno([(RT + .014, ZS + .012), (RT + .014, -.020), (RT + .020, -.016), (RT + .022, -.006), (RT + .014, .0015), (RT - .004, .0015), (RT - .006, -.004)], 160), br)
    malla(bm_torno([(RT + .017, ZS + .020), (RT + .025, ZS + .026), (RT + .025, ZS + .036), (RT + .017, ZS + .040)], 160), im('filo encendido', '#FFD27A', 0, .3, 0, '#FFA542', 2.3, 0)); ta = madera('tarima', '#2A1810', '#6A4026', 1, 1.1, .20, .9, .45)
    for i in range(16):                                        # tablas recortadas al circulo
        w = 2 * (RT - .006) / 16; x = -RT + .006 + w * (i + .5); q = [(x + w * (k / 4 - .5) * .985) for k in range(5)]; P = [(a, math.sqrt(max(0, (RT - .008) ** 2 - a * a))) for a in q]; P = P + [(a, -b) for a, b in P[::-1]]; placa(P[::-1], .020, .0015, ta, T(0, 0, -.0205))
    placa([circulo(.500, 128), circulo(.488, 128)], .004, .001, br, T(0, 0, -.0025)); placa([circulo(.120, 64), circulo(.112, 64)], .004, .001, br, T(0, 0, -.0025))
    for i in range(24): g = math.radians(15 * i); malla(bm_torno([(.006, 0), (.0045, .0025), (0, .003)], 12), br, T((RT - .030) * math.cos(g), (RT - .030) * math.sin(g), -.001))
    # ---- muro del fondo con portalon abierto a la noche
    pa, zo, tr, vg = desgaste('muro taller', '#E8D3AE', '#B08A62', .62, .1, .020, .50, .42, esc=5), desgaste('zocalo taller', '#A63A22', '#D9BE97', .45, .3, .015, .45, .4, esc=9), desgaste('azul taller', '#1C8C84', '#7A5130', .42, .3, .016, .50, .3, esc=12), madera('viga taller', '#3E2112', '#8A5230', 2, 1.0, .38, .4)
    vh = madera('viga h', '#3E2112', '#8A5230', 0, 1.0, .38, .4); PW, PH = .50, 1.06; arco = [(-PW, -.2), (PW, -.2)] + [(PW * math.cos(math.radians(a)), PH - .26 + .26 * math.sin(math.radians(a))) for a in range(0, 181, 6)]
    placa([[(-1.6, -.1), (1.6, -.1), (1.6, 1.9), (-1.6, 1.9)], arco[::-1]], .16, .010, pa, T(0, YP + .16, ZS) @ Vf, 3)
    mo = [(PW, 0), (PW, .25), (PW, .50)] + [(PW * math.cos(math.radians(a)), PH - .26 + .26 * math.sin(math.radians(a))) for a in range(0, 181, 6)] + [(-PW, .50), (-PW, .25), (-PW, 0)]; tubo([(x, YP - .006, ZS + z) for x, z in mo], .026, tr, None, 10); tubo([(x, YP + .03, ZS + z) for x, z in [(a * .955, b * .985) for a, b in mo]], .014, vh, None, 8)
    for s in (-1, 1): caja(1.1, .022, .20, .005, zo, T(s * (PW + .57), YP - .010, ZS + .10)); caja(1.1, .030, .018, .004, tr, T(s * (PW + .57), YP - .014, ZS + .206))
    # la noche de afuera: la misma del inicio
    r = TMP + '/noche_garaje.png'; D_ = LAM if os.path.exists(LAM + '/Inicio_Montanas.png') else TMP; q = sobre(leer_png(f'{D_}/Inicio_Cielo.png'), leer_png(f'{D_}/Inicio_Montanas.png')); h0 = q.shape[0]; guardar_png(r, q[int(h0 * .13):int(h0 * .55)]); asp = q.shape[1] / (h0 * .42); mn = bpy.data.materials.new('noche'); mn.use_nodes = True; nt = mn.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(r); e.inputs[1].default_value = 1.15; nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
    an = 1.62; al = an / asp; bm = bmesh.new(); lu = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new(v) for v in ((-an / 2, 0, 0), (an / 2, 0, 0), (an / 2, 0, al), (-an / 2, 0, al))])
    for l in f.loops: l[lu].uv = (l.vert.co.x / an + .5, l.vert.co.z / al)
    malla(bm, mn, T(.10, YP + 1.1, -.34), ang=180); o1 = set(s_.objects); empedrado(-1.1, 1.1, YP + .16, YP + 1.14, 0, sem=9, nivel=-.002, zona=0)
    for o in s_.objects:
        if o not in o1 and o.parent is None: o.matrix_world = T(0, 0, ZS) @ o.matrix_world
    # hojas del portalon abiertas contra el muro
    for s in (-1, 1):
        for k in range(4): caja(.066, .018, .90, .004, tr, T(s * (PW + .075 + .070 * k), YP - .040, ZS + .47))
        for z in (.12, .48, .84): caja(.285, .012, .040, .004, vh, T(s * (PW + .18), YP - .054, ZS + z)); caja(.12, .006, .016, .002, osc, T(s * (PW + .10), YP - .062, ZS + z))
    # vigas del techo y lamparas de esmalte
    for x in (-.86, .86): caja(.07, .07, 2.0, .010, vg, T(x, YP - .10, .8))
    caja(3.2, .09, .10, .012, vh, T(0, YP - .12, 1.30)); es, bo = im('esmalte', '#1C7F78', 0, .22, .8, ao=.4), im('bombillo taller', '#FFE9B8', 0, .4, 0, '#FFC765', 14, 0)
    for x, y, z in ((-.60, .95, .955), (.60, .95, .955), (0, 1.25, 1.17)):
        M = T(x, y, z); tubo([(x, y, z + .05), (x, y, 2.2)], .0035, osc, None, 8); malla(bm_torno([(.018, .062), (.020, .040), (.040, .030), (.075, .010), (.092, -.018), (.089, -.020), (.072, .004), (.036, .022), (.014, .030)], 48), es, M); tubo([(x + .0905 * math.cos(6.28318 * i / 48), y + .0905 * math.sin(6.28318 * i / 48), z - .019) for i in range(48)], .0030, im('filo blanco', '#FFF6E2', 0, .3, .5), None, 8, True); malla(I.esfera(.024, 24, (1, 1, 1.15)), bo, T(x, y, z - .006)); luz('SPOT', (x, y, z - .035), 26 if x else 10, '#FFB868', .025, mira=(x * .55, y - .55, 0), cono=150, nombre='lampara')
    # ---- pared izquierda: tablero de herramientas, repisa y banco
    cl = im('tablero', '#B98450', 0, .7, .1, ao=.5, tex='Madera_C.png', escala=1.2); ac, ro = im('acero', '#C9CCD2', 1, .26, .3), im('mango rojo', '#D7301F', 0, .35, .5); YW = YP - .075
    def llave(M, L, r=.020): placa(redondea([(-r * .42, 0), (r * .42, 0), (r * .42, L), (-r * .42, L)], .002, 3), .006, .0015, ac, M); placa(redondea([(-r, L - r * .4), (-r, L + r * 1.2), (-r * .42, L + r * 1.5), (-r * .42, L + r * .5), (r * .42, L + r * .5), (r * .42, L + r * 1.5), (r, L + r * 1.2), (r, L - r * .4), (0, L - r * 1.3)], .002, 3)[::-1], .007, .0015, ac, M); placa([circulo(r * .95, 28), circulo(r * .48, 20)], .007, .0015, ac, M)
    def martillo(M): placa(redondea([(-.008, 0), (.008, 0), (.006, .15), (-.006, .15)], .003, 3), .012, .004, vg, M); placa(redondea([(-.040, .145), (.030, .145), (.034, .150), (.034, .170), (.030, .176), (-.020, .176), (-.045, .160)], .004, 3), .020, .004, osc, M @ T(0, 0, -.004))
    def desarmador(M, m): tubo([(0, 0, .006), (0, -.075, .006)], .0032, ac, M, 8); malla(bm_torno([(0, 0), (.010, .004), (.011, .030), (.009, .050), (0, .056)], 14), m, M @ T(0, 0, .006) @ R('X', -90))
    Mb = T(-.695, YW, ZS + .640) @ Vf; placa(redondea([(-.150, -.13), (.150, -.13), (.150, .13), (-.150, .13)], .008), .014, .003, cl, Mb)
    for i, L in enumerate((.135, .118, .102, .086)): llave(Mb @ T(-.125 + .036 * i, -.065, .020), L, .0155 - .0015 * i)
    martillo(Mb @ T(.045, -.085, .022)); desarmador(Mb @ T(.092, .02, .016), ro); desarmador(Mb @ T(.122, .02, .016), im('mango amarillo', '#F2B01E', 0, .35, .5))
    # (banco con prensa, latas y caja de herramientas)
    caja(.46, .26, .035, .006, vh, T(-.80, YP - .17, ZS + .345)); [caja(.04, .04, .33, .005, vg, T(x, y, ZS + .165)) for x in (-.62, -.98) for y in (YP - .07, YP - .27)]; caja(.42, .22, .018, .004, vh, T(-.80, YP - .17, ZS + .10))
    def caja_h(M): caja(.15, .075, .060, .008, ro, M @ T(0, 0, .030)); placa(redondea([(-.0375, .060), (.0375, .060), (.020, .086), (-.020, .086)], .006), .150, .004, ro, M @ T(-.075, 0, 0) @ R('Z', 90) @ R('X', 90)); tubo(suave([(-.035, 0, .084), (-.032, 0, .104), (.032, 0, .104), (.035, 0, .084)], 5), .0045, osc, M, 8); caja(.018, .008, .020, .002, ac, M @ T(0, -.040, .052))
    caja_h(T(-.66, YP - .18, ZS + .363) @ R('Z', 8)); caja(.06, .05, .05, .008, osc, T(-.86, YP - .25, ZS + .388)); caja(.075, .030, .030, .006, ac, T(-.86, YP - .285, ZS + .420)); tubo([(-.895, YP - .315, ZS + .400), (-.825, YP - .315, ZS + .400)], .0035, ac, None, 8)
    def lata(x, y, z, r, h, c1, c2): M = T(x, y, z); malla(bm_torno([(0, 0), (r, 0), (r * 1.03, .003), (r, .006), (r, h - .006), (r * 1.03, h - .003), (r * .95, h), (0, h - .004)], 32), im('lata' + c1, c1, .2, .3, .5), M); malla(bm_torno([(r * 1.008, h * .28), (r * 1.008, h * .72)], 32), im('etiq' + c2, c2, 0, .4, .3), M)
    lata(-.74, YP - .22, ZS + .363, .026, .072, '#E8B62A', '#1F3F8C'); lata(-.80, YP - .13, ZS + .363, .030, .085, '#1F8E7A', '#F4E6C2'); caja(.32, .10, .016, .004, vh, T(-.765, YP - .07, ZS + .860))
    for x, r, h, c1, c2 in ((-.86, .024, .070, '#C7331F', '#F4E6C2'), (-.80, .024, .070, '#E8B62A', '#1F3F8C'), (-.735, .028, .085, '#2A6FB8', '#F4E6C2'), (-.67, .022, .060, '#1F8E7A', '#E8B62A'), (-.625, .020, .058, '#C7331F', '#F4E6C2')): lata(x, YP - .07, ZS + .868, r, h, c1, c2)
    # ---- derecha: pila de llantas, tambor, escudo de la ruta y placas
    for i, (dx, dy) in enumerate(((0, 0), (.012, -.008), (-.010, .006))): llanta(T(.775 + dx, YP - .20 + dy, ZS + .040 + .077 * i) @ R('Z', 25 * i), .140, .077)
    llanta(T(.665, YP - .385, ZS + .118) @ R('Z', 18) @ R('X', 76), .118, .066)
    grupo(I.Escudo, T(.695, YW + .005, ZS + .690) @ S(.125)); ga = im('galon', '#D7301F', 0, .35, .5); caja(.10, .055, .125, .012, ga, T(.585, YP - .17, ZS + .064)); tubo(suave([(.555, YP - .17, ZS + .125), (.558, YP - .17, ZS + .146), (.600, YP - .17, ZS + .146), (.606, YP - .17, ZS + .125)], 5), .006, ga, None, 10); malla(bm_torno([(.010, 0), (.010, .016), (0, .018)], 14), osc, T(.620, YP - .17, ZS + .125))
    for x, z, t in ((.625, .905, 'RTA 013'), (.715, .440, 'SAL 357')): placa(redondea([(-.085, -.026), (.085, -.026), (.085, .026), (-.085, .026)], .006), .006, .0015, im('placa', '#F2C22E', 0, .4, .4), T(x, YW, ZS + z) @ Vf @ R('Z', 3 if x < .7 else -5)); I.texto(t, .026, .004, .0005, im('tinta placa', '#17181C', 0, .5, .1), T(x, YW, ZS + z) @ Vf @ R('Z', 3 if x < .7 else -5) @ T(0, 0, .008), .135, 1.0)
    # ---- primer plano: a los lados, fuera del centro
    caja_h(T(.43, -.86, ZS) @ R('Z', -24) @ S(1.25)); llanta(T(-.47, -.80, ZS + .034) @ R('Z', 12), .105, .064); lata(-.30, -.93, ZS, .026, .070, '#E8B62A', '#1F3F8C')
    # ---- luz
    luz('AREA', (0, YP + .9, 1.4), 26, '#5F9CFF', 1.1, mira=(0, 0, 0)); luz('AREA', (-1.5, -2.6, 2.3), 34, '#FFC890', 1.0, mira=(0, .3, .1)); luz('AREA', (1.6, -2.4, 1.9), 20, '#8FB8FF', 1.0, mira=(0, .4, .1)); luz('AREA', (0, YP - .9, 1.9), 14, '#FFC07A', .9, mira=(0, YP, .55))
    PTS['Garaje tarima (centro, altura 0)'] = punto((0, 0, 0)); PTS['Garaje tarima borde izquierdo'] = punto((-RT, 0, 0)); PTS['Garaje tarima borde derecho'] = punto((RT, 0, 0)); PTS['Garaje tarima borde de adelante'] = punto((0, -RT, 0)); PTS['Garaje tarima borde de atras'] = punto((0, RT, 0))
    for k, x in enumerate((-.60, .60)): PTS[f'Garaje lampara {k + 1}'] = punto((x, .95, .95))
    c, z = pase('garaje', transparente=False, rebotes=7); rgb = c[..., :3] + brillo(c, 1.2, ((.0025, .50), (.010, .34), (.034, .24)), 1.0); j = grado(rgb, 1.10); guarda('Garaje_Fondo', j)
    if 'bus' in os.environ.get('R13_CON', ''): I.trae('R13_BusAlta', R('Z', 180 - 32)); c, z = pase('garaje_bus', 48, transparente=False); guardar_png(RENDERS + '/prueba_garaje_bus.png', red(grado(c[..., :3] + brillo(c), 1.1)))
def red(a, m=900):
    k = max(1, a.shape[0] // m); h, w = a.shape[0] // k * k, a.shape[1] // k * k; return a[:h, :w].reshape(h // k, k, w // k, k, -1).mean((1, 3)) if k > 1 else a
def inicio_frente():
    """ramas de cafeto cargadas en las dos esquinas, muy cerca de la camara"""
    limpiar(); camara((0, -3.47, .42), 46, .5, foco=1.05, f=11); cielo_luz('#2A4A80', '#5C93E0', .7); luz('AREA', (0, -1.85, .62), 6, '#FFC890', .5, mira=(0, -2.45, .05)); luz('AREA', (0, -2.2, 1.5), 20, '#A8CCFF', .9, mira=(0, -2.45, 0)); luz('AREA', (0, -3.9, 1.0), 3.6, '#F2FFE6', .9, mira=(0, -2.45, .05))
    rnd = random.Random(8); F2.DET = 3; p = Pieza('Ramas')
    for s in (-1, 1):
        for i in range(17):
            t = i / 16; dx = .315 - .215 * t + rnd.uniform(-.02, .02); z = .10 - .30 * t ** .8 + rnd.uniform(-.03, .03); y = rnd.uniform(-2.56, -2.30); az = rnd.uniform(95, 215); L = rnd.uniform(.11, .16); F2.rama_cafe(p, Vector((s * dx, y, z)), az if s > 0 else 180 - az, L, rnd.uniform(.8, 1.6), .55, 4, rnd.uniform(.085, .110), 40 + i + 30 * s, racimos=(2, 0, 1)[i % 3], nf=6, clara=.6, ao0=.6, r=.0035)
    hornear_ao([p.objeto(60)], dist=.06, fuerza=.8, minimo=.30, suelo=None, rayos=32); c, _ = pase('frente'); rgb, a = separa(c); return guarda('Inicio_Frente', grado(rgb, 1.12, gan=1.0), a)

def solo_cielo(): guarda('Cielo', cielo(.5))
TAREAS = {'piezas': piezas, 'inicio': inicio, 'frente': inicio_frente, 'cielo': solo_cielo, 'bus': lambda: inicio(solo_bus=True), 'compon': lambda: compon_inicio(), 'radio_fondo': radio_fondo, 'radio_ventana': lambda: radio_ventana(), 'radio_mesa': lambda: radio_mesa(), 'radio': lambda: radio(), 'garaje': lambda: garaje()}
def laminas_md():
    """ArtSource/Renders/laminas.md: camaras y puntos 0..1 desde abajo a la izquierda. Corre sin Blender nuevo: -- md"""
    q = json.load(open(BLEND + '/puntos_laminas.json')); f = lambda v: '(' + ' · '.join(f'{x:.4f}' for x in v) + ')'
    def tabla(pre, quita=()): return ['| punto | x · y |', '|---|---|'] + [f'| {k[len(pre) + 1:]} | {f(v)} |' for k, v in q.items() if k.startswith(pre + ' ') and not any(t in k for t in quita)]
    flota = ('Brisa', 'Chiva', 'Orbita', 'Mirador', 'Lucero', 'Niebla', 'Carnaval', 'Espanto'); hay = ['Ruta13'] + [b for b in flota if os.path.exists(f'{LAM}/Inicio_Bus_{b}.png')]
    L = ['# Laminas de Ruta 13', '', 'Todas miden 1290 x 2796 px, menos las postales. Los puntos van de 0 a 1 desde la esquina de abajo a la izquierda.', 'Salen de `ArtSource/Blender/scripts/r13_laminas.py` (proyectados con la camara de cada lamina); `-- md` vuelve a escribir este archivo.', '',
         '## Inicio', '', 'Orden de atras hacia adelante: `Inicio_Cielo` (opaca), `Inicio_Montanas`, `Inicio_Terminal` (incluye la plaza mojada), `Inicio_Bus_<Modelo>` (bus + su reflejo + la luz de los faros en el piso), `Inicio_Frente` (cafeto).',
         'Camara: posicion (0, -3.47, .42), campo vertical 46 grados, horizonte en y = .50.', 'La terminal y el bus comparten piso: si hay paralaje, deben moverse juntas. El cielo y las montanas pueden moverse aparte.', ''] + tabla('Inicio', tuple(' ' + b for b in flota)) + ['',
         'El farol 1 y la ventana 1 caen fuera de la pantalla (x negativa): no llevan halo.', '', '### Buses', '', 'Todos usan la misma camara, el mismo sitio y los mismos dos puntos de faro que `Inicio_Bus_Ruta13`: derecho ' + f(q['Inicio faro del bus derecho']) + ', izquierdo ' + f(q['Inicio faro del bus izquierdo']) + '.', 'Laminas listas: ' + ', '.join(f'`Inicio_Bus_{b}`' for b in hay) + '.'] + (['En `Inicio_Bus_Orbita` los faros son cunas alargadas, no discos: el mismo punto cae en su centro, pero el halo conviene un 30 % mas chico.'] if 'Orbita' in hay else []) + ['',
         '## Radio', '', 'Orden: `Radio_Fondo` (opaca, lo que se ve por la ventana), `Radio_Ventana` (marco), `Radio_Mesa` (mesa, radio, pocillo y microfono).', 'Camara del fondo: posicion (-.035, -5.95, .46), campo vertical 46 grados, horizonte en y = .655.', ''] + tabla('Radio') + ['',
         'La hora se escribe dentro de la pantalla oscura (centro y tamano util de la tabla). El led y las perillas ya vienen dibujados; el led puede llevar halo.', '',
         '## Garaje', '', '`Garaje_Fondo` es opaca y esta hecha con la camara exacta de PantGaraje: campo vertical 24 grados, distancia 6.934, altura 1.687, mirando a la altura .02.', 'La tarima tiene radio .640 y su cara de arriba esta en altura 0, donde apoyan las ruedas de los buses `_Alta`.', ''] + tabla('Garaje') + ['',
         '## Terror, la curva 32', '', 'Orden: `Terror_Fondo` (opaca) y `Terror_Frente` (con alfa). Salen de `r13_postales2.py`. Puntos medidos sobre la imagen, para parpadeos y halos; las luces ya vienen dibujadas.', '', '| punto | x · y |', '|---|---|',
         '| faro del bus viejo izquierdo | (0.409 · 0.433) |', '| faro del bus viejo derecho | (0.465 · 0.435) |', '| ventana de la casona | (0.599 · 0.729) |', '| farol de la izquierda | (0.108 · 0.574) |', '| farol del poste | (0.726 · 0.682) |', '| farol del borde derecho | (0.997 · 0.425) |', '| farolito izquierdo de la casona | (0.459 · 0.682) |', '| farolito derecho de la casona | (0.623 · 0.682) |', '| luna (centro; radio .108 del ancho) | (0.700 · 0.872) |', '| rombo 32 | (0.646 · 0.415) |', '',
         '## Postales', '', 'Las `Postal_*` miden 1440 x 1052 px y son opacas. `Postal_Mar`, `Postal_Saca`, `Postal_Nueva` y `Postal_T` salen de `r13_postales3.py`.', '',
         '## Halos del tablero', '', 'En `BusVista` los destellos de los faros estan en (+-.075, .10, .335). Los faros de los buses de tablero, con la escala .88, quedan en (+-.104, .156, .435) para la flota nueva y en (+-.130, .199, .368) para `Bus_Ruta13`.', '']
    open(RENDERS + '/laminas.md', 'w').write('\n'.join(L)); print('R13 laminas.md')
TAREAS['md'] = laminas_md
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]
    if 'prueba' in arg: PRUEBA = True; ESC = .34; MU = 40; arg.remove('prueba')
    if 'media' in arg: PRUEBA = True; ESC = .5; MU = 48; arg.remove('media')
    for n in arg:
        if n.startswith('bus:'): inicio(f'R13_Bus_{n[4:]}_Fino', True); compon_inicio(n[4:])
        else: TAREAS[n]()
    if PTS:
        r = (TMP if PRUEBA else BLEND) + '/puntos_laminas.json'; q = json.load(open(r)) if os.path.exists(r) else {}; q.update(PTS); json.dump(q, open(r, 'w'), ensure_ascii=False, indent=1)
    for k, v in PTS.items(): print('R13 punto', k, v)
