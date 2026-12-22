# -*- coding: utf-8 -*-
"""Texturas con mosaico de Ruta 13. Uso: Blender -b -P r13_texturas.py -- [nombres]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
os.makedirs(TEX, exist_ok=True)

def ruido(n, beta, sem, fmin=1, fmax=1e9, estira=(1, 1)):
    """ruido periodico 1/f^beta, normalizado a media 0, desviacion 1."""
    g = np.random.default_rng(sem); e = np.fft.fft2(g.standard_normal((n, n)))
    fy = np.fft.fftfreq(n)[:, None] * n * estira[1]; fx = np.fft.fftfreq(n)[None] * n * estira[0]; f = np.sqrt(fx * fx + fy * fy)
    k = np.where((f >= fmin) & (f <= fmax), 1 / np.maximum(f, .5) ** (beta / 2 * 1.0), 0); k[0, 0] = 0
    a = np.fft.ifft2(e * k).real; return a / a.std()

def desenfoque(a, s):
    n, m = a.shape[:2]; fy = np.fft.fftfreq(n)[:, None]; fx = np.fft.fftfreq(m)[None]
    k = np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy)); return np.fft.ifft2(np.fft.fft2(a) * k).real

def worley(n, c, sem, jit=.85, alarga=None):
    """distancias F1,F2 e id, periodico, c celdas por lado."""
    g = np.random.default_rng(sem); cx, cy = (c, c) if np.isscalar(c) else c
    P = g.random((cy, cx, 2)) * jit + (1 - jit) / 2; ID = g.random((cy, cx))
    y, x = np.mgrid[0:n, 0:n] / n; X = x * cx; Y = y * cy; ix = X.astype(int); iy = Y.astype(int)
    f1 = np.full((n, n), 9.); f2 = f1.copy(); idd = np.zeros((n, n))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            jx = ix + dx; jy = iy + dy; p = P[jy % cy, jx % cx]
            d = np.hypot((jx + p[..., 0] - X) * (1 if not alarga else alarga[0]), (jy + p[..., 1] - Y) * (1 if not alarga else alarga[1]))
            i = ID[jy % cy, jx % cx]; nuevo = d < f1
            f2 = np.where(nuevo, f1, np.minimum(f2, d)); idd = np.where(nuevo, i, idd); f1 = np.where(nuevo, d, f1)
    return f1, f2, idd

def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mez(a, b, t): return a + (b - a) * t[..., None]
def rampa(t, paradas):
    """paradas [(t, '#hex')...]"""
    t = np.clip(t, 0, 1); x = [p[0] for p in paradas]; c = np.array([hexa(p[1]) for p in paradas])
    return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)

def normal_de(h, fuerza):
    """h en unidades de pixel; convencion OpenGL (+Y arriba). Fila 0 = arriba."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    n = np.stack([-dx * fuerza, dy * fuerza, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5

def saca(nombre, c, n=None, a=None):
    if a is not None: c = np.dstack([c, a])
    guardar_png(f'{TEX}/{nombre}_C.png', c)
    if n is not None: guardar_png(f'{TEX}/{nombre}_N.png', n)
    print('R13 textura', nombre, c.shape, flush=True)

