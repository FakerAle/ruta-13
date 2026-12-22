# -*- coding: utf-8 -*-
"""Ruta 13 · base comun de los scripts de arte (Blender 4.5).
Norte = +Y, este = +X, arriba = +Z, 1 unidad = 1 celda."""
import bpy, bmesh, math, json, os, random, struct, zlib
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))          # la carpeta del proyecto donde vive este guion
ARTE = RAIZ + '/Assets/Ruta13/Art'
TEX = ARTE + '/Texturas'
MOD = ARTE + '/Modelos'
BLEND = RAIZ + '/ArtSource/Blender'
RENDERS = RAIZ + '/ArtSource/Renders'

# ------------------------------------------------------------------ PNG
def guardar_png(ruta, a):
    """a: float 0..1 (alto, ancho, 3|4), fila 0 = arriba."""
    a8 = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    h, w, c = a8.shape
    crudo = np.zeros((h, w * c + 1), np.uint8)
    crudo[:, 1:] = a8.reshape(h, w * c)
    # filtro Sub para comprimir mejor
    crudo[:, 0] = 1
    sub = crudo[:, 1:].copy()
    sub[:, c:] = (crudo[:, 1 + c:].astype(int) - crudo[:, 1:-c].astype(int)) & 255
    crudo[:, 1:] = sub
    def trozo(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(ruta, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + trozo(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2 if c == 3 else 6, 0, 0, 0))
                + trozo(b'IDAT', zlib.compress(crudo.tobytes(), 7)) + trozo(b'IEND', b''))

def leer_png(ruta):
    im = bpy.data.images.load(ruta, check_existing=False)
    im.colorspace_settings.name = 'Non-Color'
    w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()

def hexa(s):
    s = s.lstrip('#'); return np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])

