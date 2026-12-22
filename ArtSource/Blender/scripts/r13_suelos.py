# -*- coding: utf-8 -*-
"""Suelos con mosaico de la segunda entrega: HierbaSeca (La curva 32), Arena, Paramo y TierraRoja (temporadas 2, 3 y 4). Uso: Blender -b -P r13_suelos.py -- [nombres]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_texturas import ruido, desenfoque, worley, sm, mez, rampa, normal_de, saca
def pasto(nombre, tonos, pesos, fondo, media, sem=13, macollas=1900, largo=(.035, .075), ancho=(.0048, .0082), cae=(.45, .95), abre=1.1, briznas=(7, 13), mullida=.58, n=1024, ralo=None):
    """briznas de verdad vistas desde arriba, con repeticion invisible; media = color promedio que debe quedar"""
    s = limpiar(); g = np.random.default_rng(sem)
    zona = ruido(64, 2.6, sem + 5, 1, 6)                     # manchas suaves de tono, periodicas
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
    base = [lineal(hexa(h)) for h in tonos]
    mac = g.random((macollas, 2))
    for (cx, cy) in mac:                               # macollas: varias briznas abiertas en abanico
        z = zona[int(cy * 64) % 64, int(cx * 64) % 64]
        if ralo and z < ralo and g.random() < .85: continue
        a0 = g.random() * 6.283; k = g.integers(*briznas)
        tono = base[g.choice(len(base), p=pesos)] * (1 + .10 * z) * g.uniform(.85, 1.15)
        for j in range(k):
            a = a0 + g.normal(0, abre); r = g.random() * .012
            brizna(cx + r * math.cos(a), cy + r * math.sin(a), a, g.uniform(*largo), g.uniform(*ancho), g.uniform(*cae), tono * g.uniform(.82, 1.2))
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
        d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*lineal(hexa(fondo)), 1); nt.links.new(d.outputs[0], out.inputs[0])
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
    C = C * (1 - mullida) + mullida * np.stack([desenfoque(C[..., i], 2.2) for i in range(3)], -1)   # hierba mas mullida: menos ruido a 160 px por celda
    obj = hexa(media); C = np.clip(C * (obj / C.mean((0, 1))), 0, 1)
    print('R13', nombre, 'media', (C.mean((0, 1)) * 255).astype(int), 'desv', C.std((0, 1)))
    return C, N * .5 + .5


def HierbaSeca():
    """potrero abandonado: pajonal gris verdoso, ralo, con barro y hojas muertas"""
    C, N = pasto('HierbaSeca', ('#59623A', '#6E7246', '#4A5638', '#85805A', '#3F4E38', '#988E68'), [.26, .20, .22, .12, .14, .06], '#2C3122', '#4E5840', 41, 1700, (.045, .095), (.0040, .0070), (.60, 1.0), .75, (6, 12), .50)
    n = len(C); g = np.random.default_rng(3); y, x = np.mgrid[0:n, 0:n] / n
    for _ in range(26):                                   # hojas secas de yarumo, muy pocas
        cx, cy = g.random(2); a = g.random() * 6.3; r = g.uniform(.008, .014); dx = (x - cx + .5) % 1 - .5; dy = (y - cy + .5) % 1 - .5; u = (dx * math.cos(a) + dy * math.sin(a)) / r; v = (-dx * math.sin(a) + dy * math.cos(a)) / r; k = sm(1.0, .82, np.hypot(u, v * 1.9)); C = mez(C, rampa(.5 - .35 * np.abs(v) + .1 * u, [(0, '#5A4630'), (1, '#8E7450')]), k * .75)
    saca('HierbaSeca', C, N)
def Paramo():
    """pajonal dorado con colchones de musgo y frailejones chiquitos"""
    C, N = pasto('Paramo', ('#A79A4C', '#8C9148', '#C2AE62', '#728248', '#5F7746', '#D8C684'), [.26, .22, .18, .16, .12, .06], '#3E4A2A', '#86874A', 57, 1250, (.050, .105), (.0036, .0064), (.35, .85), 2.4, (12, 22), .50)
    n = len(C); g = np.random.default_rng(8); y, x = np.mgrid[0:n, 0:n] / n; b = ruido(n, 1.2, 9, 20, 300)
    mu = sm(.9, 1.9, ruido(n, 2.2, 61, 4, 14)); C = mez(C, rampa(.5 + .16 * b, [(0, '#48602E'), (1, '#86A05A')]), mu * .55)
    for _ in range(9):                                    # rosetas de plata
        cx, cy = g.random(2); r = g.uniform(.016, .026); dx = (x - cx + .5) % 1 - .5; dy = (y - cy + .5) % 1 - .5; d = np.hypot(dx, dy) / r; an = np.arctan2(dy, dx); p = .78 + .22 * np.cos(an * 11 + cx * 9); k = sm(p, p - .16, d); C = mez(C, rampa(1 - d + .12 * np.cos(an * 11 + cx * 9), [(0, '#7E9468'), (.6, '#B9C79C'), (1, '#E8E6BE')]), k * .92); C = C * (1 - .30 * (sm(1.45, .9, d) * (1 - k))[..., None])
    saca('Paramo', C, N)
def Arena(n=1024):
    """arena de playa con ondas del viento, granito brillante y unas cuantas conchas"""
    y, x = np.mgrid[0:n, 0:n] / n; a = ruido(n, 2.6, 211); w = ruido(n, 3.0, 212, 1, 6); g = ruido(n, .2, 213, 60, 500); h2 = ruido(n, 2.2, 214, 3, 60)
    f = (y * 9 + x * 2 + .30 * w + .10 * h2) % 1; on = np.where(f < .68, f / .68, (1 - f) / .32); on = on * on * (3 - 2 * on); zona = sm(-1.0, .9, ruido(n, 3.0, 215, 1, 4)); on = on * (.35 + .65 * zona)
    t = .46 + .24 * (on - .4) + .07 * a + .05 * g; c = rampa(t, [(0, '#B98F58'), (.4, '#DDB679'), (.75, '#F2D59B'), (1, '#FFF0C8')]); H = on * 9 + a * 1.2 + g * .5
    r = np.random.default_rng(6); gr = r.random((n, n)); c = mez(c, np.broadcast_to(hexa('#8C6A44'), c.shape), (gr > .985) * .45); c = mez(c, np.broadcast_to(hexa('#FFFFFF'), c.shape), (gr < .006) * .6)
    def cerca_(cx, cy): return (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5
    for k in range(15):                                   # conchas en abanico y piedritas
        cx, cy = r.random(2); dx, dy = cerca_(cx, cy); R = r.uniform(.0075, .0135); a0 = r.random() * 6.3; u = (dx * math.cos(a0) + dy * math.sin(a0)) / R; v = (-dx * math.sin(a0) + dy * math.cos(a0)) / R; d = np.hypot(u, v)
        if k % 3: an = np.arctan2(v, u + .75); q = np.hypot(u + .75, v); m = sm(1.62, 1.50, q) * sm(1.05, .95, np.abs(an)) * sm(.02, .12, q); col = rampa(.55 + .25 * np.cos(an * 14) + .25 * (q - .9), [(0, '#D98A78'), (.5, '#F6C4B0'), (1, '#FFF4E6')]); c = c * (1 - .22 * (sm(1.5, .9, d) * (1 - m))[..., None]); c = mez(c, col, m); H = H + m * (6 + 2 * np.cos(an * 14))
        else: m = sm(.62, .52, np.hypot(u, v * 1.3)); c = c * (1 - .20 * (sm(1.0, .5, d) * (1 - m))[..., None]); c = mez(c, rampa(.6 - .5 * d, [(0, '#8E8478'), (1, '#C9BDAC')]), m); H = H + m * 8
    saca('Arena', c, normal_de(H, .30))
def TierraRoja(n=1024):
    """suelo de la Tatacoa: costra roja cuarteada, vetas ocres y piedritas"""
    a = ruido(n, 2.5, 231); g = ruido(n, .6, 232, 40, 450); w = ruido(n, 2.2, 233, 2, 70); z = ruido(n, 2.4, 234, 2, 7)
    wx = ruido(n, 2.4, 235, 1, 30) * .006 * n; wy = ruido(n, 2.4, 236, 1, 30) * .006 * n; yy, xx = np.mgrid[0:n, 0:n]; dob = lambda q: q[(yy + wy.astype(int)) % n, (xx + wx.astype(int)) % n]
    f1, f2, i = worley(n, 8, 237, .95); d1 = dob(f2 - f1); i1 = dob(i); f1, f2, i = worley(n, 21, 238, .9); d2 = dob(f2 - f1); fu = sm(-.9, .7, z); gr1 = sm(.075, .015, d1) * (.45 + .55 * fu); gr2 = sm(.10, .02, d2) * fu * .75; gr = np.maximum(gr1, gr2)
    t = .50 + .11 * a + .05 * g + .16 * (i1 - .5) + .08 * z; c = rampa(t, [(0, '#8E3A1E'), (.35, '#B9542B'), (.65, '#D67840'), (1, '#F0A868')]); pol = sm(.6, 1.9, ruido(n, 2.2, 239, 3, 12)); c = mez(c, rampa(.5 + .12 * g, [(0, '#CF9050'), (1, '#F2C88C')]), pol * .45)
    bor = sm(.22, .09, d1) * (1 - gr); c = np.clip(c * (1 + .10 * bor[..., None]), 0, 1); c = mez(c, np.broadcast_to(hexa('#6A2614'), c.shape), gr * .62); H = -gr * 9 + a * 1.4 + g * .5 + 3 * sm(0, .3, d1)
    for cel, sem, um, rad in ((17, 241, .88, .30), (34, 242, .90, .34)):
        f1, f2, i = worley(n, cel, sem); r = rad * (.55 + .45 * ((i * 7) % 1)); d = f1 + .05 * w; p = sm(0, .06, r - d) * (i > um); c = c * (1 - .35 * (sm(.10, 0, d - r) * (i > um) * (1 - p))[..., None]); c = mez(c, rampa(.6 - .4 * d / r + .06 * g, [(0, '#7C4630'), (.6, '#C08A66'), (1, '#EBC8A0')]), p); H = H + p * 60 / cel * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))
    saca('TierraRoja', c, normal_de(H, .42))

# ------------------------------------------------------------------ superficies viejas
def TroncoSeco(n=512):
    """corteza gris violeta, surcos a lo largo de V, liquen verdoso"""
    a = ruido(n, 2.2, 401, 2, 200, estira=(1, 5)); b = ruido(n, 1.2, 402, 8, 250, estira=(1, 4)); s_ = 1 - np.abs(a) * .9; sur = sm(.55, .98, s_)
    c = rampa(.5 + .12 * a + .08 * b, [(0, '#3A343E'), (.5, '#6C6470'), (1, '#A59CA4')]); c = mez(c, np.broadcast_to(hexa('#241F2A'), c.shape), sur * .60); li = sm(.7, 1.7, ruido(n, 2.0, 403, 2, 60)); c = mez(c, rampa(.5 + .2 * b, [(0, '#5F7A5E'), (1, '#A9C29A')]), li * .50); saca('TroncoSeco', c, normal_de(a * 1.6 - sur * 5 + b, .55))
def ParedVieja(n=1024):
    """cal desconchada: humedad que baja, verdin abajo no (mosaico), y parches donde asoma el bahareque"""
    a = ruido(n, 2.4, 411); g = ruido(n, .9, 412, 12, 300); ch = ruido(n, 2.2, 413, 1, 60, estira=(5, 1)); w = ruido(n, 2.0, 414, 3, 120); p = ruido(n, 2.7, 415, 1, 8)
    c = rampa(.62 + .10 * a + .05 * g, [(0, '#8C8A80'), (.5, '#C9C6B4'), (1, '#EDEBDA')]); c = mez(c, rampa(.5 + .15 * g, [(0, '#5C6A58'), (1, '#8E9B82')]), sm(.2, 1.9, ch) * .60)
    d = p + .16 * w; ca = sm(1.28, 1.36, d); bo = sm(1.14, 1.28, d) * (1 - ca); y, x = np.mgrid[0:n, 0:n] / n; u = (y * 14 + .03 * w) % 1; ju = sm(.16, .05, np.minimum(u, 1 - u)); fi = np.floor(y * 14); v = (x * 6 + (fi % 2) * .5) % 1; ju = np.maximum(ju, sm(.05, .015, np.minimum(v, 1 - v)))
    la = rampa(.5 + .12 * a + .10 * g, [(0, '#5E4234'), (.5, '#8A604A'), (1, '#B08468')]); la = la * (1 - .45 * ju[..., None]); c = mez(c, la, ca); c = mez(c, np.broadcast_to(hexa('#F4F1E2'), c.shape), bo * .35)
    f1, f2, _ = worley(n, 5, 416, 1); gr = sm(.030, .005, np.abs(f2 - f1 + .05 * w)) * (1 - ca) * sm(-.2, .8, ruido(n, 2.8, 417, 1, 5)); c = mez(c, np.broadcast_to(hexa('#4A4A44'), c.shape), gr * .65); saca('ParedVieja', c, normal_de(a * 1.2 + g * .6 - ca * 9 - ca * ju * 4 - gr * 5, .45))
def MaderaSeca():
    """la misma madera del juego, lavada por la lluvia: gris plata con fondo violeta"""
    c = leer_png(TEX + '/Madera_C.png')[..., :3]; l = c @ np.array([.3, .6, .1]); n = len(l); li = sm(.9, 2.0, ruido(n, 2.2, 451, 2, 60)); c = rampa((l - l.min()) / (np.percentile(l, 99) - l.min()), [(0, '#1E1A24'), (.45, '#5A5360'), (.8, '#8E858A'), (1, '#BDB4AE')]); c = mez(c, rampa(l, [(0, '#48604A'), (1, '#94AE84')]), li * .45); saca('MaderaSeca', c)
def TejaVieja():
    """teja lavada: pizarra rojiza, hongos claros y musgo"""
    c = leer_png(TEX + '/Teja_C.png')[..., :3]; l = c @ np.array([.3, .6, .1]); n = len(l); g = ruido(n, 1.0, 455, 10, 200); c = rampa((l - l.min()) / (np.percentile(l, 99) - l.min()), [(0, '#2A2028'), (.45, '#5E454A'), (.75, '#84635E'), (1, '#AE8C7E')]); c = mez(c, rampa(.5 + .2 * g, [(0, '#3E5A40'), (1, '#7E9868')]), sm(.5, 1.6, ruido(n, 2.2, 453, 2, 40)) * .60); c = mez(c, np.broadcast_to(hexa('#B9BFAE'), c.shape), sm(1.5, 1.9, ruido(n, 1.6, 454, 5, 70)) * .45); saca('TejaVieja', c)
def Oxido(n=512):
    a = ruido(n, 2.3, 421); g = ruido(n, .8, 422, 20, 250); ch = ruido(n, 2.0, 423, 2, 60, estira=(4, 1)); c = rampa(.5 + .15 * a + .08 * g + .07 * ch, [(0, '#3C2420'), (.4, '#74402A'), (.7, '#A4623A'), (1, '#CE9258')]); saca('Oxido', c, normal_de(a * 1.4 + g * 1.0, .5))
def BusViejo(n=1024):
    """pintura que fue amarilla, quemada de sol, con oxido que come desde los bordes"""
    a = ruido(n, 2.3, 431); g = ruido(n, .8, 432, 20, 400); ch = ruido(n, 2.1, 433, 1, 70, estira=(5, 1)); p = ruido(n, 2.3, 434, 1, 60); c = rampa(.60 + .09 * a + .04 * g, [(0, '#7E7238'), (.5, '#B7A558'), (1, '#DCD08C')]); c = mez(c, rampa(.5 + .1 * g, [(0, '#6A5E46'), (1, '#93876A')]), sm(0, 1.8, ch) * .60)
    ox = rampa(.5 + .15 * a + .10 * g, [(0, '#452820'), (.5, '#80472C'), (1, '#B4733F')]); k = sm(.95, 1.10, p + .12 * g); bo = sm(.55, .95, p + .12 * g) * (1 - k); c = mez(c, ox, k * .95); c = mez(c, ox, bo * .35); mu = sm(1.2, 2.1, ruido(n, 2.5, 435, 1, 30)); c = mez(c, np.broadcast_to(hexa('#647A4C'), c.shape), mu * .45); saca('BusViejo', c)
def VidrioSucio(n=256):
    y, x = np.mgrid[0:n, 0:n] / (n - 1); a = ruido(n, 2.4, 441); c = mez(np.broadcast_to(hexa('#142A30'), (n, n, 3)).copy(), np.broadcast_to(hexa('#3C625C'), (n, n, 3)), sm(1.5, .2, x * .5 + y + .10 * a)); po = sm(.55, 1.0, y + .10 * a); c = mez(c, np.broadcast_to(hexa('#6E7C62'), c.shape), po * .55)
    g = np.random.default_rng(5); cx, cy = .60, .42; an = np.arctan2(y - cy, x - cx); d = np.hypot(x - cx, y - cy); li = np.zeros((n, n))
    for k in range(9): t = k / 9 * 6.283 + g.uniform(-.2, .2); L = g.uniform(.25, .6); u = (x - cx) * math.cos(t) + (y - cy) * math.sin(t); v = np.abs(-(x - cx) * math.sin(t) + (y - cy) * math.cos(t) + .012 * np.sin(u * 15 + k)); li = np.maximum(li, sm(.008, .002, v) * (u > 0) * (u < L))
    li = np.maximum(li, sm(.010, .003, np.abs(d - .15 - .01 * np.cos(an * 4 + 1))) * (np.sin(an * 3) > .2) * .8); c = mez(c, np.broadcast_to(hexa('#B9D6C6'), c.shape), li * .65); saca('VidrioSucio', c)
# ------------------------------------------------------------------ superficies de las temporadas
def Tabla(n=512):
    """tablas traslapadas pintadas de blanco (el color lo pone el material): ocho por mosaico, veta y pintura gastada"""
    y, x = np.mgrid[0:n, 0:n] / n; a = ruido(n, 2.2, 501, 2, 200, estira=(5, 1)); g = ruido(n, 1.0, 502, 10, 200); f = np.floor(y * 8); u = y * 8 - f; r = np.random.default_rng(3).uniform(-1, 1, 8)[f.astype(int) % 8]; ju = sm(.90, 1.0, u); lu = sm(.12, .0, u)
    jv = np.random.default_rng(4).uniform(0, 1, 8)[f.astype(int) % 8]; dv = np.abs(((x - jv + .5) % 1) - .5); jv = sm(.006, .002, dv); c = .86 + .035 * a + .02 * g + .035 * r + .08 * lu; c = c * (1 - .50 * ju) * (1 - .35 * jv); ga = sm(1.3, 2.2, ruido(n, 2.0, 503, 2, 80, estira=(4, 1))); c = np.clip(c[..., None] * np.array([1.0, .99, .965]), 0, 1); c = mez(c, rampa(.5 + .15 * a, [(0, '#8A7358'), (1, '#CDB694')]), ga * .30)
    saca('Tabla', c, normal_de(-u * 7 + a * .6 - ju * 5 - jv * 4, .5))
def Paja(n=512):
    """palma seca peinada hacia abajo"""
    a = ruido(n, 1.5, 511, 3, 250, estira=(1, 12)); b = ruido(n, 1.0, 512, 20, 256, estira=(1, 9)); z = ruido(n, 2.2, 513, 1, 12); c = rampa(.52 + .15 * a + .08 * b + .05 * z, [(0, '#6E4A22'), (.30, '#A87A3C'), (.60, '#D3A65C'), (1, '#F6DC9C')]); saca('Paja', c, normal_de(a * 2.4 + b * 1.4, .55))
def RocaRoja(n=1024):
    """capas de la Tatacoa: rojo, ocre y crema, con canales que bajan"""
    y, x = np.mgrid[0:n, 0:n] / n; w = ruido(n, 2.4, 521, 1, 30); a = ruido(n, 2.2, 522, 2, 200); g = ruido(n, .9, 523, 20, 300); ca = ruido(n, 1.9, 524, 2, 60, estira=(1, 7)); t = (y * 5 + .10 * w) % 5; k = np.floor(t).astype(int); u = t - k
    P = np.array([lineal(hexa(h)) ** (1 / 2.2) for h in ('#B4482A', '#D8733C', '#A33C26', '#E39A58', '#C65A32')]); c = P[k]; q = P[(k + 1) % 5]; c = mez(c, q, sm(.80, 1.0, u)); fi = (y * 41 + .25 * w) % 1; c = c * (1 + .075 * np.sin(6.283 * fi) + .05 * a + .04 * g)[..., None]; c = mez(c, rampa(.5 + .1 * g, [(0, '#F0C48A'), (1, '#FFE2B0')]), sm(.10, .0, np.abs(u - .52)) * .35); c = mez(c, np.broadcast_to(hexa('#6A2416'), c.shape), sm(.4, 1.8, ca) * .42); saca('RocaRoja', np.clip(c, 0, 1), normal_de(-sm(.4, 1.8, ca) * 6 + 1.2 * np.sin(6.283 * fi) + a * 1.2 + g * .6, .5))
def TejaParamo():
    """teja de tierra fria: azul verdosa de musgo y lluvia, con alguna de barro"""
    c0 = leer_png(TEX + '/Teja_C.png')[..., :3]; l = c0 @ np.array([.3, .6, .1]); n = len(l); g = ruido(n, 1.0, 541, 10, 200); z = ruido(n, 2.0, 542, 2, 40); c = rampa((l - l.min()) / (np.percentile(l, 99) - l.min()), [(0, '#12262E'), (.45, '#2F5A62'), (.78, '#5C8E90'), (1, '#A4CCC2')]); c = mez(c, c0 * np.array([.92, .80, .72]), sm(1.0, 1.7, -z) * .55); c = mez(c, rampa(.5 + .2 * g, [(0, '#5E7E3A'), (1, '#A9BE62')]), sm(.7, 1.7, z) * .55); saca('TejaParamo', np.clip(c, 0, 1))
def MuroPiedra(n=1024):
    """piedra de paramo pegada con barro claro"""
    w = ruido(n, 2.2, 531, 2, 60); a = ruido(n, 2.0, 532, 3, 200); g = ruido(n, .9, 533, 20, 300); yy, xx = np.mgrid[0:n, 0:n]; d = (w * .010 * n).astype(int); f1, f2, i = worley(n, 9, 534, .82); q = (f2 - f1)[(yy + d) % n, (xx - d) % n]; i = i[(yy + d) % n, (xx - d) % n]; p = sm(.05, .16, q + .012 * g)
    c = rampa(.30 + .45 * i + .06 * a + .04 * g, [(0, '#5C6670'), (.4, '#8A929A'), (.7, '#A8A79E'), (1, '#CFC8B6')]); c = c * (.80 + .25 * sm(.05, .35, q))[..., None]; c = mez(rampa(.6 + .1 * g, [(0, '#B7A98E'), (1, '#EADFC6')]), c, p); li = sm(.9, 1.9, ruido(n, 2.0, 535, 2, 80)); c = mez(c, rampa(.5 + .2 * g, [(0, '#8E9A52'), (1, '#D8CF7A')]), li * p * .55); saca('MuroPiedra', np.clip(c, 0, 1), normal_de(8 * sm(.03, .32, q) + a * .9 + g * .5, .5))

TODOS = {f.__name__: f for f in (HierbaSeca, Arena, Paramo, TierraRoja, TroncoSeco, ParedVieja, MaderaSeca, TejaVieja, Oxido, BusViejo, VidrioSucio, Tabla, Paja, RocaRoja, MuroPiedra, TejaParamo)}
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for k, f in TODOS.items():
        if not arg or k in arg: f()