# ------------------------------------------------------------------ hierba (briznas de verdad, renderizadas)
def hierba(n=1024):
    s = limpiar(); g = np.random.default_rng(13)
    zona = ruido(64, 2.6, 5, 1, 6)                     # manchas suaves de tono, periodicas
    verts = []; caras = []; cols = []
    def brizna(x, y, ang, lar, anc, cae, col):
        dx, dy = math.cos(ang), math.sin(ang); px, py = -dy, dx
        pts = []
        for t, w in ((0, 1), (.4, .95), (.75, .62), (1, 0)):
            d = lar * cae * (t ** 1.4); h = lar * (1 - cae * .45) * math.sin(min(1, t) * 1.5) * .8
            pts.append((x + dx * d, y + dy * d, h, w * anc / 2))
        for ox in (-1, 0, 1):
            if not -.12 < x + ox < 1.12: continue
            for oy in (-1, 0, 1):
                if not -.12 < y + oy < 1.12: continue
                b = len(verts)
                for i, (qx, qy, qz, w) in enumerate(pts):
                    sombra = (.50, .78, 1.0, 1.12)[i]; cc = tuple(np.clip(col * sombra, 0, 1))
                    if w > 0: verts.extend([(qx + ox - px * w, qy + oy - py * w, qz), (qx + ox + px * w, qy + oy + py * w, qz)]); cols.extend([cc, cc])
                    else: verts.append((qx + ox, qy + oy, qz)); cols.append(cc)
                caras.extend([(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4), (b + 4, b + 5, b + 6)])
    base = [lineal(hexa(h)) for h in ('#5E8413', '#6F9618', '#4F7714', '#87A623', '#5B8A1C', '#9BAE35')]
    mac = g.random((1900, 2))
    for (cx, cy) in mac:                               # macollas: varias briznas abiertas en abanico
        z = zona[int(cy * 64) % 64, int(cx * 64) % 64]; a0 = g.random() * 6.283; k = g.integers(7, 13)
        tono = base[g.choice(6, p=[.27, .22, .22, .12, .12, .05])] * (1 + .10 * z) * g.uniform(.85, 1.15)
        for j in range(k):
            a = a0 + g.normal(0, 1.1); r = g.random() * .012
            brizna(cx + r * math.cos(a), cy + r * math.sin(a), a, g.uniform(.035, .075), g.uniform(.0048, .0082), g.uniform(.45, .95), tono * g.uniform(.82, 1.2))
    me = bpy.data.meshes.new('h'); me.from_pydata(verts, [], caras)
    ca = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.hstack([np.array(cols), np.ones((len(cols), 1))]).astype(np.float32).ravel())
    o = bpy.data.objects.new('h', me); s.collection.objects.link(o)
    suelo = bpy.data.meshes.new('s'); suelo.from_pydata([(-1, -1, 0), (2, -1, 0), (2, 2, 0), (-1, 2, 0)], [], [(0, 1, 2, 3)])
    os_ = bpy.data.objects.new('s', suelo); s.collection.objects.link(os_)
    def mat(nodo):
        m = bpy.data.materials.new('x'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); nodo(nt, out); return m
    def difusa(nt, out):
        d = nt.nodes.new('ShaderNodeBsdfDiffuse'); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'C'
        t = nt.nodes.new('ShaderNodeBsdfTranslucent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .25
        nt.links.new(v.outputs[0], d.inputs[0]); nt.links.new(v.outputs[0], t.inputs[0]); nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    def tierra(nt, out):
        d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*lineal(hexa('#2E4A0C')), 1); nt.links.new(d.outputs[0], out.inputs[0])
    def norm(nt, out):
        ge = nt.nodes.new('ShaderNodeNewGeometry'); vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'
        vm.inputs[1].default_value = (.5, .5, .5); vm.inputs[2].default_value = (.5, .5, .5); e = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(ge.outputs['Normal'], vm.inputs[0]); nt.links.new(vm.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], out.inputs[0])
    d = bpy.data.cameras.new('c'); d.type = 'ORTHO'; d.ortho_scale = 1; c = bpy.data.objects.new('c', d); c.location = (.5, .5, 5); s.collection.objects.link(c); s.camera = c
    s.render.resolution_x = s.render.resolution_y = n
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.25
    tmp = os.environ.get('TMPDIR', '/tmp') + '/r13_hierba'
    me.materials.append(mat(difusa)); suelo.materials.append(mat(tierra)); s.cycles.max_bounces = 5
    render(tmp + '_c.png', 'CYCLES', 96); C = leer_png(tmp + '_c.png')[..., :3]
    me.materials[0] = mat(norm); suelo.materials[0] = mat(norm); s.view_settings.view_transform = 'Raw'
    s.cycles.use_denoising = False; s.cycles.samples = 24; s.render.filepath = tmp + '_n.png'; bpy.ops.render.render(write_still=True)
    N = leer_png(tmp + '_n.png')[..., :3] * 2 - 1
    N[..., :2] *= .45; N[..., 2] = np.abs(N[..., 2]) + .35; N /= np.linalg.norm(N, axis=-1, keepdims=True)
    # quitar la variacion grande (repeticion visible) y fijar la media en el verde del concepto
    for i in range(3): C[..., i] = C[..., i] - .75 * (desenfoque(C[..., i], 60) - C[..., i].mean())
    C = C * .42 + .58 * np.stack([desenfoque(C[..., i], 2.2) for i in range(3)], -1)   # hierba mas mullida: menos ruido a 160 px por celda
    obj = hexa('#5C8216'); C = np.clip(C * (obj / C.mean((0, 1))), 0, 1)
    print('R13 hierba media', (C.mean((0, 1)) * 255).astype(int), 'desv', C.std((0, 1)))
    saca('Hierba', C, N * .5 + .5)

# ------------------------------------------------------------------ procedurales
def asfalto(n=1024):
    grano = ruido(n, 0, 1, 90, 420); medio = ruido(n, 1.2, 2, 6, 60); grande = ruido(n, 3, 3, 1, 5)
    f1, f2, i = worley(n, 170, 4); piedra = sm(.55, .15, f1) * (i > .62)
    t = .5 + .07 * grano + .05 * medio + .05 * grande
    c = rampa(t, [(0, '#1E1C24'), (.5, '#302D38'), (1, '#4A4652')]); c = mez(c, np.broadcast_to(hexa('#5B5763'), c.shape), piedra * .38)
    # grietas finas
    g1, g2, _ = worley(n, 4, 9, 1); dis = ruido(n, 2.4, 12, 1, 60) * .05; gr = sm(.020, .0, np.abs(g2 - g1 + dis)) * sm(.2, 1.2, ruido(n, 2.8, 7, 1, 4))
    c = mez(c, np.broadcast_to(hexa('#17151C'), c.shape), gr * .7)
    h = .5 * grano + 2.2 * piedra - 3 * gr
    charco = sm(.1, 1.3, ruido(n, 3.2, 21, 1, 7))       # zonas mojadas: mas oscuras, lisas y brillantes
    c = c * (1 - .22 * charco[..., None]); brillo = .55 + .45 * charco - .12 * np.clip(grano, -1, 1) * (1 - charco)
    nn = normal_de(h * (1 - .8 * charco), .38); saca('Asfalto', c, nn, brillo)