def lineal(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

# ------------------------------------------------------------------ escena
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'; s.unit_settings.scale_length = 1
    return s

# ------------------------------------------------------------------ materiales
from r13_materiales import MATERIALES, NOTA

def escribir_json():
    d = {'_nota': NOTA}
    for k, v in MATERIALES.items():
        f = dict(v)
        if f.get('dosCaras'): f['doble_cara'] = 1
        if f.get('texturaEmision'): f['emision_textura'] = 1
        d[k] = f
    with open(ARTE + '/materiales.json', 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)

def material(nombre):
    """Material de vista previa con la misma receta que leera Unity: color x textura x AO."""
    m = bpy.data.materials.get(nombre)
    if m: return m
    f = MATERIALES[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    sal = nt.nodes.new('ShaderNodeOutputMaterial'); p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(p.outputs[0], sal.inputs[0])
    col = lineal(hexa(f['color']))
    m.diffuse_color = (*col, 1)
    p.inputs['Metallic'].default_value = f.get('metal', 0)
    p.inputs['Roughness'].default_value = 1 - f.get('brillo', .2)
    p.inputs['Specular IOR Level'].default_value = .5
    def mezcla(a, b):
        n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'; n.inputs[0].default_value = 1
        nt.links.new(a, n.inputs[6]); nt.links.new(b, n.inputs[7]); return n.outputs[2]
    base = nt.nodes.new('ShaderNodeRGB'); base.outputs[0].default_value = (*col, 1); c = base.outputs[0]
    uv = None
    def imagen(archivo, crudo=False):
        nonlocal uv
        if uv is None:
            t = nt.nodes.new('ShaderNodeUVMap'); t.uv_map = 'UVMap'
            mp = nt.nodes.new('ShaderNodeMapping'); s = f.get('mosaico', [1, 1]); mp.inputs['Scale'].default_value = (s[0], s[1], 1)
            nt.links.new(t.outputs[0], mp.inputs[0]); uv = mp.outputs[0]
        im = bpy.data.images.get(archivo) or bpy.data.images.load(TEX + '/' + archivo)
        if crudo: im.colorspace_settings.name = 'Non-Color'
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.links.new(uv, n.inputs[0]); return n
    tex = None
    if f.get('textura') and os.path.exists(TEX + '/' + f['textura']):
        tex = imagen(f['textura']); c = mezcla(c, tex.outputs[0])
    va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'Col'
    g = nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 1 / 2.2   # valor tal cual (0..1)
    nt.links.new(va.outputs[0], g.inputs[0])
    c = mezcla(c, g.outputs[0])
    nt.links.new(c, p.inputs['Base Color'])
    if f.get('normal') and os.path.exists(TEX + '/' + f['normal']):
        n = imagen(f['normal'], True); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'
        nm.inputs[0].default_value = f.get('relieve', 1)
        nt.links.new(n.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], p.inputs['Normal'])
    if f.get('fuerza', 0) > 0:
        e = lineal(hexa(f['emision'])); p.inputs['Emission Strength'].default_value = f['fuerza']
        if f.get('texturaEmision'):
            t = imagen(f['texturaEmision']); r = nt.nodes.new('ShaderNodeRGB'); r.outputs[0].default_value = (*e, 1)
            nt.links.new(mezcla(r.outputs[0], t.outputs[0]), p.inputs['Emission Color'])
        else: p.inputs['Emission Color'].default_value = (*e, 1)
    if f.get('transparente'):
        a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = f.get('alfa', 1)
        if tex: nt.links.new(tex.outputs[1], a.inputs[0])
        else: a.inputs[0].default_value = 1
        if f.get('alfaVertice'):
            b = nt.nodes.new('ShaderNodeMath'); b.operation = 'MULTIPLY'
            nt.links.new(a.outputs[0], b.inputs[0]); nt.links.new(va.outputs[1], b.inputs[1]); a = b
        nt.links.new(a.outputs[0], p.inputs['Alpha'])
        m.surface_render_method = 'BLENDED'
    m.use_backface_culling = not f.get('dosCaras', False)
    return m

# ------------------------------------------------------------------ geometria
def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def R(eje, g): return Matrix.Rotation(math.radians(g), 4, eje)
def S(x, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return Matrix.Diagonal((x, y, z, 1))

def bm_caja(sx, sy, sz, bisel=0, seg=2, cortes=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=S(sx, sy, sz))
    if cortes: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cortes, use_grid_fill=True)
    if bisel:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5]
        bmesh.ops.bevel(bm, geom=ed, offset=bisel, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return bm

def bm_cilindro(r1, r2, h, n=12, bisel=0, seg=1, tapas=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=tapas, cap_tris=False, segments=n, radius1=r1, radius2=r2, depth=h)
    if bisel:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1]
        bmesh.ops.bevel(bm, geom=ed, offset=bisel, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return bm

def bm_torno(perfil, n=16, ang=2 * math.pi):
    """perfil [(r,z)...] de abajo a arriba -> superficie de revolucion (caras hacia fuera)."""
    bm = bmesh.new(); aros = []
    cerr = abs(ang - 2 * math.pi) < 1e-5
    for r, z in perfil:
        if r < 1e-6: aros.append([bm.verts.new((0, 0, z))])
        else: aros.append([bm.verts.new((r * math.cos(ang * i / n), r * math.sin(ang * i / n), z)) for i in range(n if cerr else n + 1)])
    for a, b in zip(aros, aros[1:]):
        m = n
        for i in range(m):
            j = (i + 1) % n if cerr else i + 1
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if cerr else None
    return bm

def bm_tubo(puntos, r, n=6, cerrado=False, tapas=True, escala=None):
    bm = bmesh.new(); P = [Vector(p) for p in puntos]; N = len(P); aros = []
    ref = Vector((0, 0, 1)); ua = None; gira = False
    for i, p in enumerate(P):
        if cerrado: t = (P[(i + 1) % N] - P[i - 1])
        else: t = P[min(i + 1, N - 1)] - P[max(i - 1, 0)]
        t.normalize()
        u = t.cross(ref if abs(t.dot(ref)) < .95 else Vector((1, 0, 0))).normalized()
        # si el tubo se pone vertical a medio camino, arrastra el marco anterior (si no, se retuerce)
        if not cerrado and ua is not None and (gira or abs(t.dot(ref)) >= .95): gira = True; u = (ua - t * ua.dot(t)).normalized()
        ua = u; v = u.cross(t).normalized()
        # ensanche en las esquinas para conservar el grosor
        k = 1
        if 0 < i < N - 1 or cerrado:
            a = (P[i] - P[i - 1]).normalized(); b = (P[(i + 1) % N] - P[i]).normalized()
            k = 1 / max(.5, math.cos(a.angle(b, 0) / 2))
        rr = r * (escala[i] if escala else 1)
        aros.append([bm.verts.new(p + (u * math.cos(2 * math.pi * j / n + math.pi / n) * k + v * math.sin(2 * math.pi * j / n + math.pi / n)) * rr) for j in range(n)])
    pares = list(zip(aros, aros[1:])) + ([(aros[-1], aros[0])] if cerrado else [])
    for a, b in pares:
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    if tapas and not cerrado:
        bm.faces.new(aros[0][::-1]); bm.faces.new(aros[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def bm_rect_redondo(w, h, r, seg=3):
    """poligono 2D (plano XY, mirando +Z)"""
    pts = contorno_redondo(w, h, r, seg)
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts]); return bm

def contorno_redondo(w, h, r, seg=3):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def bm_anillo(exterior, perfil):
    """barrido de un perfil [(dentro, z)...] por un contorno cerrado CCW: 'dentro' = desplazamiento hacia el interior."""
    bm = bmesh.new(); n = len(exterior); E = [Vector((x, y, 0)) for x, y in exterior]; nor = []
    for i in range(n):
        a = (E[i] - E[i - 1]).normalized(); b = (E[(i + 1) % n] - E[i]).normalized()
        na = Vector((-a.y, a.x, 0)); nb = Vector((-b.y, b.x, 0)); m = (na + nb).normalized()
        nor.append(m / max(.3, m.dot(na)))
    aros = [[bm.verts.new(E[i] + nor[i] * d + Vector((0, 0, z))) for i in range(n)] for d, z in perfil]
    for a, b in zip(aros, aros[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    return bm

def bm_roca(r, semilla, achatado=.7, sub=2):
    """penasco tallado: un poliedro de cortes planos con los cantos matados. sub 1 = piedra chica sin bisel."""
    rnd = random.Random(semilla); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.2)
    for i in range(9 if sub < 2 else 13):
        n = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.35, .8))).normalized(); d = rnd.uniform(.74, .98) if i else .80
        if i == 0: n = Vector((rnd.uniform(-.3, .3), rnd.uniform(-.45, .05), 1)).normalized()
        g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * d, plane_no=n, clear_outer=True)
        e = [x for x in g['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        if e: bmesh.ops.holes_fill(bm, edges=e)
    for k in range(4):                        # quitar las esquinas del cubo de partida
        n = Vector((math.cos(math.pi / 4 + k * math.pi / 2), math.sin(math.pi / 4 + k * math.pi / 2), 0)); g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * rnd.uniform(.9, 1.1), plane_no=n, clear_outer=True)
        e = [x for x in g['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        if e: bmesh.ops.holes_fill(bm, edges=e)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.09); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.02)
    if sub >= 2: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.075, segments=1 if sub == 2 else 2, profile=.55, affect='EDGES', clamp_overlap=True)
    e = (rnd.uniform(.9, 1.2), rnd.uniform(.8, 1.0), achatado)
    for v in bm.verts: v.co = Vector((v.co.x * e[0], v.co.y * e[1], v.co.z * e[2])) * r
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < -r * achatado * .75 and f.normal.z < -.7], context='FACES_ONLY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm

class Pieza:
    """acumula partes (con material, uv y multiplicador de AO) en un solo objeto."""
    def __init__(s, nombre, pivote=(0, 0, 0)):
        s.nombre = nombre; s.pivote = Vector(pivote); s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap')
        s.ao = s.bm.loops.layers.float.new('aoM'); s.al = s.bm.loops.layers.float.new('alfaV'); s.sf = s.bm.faces.layers.int.new('sinFilo'); s.so = s.bm.faces.layers.int.new('sinOcl'); s.mats = []
    def mat(s, n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def pon(s, bm, mat, M=None, uv=1.0, liso=True, ao=1.0, desfase=(0, 0), invertir=False, conservar=False, sin_filo=False, fantasma=False):
        """uv: numero = proyeccion por caja con esa escala; funcion(co, no)->(u,v); None = conserva la capa de origen. fantasma = adorno pegado que no oscurece lo que tapa."""
        M = M or Matrix(); s.bm.verts.ensure_lookup_table(); mapa = {}
        neg = (M.determinant() < 0) != invertir
        N3 = M.to_3x3(); N3 = N3.inverted_safe().transposed()
        luv = bm.loops.layers.uv.active if uv is None else None
        if uv is None and luv is None: uv = 1.0
        lal = bm.loops.layers.float.get('alfaV'); lao = bm.loops.layers.float.get('aoM')
        for v in bm.verts: mapa[v] = s.bm.verts.new(M @ v.co)
        bm.normal_update()
        for f in bm.faces:
            ls = list(f.loops)
            if neg: ls.reverse()
            try: g = s.bm.faces.new([mapa[l.vert] for l in ls])
            except ValueError: continue
            m = mat if isinstance(mat, str) else mat(f)
            g.material_index = s.mat(m); g.smooth = liso; g[s.sf] = int(sin_filo); g[s.so] = int(fantasma)
            n = (N3 @ f.normal).normalized() * (-1 if invertir else 1)
            for lo, ln in zip(ls, g.loops):
                co = ln.vert.co
                if luv is not None: ln[s.uv].uv = lo[luv].uv
                elif callable(uv): ln[s.uv].uv = uv(co, n)
                else:
                    ax = max(range(3), key=lambda i: abs(n[i]))
                    if ax == 2: u, w = co.x, co.y
                    elif ax == 1: u, w = co.x, co.z
                    else: u, w = co.y, co.z
                    ln[s.uv].uv = (u * uv + desfase[0], w * uv + desfase[1])
                ln[s.ao] = (ao(co) if callable(ao) else ao) * (lo[lao] if lao else 1)
                ln[s.al] = lo[lal] if lal else 1
        if not conservar: bm.free()
        return s
    def objeto(s, angulo=40, unir=1e-5, ponderar=True):
        if unir: bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=unir)
        me = bpy.data.meshes.new(s.nombre)
        if s.pivote.length: bmesh.ops.translate(s.bm, verts=s.bm.verts, vec=-s.pivote)
        s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(material(m))
        if angulo < 180:
            me.set_sharp_from_angle(angle=math.radians(angulo)); sf = np.zeros(len(me.polygons), np.int32); me.attributes['sinFilo'].data.foreach_get('value', sf)
            if sf.any() and 'sharp_edge' in me.attributes:
                q = np.zeros(len(me.edges), bool); me.attributes['sharp_edge'].data.foreach_get('value', q); le = np.empty(len(me.loops), np.int32); me.loops.foreach_get('edge_index', le)
                for p in me.polygons:
                    if sf[p.index]: q[le[p.loop_start:p.loop_start + p.loop_total]] = False
                me.attributes['sharp_edge'].data.foreach_set('value', q)
        me.attributes.remove(me.attributes['sinFilo'])
        o = bpy.data.objects.new(s.nombre, me); o.location = s.pivote
        bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
        if ponderar:                          # normales ponderadas por area: los biseles se ven redondos y las caras planas
            md = o.modifiers.new('np', 'WEIGHTED_NORMAL'); md.keep_sharp = True; md.weight = 60
            dg = bpy.context.evaluated_depsgraph_get(); n2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            o.modifiers.clear(); o.data = n2; bpy.data.meshes.remove(me); n2.name = s.nombre
        return o

# ------------------------------------------------------------------ oclusion en vertices
_dirs = {}
def _direcciones(n):
    if n not in _dirs:
        d = []
        for i in range(n):   # hemisferio con peso coseno, secuencia de Fibonacci
            u = (i + .5) / n; r = math.sqrt(u); a = i * 2.399963
            d.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u)))
        _dirs[n] = d
    return _dirs[n]

