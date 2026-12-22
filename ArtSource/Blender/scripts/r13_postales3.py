# -*- coding: utf-8 -*-
"""Cuatro postales de la segunda entrega (1440x1052): Mar, Saca, Nueva y T (la curva 32 al amanecer).
Antes, una vez: python3 r13_pintura_correo.py (papeles de la saca).  Uso: Blender -b -P r13_postales3.py -- [prueba] [revela] [guarda] [Mar Saca Nueva T]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r13_postales2 as Q2
from r13_postales2 import *
PAP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'papeles')); Q2.ES.clear()

# ------------------------------------------------------------------ gente
def gente(n, M, tono=None, brazo=None, lev=2):
    """persona del tablero, alisada; brazo = (eje, grados) desde el hombro; tono = (matiz, saturacion, valor)"""
    r = pieza('Gente_' + n, M)
    for o in r:
        if not any(m.type == 'SUBSURF' for m in o.modifiers): s = o.modifiers.new('s', 'SUBSURF'); s.levels = 0; s.render_levels = lev
        for p in o.data.polygons: p.use_smooth = True
        if brazo and o.data.name.startswith('Brazo') or brazo and 'Brazo' in o.name: o.matrix_world = o.matrix_world @ R(*brazo)
        if tono:
            k = 'gente %s' % (tono,); m = bpy.data.materials.get(k)
            if not m:
                m = o.data.materials[0].copy(); m.name = k; nt = m.node_tree; h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value, h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = tono; u = nt.nodes.new('ShaderNodeUVMap'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(u.outputs[0], x.inputs[0]); F_ = None      # solo la ropa: la piel, el pelo, la paja y las caras no cambian
                for q, op, val in ((1, 'GREATER_THAN', .5), (1, 'LESS_THAN', .875), (0, 'GREATER_THAN', .125)):
                    a = nt.nodes.new('ShaderNodeMath'); a.operation = op; nt.links.new(x.outputs[q], a.inputs[0]); a.inputs[1].default_value = val
                    if F_: b = nt.nodes.new('ShaderNodeMath'); b.operation = 'MULTIPLY'; nt.links.new(F_, b.inputs[0]); nt.links.new(a.outputs[0], b.inputs[1]); F_ = b.outputs[0]
                    else: F_ = a.outputs[0]
                nt.links.new(F_, h.inputs['Fac'])
                for t in [q for q in nt.nodes if q.type == 'TEX_IMAGE' and q.outputs[0].is_linked][:1]:
                    de = [l.to_socket for l in t.outputs[0].links]; [nt.links.new(h.outputs[0], d) for d in de]; nt.links.new(t.outputs[0], h.inputs['Color'])
            o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    return r
def mira_a(dx, dy): return math.degrees(math.atan2(dx, -dy))                           # giro para que una persona (mira a -Y) quede hacia (dx, dy)
def suelo_uv(su, y0, y1, paso, n, mat, base, ancho, uv=.8, atr=None, lejos=None, nombre='suelo'):
    """abanico con UV del mundo; atr(x, y, z) -> dict de valores por vertice"""
    ys = eje((y0, y1, paso), *(lejos or ())); us = np.linspace(-1, 1, n); X = np.array([us * (base + ancho * max(0, y - y0)) for y in ys]); Y = np.repeat(ys[:, None], n, 1); Z = np.vstack([su.z(X[i], Y[i])[None] for i in range(len(ys))]); return teje(X, Y, Z, mat, uv, atr, nombre)
def teje(X, Y, Z, mat, uv=.8, atr=None, nombre='suelo'):
    m, n = X.shape; q = np.arange(n * m).reshape(m, n); Fa = np.dstack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]]).reshape(-1, 4); V = np.dstack([X, Y, Z]).reshape(-1, 3); me = bpy.data.meshes.new(nombre); me.from_pydata(V.tolist(), [], Fa.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat); u = me.uv_layers.new(name='UVMap'); i = Fa.reshape(-1); u.data.foreach_set('uv', (V[i, :2] * uv).astype(np.float32).ravel())
    for k, v in (atr(X, Y, Z) if atr else {}).items():
        v = np.asarray(v, np.float32)
        if v.ndim == 3: a = me.attributes.new(k, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.dstack([v, np.ones(v.shape[:2], np.float32)]).reshape(-1))
        else: a = me.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', v.reshape(-1))
    return une(bpy.data.objects.new(nombre, me))
def nodos(m): nt = m.node_tree; return nt, nt.nodes.new, nt.links.new, nt.nodes['Principled BSDF']

# ------------------------------------------------------------------ Mar · «Llegamos. Ya se que no contesta, pero se acuerda»
def m_arena(color='#FFF0DC', mojada='#8A6A58'):
    m = im('arena playa', color, 0, .85, 0, tex='Arena_C.png', escala=1, ao=.35); nt, N, K, p = nodos(m); p.inputs['Emission Strength'].default_value = 0; a = N('ShaderNodeAttribute'); a.attribute_name = 'moja'; l = p.inputs['Base Color'].links[0].from_socket; x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; K(a.outputs['Fac'], x.inputs[0]); K(l, x.inputs[6]); x.inputs[7].default_value = (*hl(mojada), 1); K(x.outputs[2], p.inputs['Base Color']); r = N('ShaderNodeMapRange'); r.inputs[3].default_value = .85; r.inputs[4].default_value = .07; K(a.outputs['Fac'], r.inputs[0]); K(r.outputs[0], p.inputs['Roughness']); return m
def m_mar():
    m = bpy.data.materials.new('mar'); m.use_nodes = True; nt, N, K, p = nodos(m); a = N('ShaderNodeAttribute'); a.attribute_name = 'agua'; K(a.outputs['Color'], p.inputs['Base Color']); f = N('ShaderNodeAttribute'); f.attribute_name = 'espuma'; r = N('ShaderNodeMapRange'); r.inputs[3].default_value = .06; r.inputs[4].default_value = .65; K(f.outputs['Fac'], r.inputs[0]); K(r.outputs[0], p.inputs['Roughness']); p.inputs['IOR'].default_value = 1.33; c = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 2.6, 1); K(c.outputs['Object'], mp.inputs[0]); b0 = None
    for e, d in ((2.2, .05), (9, .014), (30, .004)): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = e; n.inputs['Detail'].default_value = 3; K(mp.outputs[0], n.inputs[0]); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = d; K(n.outputs[0], b.inputs['Height']); b0 and K(b0.outputs[0], b.inputs['Normal']); b0 = b
    K(b0.outputs[0], p.inputs['Normal']); return m
def sin_sombra(o):
    """regla del dueno: ninguna luz de las postales proyecta sombra; el volumen sale de la luz de cielo y de la oclusion"""
    d = o.data; d.use_shadow = False
    if hasattr(d, 'cycles') and hasattr(d.cycles, 'cast_shadow'): d.cycles.cast_shadow = False
    return o
def sol(e, color, t, mira): o = sin_sombra(luz('SUN', (0, 0, 0), e, color, t, mira=mira)); o.visible_glossy = False; return o
orilla = lambda x: .62 + .20 * np.sin(np.asarray(x) * .95 + .6) + .10 * fr(np.asarray(x) * .8, 3, 8)
def mar(y0=.25, y1=95, n=560, m=520):
    """olas que llegan en fila: cresta fina, una que rompe y encaje de espuma en la arena"""
    t = np.linspace(0, 1, m); ys = y0 + (np.exp(t * 5.6) - 1) / (math.exp(5.6) - 1) * (y1 - y0); us = np.linspace(-1, 1, n); X = np.array([us * (2.2 + .62 * max(0, y + 1.2)) for y in ys]); Y = np.repeat(ys[:, None], n, 1); s = Y - orilla(X); ra = fr(X * .7, Y * .5, 5); fa = s * 2 * math.pi / (.62 + .05 * np.clip(s, 0, 12)) + 1.6 * ra; c = (.5 + .5 * np.sin(fa)) ** 3; A = .040 * S_(.10, .7, s) * (1 - .55 * S_(2, 9, s)); rom = np.exp(-((s - .56 - .10 * fr(X * 1.1, 2, 9)) / .075) ** 2) * (.6 + .5 * fr(X * .9, 1, 12)).clip(.1, 1.2); Z = .006 + A * c * (.7 + .5 * fr(X * .5, Y * 1.2, 3)) + .078 * rom + .030 * fr(X * .35, Y * .6, 7) * S_(2, 8, s)
    en = fr(X * 5.5, Y * 7.5, 11, 3); en2 = fr(X * 13, Y * 17, 14, 3); red = S_(.13, .02, np.abs(en + .35 * en2)); borde = np.exp(-((s - .015 - .03 * en2) / .032) ** 2); manta = S_(.60, .12, s) * S_(-.06, .04, s); e = np.clip(borde * 1.25 + manta * red * .95 + S_(.35, .75, rom) * (.75 + .5 * en2) + S_(.80, 1.0, c) * S_(.8, 1.4, s) * S_(7, 2, s) * S_(.0, .35, ra + en * .4) * .8, 0, 1)
    h_ = lambda q: hl(q)[None, None]; k = S_(.05, .9, s)[..., None]; g = S_(.8, 5, s)[..., None]; g2 = S_(5, 26, s)[..., None]; co = h_('#8FD8C4') * (1 - k) + h_('#2FB0A8') * k; co = co * (1 - g) + h_('#127A92') * g; co = co * (1 - g2) + h_('#0D4A80') * g2; co = co + np.clip(rom + .8 * A / .04 * c, 0, 1)[..., None] * h_('#46D0BC') * .25; co = co * (1 - e[..., None]) + h_('#FFF6EE') * e[..., None]
    return teje(X, Y, Z, m_mar(), .5, lambda *_: dict(agua=co, espuma=e), 'mar')
def huella(x, y, z, g, izq):
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=14, radius=1); P = im('huella', '#9A7A5C', 0, .9, 0, ao=.2); malla(bm, P, T(x, y, z + .0035) @ rz(g) @ T((-1 if izq else 1) * .020, 0, 0) @ Matrix.Diagonal((.0095, .0185, 1, 1)), ang=180)
def radio_pilas(M, k=1.0):
    """radio de pilas con la antena arriba"""
    M = M @ S(k); ro, cr, ne, lu = im('radio rojo', '#C8321E', 0, .3, .6), im('radio crema', '#F3E6C6', 0, .4, .3), im('radio malla', '#2A2320', 0, .6, 0), im('dial', '#FFD070', 0, .4, 0, '#FFB030', 5, 0); caja(.092, .030, .058, .006, ro, M @ T(0, 0, .029)); caja(.080, .006, .046, .003, cr, M @ T(0, -.0145, .030)); malla(bm_cilindro(.0165, .0165, .005, 28), ne, M @ T(-.019, -.0180, .028) @ R('X', 90)); caja(.030, .004, .010, .001, lu, M @ T(.019, -.0175, .041)); [malla(bm_cilindro(.0052, .0052, .006, 16), ro, M @ T(x, -.0185, .020) @ R('X', 90)) for x in (.012, .027)]; tubo(suave([(-.040, 0, .056), (-.034, 0, .074), (.034, 0, .074), (.040, 0, .056)], 5), .0030, cr, M, 8); tubo([(.036, .006, .056), (.075, .006, .165)], .0014, im('antena pilas', '#D8DEE8', .9, .25, 0), M, 6); malla(I.esfera(.003, 10), im('antena pilas', '#D8DEE8', .9, .25, 0), M @ T(.075, .006, .165))
def gaviota(x, y, z, k, g, al):
    """silueta a contraluz: alas en M con cuerpo, inclinada para que se lea"""
    m = im('gaviota', '#7A4A86', 0, .8, 0, '#7A4A86', .55); M = T(x, y, z) @ R('Y', g) @ R('X', 52) @ S(k); c = [(0, 0, .11), (.22, .05, .12), (.46, .10 + .05 * al, .10), (.74, .03, .07), (1.0, -.10 - .10 * al, .012)]
    for s in (-1, 1):
        bm = bmesh.new(); A = [(bm.verts.new((s * a, b + w, 0)), bm.verts.new((s * a, b - w, 0))) for a, b, w in c]; [bm.faces.new((p[0], q[0], q[1], p[1])) for p, q in zip(A, A[1:])]; malla(bm, m, M, ang=180)
    malla(I.esfera(.085, 12, (.8, 2.4, .8)), m, M)
SOL = dict(bajo='#FFC57A', medio='#FF9C86', alto='#9C7CCB', cenit='#3A5AB4', nub=('#8A5A9C', '#F08A90', '#FFE0B4'), orla='#FFE6B0')
@escena
def Mar():
    cam((0, -2.70, .60), fov=42, hor=.50); us = .335; xs = (us - .5) * L.ASP / CAM['k']
    def f(x, y): x, y = np.asarray(x, float), np.asarray(y, float); s = y - orilla(x); return np.where(s < 0, .17 * (1 - np.exp(s * .75)) + .010 * fr(x * 2.2, y * 2.6, 2) * S_(0, -.5, s) + .05 * S_(-.9, -2.2, s) * fr(x, y, 4).clip(0, 1), -.16 * s)
    su = Suelo(f); suelo_uv(su, -2.6, 1.35, .020, 420, m_arena(), 1.15, .72, .95, lambda X, Y, Z: dict(moja=S_(-.34, -.10, Y - orilla(X) + .05 * fr(X * 2.4, Y * 2, 6)))); mar()
    ds = Vector((xs * 60, 60, 2.4)); cielo_luz('#FFB48C', '#6A86D8', .80); sol(3.4, '#FFB070', .05, (-xs, -1, -.16)); luz('SUN', (0, 0, 0), .55, '#FFD8C4', .5, mira=(.25, 1, -.75)); luna_reflejo(ds, 1.9, 13, '#FFB868')
    gb = rz(rumbo(-.42, .91)); d = (gb.to_3x3() @ Vector((0, .31, 0))).xy; a, b = float(su.h(.80 + d.x, .02 + d.y)), float(su.h(.80 - d.x, .02 - d.y)); MBu = T(.80, .02, (a + b) / 2 - .004) @ gb @ R('X', math.degrees(math.atan2(a - b, .62))); bus(MBu, 0, 1.5); luz('AREA', (1.2, -2.2, 1.5), 9, '#FFD8B8', 1.0, mira=MBu @ Vector((0, 0, .3)))
    def pone(n, x, y, dx, dy, **k): return gente(n, T(x, y, su.h(x, y) - .002) @ rz(mira_a(dx, dy)), **k)
    q = MBu @ Vector((-.375, .03, 0)); d = MBu.to_3x3() @ Vector((1, .45, 0)); pone('Abuela', q.x, q.y, d.x, d.y, brazo=('X', -116)); pone('Senora', -.23, -.02, xs, 1, brazo=('Y', 148)); pone('Campesino', -.62, -.22, .05, 1)
    Mh = T(-.23, -.02, su.h(-.23, -.02)) @ rz(mira_a(xs, 1)); h = Mh @ Vector((-.093, -.008, .236)); radio_pilas(T(*h) @ rz(8), 1.0); luz('POINT', h + Vector((0, -.06, .03)), .05, '#FFC060', .01)
    for (x0, y0), (x1, y1) in (((.52, -.62), (-.23, -.06)), ((.50, -.80), (-.60, -.29))):
        n = int(math.hypot(x1 - x0, y1 - y0) / .062); g = math.degrees(math.atan2(-(x1 - x0), y1 - y0))
        for i in range(n): t = (i + .5) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + .10 * math.sin(math.pi * t); huella(x, y, su.h(x, y), g + 12 * math.cos(math.pi * t), i % 2)
    P_ = lambda n, x, y, g, e, z=-.02: pieza(n, T(x, y, su.h(x, y) + z) @ rz(g) @ S(e)); P_('Canoa', -1.10, -.64, 28, 1.15); P_('Palma_Coco_B', -1.46, .10, 0, 2.05); P_('Palma_Coco_A', 1.62, .55, 160, 2.3); P_('Palma_Coco_A', 2.25, 1.0, 60, 2.2); P_('Palma_Coco_A', -2.35, .45, 200, 2.0); P_('Deco_Costa_B', .62, -1.06, 20, .95)
    for x, y, z, k, g, a in ((-1.05, 9, 2.75, .30, 10, .8), (-.35, 10, 3.35, .25, -12, .2), (.55, 11, 3.05, .24, 6, 1), (1.35, 10, 2.45, .20, -8, .4)): gaviota(x, y, z, k, g, a)
    c, z = dibuja('Mar', rebotes=7); ce = cielo(.50, 207, SOL, estrellas=0, cubre=.02, orla=1.5); h, w = z.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((x / w - us) * w / h, 1 - y / h - .553); di = sm(.0365, .0348, r)[..., None]; ce = ce * (1 - di) + hl('#FFF3C8') * 1.9 * di
    rgb, so = compon(c, z, ce, (9, 60, .80, '#FFB496')); rgb = destello(rgb, z, .006, us, .045, .60, (3.4, 1.1), .9, 5, '#FFD79A', .03); rgb = halo(rgb, (us, .553), .105, '#FFC070', .50, .28); rgb = halo(rgb, (us, .50), .34, '#FF9E6A', .18, .2); acaba('Mar', rgb, so, .8, 1.15, sat=1.15, con=1.12, vi=.10)

# ------------------------------------------------------------------ Saca · «Veinte entregas. Cero devoluciones»
def m_papel(arch, rug=.75):
    m = bpy.data.materials.get(arch)
    if m: return m
    m = bpy.data.materials.new(arch); m.use_nodes = True; nt, N, K, p = nodos(m); t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(PAP + '/' + arch); K(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rug; p.inputs['Specular IOR Level'].default_value = .25; return m
def papel(i, M, w=.19, sem=1, comba=.012, celda=None, arch='Papeles.png', h=None):
    """hoja con las puntas levantadas; celda de 4 x 4"""
    rnd = random.Random(sem * 31 + 7); h = h or w * .75; n = 14; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); V = {}; a, b = rnd.uniform(.4, 1.3), rnd.uniform(.4, 1.3); lado = rnd.choice((-1, 1))
    for j in range(n + 1):
        for k in range(n + 1): u, v = k / n * 2 - 1, j / n * 2 - 1; z = comba * (a * max(0, -v + .1) ** 2 * (1 + .5 * u * lado) + .5 * b * abs(u) ** 2.5); V[j, k] = bm.verts.new((u * w / 2, v * h / 2, z))
    c = (i % 4, i // 4) if arch == 'Papeles.png' else None
    for j in range(n):
        for k in range(n):
            f = bm.faces.new((V[j, k], V[j, k + 1], V[j + 1, k + 1], V[j + 1, k]))
            for l, (jj, kk) in zip(f.loops, ((j, k), (j, k + 1), (j + 1, k + 1), (j + 1, k))): u, v = kk / n * .985 + .0075, jj / n * .985 + .0075; l[uv].uv = ((c[0] + u) / 4, 1 - (c[1] + 1 - v) / 4) if c else (u, v)
    o = malla(bm, m_papel(arch), M, ang=180); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .0012; s.offset = -1; return o
def chinche(v, c): m = im('chinche' + c, c, 0, .22, .8); p = Vector(v); malla(bm_torno([(0, 0), (.0068, .0005), (.0072, .003), (.0040, .0052), (.0036, .0095), (.0058, .0115), (.0056, .0140), (0, .0150)], 20), m, T(*p) @ R('X', 90))
def saca_vacia(M, w=.40, h=.62, frames=70):
    """bolsa de lona cosida por los lados, colgada de la boca fruncida; la tela cae con simulacion y despues se fija"""
    nx, ny = 46, 62; bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); V = {}
    for c in (0, 1):
        for j in range(ny + 1):
            t = j / ny; ap = .36 + .64 * S_(0, .42, t)
            for i in range(nx + 1):
                if c and (i in (0, nx) or j == ny): V[c, i, j] = V[0, i, j]; continue
                u = i / nx * 2 - 1; s = -1 if c == 0 else 1; V[c, i, j] = bm.verts.new((u * w / 2 * ap, s * (.013 + .012 * (1 - u * u)) + .026 * (1 - ap) * math.sin(i * 2 * math.pi / 5.2 + c) * 1.35, -h * t))
    for c in (0, 1):
        for j in range(ny):
            for i in range(nx):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q if c else q[::-1]; f = bm.faces.new([V[c, a, b] for a, b in q])
                for l, (a, b) in zip(f.loops, q): l[uv].uv = ((a / nx if c == 0 else 1 - a / nx), 1 - b / ny)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('saca'); bm.verts.index_update(); pin = [V[c, i, 0].index for c in (0, 1) for i in range(nx + 1)]; bm.to_mesh(me); bm.free(); o = une(bpy.data.objects.new('saca', me)); g = o.vertex_groups.new(name='pin'); g.add(list(set(pin)), 1.0, 'ADD'); pa = caja(1.2, .02, 1.4, 0, im('tope', '#FFFFFF'), T(0, .062, -.4)); bpy.context.view_layer.update(); pa.modifiers.new('c', 'COLLISION'); pa.collision.thickness_outer = .004
    k = o.modifiers.new('tela', 'CLOTH'); s = k.settings; s.vertex_group_mass = 'pin'; s.quality = 9; s.mass = .35; s.tension_stiffness = s.compression_stiffness = 22; s.shear_stiffness = 14; s.bending_stiffness = 1.1; s.air_damping = 2; k.collision_settings.use_collision = True; k.collision_settings.distance_min = .004; k.collision_settings.use_self_collision = True; k.collision_settings.self_distance_min = .003; s.time_scale = .9; k.point_cache.frame_end = frames; s.effector_weights.gravity = 1; sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.objects.remove(pa); sc.frame_set(1); r.materials.clear(); r.materials.append(m_lona()); o = une(bpy.data.objects.new('saca lona', r)); o.matrix_world = M; r.polygons.foreach_set('use_smooth', [True] * len(r.polygons)); a = o.modifiers.new('a', 'SUBSURF'); a.render_levels = a.levels = 2; b = o.modifiers.new('g', 'SOLIDIFY'); b.thickness = .0022; print('R13 saca', [round(v, 3) for v in o.dimensions]); return o
def m_lona():
    m = m_papel('Lona.png', .9); nt, N, K, p = nodos(m); t = [q for q in nt.nodes if q.type == 'TEX_IMAGE'][0]; u = N('ShaderNodeUVMap'); u.uv_map = 'UVMap'; w = N('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 60; K(u.outputs[0], w.inputs[0]); w2 = N('ShaderNodeTexWave'); w2.bands_direction = 'Y'; w2.inputs['Scale'].default_value = 90; K(u.outputs[0], w2.inputs[0]); x = N('ShaderNodeMath'); K(w.outputs['Fac'], x.inputs[0]); K(w2.outputs['Fac'], x.inputs[1]); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .28; b.inputs['Distance'].default_value = .0012; K(x.outputs[0], b.inputs['Height']); K(b.outputs[0], p.inputs['Normal']); p.inputs['Sheen Weight'].default_value = .25; return m
def cuerda(P, r, M=None, color='#C9A468'):
    """cordel torcido: dos cabos enrollados"""
    m = im('cordel' + color, color, 0, .85, 0, ao=.6); P = suave([Vector(p) for p in P], 10); n = len(P); s = 0; A, B = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); s += (p - P[i - 1]).length if i else 0; e = d.cross(Vector((.3, 1, .2))).normalized(); f = d.cross(e); a = s / r * .9; q = (e * math.cos(a) + f * math.sin(a)) * r * .52; A.append(p + q); B.append(p - q)
    [tubo(q, r * .60, m, M, 8) for q in (A, B)]
@escena
def Saca():
    cam((.045, -1.62, 1.455), fov=38.5, hor=.50); ve, ro = L.desgaste('zocalo', '#1C6B4C', '#8A5C36', .40, .40, .012, .40, esc=12), L.desgaste('liston', '#A82E1C', '#8A5C36', .40, .40, .010, .36, esc=14); cal = im('pared de cal', '#F0DDB4', 0, .9, 0, tex='Pared_C.png' if os.path.exists(TEX + '/Pared_C.png') else 'ParedVieja_C.png', escala=1, ao=.5); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); f_ = bm.faces.new([bm.verts.new(v) for v in ((-1.2, 0, .6), (1.2, 0, .6), (1.2, 0, 2.3), (-1.2, 0, 2.3))])
    for l in f_.loops: l[uv].uv = (l.vert.co.x * 1.1, l.vert.co.z * 1.1)
    malla(bm, cal, None, ang=180)
    for i in range(22): x = -1.05 + .10 * i; caja(.097, .026, .60, .004, ve, T(x, -.010, .74))                       # zocalo de tablilla
    pm = L.madera('repisa', '#5A2E16', '#A8683A', 0, 1.1, .30, .7, .5); caja(2.4, .050, .045, .006, ro, T(0, -.018, 1.058)); zr = 1.095; caja(2.4, .17, .026, .006, pm, T(0, -.085, zr)); [caja(.030, .12, .09, .006, pm, T(x, -.066, zr - .055)) for x in (-.62, .05, .70)]; zr += .013
    # percha y saca
    xp = -.355; zp = 1.760; caja(.66, .026, .095, .010, pm, T(xp, -.013, zp)); hi = im('percha hierro', '#8A7A5A', .9, .35, .2); la = im('percha laton', '#D9A440', .95, .25, .3)
    for x in (xp - .25, xp, xp + .25): malla(bm_torno([(0, 0), (.020, 0), (.020, .004), (.008, .008), (.006, .050), (.013, .056), (.015, .064), (.010, .072), (0, .074)], 28), la, T(x, -.026, zp) @ R('X', 90))
    saca_vacia(T(xp, -.072, zp - .105), .44, .555); cuerda([(xp - .075, -.085, zp - .118), (xp - .055, -.080, zp - .060), (xp - .010, -.085, zp + .004), (xp + .010, -.085, zp + .004), (xp + .055, -.080, zp - .060), (xp + .075, -.085, zp - .118)], .0060); cuerda([(xp - .085, -.100, zp - .122), (xp - .03, -.112, zp - .128), (xp + .03, -.112, zp - .128), (xp + .085, -.100, zp - .122)], .0060); cuerda([(xp + .020, -.116, zp - .130), (xp + .040, -.122, zp - .20), (xp + .030, -.116, zp - .27)], .0050); sombrero(T(xp - .255, -.085, zp - .055) @ R('X', 78) @ rz(8), .105)
    # cartas en la pared, con cordel y chinches
    rnd = random.Random(3); PA = [(1, .045, 1.845, -5, .190), (8, .285, 1.850, 3, .205), (3, .520, 1.830, -3, .185), (4, .715, 1.740, 94, .215), (12, .120, 1.655, 4, .225), (14, .375, 1.660, -4, .185), (0, .560, 1.600, 5, .185), (9, .035, 1.455, -4, .200), (7, .262, 1.472, 6, .185), (5, .455, 1.425, 87, .220), (13, .660, 1.385, -3, .200), (6, .790, 1.520, 92, .190), (2, .130, 1.280, 5, .185), (15, .560, 1.225, 4, .175), (11, .745, 1.215, -5, .185)]
    for k, (i, x, z, g, w) in enumerate(PA):
        M = T(x, -.005 - .0035 * (k % 3), z) @ R('X', 90) @ rz(g); papel(i, M, w, k + 1, .013); v = T(x, -.005 - .0035 * (k % 3), z) @ R('X', 90) @ rz(g); r = math.radians(g); u = Vector((0, w * .75 / 2 - .016, .002)) if abs(g) < 45 else Vector((w / 2 - .016, 0, .002)); chinche(v @ u, ('#C8281E', '#1E5AB0', '#E8A81E', '#1E8A5A')[k % 4])
    # repisa: planilla de veinte, reloj de bolsillo, sello, lapiz y la lampara
    papel(0, T(.335, -.052, zr + .118) @ R('X', 72) @ rz(-2), .172, 41, .004, arch='Planilla.png', h=.238); caja(.190, .010, .252, .004, im('tabla planilla', '#8A5A2E', 0, .5, .3, tex='Madera_C.png', escala=2), T(.335, -.044, zr + .118) @ R('X', -18)); caja(.060, .012, .020, .003, im('gancho', '#C8CED8', .9, .3, .2), T(.335, -.020, zr + .232) @ R('X', -18))
    taza(T(-.64, -.085, zr) @ rz(200), '#F1EEE4', '#2A56A8', '#1D4FA8'); oro_ = im('reloj oro', '#E2A83A', .95, .22, .4); Mr = T(-.03, -.095, zr + .0465) @ R('X', 70); malla(bm_torno([(0, -.012), (.040, -.010), (.047, -.003), (.047, .004), (.042, .009), (.0385, .007)], 48), oro_, Mr); malla(bm_torno([(0, .0055), (.0388, .0055)][::-1], 48), im('esfera reloj', '#FBF6E8', 0, .3, .6, '#FFF0D0', .10), Mr, ang=180); [caja(.0022 if i % 3 else .0036, .0065, .001, 0, im('hora', '#1A1A22', 0, .4, 0), Mr @ rz(30 * i) @ T(0, .0325, .0062)) for i in range(12)]; [caja(a, l, .0012, 0, im('hora', '#1A1A22', 0, .4, 0), Mr @ rz(g) @ T(0, l * .42, .0070)) for a, l, g in ((.0024, .028, -42), (.0034, .019, -64))]; malla(bm_torno([(0, 0), (.006, 0), (.006, .010), (0, .012)], 16), oro_, Mr @ T(0, .047, 0) @ R('X', -90)); cuerda([(-.03, -.080, zr + .100), (-.075, -.090, zr + .050), (-.115, -.10, zr + .006), (-.170, -.11, zr + .006), (-.215, -.08, zr + .006)], .0026, None, '#E2B040')
    Ms = T(.560, -.095, zr); malla(bm_torno([(0, 0), (.026, 0), (.026, .014), (.012, .022), (.010, .046), (.018, .060), (.020, .072), (.012, .084), (0, .086)], 28), im('sello madera', '#7A3A1A', 0, .3, .7), Ms); caja(.085, .060, .016, .004, im('tampon', '#2A2E38', .5, .4, .3), T(.665, -.085, zr + .008) @ rz(-12)); caja(.070, .046, .004, .001, im('tinta roja', '#A81E28', 0, .6, 0), T(.665, -.085, zr + .017) @ rz(-12)); tubo([(.46, -.135, zr + .005), (.60, -.150, zr + .005)], .0040, im('lapiz', '#E8A81E', 0, .4, .5), None, 6)
    F2.DET = 2; p = Pieza('Lampara'); C.farolito(p, -.80, -.12, zr + .01, 1.9); listo(p); F2.DET = 1
    cielo_luz('#3A2A30', '#4A5A90', .34); sin_sombra(luz('AREA', (.10, -.62, 2.28), 9.5, '#FFD2A0', .30, mira=(.02, 0, 1.45))); sin_sombra(luz('POINT', (-.78, -.24, 1.36), 1.6, '#FF9A3C', .03)); luz('AREA', (-1.15, -1.0, 1.75), 7, '#7FA6FF', .6, mira=(-.2, 0, 1.4)); luz('AREA', (.9, -1.5, 1.1), 2.6, '#FFD9B0', .8, mira=(.2, 0, 1.4)); sin_sombra(luz('AREA', (.0, -.62, 2.24), 2.0, '#FFE2B8', .2, mira=(xp, -.05, 1.5)))
    c, z = dibuja('Saca', 7, None if PR() else 160); rgb, a = L.separa(c); h, w = z.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); rgb = halo(rgb, (-.80, -.12, zr + .12), .13, '#FFA048', .12); acaba('Saca', rgb, rgb, .50, 1.3, sat=1.10, con=1.12, gan=1.10, vi=.22, centro=(.47, .52))

# ------------------------------------------------------------------ Nueva · «La parada trece: salieron bien todos»
DESIERTO = dict(bajo='#FFBE6A', medio='#F4846E', alto='#8A62BC', cenit='#26357F', nub=('#6A4488', '#E87A7C', '#FFD49A'), orla='#FFDD9E')
def m_tierra(): m = im('tierra roja', '#FFE6D8', 0, .8, 0, tex='TierraRoja_C.png', escala=1, ao=.45); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0; return m
@escena
def Nueva():
    cam((.08, -3.24, .80), fov=42, hor=.465); su = Suelo(lambda x, y: .02 * fr(np.asarray(x) * 1.4, np.asarray(y) * 1.4, 2) * S_(2.0, 3.2, np.hypot(np.asarray(x), np.asarray(y, float) * .8)) + .5 * fr(np.asarray(x) * .3, np.asarray(y) * .25, 4).clip(0, 1) * S_(3.5, 8, np.asarray(y, float)) + (2.6 * np.exp(-((np.asarray(y) - 24) / 5) ** 2) + 5.0 * np.exp(-((np.asarray(y) - 42) / 8) ** 2)) * (.55 + .75 * fr(np.asarray(x) * .12, np.asarray(y) * .08, 6))); suelo_uv(su, -3.6, 4, .05, 260, m_tierra(), 1.5, .72, .8, None, ((4, 16, .3), (16, 56, .8)))
    ad = im('adoquin plaza', '#E8C8AC', 0, .55, .1, tex='Adoquin_C.png', escala=3.4, ao=.5); ad.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0; bm = bmesh.new(); u = bm.loops.layers.uv.new('UVMap'); f_ = bm.faces.new([bm.verts.new((2.15 * math.cos(a) * 1.05, -.15 + 1.75 * math.sin(a), .022)) for a in (i * math.pi / 40 for i in range(80))]); [setattr(l[u], 'uv', (l.vert.co.x * .5, l.vert.co.y * .5)) for l in f_.loops]; malla(bm, ad, None, ang=180); p = Pieza('bordes'); rnd = random.Random(2)
    for i in range(150): a = i * 2 * math.pi / 150; p.pon(bm_caja(.080, .044, .050, .008, 1), 'M_Bordillo', T(2.17 * 1.05 * math.cos(a), -.15 + 1.77 * math.sin(a), .022) @ rz(math.degrees(math.atan2(1.77 * math.cos(a), -2.28 * math.sin(a)))), uv=1.2, ao=rnd.uniform(.75, 1))
    listo(p); Me = T(-.22, 1.12, .020) @ rz(5) @ S(1.30); pieza('Estacion_Nueva', Me); cielo_luz('#FFB084', '#5C7CDC', .66); sin_sombra(luz('SUN', (0, 0, 0), 2.0, '#FFB070', .07, mira=(-.75, -.62, -.24))); luz('SUN', (0, 0, 0), .65, '#FFD6C0', .4, mira=(.2, .8, -.55)); luz('AREA', (-.4, -2.8, 1.5), 22, '#FFE0C0', 1.3, mira=(-.2, -.6, .2)); [luz('POINT', Me @ Vector((s * .26, -.52, .45)), 2.6, '#FF9A3C', .04) for s in (-1, 1)]; luz('AREA', Me @ Vector((0, -.9, .9)), 5, '#FFB868', .8, mira=Me @ Vector((0, -.5, 0)))
    MBu = T(1.06, -.22, .024) @ rz(rumbo(-.58, -.81)); bus(MBu, 5, 2.2)
    # trece para la foto
    G = (('Nino', -.62, -1.02, None, ('Y', 118)), ('Abuela', -.36, -1.00, None, None), ('Estudiante', -.10, -1.03, None, ('Y', 118)), ('Nino', .15, -.98, (.14, 1, .95), None), ('Campesino', -.86, -.74, None, None), ('Senora', -.60, -.72, None, ('Y', 118)), ('Enfermera', -.32, -.74, None, None), ('Panadero', -.05, -.72, None, ('Y', 118)), ('Musico', .22, -.70, None, None), ('Campesino', -.48, -.44, (.14, .9, 1.0), ('Y', 118)), ('Estudiante', -.20, -.43, (.86, 1, 1), None), ('Abuela', -.76, -.46, (.28, 1, 1.15), None), ('Senora', .06, -.42, (.90, 1.05, 1), ('Y', 118)))
    for i, (n, x, y, to, br) in enumerate(G): gente(n, T(x, y, .024 + (.100 if y > -.5 else 0)) @ rz(mira_a(-x * .16 + .05, -1) + (i * 37 % 13) - 6), to, br)
    caja(1.06, .22, .100, .008, im('tarima', '#9A5A2E', 0, .5, .3, tex='Madera_C.png', escala=2), T(-.36, -.43, .072)); [malla(I.esfera(.0075, 10), im('boton' + c, c, 0, .5, 0, c, .6), T(rnd.choice((rnd.uniform(-1.6, -.42), rnd.uniform(.02, 1.3))), rnd.uniform(-1.3, .1), rnd.uniform(.45, 1.35)) @ R('X', rnd.uniform(0, 180)) @ rz(rnd.uniform(0, 180)) @ Matrix.Diagonal((1, .75, .12, 1)), ang=180) for c in ('#FFC81E', '#F01E82', '#10BEBE', '#7A2ED8', '#FF6A14', '#FFF8EA') for _ in range(17)]
    ps = [(-1.62, -.15, .02), (1.66, .62, .02)]; [tubo([v, (v[0], v[1], 1.22)], .016, im('palo', '#5A3B22', 0, .7, 0), None, 8) for v in ps]; e = lambda x, y, z: Me @ Vector((x, y, z)); A, B = (Vector((v[0], v[1], 1.20)) for v in ps); guirnalda(A, e(-.30, -.40, 1.02), .16, 13); guirnalda(e(.30, -.40, 1.02), B, .13, 12); guirnalda(A, e(-1.12, -.42, .76), .06, 6)
    for a, b, k, n in ((A + Vector((0, 0, -.10)), e(-.34, -.42, .80), .12, 14), (e(.34, -.42, .80), B + Vector((0, 0, -.08)), .10, 13)):
        for i in range(n):
            t = (i + .5) / n; q = a.lerp(b, t) - Vector((0, 0, k * 4 * t * (1 - t))); bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-.038, 0, 0), (.038, 0, 0), (.004, -.012, -.085))]); c = ('#F01E82', '#FFC81E', '#10BEBE', '#FF6A14', '#7A2ED8')[i % 5]; malla(bm, im('banderin' + c, c, 0, .7, 0, c, .16), T(*q) @ rz(math.degrees(math.atan2(b.y - a.y, b.x - a.x))), ang=180)
        tubo([a.lerp(b, i / 20) - Vector((0, 0, k * 4 * (i / 20) * (1 - i / 20))) for i in range(21)], .0028, im('cable', '#15161A', 0, .6, 0), None, 4)
    P_ = lambda n, x, y, g, e_, z=-.03: pieza(n, T(x, y, su.h(x, y) + z) @ rz(g) @ S(e_)); P_('Cactus_A', -1.80, -.35, 20, 1.25); P_('Cactus_B', 1.22, -1.28, 150, .80); P_('Cactus_A', 2.55, 1.4, 200, 1.7); P_('Cactus_A', -2.75, 1.7, 80, 1.8); P_('Cactus_B', -1.02, -1.32, 0, .62); P_('Roca_Roja_A', -3.5, 4.4, 30, 4.2); P_('Roca_Roja_B', 3.3, 4.6, 10, 4.0); P_('Roca_Roja_A', 5.4, 8.2, 140, 6.5); P_('Roca_Roja_B', -6.6, 9.5, 70, 8); P_('Roca_Roja_A', 1.2, 13, 220, 6.5); P_('Roca_Roja_A', 11.5, 17, 0, 12); P_('Roca_Roja_A', -10, 18, 100, 11)
    c, z = dibuja('Nueva', rebotes=7); ce = cielo(.47, 305, DESIERTO, estrellas=34, cubre=-.02, orla=1.5); rgb, so = compon(c, z, ce, (6.2, 24, .80, '#F09A86')); rgb = halo(rgb, (.90, .50), .30, '#FFC070', .40, .25); q = MBu @ Vector((0, .40, .50)); rgb = halo(rgb, tuple(q), .045, '#FFE08A', .30)
    for s in (-1, 1): rgb = halo(rgb, tuple(MBu @ Vector((s * .1185, .51, .177))), .026, '#FFE2A0', .45)
    acaba('Nueva', rgb, so, .9, 1.1, sat=1.14, con=1.12, vi=.10)

# ------------------------------------------------------------------ T · La ultima parada: la curva 32 al amanecer, «trece puestos, ninguno vacio»
ORO = dict(bajo='#FFD690', medio='#F8AC8C', alto='#86A4C4', cenit='#356A94', nub=('#5E7C98', '#EFA498', '#FFEBC0'), orla='#FFEEC0')
def florece(objs, n, sem, t=(.10, .19), alto=.45):
    """el arbol seco amanece florecido, como un ocobo"""
    r = np.random.default_rng(sem); bpy.context.view_layer.update()
    for o in objs:
        me = o.data; V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); zt = V[:, 2].max(); V = V[V[:, 2] > zt * alto]; k = r.choice(len(V), min(n, len(V)), replace=False); e = o.matrix_world.to_scale().x; pts = [(tuple(o.matrix_world @ Vector(v.tolist())), float(r.uniform(*t)) * e, float(r.uniform(0, 6.28))) for v in V[k]]; L.siembra('ocobo%d' % sem, pts, hijo_ocobo())
def pueblo(su):
    """«Ya se ve el pueblo»: la iglesia y unas casas al final de la carretera"""
    iglesia(T(.95, 8.9, su.h(.95, 8.9) - .05) @ rz(-8) @ S(.62), 3.5); r = random.Random(6); lu = im('ventana pueblo', '#FFD080', 0, .5, 0, '#FFB850', 9, 0)
    for x, y, g, e in ((-.05, 8.0, 24, 1.5), (.30, 8.5, 10, 1.4), (1.85, 8.2, -20, 1.5), (2.25, 8.8, -10, 1.6), (-.55, 8.8, 14, 1.5), (1.75, 9.4, 0, 1.5), (2.7, 8.1, -30, 1.4), (-.1, 9.5, 8, 1.6)): M = T(x, y, su.h(x, y) - .04) @ rz(g) @ S(e); trae_uno('R13_Deco', 'Deco_Casita', M)
def hijo_ocobo():
    p = Pieza('ocobo'); D.bugambilia(p, (0, 0, 0), .5, 20, 3, 0); o = listo(p); m0 = [m for m in o.data.materials if m.name.startswith('M_Flor') and 'Centro' not in m.name][0]; m = m0.copy(); m.name = 'ocobo'; q = m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for s in ('Base Color', 'Emission Color') for l in list(q.inputs[s].links)]; q.inputs['Base Color'].default_value = (*hl('#FFA6CC'), 1); q.inputs['Emission Color'].default_value = (*hl('#E86AA0'), 1); q.inputs['Emission Strength'].default_value = .12; o.data.materials[list(o.data.materials).index(m0)] = m; return o
@escena
def T_():
    cam((.10, -3.00, 1.06), fov=44, hor=.56)
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); z = .05 * fr(x * 1.3, y * 1.3, 2) + .55 * S_(.9, 3.6, y) + .5 * S_(3.2, 6, y); z = z + (1.25 + .6 * fr(x * .6, y * .5, 6)) * S_(-1.55, -3.6, x + .10 * y) * S_(-2.6, .6, y); z = z - 1.3 * S_(1.9, 3.8, x - .10 * y) * S_(6, 2, y); return z + lejanias(x, y, 81, .72) * S_(9, 15, y)
    su = Suelo(f); V = camino([(-4.2, 2.3), (-2.6, 1.25), (-1.35, .42), (-.20, -.28), (.80, -.48), (1.46, -.02), (1.42, .78), (.86, 1.50), (.48, 2.35), (.78, 3.3), (1.35, 4.2), (1.2, 5.4), (.7, 6.6)], cota=su); su.camino(V, .38, .42); terreno(su, -3.8, 7, sem=14, c=('#2E4E34', '#86A04A'), fino=.08); t, l = carretera(V, .31, vieja=1.0, charcos=.6, sem=5)
    us = .655; xs = (us - .5) * L.ASP / CAM['k']; cielo_luz('#FFC79A', '#6E9CCC', .66); sol(3.1, '#FFC078', .05, (-xs - .18, -1, -.24)); luz('SUN', (0, 0, 0), .60, '#FFE0C8', .5, mira=(.2, .9, -.6)); luz('AREA', (-.2, -3.0, 2.0), 17, '#FFE4C8', 1.3, mira=(.1, -.2, .2))
    k = min(range(len(V)), key=lambda i: (V[i].x + .98) ** 2 + (V[i].y - .18) ** 2); d = t[k]; MBu = T(V[k].x, V[k].y, V[k].z + .012) @ rz(rumbo(d.x, d.y)) @ R('X', math.degrees(math.asin(d.z)) * .6); pieza('Bus_Abandonado', MBu @ R('Y', -1.5)); emite('M_VidrioSucio', '#FFC878', .85); lu = im('faro viejo', '#FFE9B0', 0, .3, 0, '#FFDF9A', 9, 0); [malla(I.esfera(.030, 16), lu, T(*(MBu @ Vector((s * .1185, .535, .180)))), ang=180) for s in (-1, 1)]
    # trece: uno en el estribo, los demas ya van caminando hacia el pueblo
    q = MBu @ Vector((.272, .27, .055)); gente('Campesino', T(*q) @ rz(mira_a(*(MBu.to_3x3() @ Vector((1, .15, 0))).xy)), None, ('Y', 112)); N_ = ('Abuela', 'Musico', 'Senora', 'Nino', 'Panadero', 'Enfermera', 'Campesino', 'Estudiante', 'Abuela', 'Senora', 'Musico', 'Nino'); S0 = [(.26, -.50), (.74, -.24), (.90, .13), (1.07, -.17), (1.27, .13), (1.45, -.13), (1.66, .13), (1.86, -.13), (2.10, .13), (2.32, -.14), (2.78, -.12), (3.42, .02)]; TO = (None, None, None, None, None, None, (.13, .9, 1), None, (.28, 1, 1.1), (.88, 1, 1), (.60, 1, 1.05), (.14, 1, 1))
    for i, (n, (s, la_)) in enumerate(zip(N_, S0)):
        j = min(len(V) - 8, k + int(s / .05)); p_ = V[j] + l[j] * la_; dd = t[min(len(V) - 1, j + 4)]; gi = mira_a(dd.x, dd.y); gi += (125, -25, 0, 20, 0, -14, 10, -8, -6, 8, 0, 0)[i]; gente(n, T(p_.x, p_.y, max(p_.z, su.h(p_.x, p_.y)) + .012) @ rz(gi), TO[i], {3: ('Y', 118), 6: ('Y', 112), 9: ('Y', 118)}.get(i))
    ar = [('Arbol_Seco_A', -1.95, -.55, 1.5, 300), ('Arbol_Seco_B', -2.5, 1.8, 1.7, 0), ('Arbol_Seco_C', -.22, 1.25, 1.40, 60), ('Arbol_Seco_A', 2.25, 1.35, 1.5, 120), ('Arbol_Seco_B', -.65, 2.7, 1.6, 160), ('Arbol_Seco_C', 2.2, 3.6, 1.5, 20)]
    for i, (n, x, y, e, g) in enumerate(ar): florece(pieza(n, T(x, y, su.h(x, y) - .03) @ rz(g) @ S(e)), 150, 40 + i)
    senal(T(.60, .36, su.h(.60, .36)) @ rz(-4), 1.15)
    for x, y, g in ((-1.28, -.72, -30), (1.98, .30, 80)): pieza('Valla_Rota', T(x, y, su.h(x, y) - .01) @ rz(g))
    for x, y, e, g in ((-.95, -1.10, .8, 30), (1.55, -1.0, .7, 100), (.55, .45, .55, 10)): pieza('Piedra_Musgo', T(x, y, su.h(x, y) - .04) @ rz(g) @ S(e))
    siembra(su, 'pasto', 5200, (-4, 3.4, -2.8, 4.6), (.07, .16), 4, None, .37); siembra(su, 'flores', 120, (-2.6, 2.6, -2.1, 3.0), (.09, .20), 8, None, .44, .1); siembra(su, 'mata', 100, (-3.6, 3, -1.6, 4.4), (.13, .28), 5, None, .5); arboleda(su, 900, (-8, 8, 4.5, 10), (.35, .70), 6, lambda x, y, z: np.abs(x - 1.0) > 1.5, .6); bosque_lejos(su, 6500, 11, 50)
    pueblo(su)
    for i in range(14, len(V) - 60, 10):
        cu = t[i - 5].x * t[i + 5].y - t[i - 5].y * t[i + 5].x
        if abs(cu) > .12: q = V[i] - l[i] * math.copysign(.42, cu); mojon(q.x, q.y, su.h(q.x, q.y) - .02, math.degrees(math.atan2(t[i].y, t[i].x)), .9)
    c, z = dibuja('T', rebotes=7); ce = cielo(.56, 405, ORO, estrellas=0, cubre=.0, orla=1.6); h, w = z.shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); vs = .775; r = np.hypot((x / w - us) * w / h, 1 - y / h - vs); di = sm(.037, .035, r)[..., None]; ce = ce * (1 - di) + hl('#FFF6D2') * 2.0 * di
    rgb, so = compon(c, z, ce, (5.2, 18, .86, '#FFCB9C'), [(.35, .45, .62, '#FFDDB2', 4.0, 7.5, 5, 3.0), (.9, 1.0, .60, '#FFE2B8', 8, 14, 9, 3.2)])
    for a, k_ in ((-118, .10), (-104, .13), (-88, .10), (-72, .12), (-58, .08)): b = math.radians(a); rgb = haz(rgb, (us, vs), (us + .62 * math.cos(b), vs + .62 * math.sin(b)), .010, .085, '#FFDFA6', k_, 1.0, 30 - a)
    rgb = halo(rgb, (us, vs), .13, '#FFD490', .55, .32); acaba('T', rgb, so, .8, 1.15, sat=1.12, con=1.12, vi=.10)
Q2.ES['T'] = Q2.ES.pop('T_')

if __name__ == '__main__':
    import traceback
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; P.PRUEBA, P.REVELA, P.GUARDA = 'prueba' in a, 'revela' in a, 'guarda' in a
    for n in [q for q in Q2.ES if q in a] or list(Q2.ES):
        try: Q2.hace2(n)
        except Exception: traceback.print_exc(); print('R13 MAL', n, flush=True)