def tierra(n=1024):
    a = ruido(n, 2.2, 31); g = ruido(n, .6, 33, 40, 400); w = ruido(n, 2.2, 35, 2, 80)
    c = rampa(.5 + .16 * a + .06 * g, [(0, '#3B2413'), (.45, '#6A4526'), (.8, '#8C6037'), (1, '#A87B4B')]); h = a * 2 + g * .5
    for cel, sem, um, rad in ((9, 32, .62, .42), (19, 34, .70, .40)):      # piedras grandes y chicas, de borde irregular
        f1, f2, i = worley(n, cel, sem); r = rad * (.55 + .45 * ((i * 7) % 1)); d = f1 + .05 * w; p = sm(0, .06, r - d) * (i > um)
        c = c * (1 - .45 * (sm(.10, 0, d - r) * (i > um) * (1 - p))[..., None])
        c = mez(c, rampa((i - um) / (1 - um) * .8 + .12 + .06 * g - .25 * d / r, [(0, '#5A4B40'), (.5, '#85766A'), (1, '#B3A595')]), p); h = h + p * 60 / cel * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))
    saca('Tierra', c, normal_de(h, .45))

def piedra(n=1024):
    a = ruido(n, 2.5, 41); b = ruido(n, 1.3, 42, 8, 300); g1, g2, i = worley(n, 5, 43, 1)
    gr = sm(.06, 0, np.abs(g2 - g1 + .10 * ruido(n, 2.2, 44, 2, 60))) * sm(-.4, .8, a)
    t = .52 + .12 * a + .07 * b + .10 * (i - .5); c = rampa(t, [(0, '#3E3B46'), (.5, '#77727C'), (.85, '#A09BA3'), (1, '#BDB8BC')])
    musgo = sm(.9, 1.9, ruido(n, 2.6, 45) + .3 * b); c = mez(c, rampa(.5 + .2 * b, [(0, '#3E5217'), (1, '#6F8530')]), musgo * .55)
    c = mez(c, np.broadcast_to(hexa('#2B2932'), c.shape), gr * .75); saca('Piedra', c, normal_de(a * 3 + b * 1.2 - gr * 6, .5))

def concreto(n=512):
    a = ruido(n, 2.4, 51); g = ruido(n, .4, 52, 30, 250); f1, _, i = worley(n, 40, 53); poro = sm(.22, .08, f1) * (i > .8)
    t = .55 + .10 * a + .05 * g; c = rampa(t, [(0, '#85808A'), (.55, '#B4AEB4'), (1, '#D4CED0')]); c = c * (1 - .35 * poro[..., None])
    saca('Concreto', c, normal_de(a + g * .5 - poro * 3, .5))

def bordillo(n=512):
    a = ruido(n, 2.0, 55); g = ruido(n, .5, 56, 20, 250); y, x = np.mgrid[0:n, 0:n] / n
    u = (x * 4) % 1; junta = sm(.028, .010, np.minimum(u, 1 - u)); tono = np.random.default_rng(3).random(4)[(x * 4).astype(int) % 4]
    t = .62 + .08 * a + .06 * g + .12 * (tono - .5); c = rampa(t, [(0, '#8E8592'), (.5, '#C6BCC9'), (1, '#EDE4EC')]); c = c * (1 - .38 * junta[..., None])
    saca('Bordillo', c, normal_de(a * .8 + g * .5 - junta * 5, .5))

def revoque(n=512):
    a = ruido(n, 2.3, 61); g = ruido(n, 1.0, 62, 12, 200); t = .70 + .07 * a + .05 * g
    c = rampa(t, [(0, '#B9B0A4'), (.6, '#EFEAE2'), (1, '#FFFFFF')]); saca('Revoque', c, normal_de(a * 1.4 + g * .8, .5))

def madera(n=1024):
    """vetas a lo largo de U, 6 tablas en V"""
    y, x = np.mgrid[0:n, 0:n] / n; k = 6; tab = (y * k).astype(int); v = (y * k) % 1; g = np.random.default_rng(71); des = g.random(k)[tab]; ton = g.random(k)[tab]
    veta = np.zeros((n, n)); base = ruido(n, 2.2, 72, estira=(9, 1)); fina = ruido(n, 1.0, 73, 20, 480, estira=(22, 1))
    fase = v * 9 + base * .55 + des * 7; veta = .5 + .5 * np.sin(fase * 6.283)
    t = .48 + .16 * (veta - .5) + .08 * fina + .05 * base + .22 * (ton - .5)
    c = rampa(t, [(0, '#3A2212'), (.4, '#74492A'), (.7, '#9C6A3E'), (1, '#C39160')]); ju = sm(.045, .012, np.minimum(v, 1 - v)); c = c * (1 - .72 * ju[..., None])
    saca('Madera', c, normal_de(veta * .8 + fina * .7 - ju * 9, .45))