def hornear_ao(objs, dist=.25, fuerza=1.0, minimo=.35, rayos=72, suelo=None, extra=(), gama=1.0, solo=None):
    """Escribe 'Col' (BYTE_COLOR por esquina). suelo: altura de un plano que tambien ocluye; extra: objetos que ocluyen."""
    V = []; F = []
    def mete(o):
        b = len(V); mw = o.matrix_world; so = np.zeros(len(o.data.polygons), np.int32)
        if 'sinOcl' in o.data.attributes: o.data.attributes['sinOcl'].data.foreach_get('value', so)
        V.extend(mw @ v.co for v in o.data.vertices); F.extend([tuple(b + i for i in p.vertices) for p in o.data.polygons if not so[p.index]])
    for o in list(objs) + list(extra):
        if not any(m and m.name in ('M_Contacto',) for m in o.data.materials): mete(o)
    if suelo is not None:
        b = len(V); V.extend(Vector(p) for p in ((-9, -9, suelo), (9, -9, suelo), (9, 9, suelo), (-9, 9, suelo))); F.append((b, b + 1, b + 2, b + 3))
    arbol = BVHTree.FromPolygons(V, F, epsilon=0)
    D = _direcciones(rayos)
    for o in (solo or objs):
        me = o.data; mw = o.matrix_world; n3 = mw.to_3x3()
        if 'Col' in me.color_attributes: me.color_attributes.remove(me.color_attributes['Col'])
        ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
        me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
        nl = len(me.loops); sal = np.ones(nl * 4, np.float32)
        aom = np.ones(nl, np.float32); alf = np.ones(nl, np.float32)
        if 'aoM' in me.attributes: me.attributes['aoM'].data.foreach_get('value', aom)
        if 'alfaV' in me.attributes: me.attributes['alfaV'].data.foreach_get('value', alf)
        nor = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nor); nor = nor.reshape(-1, 3)
        cache = {}; dos = [MATERIALES[m.name].get('dosCaras', False) for m in me.materials]; nada = [m.name in ('M_Contacto',) for m in me.materials]
        for p in me.polygons:
            if nada[p.material_index]:
                for li in p.loop_indices: sal[li * 4:li * 4 + 4] = (1, 1, 1, alf[li])
                continue
            c = mw @ p.center
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index; nn = nor[li]
                k = (vi, round(float(nn[0]), 1), round(float(nn[1]), 1), round(float(nn[2]), 1), aom[li])
                if k not in cache:
                    n = (n3 @ Vector(nn)).normalized()
                    if dos[p.material_index] and n.z < 0: n = -n
                    co = mw @ me.vertices[vi].co; co = co.lerp(c, .06) + n * .0015
                    t = n.orthogonal().normalized(); b = n.cross(t); oc = 0
                    for x, y, z in D:
                        h = arbol.ray_cast(co, t * x + b * y + n * z, dist)
                        if h[0] is not None: oc += 1 - (h[3] / dist) ** 1.5
                    a = max(0, 1 - fuerza * oc / len(D)) ** gama
                    cache[k] = max(minimo, min(1, a * aom[li]))
                a = cache[k]; sal[li * 4:li * 4 + 4] = (a, a, a, alf[li])
        ca.data.foreach_set('color_srgb', sal)
        for q in ('aoM', 'alfaV', 'sinOcl'):
            if q in me.attributes: me.attributes.remove(me.attributes[q])
        me.update()

