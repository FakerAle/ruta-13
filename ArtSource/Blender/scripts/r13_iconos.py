# -*- coding: utf-8 -*-
"""Iconos 3D de la interfaz (Cycles): 512x512, fondo transparente, alfa recto, misma luz para todos.
Uso: Blender -b -P r13_iconos.py -- [Icono...]   ·   hoja de contacto: -- hoja"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
import r13_fase2 as F2
from r13_deco import racimo, bolita
from bpy_extras.object_utils import world_to_camera_view
ICO = ARTE + '/Iconos'; TMP = os.environ.get('TMPDIR', '/tmp').rstrip('/') + '/r13_ico'; FUENTE = RAIZ + '/Assets/Ruta13/Fonts/Nunito-900.ttf'
ORO, MARINO, CREMA, MENTA, TURQ, ROJO, CIELO, MADERA = '#FFB21A', '#12295E', '#FFF1D6', '#3FE39A', '#1FA79E', '#E5262B', '#3FA8FF', '#9A5A2C'

# ------------------------------------------------------------------ materiales de estudio
def im(nombre, color=CREMA, metal=0, rug=.35, capa=.5, emis=None, fuerza=0, ao=.65, tex=None, escala=1, sub=0, color2=None, dos=False):
    """plastico brillante de juguete: color x AO, capa de barniz y un punto de luz propia para que la sombra no se apague"""
    m = bpy.data.materials.get('I_' + nombre)
    if m: return m
    m = bpy.data.materials.new('I_' + nombre); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; c = (*lineal(hexa(color)), 1); L = nt.links.new
    a = nt.nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 8; a.inputs['Distance'].default_value = .16; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = ao
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex if '/' in tex else TEX + '/' + tex, check_existing=True); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (escala, escala, 1); L(u.outputs[0], mp.inputs[0]); L(mp.outputs[0], t.inputs[0])
        q = nt.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; q.inputs[7].default_value = c; L(t.outputs[0], q.inputs[6]); L(q.outputs[2], mx.inputs[6]); fuente = q.outputs[2]
        n = (tex if '/' in tex else TEX + '/' + tex).replace('_C.png', '_N.png')
        if n != tex and os.path.exists(n) and n.endswith('_N.png'): ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(n, check_existing=True); ti.image.colorspace_settings.name = 'Non-Color'; L(mp.outputs[0], ti.inputs[0]); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; L(ti.outputs[0], nm.inputs[1]); L(nm.outputs[0], p.inputs['Normal'])
    else: mx.inputs[6].default_value = c; fuente = None
    L(a.outputs['Color'], mx.inputs[7]); L(mx.outputs[2], p.inputs['Base Color'])
    p.inputs['Metallic'].default_value = metal; p.inputs['Roughness'].default_value = rug; p.inputs['Coat Weight'].default_value = capa; p.inputs['Coat Roughness'].default_value = .08
    if sub: p.inputs['Subsurface Weight'].default_value = sub; p.inputs['Subsurface Radius'].default_value = (.12, .05, .03); p.inputs['Subsurface Scale'].default_value = .6
    e = emis or color
    if fuente and not emis: L(fuente, p.inputs['Emission Color'])
    else: p.inputs['Emission Color'].default_value = (*lineal(hexa(e)), 1)
    p.inputs['Emission Strength'].default_value = fuerza or .10
    return m
def oro(): return im('oro', '#FFB420', .92, .20, .3, '#FF8A00', .10, .55)
def orov(): return im('oro viejo', '#E08A10', .90, .30, .2, '#C85A00', .08, .6)
def plata(): return im('plata', '#E4EAF4', .9, .22, .3, '#6A86C0', .10, .5)
def marino(): return im('marino', '#16336F', .1, .30, .6, '#1B3F90', .16, .6)
def luz(): return im('luz', '#FFE9B0', 0, .4, 0, '#FFC045', 3.2, 0)

# ------------------------------------------------------------------ piezas
def une(o): bpy.context.scene.collection.objects.link(o); return o
def malla(bm, mat, M=None, bisel=0, seg=3, sub=0, ang=40, nombre='p'):
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); o = une(bpy.data.objects.new(nombre, me)); o.matrix_world = M or Matrix(); mats = mat if isinstance(mat, list) else [mat]
    for x in mats: me.materials.append(x)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if ang < 180 and not sub: me.set_sharp_from_angle(angle=math.radians(ang))
    if bisel: b = o.modifiers.new('b', 'BEVEL'); b.width = bisel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35); b.harden_normals = False; o.modifiers.new('n', 'WEIGHTED_NORMAL')
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o
def placa(polys, g, bis, mat, M=None, res=5):
    """silueta 2D (con huecos) extruida con canto redondo; z 0..g"""
    cu = bpy.data.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(0, g / 2 - bis); cu.bevel_depth = bis; cu.bevel_resolution = res; cu.offset = -bis
    for pts in (polys if isinstance(polys[0][0], (tuple, list, Vector)) else [polys]):
        s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for q, v in zip(s.points, pts): q.co = (v[0], v[1], 0, 1)
    cu.materials.append(mat); o = une(bpy.data.objects.new('p', cu)); o.matrix_world = (M or Matrix()) @ T(0, 0, g / 2); return o
def a_malla(o, mat=None):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); q = une(bpy.data.objects.new('m', me)); q.matrix_world = o.matrix_world.copy(); bpy.data.objects.remove(o); return q
def puf(polys, g, mat, M=None, vox=.018, it=60):
    """silueta inflada: sirve con puntas y rincones donde el bisel de curva se cruza"""
    o = a_malla(placa(polys, g, 0, mat, None, 0)); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); o.matrix_world = (M or Matrix()) @ T(0, 0, g / 2)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; r.use_smooth_shade = True; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = it; return o
def dentro(o, molde):
    """deja solo lo que cae dentro del molde"""
    o = a_malla(o); molde = a_malla(molde); b = o.modifiers.new('b', 'BOOLEAN'); b.operation = 'INTERSECT'; b.object = molde; b.solver = 'EXACT'; o = a_malla(o); bpy.data.objects.remove(molde); return o
def silueta_limpia(lazos, c):
    """une trazos superpuestos: numero de vueltas en una rejilla fina y contorno por cuadrados marchantes"""
    X = np.array([p for L in lazos for p in L]); x0, y0 = X.min(0) - 6 * c; nx, ny = (np.ceil((X.max(0) - X.min(0)) / c) + 12).astype(int); gx = x0 + np.arange(nx) * c; gy = y0 + np.arange(ny) * c; W = np.zeros((ny, nx), int)
    for L in lazos:
        for (ax, ay), (bx, by) in zip(L, L[1:] + L[:1]):
            if ay == by: continue
            f = np.nonzero((gy >= min(ay, by)) & (gy < max(ay, by)))[0]; xc = ax + (gy[f] - ay) * (bx - ax) / (by - ay); W[f] += np.where(gx[None] < xc[:, None], 1 if by > ay else -1, 0)
    F = borron((W != 0).astype(float), 1.1) - .5; seg = {}
    for j, i in zip(*np.nonzero(np.abs((F[:-1, :-1] > 0).astype(int) + (F[:-1, 1:] > 0) + (F[1:, :-1] > 0) + (F[1:, 1:] > 0) - 2) < 2)):
        v = [F[j, i], F[j, i + 1], F[j + 1, i + 1], F[j + 1, i]]; e = [('h', j, i), ('v', j, i + 1), ('h', j + 1, i), ('v', j, i)]; cr = [k for k in range(4) if (v[k] > 0) != (v[(k + 1) % 4] > 0)]
        for k in range(0, len(cr), 2): seg.setdefault(e[cr[k]], []).append(e[cr[k + 1]]); seg.setdefault(e[cr[k + 1]], []).append(e[cr[k]])
    def pt(k):
        t, j, i = k; a, b = (F[j, i], F[j, i + 1]) if t == 'h' else (F[j, i], F[j + 1, i]); q = a / (a - b); return (gx[i] + q * c, gy[j]) if t == 'h' else (gx[i], gy[j] + q * c)
    out = []; v = set()
    for k in seg:
        if k in v: continue
        L = []
        while k is not None: v.add(k); L.append(pt(k)); k = next((q for q in seg[k] if q not in v), None)
        if len(L) > 12: out.append(L)
    return out
def texto(t, alto, g, bis, mat, M=None, ancho=None, sep=1.0):
    """letrero como malla limpia: silueta -> voxeles -> suavizado (sin biseles que se crucen)"""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.font = bpy.data.fonts.load(FUENTE, check_existing=True); cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 1; cu.space_character = sep; o = une(bpy.data.objects.new('t', cu)); bpy.context.view_layer.update(); d = o.dimensions
    e = alto / d.y; ex = e if ancho is None else ancho / d.x; bb = [Vector(q) for q in o.bound_box]; cx = (bb[0].x + bb[6].x) / 2; cy = (bb[0].y + bb[6].y) / 2; cu.resolution_u = 16; cu.fill_mode = 'NONE' if cu.dimensions == '3D' else 'BOTH'; cu.dimensions = '3D'; cu.fill_mode = 'HALF'; cu.extrude = 0; bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); vec = {}       # la fuente trae trazos superpuestos: cada contorno se rellena aparte y los voxeles los unen
    for q in me.edges: a_, b_ = q.vertices; vec.setdefault(a_, []).append(b_); vec.setdefault(b_, []).append(a_)
    vistos = set(); lazos = []
    for i in range(len(me.vertices)):
        if i in vistos or i not in vec: continue
        L_ = [i]; vistos.add(i); k = min(vec[i], key=lambda j: abs(j - i - 1))
        while k not in vistos: L_.append(k); vistos.add(k); r_ = [j for j in vec[k] if j not in vistos]; k = r_[0] if r_ else i
        if len(L_) > 2: lazos.append([((me.vertices[j].co.x - cx) * ex, (me.vertices[j].co.y - cy) * e) for j in L_])
    bpy.data.objects.remove(o); o = a_malla(placa(silueta_limpia(lazos, alto / 110), g, 0, mat, None, 0)); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=alto * 1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.matrix_world = (M or Matrix()) @ T(0, 0, g / 2)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = min(alto * .0110, g * .10); r.use_smooth_shade = True; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = max(6, round((bis / r.voxel_size) ** 2 * .9)); return o
def redondea(pts, r, n=8):
    """mata las esquinas de un poligono con arcos (r = numero o lista por vertice)"""
    P = [Vector((a[0], a[1])) for a in pts]; N = len(P); out = []
    for i in range(N):
        ri = r[i] if isinstance(r, (list, tuple)) else r; a, b, c = P[i - 1], P[i], P[(i + 1) % N]; u = (a - b); v = (c - b); lu, lv = u.length, v.length; u /= lu; v /= lv; an = math.acos(max(-1, min(1, u.dot(v))))
        if ri < 1e-5 or an > 3.0: out.append(tuple(b)); continue
        d = min(ri / math.tan(an / 2), lu * .48, lv * .48); p0, p1 = b + u * d, b + v * d
        for k in range(n + 1): t = k / n; out.append(tuple(p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p1 * t * t))
    return out
def bez(tramos, n=14):
    """[(p0,c0,c1,p1)...] -> puntos"""
    out = []
    for a, b, c, d in tramos:
        a, b, c, d = map(lambda q: Vector(q), (a, b, c, d))
        for k in range(n): t = k / n; out.append(tuple(a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t ** 3))
    return out
def circulo(r, n=64, cx=0, cy=0): return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def capsula(a, b, r0, r1, n=24, m=8):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; per = [(r0 * math.sin(math.pi / 2 * i / m), -r0 * math.cos(math.pi / 2 * i / m)) for i in range(m + 1)] + [(r1 * math.cos(math.pi / 2 * i / m), L + r1 * math.sin(math.pi / 2 * i / m)) for i in range(m + 1)]
    bm = bm_torno(per, n); bm.transform(Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); return bm
def esfera(r, seg=40, e=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); bm.transform(S(*e)); return bm
def caja(x, y, z, b, mat, M=None, seg=4): return malla(bm_caja(x, y, z), mat, M, min(b, x / 2.1, y / 2.1, z / 2.1), seg)
def tubo(pts, r, mat, M=None, n=16, cerrado=False, escala=None): return malla(bm_tubo(pts, r, n, cerrado, True, escala), mat, M, ang=60)
def suave(pts, n=8):
    """Catmull-Rom por los puntos"""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n): t = k / n; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2]); return out

def grano(mat, M, L=.5, h=.16):
    """grano de cafe en relieve con su surco en S"""
    bm = bmesh.new(); n, k = 48, 72; V = []; a, b = L * .66 / 2, L / 2
    for i in range(n + 1):
        r = i / n
        fila = []
        for j in range(k):
            t = 2 * math.pi * j / k; x, y = r * math.cos(t), r * math.sin(t); sx = .22 * math.sin(y * 2.6); d = abs(x - sx); z = h * math.sqrt(max(0, 1 - r * r)) ** .9 - h * .62 * math.exp(-(d / .085) ** 2) * (1 - r ** 6)
            fila.append(bm.verts.new((x * a, y * b, max(z, 0))))
            if i == 0: break
        V.append(fila)
    for j in range(k): bm.faces.new((V[0][0], V[1][j], V[1][(j + 1) % k]))
    for p, q in zip(V[1:], V[2:]):
        for j in range(k): bm.faces.new((p[j], q[j], q[(j + 1) % k], p[(j + 1) % k]))
    return malla(bm, mat, M, ang=180)
def moneda(M, r=1.0, g=.26, detalle=True):
    """moneda gruesa: canto estriado, aro en relieve y grano de cafe"""
    k = r; n = 168; bm = bm_torno([(0, -g / 2 + .05 * k), (.74 * k, -g / 2 + .05 * k), (.79 * k, -g / 2), (.95 * k, -g / 2), (1.0 * k, -g / 2 + .045 * k), (1.0 * k, g / 2 - .045 * k), (.95 * k, g / 2), (.80 * k, g / 2), (.75 * k, g / 2 - .055 * k), (0, g / 2 - .055 * k)], n)
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        q = math.hypot(v.co.x, v.co.y)
        if q > .99 * k: i = round(math.atan2(v.co.y, v.co.x) / (2 * math.pi) * n) % 2; f = 1 if i else .980; v.co.x *= f; v.co.y *= f
    malla(bm, oro(), M, ang=50)
    if detalle: grano(orov(), M @ T(0, 0, g / 2 - .058 * k) @ R('Z', -28), 1.06 * k, .15 * k); malla(bm_tubo([(x, y, g / 2 - .050 * k) for x, y in circulo(.66 * k, 72)], .018 * k, 6, cerrado=True), oro(), M)
def monton(n, R_, alto, sem, r=.26, z0=0, M=Matrix(), incl=34):
    rnd = random.Random(sem)
    for i in range(n):
        t = (i + .5) / n; q = R_ * math.sqrt(t); a = i * 2.399963 + rnd.uniform(-.2, .2); z = z0 + alto * (1 - t ** 1.3)
        moneda(M @ T(q * math.cos(a), q * math.sin(a), z) @ R('Z', math.degrees(a)) @ R('Y', incl * t + rnd.uniform(-14, 22)) @ R('X', rnd.uniform(-22, 22)), r, r * .24)
def cereza(M, r=1.0):
    bm = esfera(r, 48, (1, 1, 1.07)); malla(bm, im('cereza', '#E3141C', 0, .16, 1, '#B00008', .22, .55, sub=.12), M, ang=180)
    malla(bm_torno([(.17 * r, 1.035 * r), (.20 * r, 1.085 * r), (.14 * r, 1.10 * r), (.09 * r, 1.055 * r), (0, 1.045 * r)], 24), im('ombligo', '#6E1A12', 0, .5, .2), M, ang=180)
def hoja(M, L, W, sube=20, cae=.5, fase=0):
    F2.DET = 3; bm = F2.bm_hoja2(L, W, sube, cae, 7, .016, .24, fase); F2.DET = 1
    o = malla(bm, im('hoja', '#E9FFD0', 0, .30, .8, None, .16, .7, 'HojaCafe_C.png'), M, sub=1, ang=180); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = L * .012; return o
def follaje(M, r, sem):
    rnd = random.Random(sem); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=r)
    for v in bm.verts: v.co *= 1 + .16 * F2.ruidof(*(v.co * (2.4 / r) + Vector((sem, 0, 0))))
    luv = bm.loops.layers.uv.new('UVMap'); bm.normal_update()
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        for l in f.loops: c = l.vert.co / r; l[luv].uv = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]
    return malla(bm, im('follaje', '#F2FFD8', 0, .45, .3, None, .14, .8, 'Follaje_C.png', .34), M, ang=180)
def flecha(Rm, h, a0, a1, hh, L, dentro=.12, n=48):
    """flecha circular (grados; a1 < a0 = horaria). h = medio grosor, hh = medio ancho de la punta"""
    s = 1 if a1 > a0 else -1; q = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; P = lambda r, a: (r * math.cos(a), r * math.sin(a)); e = q[-1]; t = Vector((-math.sin(e) * s, math.cos(e) * s)); c = Vector(P(1, e)); pt = c * (Rm - dentro * L) + t * L
    ext = [P(Rm + h, a) for a in q]; inn = [P(Rm - h, a) for a in q[::-1]]; cap = [tuple(Vector(P(Rm, q[0])) + Vector((math.cos(q[0]), math.sin(q[0]))) * h * math.cos(g) - Vector((-math.sin(q[0]) * s, math.cos(q[0]) * s)) * h * math.sin(g)) for g in (math.pi * k / 12 for k in range(11, 0, -1))]
    punta = redondea([P(Rm + hh, e), tuple(pt), P(Rm - hh, e)], .085); pts = ext + punta + inn + cap; return pts if s > 0 else pts[::-1]

# ------------------------------------------------------------------ iconos
Vf = R('X', 90)              # placas que miran a la camara: plano XY -> XZ, z local hacia -Y
def escudo_pts(d=0):
    der = [((0, 1.16), (.10, 1.10), (.22, 1.02), (.36, 1.00)), ((.36, 1.00), (.50, .98), (.58, 1.02), (.70, 1.10)), ((.70, 1.10), (.78, 1.02), (.88, .93), (1.00, .86)), ((1.00, .86), (.90, .72), (.86, .56), (.88, .40)), ((.88, .40), (.92, .18), (1.02, .02), (1.00, -.26)), ((1.00, -.26), (.96, -.66), (.52, -.86), (0, -1.14))]
    a = bez(der, 26); a = (a + [(0, -1.14)] + [(-x, y) for x, y in a[::-1]][:-1])[::-1]; kx, ky = 1 - d, (1.15 - d) / 1.15; return [(x * kx, y * ky) for x, y in a]
def faros_vidrio(fuerza=1):
    """lente con estrias y foco: centro blanco, orilla ambar (el material del juego es un disco liso)"""
    m = bpy.data.materials.get('M_Faro')
    if not m: return
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; nt.nodes.clear(); o = N('ShaderNodeOutputMaterial'); p = N('ShaderNodeBsdfPrincipled'); L(p.outputs[0], o.inputs[0]); c = N('ShaderNodeTexCoord'); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; se = N('ShaderNodeSeparateXYZ'); L(c.outputs['Object'], se.inputs[0]); ab = N('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(se.outputs[0], ab.inputs[0]); cb = N('ShaderNodeCombineXYZ'); L(ab.outputs[0], cb.inputs[0]); L(se.outputs[2], cb.inputs[2]); di = N('ShaderNodeVectorMath'); di.operation = 'DISTANCE'; L(cb.outputs[0], di.inputs[0]); di.inputs[1].default_value = (.1185, 0, .177)
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; mr = N('ShaderNodeMapRange'); mr.inputs[2].default_value = .0365; L(di.outputs['Value'], mr.inputs[0]); L(mr.outputs[0], r.inputs[0]); e[0].color = (2.2, 2.0, 1.5, 1); e[1].color = (.75, .34, .06, 1); x = e.new(.40); x.color = (1.6, 1.25, .62, 1); x = e.new(.78); x.color = (1.05, .68, .20, 1)
    w = N('ShaderNodeMath'); w.operation = 'SINE'; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 900; L(se.outputs[0], mu.inputs[0]); L(mu.outputs[0], w.inputs[0]); s = N('ShaderNodeMapRange'); s.inputs[1].default_value = -1; s.inputs[3].default_value = .80; s.inputs[4].default_value = 1.06; L(w.outputs[0], s.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(r.outputs[0], mx.inputs[6]); L(s.outputs[0], mx.inputs[7]); L(mx.outputs[2], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = fuerza; p.inputs['Base Color'].default_value = (.3, .25, .15, 1); p.inputs['Roughness'].default_value = .08
def Escudo():
    M = Vf; puf([escudo_pts(-.012), escudo_pts(.155)[::-1]], .42, oro(), M, .012, 52); placa(escudo_pts(.05), .22, 0, orov(), M); placa(escudo_pts(.120), .345, 0, marino(), M)
    cresta = [(1.2, -1.3), (1.2, .06), (.80, .24), (.62, .12), (.34, .38), (.12, .16), (-.14, .33), (-.42, .04), (-.66, .23), (-1.2, .02), (-1.2, -1.3)]; dentro(placa(redondea(cresta, .04), .05, .012, im('monte', '#1C6E86', .1, .4, .4, '#126072', .22), M @ T(0, 0, .325)), placa(escudo_pts(.130), .5, 0, marino(), M @ T(0, 0, .25), 0))
    loma_ = [(1.2, -1.3), (1.2, -.30), (.5, -.46), (0, -.40), (-.5, -.52), (-1.2, -.30), (-1.2, -1.3)]; dentro(placa(redondea(loma_, .3), .05, .012, im('loma', '#16885F', .1, .4, .4, '#0E7048', .22), M @ T(0, 0, .350)), placa(escudo_pts(.130), .5, 0, marino(), M @ T(0, 0, .25), 0))
    placa([(-.64, .445), (.64, .445), (.64, .490), (-.64, .490)], .05, .012, oro(), M @ T(0, 0, .335)); cl = im('oro claro', '#FFD04A', .75, .22, .5, '#FFA010', .22)
    texto('RUTA', .31, .13, .022, cl, M @ T(0, .700, .325), 1.04, 1.04); texto('13', 1.02, .24, .048, cl, M @ T(.0, -.15, .34), 1.12)
    Mr = M @ T(.0, -.95, .44); hoja(Mr @ R('Z', 100) @ T(0, .08, 0), .62, .30, 12, .25, 1); hoja(Mr @ R('Z', -100) @ T(0, .08, 0), .62, .30, 12, .25, 2)
    for x, y, z in ((-.115, .03, .07), (.115, .03, .07), (0, -.12, .12)): cereza(Mr @ T(x, y, z) @ R('X', 30), .125)
    return dict(az=-13, el=7)
def Ramita():
    P = suave([(-1.05, .0, -.62), (-.45, .02, -.18), (.10, 0, .12), (.62, -.02, .62)], 8); tubo(P, .050, im('rama', '#7A4A26', 0, .6, .2), None, 12, False, [1.25 - .7 * i / (len(P) - 1) for i in range(len(P))])
    cam = R('X', 90)
    for (x, z), g, L, W, s, f in (((-.52, -.24), 62, 1.05, .52, 6, 0), ((.02, .06), 48, 1.15, .56, 10, 2), ((.60, .60), -38, .98, .48, 4, 4), ((-.40, -.16), -152, .92, .46, 2, 1), ((.34, .30), -128 + 18, 1.00, .50, 6, 3)): hoja(T(x, .04, z) @ cam @ R('Z', g) @ R('X', 10), L, W, s, .28, f)
    for x, y, z, r in ((.02, -.30, -.16, .285), (-.40, -.26, -.46, .27), (.16, -.24, -.66, .28)): cereza(T(x, y, z) @ R('Y', 20) @ R('X', 118), r); tubo([(x, y + .1, z + r * .7), (x - .02, y + .16, z + r * 1.4), (-.14 + x * .4, .0, -.02)], .022, im('rama'), None, 8)
    return dict(az=0, el=4)
def Moneda(): moneda(Vf @ T(0, 0, 0), 1.0, .28); return dict(az=-24, el=10, giro=-8)
def Monedas():
    for x, y, n, s in ((-.62, .22, 5, 1), (.66, .30, 3, 2)):
        rnd = random.Random(s)
        for i in range(n): moneda(T(x + rnd.uniform(-.05, .05), y + rnd.uniform(-.05, .05), .12 + .235 * i) @ R('Z', rnd.uniform(0, 360)), .62, .225, i == n - 1)
    moneda(T(.12, -.62, .60) @ R('X', 74) @ R('Z', 12) @ R('Y', 8), .66, .2); moneda(T(-.92, -.72, .10) @ R('Z', 40), .42, .18); moneda(T(1.02, -.55, .10) @ R('Z', 10), .40, .17); return dict(az=-12, el=24)
def Monedas_1():
    n = 96; per = [(0, 0), (.50, .0), (.74, .10), (.86, .34), (.84, .62), (.66, .90), (.42, 1.10), (.335, 1.20), (.335, 1.28), (.46, 1.42), (.60, 1.56), (.565, 1.57), (.40, 1.43), (.26, 1.28)]; pp = suave([(r, 0, z) for r, z in per], 4); bm = bm_torno([(q.x if i else 0, q.z) for i, q in enumerate(pp)], n); luv = bm.loops.layers.uv.new('UVMap')
    for v in bm.verts:
        a = math.atan2(v.co.y, v.co.x); z = v.co.z; k = math.exp(-((z - 1.22) / .34) ** 2) * .11 + (.10 if z > 1.36 else 0); f = 1 + k * math.sin(a * 13) + .03 * F2.ruidof(v.co.x * 2, v.co.y * 2, z * 2); v.co.x *= f; v.co.y *= f * .86
    for f in bm.faces:
        for l in f.loops: c = l.vert.co; l[luv].uv = (c.x * 1.3, c.z * 1.3) if abs(f.normal.y) > .6 else (c.y * 1.3, c.z * 1.3)
    malla(bm, im('cuero claro', '#E8B070', 0, .55, .25, None, .10, .75, 'Costal_C.png', 1.4), None, ang=180); tubo([(.40 * math.cos(a), .345 * math.sin(a), 1.235 + .015 * math.sin(a * 3)) for a in (2 * math.pi * i / 48 for i in range(48))], .062, im('cuerda roja', '#D8342C', 0, .4, .5), None, 12, True)
    for s in (-1, 1): tubo(suave([(.02 * s, -.37, 1.23), (.13 * s, -.46, 1.10), (.20 * s, -.60, .92)], 6), .042, im('cuerda roja'), None, 10); malla(esfera(.075), oro(), T(.20 * s, -.61, .88))
    moneda(T(0, -.700, .52) @ R('X', 82), .34, .12); moneda(T(.78, -.62, .30) @ R('Z', 25) @ R('X', 62) @ R('Z', 20), .36, .13); moneda(T(-.74, -.66, .09) @ R('Z', 30), .36, .13); moneda(T(-.64, -.60, .22) @ R('Z', 60) @ R('Y', 9), .36, .13); moneda(T(.36, -.98, .08), .33, .12); return dict(az=-10, el=15)
def canasto(h=.92, r0=.66, r1=.98, filas=9, est=30):
    mi = im('mimbre', '#D9913F', 0, .5, .35, None, .10, .8); mo = im('mimbre oscuro', '#A9662A', 0, .5, .3, None, .10, .8); rf = lambda t: F2.mezcla(r0, r1, t ** .75); N = est * 8
    malla(bm_torno([(0, .02), (r0 * .96, .02), (r0 * .98, .06), (r1 * .92, h * .96), (r1 * .86, h * .96)], 48), im('fondo canasto', '#5A3213', 0, .8, 0), None, ang=180)
    for f in range(filas):
        t = (f + .5) / filas; tubo([((rf(t) + .035 * math.cos(est * a / 2 + math.pi * f)) * math.cos(a), (rf(t) + .035 * math.cos(est * a / 2 + math.pi * f)) * math.sin(a), h * t) for a in (2 * math.pi * i / N for i in range(N))], h / filas * .54, mi if f % 3 else mo, None, 8, True)
    for i in range(est): a = 2 * math.pi * i / est; tubo([(rf(t) * math.cos(a), rf(t) * math.sin(a), h * t) for t in (0, .25, .5, .75, 1)], .034, mo, None, 8)
    for d in (0, math.pi): tubo([((r1 + .02 + .045 * math.cos(a * 16 + d)) * math.cos(a), (r1 + .02 + .045 * math.cos(a * 16 + d)) * math.sin(a), h + .05 + .045 * math.sin(a * 16 + d)) for a in (2 * math.pi * i / 320 for i in range(320))], .055, mi if d else mo, None, 8, True)
    for s in (-1, 1):
        for d in (0, math.pi): tubo([(s * (r1 + .06 + .16 * math.sin(u * math.pi) + .03 * math.cos(u * 26 + d)), F2.mezcla(-.30, .30, u) + .0, h + .02 + .30 * math.sin(u * math.pi) + .03 * math.sin(u * 26 + d)) for u in (i / 60 for i in range(61))], .042, mi if d else mo, None, 8)
def Monedas_2():
    canasto(); malla(bm_torno([(.92, .86), (.62, 1.10), (0, 1.26)], 32), orov(), None, ang=180); monton(26, .80, .40, 5, .30, .98); moneda(T(.10, -.50, 1.20) @ R('X', 52) @ R('Z', 10), .34, .09); moneda(T(-.86, -.86, .07), .32, .12); moneda(T(.94, -.80, .20) @ R('X', 58) @ R('Y', 12), .33, .12); return dict(az=-8, el=22)
def Monedas_3():
    ma = im('tabla', '#B5652D', 0, .42, .5, None, .10, .8, 'Madera_C.png', 1.0); W, D, H = 1.9, 1.15, .78
    def tabla(x, y, z, M): 
        bm = bm_caja(x, y, z); luv = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            for l in f.loops: c = l.vert.co; l[luv].uv = (c.x * .8 + M.translation.z * .7, (c.z if abs(f.normal.y) > .5 else c.y) * .8 + M.translation.z)
        malla(bm, ma, M, .025, 3)
    for k in range(3):
        z = H / 3 * (k + .5)
        for s in (-1, 1): tabla(W, .10, H / 3 - .012, T(0, s * (D / 2 - .05), z))
        for s in (-1, 1): tabla(.10, D - .02, H / 3 - .012, T(s * (W / 2 - .05), 0, z))
    caja(W - .1, D - .1, .08, .01, im('fondo canasto', '#5A3213'), T(0, 0, .06))
    for x in (-.62, .62): caja(.17, D + .07, .06, .02, oro(), T(x, 0, .02)); caja(.17, .05, H, .02, oro(), T(x, -D / 2 - .012, H / 2)); [malla(esfera(.038), oro(), T(x, -D / 2 - .045, zz)) for zz in (.12, .40, .66)]
    for x in (-1, 1):
        for y in (-1, 1): caja(.13, .13, H + .02, .03, oro(), T(x * (W / 2 - .03), y * (D / 2 - .03), H / 2))
    caja(W + .05, .075, .10, .025, oro(), T(0, -D / 2 - .010, H - .03)); Mb = T(0, D / 2 - .02, H + .02) @ R('X', -74) @ T(0, -D / 2, 0)      # tapa abovedada abierta
    n = 9
    for i in range(n):
        a = math.pi * (i + .5) / n; tabla(W, D / 2 * math.pi / n * 1.10, .085, Mb @ T(0, -D / 2 * math.cos(a), D * .40 * math.sin(a)) @ R('X', math.degrees(math.atan2(math.cos(a) * .40, math.sin(a) * .5))))
    for x in (-.62, .62): tubo([(x, -D / 2 * 1.02 * math.cos(math.pi * i / 20), D * .425 * math.sin(math.pi * i / 20)) for i in range(21)], .075, oro(), Mb, 10)
    for s in (-1, 1): placa([(D / 2 * .95 * math.cos(math.pi * i / 20), D * .40 * math.sin(math.pi * i / 20)) for i in range(21)], .07, .02, ma, Mb @ T(s * (W / 2 - .04) + .035, 0, 0) @ R('Z', -90) @ R('X', 90) @ T(0, 0, 0) if False else Mb @ T(s * (W / 2 - .05) - .035, 0, 0) @ R('Y', 90) @ R('Z', 90))
    caja(W + .05, .09, .09, .025, oro(), Mb @ T(0, -D / 2 + .02, .02)); placa(redondea([(-.17, -.20), (.17, -.20), (.17, .20), (-.17, .20)], .07), .09, .03, orov(), T(0, -D / 2 - .035, H - .12) @ Vf); malla(bm_cilindro(.05, .05, .03, 20), im('hueco', '#20100A', 0, .8, 0), T(0, -D / 2 - .13, H - .09) @ Vf)
    b = bm_caja(W - .22, D - .22, .5); malla(b, orov(), T(0, 0, H - .22)); rnd = random.Random(3)
    for i in range(34): x, y = rnd.uniform(-.76, .76), rnd.uniform(-.40, .40); moneda(T(x, y, H + .06 + .34 * (1 - (x / .95) ** 2) * (1 - (y / .75) ** 2) + .02 * (i % 3)) @ R('Z', rnd.uniform(0, 360)) @ R('Y', rnd.uniform(-34, 34)) @ R('X', rnd.uniform(-10, 42)), .27, .07)
    for x, y, g, s in ((-.98, -.95, 0, 0), (.95, -.98, 62, 14), (.50, -1.02, 0, 0)): moneda(T(x, y, .07 + (.20 if g else 0)) @ R('Z', s) @ R('X', g), .30, .10)
    return dict(az=-16, el=19)
def Giros():
    m = im('amarillo', '#FFC22E', .0, .25, .9, '#FF9A10', .16); puf(flecha(.80, .225, 112, -178, .47, .66), .50, m, Vf); return dict(az=-14, el=10)
def Deshacer():
    m = im('cielo', CIELO, .0, .25, .9, '#1B74E0', .20); h, hh = .215, .50; n = 30; cx, cy, r = .28, -.10, .62        # flecha que vuelve: recta arriba y media vuelta a la derecha
    ext = [(cx + (r + h) * math.sin(math.pi * i / n), cy + (r + h) * math.cos(math.pi * i / n)) for i in range(n + 1)]; inn = [(cx + (r - h) * math.sin(math.pi * i / n), cy + (r - h) * math.cos(math.pi * i / n)) for i in range(n + 1)]; y = cy + r; xb = -.42
    fin_ = [(cx - .42, cy - r - h), (cx - .42, cy - r + h)]; pts = [(xb, y + h)] + ext + fin_ + inn[::-1] + [(xb, y - h), (xb, y - hh), (xb - .72, y), (xb, y + hh)]
    rr = [0.02] + [0] * len(ext) + [.16, .16] + [0] * len(inn) + [.02, .10, .10, .10]; puf(redondea(pts, rr)[::-1], .50, m, Vf); return dict(az=-14, el=10)
def MasGiros():
    m = im('menta', MENTA, .0, .25, .9, '#0FA860', .20)
    for k in (0, 180): puf(flecha(.92, .165, 160 + k, 36 + k, .36, .50), .42, m, Vf, .018, 40)
    placa(circulo(.60), .10, .04, marino(), Vf @ T(0, 0, .06)); texto('+1', .66, .26, .06, im('blanco', '#FFFFFF', 0, .25, .8, '#FFF3DA', .25), Vf @ T(-.01, .0, .17), .88); return dict(az=-12, el=9)
def Pista():
    v = bpy.data.materials.new('vidrio'); v.use_nodes = True; nt = v.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (1, .60, .12, 1); p.inputs['Roughness'].default_value = .12; p.inputs['Coat Weight'].default_value = 1; p.inputs['Emission Color'].default_value = (1, .50, .05, 1)
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .85; mr.inputs[3].default_value = 1.35; mr.inputs[4].default_value = .35; nt.links.new(lw.outputs['Facing'], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs['Emission Strength'])
    per = suave([(.30, 0, .0), (.33, 0, .16), (.48, 0, .40), (.67, 0, .72), (.72, 0, 1.02), (.60, 0, 1.36), (.33, 0, 1.60), (.0, 0, 1.68)], 6); malla(bm_torno([(max(0, q.x) if i < len(per) - 1 else 0, q.z) for i, q in enumerate(per)], 64), v, None, ang=180)
    f = im('filamento', '#FFFFFF', 0, .5, 0, '#FFF6D0', 6, 0); tubo(suave([(-.22, -.50, .52), (-.24, -.62, .90), (-.12, -.665, 1.08), (0, -.67, .88), (.12, -.665, 1.08), (.24, -.62, .90), (.22, -.50, .52)], 8), .034, f, None, 10)
    malla(bm_torno([(.0, -.50), (.12, -.50), (.16, -.44), (.17, -.38)], 32), im('hueco', '#20100A', 0, .8, 0)); malla(bm_torno([(.34, .06), (.36, .02), (.36, -.02)] + sum([[(.315, -.04 - .085 * i), (.345, -.065 - .085 * i), (.315, -.09 - .085 * i)] for i in range(4)], []) + [(.24, -.40), (.15, -.42)], 48), orov(), None, ang=180)
    for a in (-74, -37, 0, 37, 74): tubo([(math.sin(math.radians(a)) * q, 0, 1.0 + math.cos(math.radians(a)) * q) for q in (.98, 1.22)], .062, im('rayo', '#FFC93A', 0, .3, .8, '#FFB020', 1.0), None, 14); [malla(esfera(.062, 20), im('rayo'), T(math.sin(math.radians(a)) * q, 0, 1.0 + math.cos(math.radians(a)) * q)) for q in (.98, 1.22)]
    return dict(az=-10, el=6, halo=('#FFB535', 46, .55))
def Insignia():
    cinta, am = im('cinta', TURQ, 0, .45, .4), im('cinta oro', '#FFC93A', 0, .4, .4)
    for s in (-1, 1):
        Mc = Vf @ T(s * .30, .84, .02 if s > 0 else -.04) @ R('Z', s * -24); q = redondea([(-.24, -.55), (.24, -.55), (.24, .62), (-.24, .62)], .03); placa(q, .07, .02, cinta, Mc); placa([(-.07, -.55), (.07, -.55), (.07, .62), (-.07, .62)], .085, .02, am, Mc)
        Mc = Vf @ T(s * .34, -.80, -.10) @ R('Z', s * 20); q = [(-.21, .55), (-.21, -.50), (0, -.32), (.21, -.50), (.21, .55)]; placa(redondea(q, .02)[::-1], .06, .02, im('cinta oscura', '#15807E', 0, .45, .4), Mc)
    caja(.95, .14, .16, .05, oro(), T(0, -.02, 1.40)); malla(bm_tubo([(.13 * math.cos(a), 0, .13 * math.sin(a)) for a in (2 * math.pi * i / 24 for i in range(24))], .04, 12, True), oro(), T(0, -.10, .70))
    pet = [((.74 + .055 * math.cos(a * 16)) * math.cos(a), (.74 + .055 * math.cos(a * 16)) * math.sin(a)) for a in (2 * math.pi * i / 192 for i in range(192))]; M = Vf @ T(0, -.10, .10); placa(pet, .22, .06, oro(), M); placa(circulo(.60), .06, .025, orov(), M @ T(0, 0, .195)); placa(circulo(.56), .06, .02, marino(), M @ T(0, 0, .205))
    hoja(M @ T(.0, .12, .30) @ R('Z', 58), .52, .27, 8, .2, 1); hoja(M @ T(.02, .12, .30) @ R('Z', -50), .52, .27, 8, .2, 3); cereza(M @ T(-.17, -.08, .36) @ R('X', 38) @ R('Y', -16), .235); cereza(M @ T(.18, -.17, .38) @ R('X', 38) @ R('Y', 16), .235); return dict(az=-11, el=6)
def Video():
    neg, bl = im('pizarra', '#27407F', 0, .35, .6, '#2A4CA8', .14), im('blanco', '#FFFFFF', 0, .25, .8, '#FFF3DA', .25); g = .30
    placa(redondea([(-1.0, -.80), (1.0, -.80), (1.0, .42), (-1.0, .42)], .14), g, .06, neg, Vf); placa(redondea([(-.90, -.70), (.90, -.70), (.90, .32), (-.90, .32)], .09), .05, .02, im('pizarra clara', '#345AB0', 0, .35, .6, '#3B63C8', .18), Vf @ T(0, 0, g - .02))
    def barra(M, incl):
        placa(redondea([(-1.0, -.14), (1.0, -.14), (1.0, .14), (-1.0, .14)], .05), g, .05, neg, M)
        for i in range(4): x = -.80 + .50 * i; placa(redondea([(x, -.135), (x + .25, -.135), (x + .25 + incl, .135), (x + incl, .135)], .015), g + .03, .03, bl, M @ T(0, 0, -.012))
    barra(Vf @ T(0, .56, 0), -.14); barra(Vf @ T(-.96, .74, 0) @ R('Z', 17) @ T(.96, .14, 0), .14); malla(bm_torno([(0, -.02), (.10, -.02), (.10, g + .03), (.06, g + .06), (0, g + .06)], 32), oro(), Vf @ T(-.88, .70, 0))
    puf(redondea([(-.30, -.44), (.44, -.02), (-.30, .40)], .10), .34, im('amarillo', '#FFC22E', .0, .25, .9, '#FF9A10', .16), Vf @ T(-.02, -.17, g - .05), .016, 34); return dict(az=-15, el=9)
def Ajustes():
    pts = []; n = 8
    for i in range(n):
        a = 2 * math.pi * i / n; P = lambda r, d: (r * math.cos(a + d), r * math.sin(a + d)); pts += [P(.74, -.245), P(1.04, -.165), P(1.04, .165), P(.74, .245)]
    m = im('oro crema', '#FFD680', .55, .26, .7, '#E89A20', .14); puf([redondea(pts, .05), circulo(.34, 48)[::-1]], .48, m, Vf, .018, 24); malla(bm_tubo([(x, y, .41) for x, y in circulo(.54, 64)], .045, 10, True), orov(), Vf @ T(0, 0, .035)); return dict(az=-16, el=12)
def Mano():
    """guante de conductor que senala hacia arriba; la punta del dedo es lo mas alto del icono"""
    partes = [capsula((-.26, -.02, .25), (-.26, .0, 1.46), .205, .185), capsula((.10, -.06, .30), (.10, -.10, .78), .20, .20), capsula((.46, -.04, .28), (.46, -.08, .68), .19, .19), capsula((.78, .0, .20), (.78, -.03, .52), .17, .17), capsula((-.42, -.05, -.16), (-.86, -.10, .34), .20, .17), esfera(.56, 48, (1.12, .60, 1.0))]
    partes[5].transform(T(.24, .04, .02)); e = esfera(.5, 48, (1.05, .60, .9)); e.transform(T(.26, .03, -.34)); partes.append(e); bm = bmesh.new()
    for q in partes:
        me = bpy.data.meshes.new('t'); q.to_mesh(me); q.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    o = malla(bm, im('guante', '#FFFDF6', 0, .42, .35, '#FFE9C8', .20, .75), None, ang=180); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .018; r.use_smooth_shade = True; s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 9
    malla(bm_torno([(.40, 0), (.50, .02), (.53, .10), (.53, .26), (.50, .34), (.40, .36)], 64), im('puno', TURQ, 0, .35, .7), T(.27, .03, -.98) @ S(1.02, .70, 1), ang=60); tubo([(.27 + .56 * math.cos(a), .03 + .385 * math.sin(a), -.80) for a in (2 * math.pi * i / 64 for i in range(64))], .045, im('amarillo', '#FFC22E', .0, .25, .9, '#FF9A10', .16), None, 12, True)
    return dict(az=-8, el=4, giro=14)
def _mapa_tex():
    n = 768; y, x = np.mgrid[0:n, 0:n * 1] / n; from r13_texturas import ruido, sm, mez; a = ruido(n, 2.6, 901, 1, 8); b = ruido(n, 2.2, 902, 2, 16)
    c = np.broadcast_to(hexa('#F6E4B4'), (n, n, 3)).copy(); c = mez(c, np.broadcast_to(hexa('#8CCB4E'), c.shape), sm(-.1, .1, a)); c = mez(c, np.broadcast_to(hexa('#57A83C'), c.shape), sm(.75, .95, a)); c = mez(c, np.broadcast_to(hexa('#C9B26A'), c.shape), sm(1.0, 1.15, b) * .6)
    r = y - (.30 + .16 * np.sin(x * 5 + .6) + .04 * np.sin(x * 13)); c = mez(c, np.broadcast_to(hexa('#45B4E8'), c.shape), sm(.042, .030, np.abs(r)))
    yr = .78 - .42 * x + .10 * np.sin(x * 9); d = np.abs(y - yr) / np.sqrt(1 + (-.42 + .9 * np.cos(x * 9)) ** 2); c = mez(c, np.broadcast_to(hexa('#FFFFFF'), c.shape), sm(.036, .028, d)); c = mez(c, np.broadcast_to(hexa('#F0451E'), c.shape), sm(.024, .016, d) * (np.sin(x * 80) > -.35))
    bo = np.minimum.reduce([x, 1 - x, y, 1 - y]); c = mez(c, np.broadcast_to(hexa('#FFF6DC'), c.shape), sm(.035, .028, bo)); guardar_png(TMP + '_mapa.png', c); return TMP + '_mapa.png'
def pin_rojo(M, k=1):
    ro = im('pin', '#F2302A', 0, .20, 1, '#B00808', .20); per = suave([(.0, 0, 0), (.10, 0, .16), (.26, 0, .44), (.36, 0, .74), (.33, 0, .98), (.18, 0, 1.15), (0, 0, 1.20)], 7); malla(bm_torno([(max(0, q.x) if 0 < i < len(per) - 1 else 0, q.z) for i, q in enumerate(per)], 48), ro, M @ S(k), ang=180); malla(bm_torno([(0, 0), (.17, 0), (.17, .04), (.14, .07), (0, .08)], 40), im('blanco', '#FFFFFF', 0, .25, .8, '#FFF3DA', .25), M @ S(k) @ T(0, -.315, .78) @ R('X', 84))
def Mapa():
    tx = im('mapa', '#FFFFFF', 0, .5, .35, None, .16, .6, _mapa_tex()); n = 4; W = 2.1; H = 1.5; bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); col = []
    for i in range(n + 1): x = -W / 2 + W * i / n; y = -.17 if i % 2 else .17; col.append([bm.verts.new((x, y, z)) for z in (-H / 2 + (.10 if i % 2 else 0), H / 2 + (.10 if i % 2 else 0))])
    for i in range(n):
        f = bm.faces.new((col[i][0], col[i + 1][0], col[i + 1][1], col[i][1]))
        for l, uv in zip(f.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))): l[luv].uv = uv
    o = malla(bm, tx, None, ang=1); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .05; s.offset = -1; b = o.modifiers.new('b', 'BEVEL'); b.width = .012; b.segments = 2; pin_rojo(T(.50, -.42, .08) @ R('X', 8), 1.0); malla(bm_torno([(0, 0), (.12, .0)], 24), im('hueco', '#20100A', 0, .8, 0), T(.5, -.20, .05)); return dict(az=-14, el=20)
def casita(M=Matrix(), garaje=False):
    """casita del paradero, rechoncha: teja roja, muros crema, zocalo rojo, puerta turquesa y luz"""
    p = Pieza('t'); pa, zo, tu, ma = im('muro', '#FFEBCB', 0, .6, .2, '#FFC27A', .16), im('zocalo', '#C8402C', 0, .5, .3), im('puerta', TURQ, 0, .35, .6), im('viga', '#7A4522', 0, .5, .3, None, .08, .8)
    caja(1.7, 1.15, 1.05, .05, pa, M @ T(0, 0, .56)); caja(1.78, 1.23, .22, .04, zo, M @ T(0, 0, .13)); caja(2.15, 1.65, .09, .035, im('piso', '#C9B8A8', 0, .6, .2), M @ T(0, -.08, -.01))
    for s in (-1, 1): placa([(-.60, 0), (.60, 0), (0, .52)], .05, .02, pa, M @ T(s * .85 - (.05 if s > 0 else 0), 0, 1.05) @ R('Z', 90) @ R('X', 90))
    F2.DET = 2
    for s in (-1, 1): F2.tejado(p, (-1.08 * s, -.82 * s, .93), (1.08 * s, -.82 * s, .93), (-1.08 * s, 0, 1.64), (1.08 * s, 0, 1.64), .175, .25, 3 + s, t0=.80)
    F2.cumbrera(p, (-1.10, 0, 1.68), (1.10, 0, 1.68), .105, .24); F2.DET = 1; q = p.objeto(50); q.matrix_world = M
    q.data.materials.clear(); q.data.materials.append(im('teja', '#FF7A5C', 0, .45, .35, None, .12, .85, 'Teja_C.png', .5)); lu = luz()
    caja(.24, .24, .62, .03, pa, M @ T(.55, .22, 1.62)); caja(.32, .32, .09, .025, zo, M @ T(.55, .22, 1.94)); arco = lambda w, h: F2.arco_pts(w, h, 20)
    placa(arco(.50, .80), .05, .015, ma, M @ T(0, -.575, .05) @ Vf); placa(arco(.40, .74), .06, .02, tu, M @ T(0, -.590, .05) @ Vf); placa(F2.arco_pts(.24, .26, 16), .03, .008, lu, M @ T(0, -.640, .42) @ Vf); malla(esfera(.032), oro(), M @ T(.13, -.66, .36))
    for s in (-1, 1):
        Mv = M @ T(s * .55, -.575, .42) @ Vf; placa(arco(.38, .46), .05, .015, ma, Mv @ T(0, -.02, 0)); placa(arco(.30, .40), .04, .01, lu, Mv @ T(0, .01, .02)); caja(.03, .38, .03, .005, ma, Mv @ T(0, .2, .065)); caja(.30, .03, .03, .005, ma, Mv @ T(0, .17, .065)); caja(.44, .05, .10, .02, zo, Mv @ T(0, -.03, .06))
    return dict(az=-24, el=12)
def flores(M, r, sem, n=14):
    rnd = random.Random(sem); follaje(M, r * .8, sem); fl = im('flor', '#FF4FB0', 0, .45, .3, '#E0208A', .25)
    for i in range(n): d = Vector((rnd.gauss(0, 1), rnd.gauss(-.7, .7), rnd.gauss(.5, .8))).normalized() * r * .84; malla(esfera(r * .23, 14, (1, 1, .8)), fl, M @ T(*d))
def Inicio():
    f = casita(); follaje(T(-1.02, -.62, .16), .30, 3); flores(T(1.00, -.66, .16), .30, 5); follaje(T(.72, -.86, .08), .19, 7); return f
def Radio():
    tu, cr, os_ = im('turquesa', '#23A89F', 0, .28, .8, '#0E7A78', .14), im('crema', '#FFE8BE', 0, .4, .5, '#FFC27A', .12), im('rejilla', '#3A2416', 0, .6, .2); W, D, H = 2.1, .78, 1.30
    placa(redondea([(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)], .26, 12), D, .10, tu, Vf @ T(0, 0, -D / 2)); M = Vf @ T(0, 0, D / 2); placa(redondea([(-W / 2 + .11, -H / 2 + .11), (W / 2 - .11, -H / 2 + .11), (W / 2 - .11, H / 2 - .11), (-W / 2 + .11, H / 2 - .11)], .17, 12), .07, .03, cr, M @ T(0, 0, -.03)); cx, r = -.44, .42
    placa(circulo(r + .06), .06, .025, oro(), M @ T(cx, 0, .02)); placa(circulo(r), .04, .01, os_, M @ T(cx, 0, .045))
    for i in range(6): y = -.30 + .12 * i; a = math.sqrt(r * r - y * y) - .02; tubo([(cx - a, y, .085), (cx + a, y, .085)], .030, cr, M, 12)
    placa(redondea([(.12, .08), (.84, .08), (.84, .42), (.12, .42)], .07), .06, .025, oro(), M @ T(0, 0, .02)); placa(redondea([(.16, .12), (.80, .12), (.80, .38), (.16, .38)], .05), .05, .015, im('dial', '#FFC65A', 0, .3, .9, '#FFA020', 1.5, 0), M @ T(0, 0, .04))
    for i in range(7): caja(.020, .12 if i % 3 else .18, .02, .004, os_, M @ T(.22 + .087 * i, .25, .092))
    caja(.030, .25, .03, .008, im('aguja', '#E5262B', 0, .3, .5, None, .4), M @ T(.56, .25, .10))
    for x in (.28, .70): malla(bm_torno([(.175, 0), (.175, .10), (.15, .15), (.13, .15), (.12, .13), (0, .13)], 40), oro(), M @ T(x, -.24, .02), ang=50); caja(.035, .14, .03, .01, os_, M @ T(x, -.18, .165) if x < .5 else M @ T(x, -.24, .152) @ R('Z', -48) @ T(0, .06, .013))
    tubo(suave([(-.66, 0, H / 2 - .03), (-.62, 0, H / 2 + .22), (-.40, 0, H / 2 + .30), (.40, 0, H / 2 + .30), (.62, 0, H / 2 + .22), (.66, 0, H / 2 - .03)], 8), .062, orov(), None, 14); tubo([(.80, .12, H / 2 - .05), (1.30, .16, H / 2 + .78)], .026, plata(), None, 10); malla(esfera(.065), im('pin', '#F2302A', 0, .20, 1, '#B00808', .20), T(1.31, .16, H / 2 + .80))
    for x in (-.7, .7): caja(.26, .5, .10, .03, os_, T(x, 0, -H / 2 - .03))
    return dict(az=-17, el=11)
def Tienda():
    ro, bl, ma, mo = im('toldo rojo', '#EE3A33', 0, .4, .5, '#C01010', .12), im('toldo crema', '#FFF3DC', 0, .45, .4, '#FFDDA8', .16), im('viga', '#7A4522', 0, .5, .3, None, .08, .8), im('tabla clara', '#C9803E', 0, .45, .4, None, .10, .8, 'Madera_C.png', .8); n = 7; W = 2.2; x0 = -W / 2; dx = W / n
    caja(1.94, .08, 1.5, .02, im('muro', '#FFEBCB', 0, .6, .2, '#FFC27A', .30), T(0, .52, .80)); caja(2.05, 1.2, .10, .03, im('piso', '#C9B8A8', 0, .6, .2), T(0, -.05, .02))
    for s in (-1, 1): caja(.12, .12, 1.6, .03, ma, T(s * .95, -.50, .82)); caja(.08, 1.0, 1.5, .02, mo, T(s * .97, .05, .80))
    mt = im('mostrador', '#1FA79D', 0, .4, .5, '#0E8A86', .30)
    for i in range(6): caja(.325, .10, .62, .025, mt, T(-.838 + .335 * i, -.50, .37))
    caja(2.06, .52, .09, .03, ma, T(0, -.40, .71)); caja(1.8, .24, .06, .015, ma, T(0, .34, 1.12)); lu = luz()
    for i in range(n):                                       # toldo: gajos curvos con faldon festoneado
        a, b = x0 + dx * i, x0 + dx * (i + 1); P = [(.44, 2.02), (.10, 1.97), (-.34, 1.84), (-.68, 1.62), (-.86, 1.42)]; bm = bmesh.new(); m = 8; V = []
        for (y, z) in suave([(0, y, z) for y, z in P], 4) and [(q.y, q.z) for q in suave([(0, y, z) for y, z in P], 4)]: V.append([bm.verts.new((F2.mezcla(a, b, j / m), y - .035 * math.sin(math.pi * j / m), z + .055 * math.sin(math.pi * j / m))) for j in range(m + 1)])
        for k in range(1, 7): t = k / 6; V.append([bm.verts.new((F2.mezcla(a, b, j / m), -.865 - .02 * t - .035 * math.sin(math.pi * j / m), 1.40 - t * (.10 + .15 * math.sqrt(max(0, 1 - (2 * j / m - 1) ** 2))))) for j in range(m + 1)])
        for p, q in zip(V, V[1:]):
            for j in range(m): bm.faces.new((p[j], p[j + 1], q[j + 1], q[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = malla(bm, bl if i % 2 else ro, None, ang=180); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .05; s.offset = 0; b_ = o.modifiers.new('b', 'BEVEL'); b_.width = .012; b_.segments = 2
    tubo([(-W / 2 - .03, .40, 2.04), (W / 2 + .03, .40, 2.04)], .055, oro(), None, 14); import r13_bus as Bu
    # mercancia: canasto de cerezas, costal, frascos y farolito
    malla(bm_torno([(.17, .0), (.21, .12), (.24, .20), (.21, .20)], 32), im('mimbre', '#D9913F', 0, .5, .35, None, .10, .8), T(-.58, -.46, .755)); rnd = random.Random(1)
    for i in range(24): t = (i + .5) / 24; q = .20 * math.sqrt(t); a = i * 2.4; malla(esfera(.062, 20), im('cereza', '#E3141C', 0, .16, 1, '#B00008', .22, .55, sub=.12), T(-.58 + q * math.cos(a), -.46 + q * math.sin(a), .755 + .30 - .10 * t))
    for x, c in ((.02, '#FFB420'), (.26, '#7BC94A'), (.50, '#E8632A')): malla(bm_torno([(0, 0), (.095, 0), (.10, .03), (.10, .22), (.07, .27), (.07, .30), (0, .30)], 28), im('frasco' + c, c, 0, .15, 1), T(x, -.46, .755)); malla(bm_torno([(0, .0), (.08, .0), (.08, .05), (0, .06)], 24), oro(), T(x, -.46, 1.045))
    for x, c in ((-.6, '#E8632A'), (-.36, '#FFB420'), (-.12, '#23A89F'), (.14, '#FFB420'), (.40, '#7BC94A'), (.64, '#E8632A')): caja(.17, .16, .22, .02, im('frasco' + c, c, 0, .15, 1), T(x, .34, 1.26))
    L = bpy.data.lights.new('l', 'POINT'); L.energy = 26; L.color = (1, .68, .32); L.shadow_soft_size = .2; o = une(bpy.data.objects.new('l', L)); o.location = (0, -.15, 1.50); return dict(az=-20, el=9)
def _postal_tex():
    n = 900; w, h = n, int(n * .70); y, x = np.mgrid[0:h, 0:w]; x = x / w; y = y / h; from r13_texturas import sm, mez
    C_ = lambda s: np.broadcast_to(hexa(s), (h, w, 3)); c = mez(C_('#1B3F9C').copy(), C_('#6A5BD0'), sm(.10, .45, y)); c = mez(c, C_('#FF9A5A'), sm(.36, .62, y)); d = np.hypot((x - .30) * w / h, y - .27); c = mez(c, C_('#FFE9A8'), sm(.30, .10, d) * .35); c = mez(c, C_('#FFF4CF'), sm(.112, .104, d)); rng = np.random.default_rng(5)
    for _ in range(26): a, b = rng.random(2); c = mez(c, C_('#FFFFFF'), sm(.008, .003, np.hypot((x - a) * w / h, y - b * .4)))
    for k, (col, b, am, f, ph) in enumerate((('#4A4FB0', .56, .10, 5, 1), ('#24467F', .68, .09, 7, 2.4), ('#15605A', .80, .07, 6, .4), ('#0F4A3A', .92, .04, 9, 4))): c = mez(c, C_(col), sm(-.004, .004, y - (b - am * np.sin(x * f + ph) - .03 * np.sin(x * f * 2.7 + ph * 2))))
    yr = .93 - .0 * x; t = np.clip((y - .70) / .30, 0, 1); cx = .60 + .10 * np.sin(t * 5); c = mez(c, C_('#2A2C44'), sm(.004, -.004, np.abs(x - cx) - .015 - .085 * t) * (y > .70)); c = mez(c, C_('#FFD66A'), sm(.003, -.003, np.abs(x - cx) - .003 - .008 * t) * (y > .72) * (np.sin(t ** .6 * 46) > 0))
    for px, py, s in ((.80, .56, .62), (.68, .60, .42)):
        c = mez(c, C_('#0C2B3A'), sm(.003, -.003, np.abs(x - px - .012 * (y - py)) - .007 * s) * (y > py) * (y < .9))
        for a in range(0, 360, 36):
            a = math.radians(a + 8); ux, uy = math.cos(a), math.sin(a) * .7; X = (x - px) * w / h; Y = y - py; q = X * ux + Y * uy; q = q / (ux * ux + uy * uy); r_ = np.hypot(X - q * ux, Y - q * uy - .35 * np.clip(q, 0, 1) ** 2 * 4 * .12 / .12 * .0); L = .17 * s; c = mez(c, C_('#0C2B3A'), sm(.002, -.002, np.hypot(X - np.clip(q, 0, L) * ux, Y - np.clip(q, 0, L) * uy - 2.2 * np.clip(q, 0, L) ** 2) - .012 * s * (1 - np.clip(q, 0, L) / L * .7)))
    bo = np.minimum.reduce([x * w / h, (1 - x) * w / h, y, 1 - y]); c = mez(c, C_('#FFF6E2'), sm(.060, .054, bo)); guardar_png(TMP + '_postal.png', c); return TMP + '_postal.png'
def carton(tx, w, h, M, g=.05, r=.05):
    pts = redondea([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r); placa(pts, g, .015, im('papel', '#FFF6E2', 0, .5, .3, '#FFE2B0', .16), M); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((x, y, g + .002)) for x, y in pts])
    for l in f.loops: l[luv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
    malla(bm, tx, M)
def Postal():
    tx = im('postal', '#FFFFFF', 0, .4, .6, None, .30, .3, _postal_tex()); W, H = 2.1, 1.47; M = Vf @ R('Z', 8); pap = im('papel', '#FFF6E2', 0, .5, .3, '#FFE2B0', .16)
    placa(redondea([(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)], .05), .05, .015, im('sobre', '#E9B36A', 0, .5, .3), Vf @ R('Z', -7) @ T(.06, .10, -.10)); carton(tx, W, H, M)
    k = 9; w, h = .60, .72; pts = []                                # estampilla dentada
    def lado(a, b, n):
        a, b = Vector(a), Vector(b); d = (b - a); t = d.normalized(); nn = Vector((t.y, -t.x)); p = d.length / n
        for i in range(n):
            for j in range(6): u = (i + j / 6) * p; q = (j / 6 - .5) * 2; pts.append(tuple(a + t * u - nn * (p * .30 * math.sqrt(max(0, 1 - min(1, (q / .66) ** 2))))))
    lado((-w / 2, -h / 2), (w / 2, -h / 2), 6); lado((w / 2, -h / 2), (w / 2, h / 2), 7); lado((w / 2, h / 2), (-w / 2, h / 2), 6); lado((-w / 2, h / 2), (-w / 2, -h / 2), 7)
    Me = M @ T(W / 2 - .30, H / 2 - .26, .06) @ R('Z', -8); placa(pts, .05, .012, im('blanco', '#FFFFFF', 0, .25, .8, '#FFF3DA', .25), Me); placa([(-.21, -.27), (.21, -.27), (.21, .27), (-.21, .27)], .02, .005, im('sello', '#E5262B', 0, .4, .4, '#B00808', .2), Me @ T(0, 0, .045)); hoja(Me @ T(0, .02, .085) @ R('Z', 50), .24, .13, 4, .1, 1); hoja(Me @ T(0, .02, .085) @ R('Z', -50), .24, .13, 4, .1, 1); malla(esfera(.085, 28), im('amarillo', '#FFC22E', .0, .25, .9, '#FF9A10', .16), Me @ T(-.07, -.08, .10)); malla(esfera(.085, 28), im('amarillo'), Me @ T(.08, -.10, .10))
    return dict(az=-12, el=9)
def Candado():
    tubo(suave([(-.44, 0, .20), (-.44, 0, .74), (-.36, 0, 1.02), (-.14, 0, 1.20), (.14, 0, 1.20), (.36, 0, 1.02), (.44, 0, .74), (.44, 0, .20)], 8), .135, plata(), None, 28); q = redondea([(-.78, -.86), (.78, -.86), (.78, .34), (-.78, .34)], .26, 12); placa(q, .62, .16, oro(), Vf @ T(0, 0, -.31), 9)
    q2 = redondea([(-.60, -.68), (.60, -.68), (.60, .16), (-.60, .16)], .18, 12); placa([q2, redondea([(-.52, -.60), (.52, -.60), (.52, .08), (-.52, .08)], .12, 12)], .06, .025, orov(), Vf @ T(0, 0, .285)); hu = im('hueco', '#20100A', 0, .8, 0); placa(circulo(.22, 48, 0, -.18), .05, .02, orov(), Vf @ T(0, 0, .295)); placa(circulo(.125, 40, 0, -.14), .03, .005, hu, Vf @ T(0, 0, .325)); placa(redondea([(-.055, -.18), (.055, -.18), (.095, -.42), (-.095, -.42)][::-1], .02), .03, .005, hu, Vf @ T(0, 0, .325)); return dict(az=-17, el=10)
def trae(blend, M=Matrix(), sin=('Contacto',)):
    with bpy.data.libraries.load(f'{BLEND}/{blend}.blend') as (a, b): b.objects = a.objects
    for o in b.objects:
        if o and o.type == 'MESH' and not any(s in o.name for s in sin): une(o); bpy.context.view_layer.update(); o.matrix_world = M @ o.matrix_world
def bus_blend(): return 'R13_BusAlta' if os.path.exists(BLEND + '/R13_BusAlta.blend') else 'R13_Bus'
def Bus_Ruta13(): trae(bus_blend(), R('Z', 180)); return dict(az=-38, el=13, halo=('#FFC860', 20, .30), llenado=.92)
FLOTA = ('Brisa', 'Chiva', 'Orbita', 'Mirador', 'Lucero', 'Niebla', 'Carnaval', 'Espanto')
def _flota(n):
    def f():
        s = bpy.context.scene; trae('R13_BusFino', R('Z', 180)); ref = [o for o in s.objects if o.type == 'MESH']; trae(f'R13_Bus_{n}_Fino', R('Z', 180)); return dict(az=-38, el=13, halo=('#5CFFB4' if n == 'Espanto' else '#FFC860', 20, .30), llenado=.92, ref=ref)      # mismo encuadre y tamano que Bus_Ruta13
    f.__name__ = 'Bus_' + n; return f
def Garaje():
    pa, zo, ma = im('muro', '#FFEBCB', 0, .6, .2, '#FFC27A', .16), im('zocalo', '#C8402C', 0, .5, .3), im('viga', '#7A4522', 0, .5, .3, None, .08, .8); W, H, D = 1.16, 1.0, .60; w, h = .80, .74; M = Vf
    placa([[(-W / 2, 0), (W / 2, 0), (W / 2, H * .86), (0, H * 1.16), (-W / 2, H * .86)], redondea([(-w / 2, -.02), (w / 2, -.02), (w / 2, h), (-w / 2, h)], [0, 0, .10, .10])], .10, .015, pa, M)
    for s in (-1, 1): caja(.05, D, H * .86, .01, pa, T(s * (W / 2 - .025), D / 2 - .02, H * .43)); caja(.20, .14, .17, .02, zo, T(s * (W / 2 - .085), -.06, .085))
    caja(W, .04, H, .01, im('interior', '#5A2E14', 0, .6, .1, '#FF9A30', .35), T(0, D, H / 2)); caja(W + .16, D + .30, .05, .015, im('piso', '#C9B8A8', 0, .6, .2), T(0, .14, -.028)); p = Pieza('t'); F2.DET = 2; z1, z0, xe = H * 1.16 + .03, H * .80, W / 2 + .13
    F2.tejado(p, (-xe, D, z0), (-xe, -.19, z0), (0, D, z1), (0, -.19, z1), .10, .15, 4, t0=.8); F2.tejado(p, (xe, -.19, z0), (xe, D, z0), (0, -.19, z1), (0, D, z1), .10, .15, 5, t0=.8); F2.cumbrera(p, (0, -.21, z1 + .02), (0, D, z1 + .02), .062, .14); F2.DET = 1; q = p.objeto(50); q.data.materials.clear(); q.data.materials.append(im('teja', '#FF7A5C', 0, .45, .35, None, .12, .85, 'Teja_C.png', .9))
    me = im('persiana', '#23A89F', .2, .35, .6, '#0E7A78', .14)
    for i in range(4): caja(w + .03, .03, .062, .012, me, T(0, -.045, h - .025 - .060 * i))
    caja(w + .03, .05, .035, .012, oro(), T(0, -.050, h - .235)); placa(circulo(.085), .03, .01, oro(), M @ T(0, H * .955, .10)); placa(circulo(.066), .03, .008, marino(), M @ T(0, H * .955, .112)); texto('13', .075, .02, .004, oro(), M @ T(0, H * .955, .14))
    trae(bus_blend(), T(0, .50, 0) @ R('Z', 180) @ S(1.22), ('Contacto', 'Equipaje')); L = bpy.data.lights.new('l', 'POINT'); L.energy = 9; L.color = (1, .66, .30); L.shadow_soft_size = .1; o = une(bpy.data.objects.new('l', L)); o.location = (0, .12, .68); return dict(az=-20, el=10, halo=('#FFC860', 18, .28), llenado=.93)

ICONOS = {f.__name__: f for f in (Escudo, Ramita, Moneda, Monedas, Monedas_1, Monedas_2, Monedas_3, Giros, Pista, Deshacer, MasGiros, Insignia, Video, Ajustes, Mano, Mapa, Garaje, Inicio, Radio, Tienda, Postal, Candado, Bus_Ruta13) + tuple(_flota(n) for n in FLOTA)}

# ------------------------------------------------------------------ estudio, encuadre y acabado
def estudio(az=-15, el=10, giro=0, llenado=.95, ref=None):
    """camara larga con encuadre exacto; luces pegadas a la camara para que la luz sea la misma en todos. ref: objetos que marcan el encuadre y se borran"""
    s = bpy.context.scene; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []; prop = [np.array(o.matrix_world @ v.co) for o in s.objects if o.type == 'MESH' and o not in ref for v in o.data.vertices] if ref else None
    for o in (ref or s.objects):
        if o.type in ('MESH', 'CURVE', 'FONT'):
            e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); P.append(co @ np.array(mw.to_3x3()).T + np.array(mw.translation)); e.to_mesh_clear()
    for o in ref or (): bpy.data.objects.remove(o)
    P = np.vstack(P); c = Vector((P.min(0) + P.max(0)) / 2); rad = float(np.linalg.norm(P - np.array(c), axis=1).max())
    Rg = R('Z', az) @ R('X', 90 - el) @ R('Z', giro); d = bpy.data.cameras.new('c'); cam = une(bpy.data.objects.new('c', d)); s.camera = cam; dist = rad / math.sin(math.radians(9)); cam.matrix_world = Matrix.Translation(c) @ Rg @ T(0, 0, dist); d.clip_end = dist * 4; d.clip_start = dist * .02; d.sensor_width = 36; d.lens = 18 / math.tan(math.radians(9)); bpy.context.view_layer.update()
    I = np.array(cam.matrix_world.inverted()); q = np.c_[P, np.ones(len(P))] @ I.T; u = q[:, 0] / -q[:, 2] * d.lens / 36; v = q[:, 1] / -q[:, 2] * d.lens / 36; w = max(np.ptp(u), np.ptp(v)); k = llenado / w; d.lens *= k; d.shift_x = (u.min() + u.max()) / 2 * k; d.shift_y = (v.min() + v.max()) / 2 * k
    if prop: q = np.c_[np.array(prop), np.ones(len(prop))] @ I.T; u = q[:, 0] / -q[:, 2] * d.lens / 36; d.shift_x = (u.min() + u.max()) / 2      # misma escala y mismo piso que la referencia, centrado en lo suyo
    F = Matrix.Translation(c) @ Rg
    def area(x, y, z, e, col, t):
        L = bpy.data.lights.new('a', 'AREA'); L.energy = e * rad * rad; L.color = col; L.shape = 'DISK'; L.size = t * rad; o = une(bpy.data.objects.new('a', L)); p = F @ Vector((x * rad, y * rad, z * rad)); o.matrix_world = Matrix.Translation(p) @ (p - c).to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.visible_camera = False
    area(-2.6, 3.0, 2.8, 185, (1, .86, .66), 2.2); area(2.8, .6, 2.4, 42, (.62, .78, 1), 3); area(2.8, 1.8, -2.4, 260, (.34, .58, 1), 1.8); area(-2.6, -.6, -2.6, 90, (1, .62, .32), 1.6); area(0, -3.0, 1.2, 26, (1, .70, .45), 3)
    w_ = bpy.data.worlds.new('w'); s.world = w_; w_.use_nodes = True; nt = w_.node_tree; bg = nt.nodes['Background']; g = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; nt.links.new(g.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (.30, .13, .06, 1); e[1].position = 1; e[1].color = (.85, .90, 1.0, 1)
    for p, col in ((.42, (.10, .10, .20, 1)), (.52, (.22, .28, .50, 1)), (.72, (.55, .62, .85, 1)), (.80, (1.5, 1.35, 1.1, 1)), (.88, (1.5, 1.35, 1.1, 1)), (.92, (.55, .65, .9, 1))): x = e.new(p); x.color = col

def borron(a, r):
    """desenfoque gaussiano por FFT con margen de ceros (nada se cuela por el lado contrario)"""
    m = int(min(3 * r, max(a.shape[:2]))) + 1; H0, W0 = a.shape[:2]; a = np.pad(a, ((0, m), (0, m)) + ((0, 0),) * (a.ndim - 2)); h, w = a.shape[:2]; fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None]; G = np.exp(-2 * (math.pi * r) ** 2 * (fx ** 2 + fy ** 2)); G = G[..., None] if a.ndim == 3 else G
    return np.fft.irfft2(np.fft.rfft2(a, axes=(0, 1)) * G, s=(h, w), axes=(0, 1))[:H0, :W0]
def acaba(src, dst, halo=None, n=512):
    esc = n / 512
    a = leer_png(src).astype(float); al = a[..., 3]; c = a[..., :3]; g = c.mean(-1, keepdims=True); c = np.clip(g + (c - g) * 1.12, 0, 1); c = np.clip(c + .07 * np.sin((c - .5) * 2 * math.pi) * .5, 0, 1)
    d = round(4 * esc); s1 = np.roll(np.roll(al, d, 0), d, 1); s2 = np.roll(np.roll(al, -d, 0), -d, 1); f1 = np.clip(borron(np.clip(al - s1, 0, 1), 1.2 * esc), 0, 1) * al; f2 = np.clip(borron(np.clip(al - s2, 0, 1), 1.2 * esc), 0, 1) * al          # filo claro: calido arriba-izquierda, luna abajo-derecha
    c = 1 - (1 - c) * (1 - f1[..., None] * np.array([1, .94, .78]) * .62); c = 1 - (1 - c) * (1 - f2[..., None] * np.array([.45, .70, 1]) * .42); p = c * al[..., None]
    if halo:
        col, r, f = halo; br = np.clip((c @ np.array([.4, .5, .1]) - .80) / .2, 0, 1) * np.clip((c[..., 0] - c[..., 2]) * 3, 0, 1) * al; gl = borron(br, r * esc); gl = np.clip(gl / max(gl.max(), 1e-4), 0, 1) ** .8 * f
        y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]] / a.shape[0]; gl *= np.clip(np.minimum.reduce([x, 1 - x, y, 1 - y]) / .05, 0, 1); H = hexa(col); p = p + H * gl[..., None] * (1 - al[..., None]) + gl[..., None] * H * al[..., None] * .25; al = al + gl * (1 - al); p = np.minimum(p, al[..., None])
    k = a.shape[0] // n; h = n * k; P = p[:h, :h].reshape(n, k, n, k, 3).mean((1, 3)); A = al[:h, :h].reshape(n, k, n, k).mean((1, 3)); C = np.where(A[..., None] > 1e-3, P / np.maximum(A[..., None], 1e-3), 0)
    sol = np.zeros((n, n, 3)); pes = np.zeros((n, n))                # color del borde hacia fuera: sin halo oscuro al filtrar
    for r in (2, 6, 18, 60): b = borron(P, r); w = np.clip(borron(A, r), 0, None); ok = (pes < .02) & (w > .02); sol[ok] = (b / np.maximum(w, 1e-4)[..., None])[ok]; pes[ok] = 1
    sol[pes == 0] = P.sum((0, 1)) / max(A.sum(), 1); t = np.clip(A / .04, 0, 1)[..., None]; C = C * t + np.clip(sol, 0, 1) * (1 - t); guardar_png(dst, np.dstack([C, A]))

GRANDES = {'Escudo': 1024}
def hace(n, muestras=96):
    tam = GRANDES.get(n, 512); px = tam * 2; s = limpiar(); k = ICONOS[n](); halo = k.pop('halo', None); k.setdefault('llenado', .80 if halo else .95); estudio(**k); s.render.resolution_x = s.render.resolution_y = px; s.cycles.max_bounces = 6; s.cycles.use_adaptive_sampling = True
    render(TMP + '.png', 'CYCLES', muestras, True); os.makedirs(ICO, exist_ok=True); acaba(TMP + '.png', f'{ICO}/{n}.png', halo, tam); print('R13 icono', n, flush=True)
def hoja_contacto():
    fondo = hexa('#0B1C44'); cols = 6; L = [n for n in ICONOS if os.path.exists(f'{ICO}/{n}.png')]; cw, ch = 270, 270; W = cols * cw + 40; filas = -(-len(L) // cols); H = filas * (ch + 84) + 40; im_ = np.broadcast_to(fondo, (H, W, 3)).copy()
    def pega(a, x, y): h, w = a.shape[:2]; im_[y:y + h, x:x + w] = im_[y:y + h, x:x + w] * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]
    def red(a, n): k = a.shape[0] // n; A = a[..., 3:]; P = (a[..., :3] * A).reshape(n, k, n, k, 3).mean((1, 3)); B = A.reshape(n, k, n, k, 1).mean((1, 3)); return np.dstack([P / np.maximum(B, 1e-4), B])
    for i, n in enumerate(L): a = leer_png(f'{ICO}/{n}.png'); x = 20 + (i % cols) * cw; y = 20 + (i // cols) * (ch + 84); pega(red(a, 256), x, y); pega(red(a, 64), x + 96, y + 264)
    guardar_png(RENDERS + '/muestra_iconos.png', im_); print('R13 hoja', len(L), im_.shape, flush=True)

if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for n in ICONOS:
        if (not arg and not (n[4:] in FLOTA and not os.path.exists(f'{BLEND}/R13_{n}_Fino.blend'))) or n in arg: hace(n)
    hoja_contacto()