def teja(n=512):
    a = ruido(n, 2.2, 81); g = ruido(n, .8, 82, 16, 250); m = sm(1.0, 2.2, ruido(n, 2.4, 83)); hum = sm(.6, 2, ruido(n, 2.6, 84))
    c = rampa(.55 + .15 * a + .06 * g, [(0, '#8A2F20'), (.4, '#BC4A30'), (.7, '#D6633F'), (1, '#EC8A5C')])
    c = mez(c, np.broadcast_to(hexa('#5C5A2C'), c.shape), m * .4); c = c * (1 - .25 * hum[..., None]); saca('Teja', c, normal_de(a + g * .7, .5))

def adoquin(n=1024):
    """empedrado de cantos redondeados, hiladas trabadas; alfa = brillo (mojado)"""
    y, x = np.mgrid[0:n, 0:n] / n; filas = 10; cols = 8; g = np.random.default_rng(91)
    w1 = ruido(n, 2.6, 92, 1, 20) * .05; w2 = ruido(n, 2.6, 93, 1, 20) * .05
    Y = y * filas + w1; fi = np.floor(Y).astype(int); X = x * cols + w2 + (fi % 2) * .5; ci = np.floor(X).astype(int)
    anc = g.random((filas, cols)) * .16 - .08
    fx = X - ci; fy = Y - fi; izq = anc[fi % filas, ci % cols]; der = anc[fi % filas, (ci + 1) % cols]
    dx = np.minimum(fx - izq, 1 + der - fx) / 1.0; dy = np.minimum(fy, 1 - fy) * .8; r = .26; qx = np.clip(r - dx, 0, None); qy = np.clip(r - dy, 0, None); d = r - np.hypot(qx, qy)
    id1 = g.random((filas, cols)); alto = sm(.02, .16, d); ton = id1[fi % filas, ci % cols]; a = ruido(n, 2.2, 94); b = ruido(n, .9, 95, 20, 300)
    t = .45 + .35 * (ton - .5) + .08 * a + .05 * b; c = rampa(t, [(0, '#4A4550'), (.35, '#6F6570'), (.65, '#92857F'), (1, '#B7A48F')]); c = mez(np.broadcast_to(hexa('#1F1C22'), c.shape), c, sm(0, .06, d))
    h = 14 * np.sqrt(np.clip(alto, 0, 1)) + a * .8 + b * .5; saca('Adoquin', c, normal_de(h, .42), .55 + .4 * alto - .1 * ton)

def ladrillo(n=1024):
    """baldosin de terracota del anden"""
    y, x = np.mgrid[0:n, 0:n] / n; fl = 10; co = 5; g = np.random.default_rng(101); wob = ruido(n, 2.4, 102, 2, 40) * .03
    Y = y * fl + wob; fi = np.floor(Y).astype(int); X = x * co + (fi % 2) * .5 + wob * .5; ci = np.floor(X).astype(int); fx = X - ci; fy = Y - fi
    d = np.minimum(np.minimum(fx, 1 - fx) * 2, np.minimum(fy, 1 - fy)); ton = g.random((fl, co))[fi % fl, ci % co]; a = ruido(n, 2.2, 103); b = ruido(n, .8, 104, 20, 300); lad = sm(.03, .10, d)
    c = rampa(.5 + .5 * (ton - .5) + .08 * a + .06 * b, [(0, '#8C4630'), (.5, '#BE6A48'), (1, '#E09A70')]); c = mez(np.broadcast_to(hexa('#4A2E26'), c.shape), c, lad); saca('Ladrillo', c, normal_de(8 * lad + a + b * .6, .45))

def agua(n=512):
    """corriente a lo largo de U: azul noche con hilos de espuma"""
    a = ruido(n, 2.4, 111, estira=(2.6, 1)); b = ruido(n, 1.9, 112, 3, 90, estira=(3.4, 1)); w = ruido(n, 2.6, 114, 1, 12)
    cr = 1 - np.abs(ruido(n, 2.3, 113, 2, 60, estira=(3, 1)) * .55 + .25 * w); hil = sm(.80, 1.0, cr) * sm(-.3, 1.2, b + .5 * a); espu = sm(1.1, 2.0, a * .6 + b * .8)
    c = rampa(.45 + .15 * a + .07 * b, [(0, '#0C2F49'), (.45, '#1C5E83'), (.8, '#3787AC'), (1, '#74BCD6')]); c = mez(c, np.broadcast_to(hexa('#CBEBF6'), c.shape), np.clip(hil * .55 + espu * .7, 0, .9))
    saca('Agua', c, normal_de(a * 2.2 + b * 1.6 + hil * 1.5, .7))