def triangulos(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

# ------------------------------------------------------------------ exportar
def exportar(nombre, objs):
    """FBX segun el contrato. Blender saca +Y hacia -Z de Unity, asi que se gira 180 grados en Z antes de exportar."""
    bpy.ops.object.select_all(action='DESELECT'); G = Matrix.Rotation(math.pi, 4, 'Z'); cop = []
    nombres = [o.name for o in objs]
    for o in objs:
        c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); cop.append(c)
    for o, n in zip(objs, nombres): o.name = n + '__orig'
    for c, n in zip(cop, nombres):
        c.name = n; c.data.name = n; c.data.transform(G); c.location = G @ c.location; c.select_set(True)
    bpy.context.view_layer.objects.active = cop[0]; bpy.context.view_layer.update()
    os.makedirs(MOD, exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=f'{MOD}/{nombre}.fbx', use_selection=True, axis_forward='-Z', axis_up='Y',
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, object_types={'MESH'},
        use_mesh_modifiers=True, mesh_smooth_type='OFF', colors_type='SRGB', prioritize_active_color=True,
        use_tspace=False, add_leaf_bones=False, bake_anim=False, path_mode='STRIP', embed_textures=False)
    for c in cop:
        d = c.data; bpy.data.objects.remove(c); bpy.data.meshes.remove(d)
    for o, n in zip(objs, nombres): o.name = n
    print(f'R13 {nombre}: {sum(triangulos(o) for o in objs)} triangulos, {len(objs)} objetos', flush=True)