def _cenital(me, n, fondo, muestras=96, aire=1.25):
    """foto cenital de una malla con color 'C' en los vertices, en el cuadro 0..1 -> color y normal"""
    s = bpy.context.scene; o = bpy.data.objects.new('m', me); s.collection.objects.link(o); q = bpy.data.meshes.new('s'); q.from_pydata([(-1, -1, 0), (2, -1, 0), (2, 2, 0), (-1, 2, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new('s', q))
    def mat(tipo):
        m = bpy.data.materials.new('x'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial')
        if tipo == 'n':
            ge = nt.nodes.new('ShaderNodeNewGeometry'); vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = (.5,) * 3; vm.inputs[2].default_value = (.5,) * 3; e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(ge.outputs['Normal'], vm.inputs[0]); nt.links.new(vm.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], out.inputs[0]); return m
        d = nt.nodes.new('ShaderNodeBsdfDiffuse')
        if tipo == 'f': d.inputs[0].default_value = (*lineal(hexa(fondo)), 1)
        else: v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'C'; nt.links.new(v.outputs[0], d.inputs[0])
        nt.links.new(d.outputs[0], out.inputs[0]); return m
    d = bpy.data.cameras.new('c'); d.type = 'ORTHO'; d.ortho_scale = 1; c = bpy.data.objects.new('c', d); c.location = (.5, .5, 5); s.collection.objects.link(c); s.camera = c; s.render.resolution_x = s.render.resolution_y = n
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = aire
    tmp = os.environ.get('TMPDIR', '/tmp') + '/r13_cen'; me.materials.append(mat('c')); q.materials.append(mat('f')); s.cycles.max_bounces = 4
    render(tmp + '_c.png', 'CYCLES', muestras); Co = leer_png(tmp + '_c.png')[..., :3]; me.materials[0] = mat('n'); q.materials[0] = mat('n'); s.view_settings.view_transform = 'Raw'; s.cycles.use_denoising = False; s.cycles.samples = 24; s.render.filepath = tmp + '_n.png'; bpy.ops.render.render(write_still=True)
    N = leer_png(tmp + '_n.png')[..., :3] * 2 - 1; N[..., 2] = np.abs(N[..., 2]) + .25; N /= np.linalg.norm(N, axis=-1, keepdims=True); return Co, N

def follaje(n=1024):
    """masa de hojas pequenas solapadas, para copas, setos y lomas"""
    limpiar(); g = np.random.default_rng(77); V, Ca, Co = [], [], []; base = [lineal(hexa(h)) for h in ('#2F7420', '#3D8A28', '#57A332', '#7BBE42', '#266519', '#95CC50')]
    for k in range(1500):
        x, y = g.random(2); a = g.random() * 6.283; L = g.uniform(.075, .135); W = L * g.uniform(.40, .52); z = .02 + .10 * (k / 1500) + g.uniform(0, .02); inc = g.uniform(-.15, .75); gi = g.normal(0, .35); col = base[g.choice(6, p=[.26, .25, .20, .12, .12, .05])] * g.uniform(.85, 1.15); dx, dy = math.cos(a), math.sin(a); px, py = -dy, dx
        P = []
        for t, w in ((0, 0), (.18, .62), (.45, 1), (.75, .68), (1, 0)):
            d = L * t * math.cos(inc * .8); h = L * (math.sin(inc) * t - .45 * t * t)
            if w == 0: P.append([(0, d, h, .75 if t == 0 else 1.25)])
            else: P.append([(-W / 2 * w, d, h + W * w * (.16 - gi * .3), 1.08), (0, d, h, .72), (W / 2 * w, d, h + W * w * (.16 + gi * .3), 1.08)])
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                if not (-.15 < x + ox < 1.15 and -.15 < y + oy < 1.15): continue
                idx = []
                for fila in P:
                    r = []
                    for s, d, h, l in fila: r.append(len(V)); V.append((x + ox + dx * d + px * s, y + oy + dy * d + py * s, z + h)); Co.append(tuple(np.clip(col * l * (.62 + .50 * k / 1500), 0, 1)))
                    idx.append(r)
                for A, B in zip(idx, idx[1:]):
                    if len(A) == 1: Ca += [(A[0], B[1], B[0]), (A[0], B[2], B[1])]
                    elif len(B) == 1: Ca += [(A[0], A[1], B[0]), (A[1], A[2], B[0])]
                    else: Ca += [(A[0], A[1], B[1], B[0]), (A[1], A[2], B[2], B[1])]
    me = bpy.data.meshes.new('f'); me.from_pydata(V, [], Ca); ca = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.hstack([np.array(Co), np.ones((len(Co), 1))]).astype(np.float32).ravel())
    C, N = _cenital(me, n, '#0C2A0A')
    for i in range(3): C[..., i] -= .7 * (desenfoque(C[..., i], 70) - C[..., i].mean())
    C = np.clip(C * (hexa('#3F7F28') / C.mean((0, 1))), 0, 1); N[..., :2] *= .8; N /= np.linalg.norm(N, axis=-1, keepdims=True); saca('Follaje', C, N * .5 + .5)

def hoja_cafe(n=1024):
    """hoja grande de cafeto: brillante, nervio claro fino, laterales suaves y filo claro"""
    y, x = np.mgrid[0:n, 0:n] / n; v = 1 - y; s = np.abs(x - .5) * 2; a = ruido(n, 2.4, 421); g = ruido(n, 1.2, 422, 10, 160)
    lat = v * 8.5 - s ** 1.25 * 2.1; d = lat - np.round(lat); fl = sm(.045, .004, np.abs(d)) * sm(1.0, .55, s) * sm(.02, .10, s); cen = sm(.038, .010, s * (.75 + .5 * v)); pan = np.cos(d * 6.283)
    t = .40 + .13 * pan * (1 - s * .6) + .05 * a + .02 * g + .22 * s ** 2 + .12 * (v - .5)
    c = rampa(t, [(0, '#123F12'), (.35, '#25691C'), (.62, '#3F8F27'), (1, '#86C241')]); c = mez(c, np.broadcast_to(hexa('#B7DC74'), c.shape), np.clip(cen * .9 + fl * .30, 0, 1)); c = mez(c, np.broadcast_to(hexa('#A6D45A'), c.shape), sm(.90, .99, s) * .55)
    h = 8 * pan * sm(0, .2, s) - 8 * cen - 2.5 * fl + g * .3; saca('HojaCafe', c, normal_de(h, .55))

def cascada(n=512):
    """agua que cae a lo largo de V: hilos blancos verticales sobre azul"""
    a = ruido(n, 2.2, 431, estira=(1, 4)); b = ruido(n, 1.8, 432, 4, 120, estira=(1, 5)); w = ruido(n, 2.6, 433, 1, 8, estira=(1, 2)); hil = sm(.0, 1.5, a * .5 + b * .6 + w * .55); fino = sm(.6, 1.6, b + .3 * a)
    c = rampa(.42 + .16 * a + .08 * b, [(0, '#164867'), (.45, '#2C7A9F'), (1, '#7FC6DE')]); c = mez(c, np.broadcast_to(hexa('#E6F7FC'), c.shape), np.clip(hil * .80 + fino * .35, 0, .97)); saca('Cascada', c, normal_de(a * 2 + b * 2, .5))

def palma(n=512):
    """tronco de la palma de cera: gris ceniza claro con anillos oscuros"""
    y, x = np.mgrid[0:n, 0:n] / n; a = ruido(n, 2.0, 301, estira=(1, 2.5)); g = ruido(n, 1.0, 302, 20, 200); k = 9; f = (y * k + .05 * a) % 1; an = sm(.16, .0, np.abs(f - .5)); bajo = sm(.5, .9, f)
    c = rampa(.60 + .10 * a + .05 * g - .10 * bajo, [(0, '#6E6A5C'), (.5, '#A9A48E'), (1, '#D9D3BC')]); c = mez(c, np.broadcast_to(hexa('#4A4436'), c.shape), an * .75); saca('Palma', c, normal_de(-an * 3 + a * .6 + g * .3, .5))

def hoja(n=512):
    """u = ancho (0..1), v = largo, base abajo. Nervio central y laterales."""
    y, x = np.mgrid[0:n, 0:n] / n; v = 1 - y; s = np.abs(x - .5) * 2; a = ruido(n, 2.2, 121); g = ruido(n, .9, 122, 16, 250)
    lat = (v * 9.5 - s * 2.3); dl = np.abs(lat - np.round(lat)); fl = sm(.085, .012, dl) * sm(1.0, .5, s) * sm(0, .06, s); cen = sm(.055, .016, s * (.7 + .6 * v))
    pan = np.cos((lat - np.round(lat)) * 6.283)        # panza entre nervios
    t = .42 + .10 * pan * (1 - s * .5) + .05 * a + .03 * g + .14 * s + .10 * (v - .5)
    c = rampa(t, [(0, '#1C4A16'), (.35, '#2F741F'), (.65, '#4E9A2B'), (1, '#8CC647')]); c = mez(c, np.broadcast_to(hexa('#A9D667'), c.shape), np.clip(cen + fl * .55, 0, 1) * .8)
    c = c * (1 - .18 * sm(.86, 1, s)[..., None]); h = 6 * pan * sm(0, .15, s) - 7 * cen - 4 * fl + g * .4; saca('Hoja', c, normal_de(h, .55))

def contacto(n=128):
    """sombra de contacto: v=0 (abajo) opaco junto al objeto -> v=1 transparente"""
    y, x = np.mgrid[0:n, 0:n] / (n - 1); v = 1 - y; a = (1 - v) ** 2.0; c = np.broadcast_to(hexa('#0B1406'), (n, n, 3)); guardar_png(TEX + '/Contacto_C.png', np.dstack([c, a])); print('R13 textura Contacto')

def cuero(n=512):
    a = ruido(n, 2.2, 131); f1, f2, i = worley(n, 48, 132); gr = sm(0, .25, f2 - f1); c = rampa(.5 + .14 * a + .12 * (gr - .5), [(0, '#5A2814'), (.5, '#A0522A'), (1, '#D27E48')]); saca('Cuero', c, normal_de(a + gr * 2.2, .5))

def costal(n=512):
    y, x = np.mgrid[0:n, 0:n] / n; k = 56; w = ruido(n, 2.4, 141, 2, 60) * .18; u = x * k + w; v = y * k + w; par = (np.floor(u) + np.floor(v)) % 2
    hilo = np.where(par > 0, np.sin((v % 1) * math.pi), np.sin((u % 1) * math.pi)); a = ruido(n, 2.2, 142); g = ruido(n, .8, 143, 10, 200)
    c = rampa(.38 + .30 * hilo + .08 * a + .05 * g, [(0, '#7E4C22'), (.5, '#CC8E50'), (1, '#F2C688')]); saca('Costal', c, normal_de(hilo * 3 + a, .5))

def canasto(n=512):
    y, x = np.mgrid[0:n, 0:n] / n; kx, ky = 10, 16; u = x * kx; v = y * ky; par = (np.floor(u) + np.floor(v)) % 2; fu = u % 1; fv = v % 1
    al = np.where(par > 0, np.sin(fu * math.pi), np.sin(fu * math.pi) * .35) * np.sin(fv * math.pi) ** .5; a = ruido(n, 2, 151); g = ruido(n, .8, 152, 10, 200, estira=(8, 1))
    c = rampa(.30 + .5 * al + .06 * a + .06 * g, [(0, '#4A2C12'), (.5, '#A66F35'), (1, '#DDAA62')]); saca('Canasto', c, normal_de(al * 10, .5))

# ------------------------------------------------------------------ pinturas (no repiten)
def suave(d, w): return np.clip(.5 - d / w, 0, 1)     # d<0 dentro
def caja2(x, y, cx, cy, w, h, r):
    qx = np.abs(x - cx) - w / 2 + r; qy = np.abs(y - cy) - h / 2 + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

def ventana_bus(n=256):
    """una ventanilla: interior calido con espaldares y reflejo azul arriba. _E solo lo que da luz."""
    y, x = np.mgrid[0:n, 0:n] / n; v = 1 - y
    luz = np.exp(-((x - .5) ** 2 / .16 + (v - .80) ** 2 / .20)); c = rampa(.10 + .62 * luz, [(0, '#1A1210'), (.4, '#6B3A16'), (.75, '#D98A35'), (1, '#FFD48A')])
    for cx in (.22, .78):
        d = np.minimum(caja2(x, v, cx, .16, .36, .62, .12), caja2(x, v, cx, .50, .22, .12, .05)); c = mez(c, rampa(v * 1.2, [(0, '#1E0F0B'), (1, '#6B2E1C')]), suave(d, .03))
    e = c.copy()
    refl = sm(.0, .04, (x * .55 + v) - 1.12) * sm(.34, .30, (x * .55 + v) - 1.12); c = mez(c, np.broadcast_to(hexa('#8FB2D8'), c.shape), refl * .30)
    bor = suave(-caja2(x, v, .5, .5, 1, 1, .02) - .03, .06); c = c * (1 - .5 * bor[..., None]); e = e * (1 - .8 * bor[..., None])
    guardar_png(TEX + '/VentanaBus_C.png', c); guardar_png(TEX + '/VentanaBus_E.png', e); print('R13 textura VentanaBus')

def parabrisas(n=256):
    y, x = np.mgrid[0:n, 0:n] / n; v = 1 - y; luz = np.exp(-((x - .5) ** 2 / .2 + (v - 1.0) ** 2 / .25)); c = rampa(.06 + .5 * luz, [(0, '#131318'), (.4, '#4A2C18'), (.8, '#C07A32'), (1, '#FFD08A')])
    r = np.minimum(np.abs((x * .6 + v) - .75) - .07, np.abs((x * .6 + v) - .98) - .03); c = mez(c, np.broadcast_to(hexa('#9FC0E6'), c.shape), suave(r, .03) * .32); guardar_png(TEX + '/Parabrisas_C.png', c); print('R13 textura Parabrisas')

def ventana_luz(n=512):
    """ventana de la casa: cristales en cuadros con luz de lampara; el marco lo pone la geometria"""
    y, x = np.mgrid[0:n, 0:n] / n; v = 1 - y; luz = np.exp(-((x - .5) ** 2 / .14 + (v - .62) ** 2 / .2)); a = ruido(n, 2.4, 161)
    c = rampa(.35 + .62 * luz + .03 * a, [(0, '#7A3408'), (.4, '#E08A26'), (.75, '#FFC65C'), (1, '#FFF0BE')]); cor = np.minimum(sm(.0, .30, x), sm(0, .30, 1 - x))
    tela = .5 + .5 * np.sin(x * 60); c = c * (1 - (1 - cor)[..., None] * (.22 + .12 * tela[..., None])); guardar_png(TEX + '/VentanaLuz_C.png', c); print('R13 textura VentanaLuz')

def bandera(n=256):
    y, x = np.mgrid[0:n, 0:n] / n; k = ((np.floor(x * 4) + np.floor(y * 3)) % 2); c = np.where(k[..., None] > 0, hexa('#16181C'), hexa('#FFFFFF')); guardar_png(TEX + '/Bandera_C.png', c); print('R13 textura Bandera')

def letrero13():
    """el numero se escribe con la Nunito del proyecto y se lee de vuelta"""
    s = limpiar(); s.render.resolution_x = 512; s.render.resolution_y = 256; d = bpy.data.cameras.new('c'); d.type = 'ORTHO'; d.ortho_scale = 2; c = bpy.data.objects.new('c', d); c.location = (0, 0, 5); s.collection.objects.link(c); s.camera = c
    import glob
    fu = sorted(glob.glob(RAIZ + '/Assets/Ruta13/Fonts/*.ttf')); cv = bpy.data.curves.new('t', 'FONT'); cv.body = '13'; cv.align_x = 'CENTER'; cv.align_y = 'CENTER'; cv.size = 1.05; cv.offset = .022
    nom = [f for f in fu if 'Black' in f or 'ExtraBold' in f] or fu
    if nom: cv.font = bpy.data.fonts.load(nom[0])
    m = bpy.data.materials.new('b'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], o.inputs[0]); cv.materials.append(m)
    ob = bpy.data.objects.new('t', cv); s.collection.objects.link(ob); w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); s.world = w
    t = os.environ.get('TMPDIR', '/tmp') + '/r13_13.png'; render(t, 'BLENDER_EEVEE_NEXT', 16); a = leer_png(t)[..., :1]; y, x = np.mgrid[0:256, 0:512]; f = np.broadcast_to(hexa('#141015'), (256, 512, 3)); col = rampa(y / 256, [(0, '#FFE9A8'), (1, '#FFC24A')])
    guardar_png(TEX + '/Letrero13_C.png', f * (1 - a) + col * a); print('R13 textura Letrero13', [os.path.basename(q) for q in fu])

# ------------------------------------------------------------------ segunda entrega
def losa_piedra(n=1024):
    """lajas oscuras y gastadas, con musgo en las juntas (una celda = una vuelta)"""
    y, x = np.mgrid[0:n, 0:n] / n; w1 = ruido(n, 2.6, 301, 1, 24) * .010; w2 = ruido(n, 2.6, 302, 1, 24) * .010; a = ruido(n, 2.4, 303); g = ruido(n, .8, 304, 20, 400); X = (x + w1) % 1; Y = (y + w2) % 1
    filas = [(0, .30, (0, .38, .70)), (.30, .56, (.18, .52, .86)), (.56, .80, (.06, .34, .74)), (.80, 1, (.24, .58, .88))]; d = np.full((n, n), 9.); ide = np.zeros((n, n))
    for j, (y0, y1, c) in enumerate(filas):
        en = (Y >= y0) & (Y < y1); dy = np.minimum(Y - y0, y1 - Y)
        for i in range(3):
            x0 = c[i]; x1 = c[(i + 1) % 3] + (1 if i == 2 else 0); u = (X - x0) % 1; an = x1 - x0; q = en & (u < an); d = np.where(q, np.minimum(dy, np.minimum(u, an - u)), d); ide = np.where(q, (j * 3 + i * 5 + 2) % 7 / 7, ide)
    d = d + .004 * ruido(n, 1.8, 305, 6, 90); junta = sm(.013, .005, d); canto = sm(.034, .012, d) * (1 - junta)
    t = .46 + .26 * (ide - .45) + .10 * a + .07 * g; c = rampa(t, [(0, '#252B33'), (.4, '#424C55'), (.7, '#5C6768'), (1, '#7E8A86')]); c = c * (1 - .30 * canto[..., None])
    musgo = sm(.2, 1.5, ruido(n, 2.4, 306, 2, 60) + 1.5 * canto + .9 * junta); c = mez(c, rampa(.5 + .2 * g, [(0, '#2C3F1E'), (1, '#5C7436')]), musgo * .60); c = mez(c, np.broadcast_to(hexa('#1E2820'), c.shape), junta * .55)
    h = np.clip(d, 0, .05) / .05; h = np.sqrt(np.clip(h * (2 - h), 0, 1)) * 26 + a * 1.2 + g * .6; saca('LosaPiedra', c, normal_de(h, .42))

if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    todas = [hierba, asfalto, tierra, piedra, concreto, bordillo, revoque, madera, teja, adoquin, ladrillo, agua, palma, follaje, hoja_cafe, cascada, hoja, contacto, cuero, costal, canasto, ventana_bus, parabrisas, ventana_luz, bandera, letrero13, losa_piedra]
    for f in todas:
        if not arg or f.__name__ in arg: f()
    escribir_json()