def guardar_blend(nombre):
    bpy.ops.wm.save_as_mainfile(filepath=f'{BLEND}/{nombre}.blend', compress=True)

# ------------------------------------------------------------------ vista previa oblicua (la camara del juego)
ELEV = math.atan(1 / .6)   # 59.04 grados: suelo sin deformar y alturas x0,6
def camara_oblicua(cx, cy, ancho, alto, px=1000):
    """camara ortografica inclinada + estirado vertical = exactamente la cizalla del juego."""
    s = bpy.context.scene; d = bpy.data.cameras.new('Cam'); d.type = 'ORTHO'; o = bpy.data.objects.new('Cam', d)
    s.collection.objects.link(o); s.camera = o
    o.rotation_euler = (math.pi / 2 - ELEV, 0, 0)
    v = Vector((0, math.cos(ELEV), -math.sin(ELEV))); o.location = Vector((cx, cy, 0)) - v * 12
    d.clip_end = 60; d.sensor_fit = 'HORIZONTAL'; d.ortho_scale = ancho
    s.render.resolution_x = px; s.render.resolution_y = round(px * alto / ancho); s.render.resolution_percentage = 100
    s.render.pixel_aspect_x = 1 / math.sin(ELEV); s.render.pixel_aspect_y = 1
    d.ortho_scale = ancho if ancho / math.sin(ELEV) >= 0 else ancho
    return o

def luces_noche(sol=2.6, ambiente=(.32, .40, .62), fuerza=.9):
    """noche de montana sin sombras: luna alta + relleno azul. Los faroles se ponen aparte."""
    s = bpy.context.scene; w = bpy.data.worlds.new('Noche'); s.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value = (*ambiente, 1); bg.inputs[1].default_value = fuerza
    L = bpy.data.lights.new('Luna', 'SUN'); L.energy = sol; L.color = (1, .97, .88); L.use_shadow = False; L.angle = .2; L.specular_factor = .6
    o = bpy.data.objects.new('Luna', L); o.rotation_euler = (math.radians(38), math.radians(-28), 0); s.collection.objects.link(o)
    return o

def farol(x, y, z, e=6, color=(1, .62, .25), r=.05):
    L = bpy.data.lights.new('Farol', 'POINT'); L.energy = e; L.color = color; L.use_shadow = False; L.shadow_soft_size = r
    o = bpy.data.objects.new('FarolLuz', L); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o); return o

def render(ruta, motor='BLENDER_EEVEE_NEXT', muestras=32, transparente=False):
    s = bpy.context.scene; s.render.engine = motor; s.render.filepath = ruta; s.render.image_settings.file_format = 'PNG'
    s.render.film_transparent = transparente; s.render.image_settings.color_mode = 'RGBA' if transparente else 'RGB'
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    if motor == 'CYCLES': gpu(); s.cycles.samples = muestras; s.cycles.use_denoising = True
    else: s.eevee.taa_render_samples = muestras; s.eevee.use_raytracing = False
    os.makedirs(os.path.dirname(ruta), exist_ok=True); bpy.ops.render.render(write_still=True)

def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences if 'cycles' in bpy.context.preferences.addons else None
    if p is None:
        bpy.ops.preferences.addon_enable(module='cycles'); p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    bpy.context.scene.cycles.device = 'GPU'
