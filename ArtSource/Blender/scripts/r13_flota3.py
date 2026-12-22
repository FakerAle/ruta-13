# -*- coding: utf-8 -*-
"""Ayudantes de la tercera entrega de la flota: cuerpos fundidos, ojos, manos, brazos y la hoja de muestra.
Todo lo demas (casco, ventanas, ruedas, letrero, exportacion) sale de r13_flota y r13_buses."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_buses import *
import r13_flota as FL, r13_deco as DC
from r13_buses2 import base_z, flor_p, cinta3, costado, banco
OJ, PU = 'M_OjoBlanco', 'M_Pupila'

# ------------------------------------------------------------------ solidos
def esfera(r, u=12, v=8, M=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    if M is not None: bm.transform(M)
    return bm
def bola(o, p, mat, P, r, e=(1, 1, 1), giro=None, n=(6, 14, 26), **k):
    """elipsoide: e = escala por eje; giro = matriz"""
    u = n[o.D]; p.pon(esfera(r, u, max(4, round(u * .62))), mat, T(*P) @ (giro or Matrix()) @ S(*e), sin_filo=True, **k)
def capsula(P, radios, n=10, m=3):
    """tubo de radio variable con las puntas redondas"""
    P = [Vector(q) for q in P]; N = len(P); rr = list(radios) if hasattr(radios, '__len__') else [radios] * N; a, b = (P[0] - P[1]).normalized(), (P[-1] - P[-2]).normalized(); Q, E = [], []
    for i in range(m): t = math.pi / 2 * i / m; Q.append(P[0] + a * rr[0] * math.cos(t)); E.append(max(1e-4, rr[0] * math.sin(t)) if i else rr[0] * .05)
    Q += P; E += rr
    for i in range(m - 1, -1, -1): t = math.pi / 2 * i / m; Q.append(P[-1] + b * rr[-1] * math.cos(t)); E.append(rr[-1] * math.sin(t) if i else rr[-1] * .05)
    return bm_tubo(Q, 1, n, escala=E)
def brazo(o, p, mat, pts, radios, n=(4, 9, 16), seg=(1, 5, 9), puntas=True, **k):
    """miembro de caricatura: curva suave con radios interpolados"""
    P = suave(pts, seg[o.D]); N = len(P); rr = [float(np.interp(i / (N - 1) * (len(radios) - 1), range(len(radios)), radios)) for i in range(N)]
    p.pon(capsula(P, rr, n[o.D], o.n(1, 3, 5)) if puntas else bm_tubo(P, 1, n[o.D], escala=rr), mat, sin_filo=True, **k); return P
def casquete(r, a0, a1, n, m=3):
    """casquete de esfera entre los angulos a0 y a1 desde +Z (grados)"""
    return bm_torno([(r * math.sin(math.radians(a1 + (a0 - a1) * i / m)) if a1 + (a0 - a1) * i / m > .01 else 0, r * math.cos(math.radians(a1 + (a0 - a1) * i / m))) for i in range(m + 1)], n)
def ojo(o, p, C, N, r, iris=None, mira=(0, 0), ai=44, ap=30, parp=None, cierre=0, abajo=0, giro=0, blanco=OJ, plano=1, n=(8, 18, 32), brillo=True):
    """ojo de caricatura mirando a N: blanco, iris, pupila, destello y parpados (cierre 0..1 arriba, abajo 0..1)"""
    M = Matrix.Translation(Vector(C)) @ base_z(Vector(N)) @ R('Z', giro) @ S(1, 1, plano); k = n[o.D]; F = M @ R('X', -mira[1]) @ R('Y', mira[0])
    if o.D: p.pon(esfera(r, k, round(k * .6)), blanco, M, sin_filo=True)
    else: p.pon(casquete(r, 0, 100, k, 2), blanco, M, sin_filo=True)
    if iris: p.pon(casquete(r * 1.012, 0, ai, k, o.n(1, 3)), iris, F, sin_filo=True, fantasma=True)
    p.pon(casquete(r * 1.026, 0, ap, k, o.n(1, 3)), PU, F, sin_filo=True, fantasma=True)
    if o.D and brillo: p.pon(casquete(r * 1.040, 0, 9.5, 10, 1), blanco, F @ R('X', -20) @ R('Y', 18), sin_filo=True, fantasma=True); p.pon(casquete(r * 1.038, 0, 4.5, 8, 1), blanco, F @ R('X', 15) @ R('Y', -15), sin_filo=True, fantasma=True)
    if parp:
        for c, s in ((cierre, -1), (abajo, 1)):
            if c > .01: p.pon(casquete(r * 1.075, 0, 90, k, o.n(2, 5, 8)), parp, M @ R('X', s * (90 + 8 - c * 90)), sin_filo=True)
def mano(o, p, M, k, mat, dedos=4, abre=.34, curva=.35, pulgar=1, n=(3, 6, 9), una=None):
    """mano de caricatura: la palma mira a +Z, los dedos van a +Y"""
    p.pon(esfera(.5, o.n(6, 10, 22), o.n(4, 6, 14)), mat, M @ S(k * 1.02, k * .98, k * .50), sin_filo=True)
    dedos = dedos if o.D else min(dedos, 3)
    for i in range(dedos):
        a = (i - (dedos - 1) / 2) * abre; L = k * (.84 - .10 * abs(i - (dedos - 1) / 2)); b = Vector((math.sin(a) * k * .42 + (i - (dedos - 1) / 2) * k * .10, math.cos(a) * k * .34, 0)); d = Vector((math.sin(a), math.cos(a), 0)); P = [b, b + d * L * .55 + Vector((0, 0, k * curva * .16)), b + d * L * (1 - .25 * curva) + Vector((0, 0, k * curva * .62))]
        P = [M @ q for q in (suave(P, o.n(1, 2, 5)) if o.D else (P[0], P[-1]))]; m = len(P); p.pon(capsula(P, [k * (.150 - .020 * j / (m - 1)) for j in range(m)], n[o.D], o.n(1, 2, 4)), mat, sin_filo=True)
        if una and o.D: p.pon(esfera(k * .085, 8, 6), una, Matrix.Translation(P[-1] - (P[-1] - P[-2]).normalized() * k * .02) @ M.to_3x3().to_4x4() @ T(0, k * .05, -k * .065) @ S(1.05, 1.2, .6), sin_filo=True)
    if pulgar: P = [M @ Vector(q) for q in ((pulgar * k * .30, -k * .10, 0), (pulgar * k * .62, k * .12, k * .10), (pulgar * k * .72, k * .38, k * .20))]; p.pon(capsula(suave(P, o.n(1, 3, 5)) if o.D else P[::2], k * .140, n[o.D], o.n(1, 2, 4)), mat, sin_filo=True)
def fundir(o, bms, tri, vox=.0055, it=5, f=.5, sim=False):
    """funde varios solidos en una sola piel lisa y la deja en «tri» triangulos (por nivel)"""
    bm = bmesh.new()
    for b in bms: me = bpy.data.meshes.new('t'); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new('fundido'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('fundido', me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m = ob.modifiers.new('s', 'SMOOTH'); m.factor = f; m.iterations = it; bpy.context.view_layer.update()
    n = sum(len(q.vertices) - 2 for q in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tri[o.D] / n)
    if sim: m.use_symmetry = True; m.symmetry_axis = 'X'
    bpy.context.view_layer.update(); r = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); b = bmesh.new(); b.from_mesh(r); bpy.data.meshes.remove(r); bmesh.ops.recalc_face_normals(b, faces=b.faces); return b
def _tapa(bm, vs, arriba):
    from mathutils.geometry import tessellate_polygon
    for t in tessellate_polygon([[v.co.copy() for v in vs]]):
        u = [vs[i] for i in t]; n = (u[1].co - u[0].co).cross(u[2].co - u[0].co)
        if abs(n.z) > 1e-12: bm.faces.new(u if (n.z > 0) == arriba else u[::-1])
def extruye(cont, g, bisel, zc=0, simple=False, atras=False):
    """como la de r13_deco, pero triangula bien los contornos concavos (alli la cara nueva aun no tiene normal y tapa las bocas) y puede cerrar la espalda"""
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(cont, cont[1:] + cont[:1])) < 0: cont = cont[::-1]
    if simple: per = [(0, -g / 2), (0, g / 2 - bisel), (bisel, g / 2)]
    else: per = [(bisel, -g / 2), (bisel * .3, -g / 2 + bisel * .3), (0, -g / 2 + bisel), (0, g / 2 - bisel), (bisel * .12, g / 2 - bisel * .45), (bisel * .45, g / 2 - bisel * .12), (bisel, g / 2)]
    bm = bm_anillo(cont, [(d, z + zc) for d, z in per]); n = len(cont); vs = bm.verts[:]; _tapa(bm, vs[-n:], True); atras and _tapa(bm, vs[:n], False); bm.normal_update(); return bm
def macizo(cont, g, bisel, zc=0, simple=False): return extruye(cont, g, bisel, zc, simple, True)
def placa_c(o, p, M, pts, g, mat, bisel=.003, n=(1, 4, 7), atras=True, **k):
    """placa recortada con contorno suave (puntos CCW); atras = cerrar tambien la cara de atras"""
    q = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in list(pts) + [pts[0]]], n[o.D])][:-1]; q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]; p.pon((macizo if atras else extruye)(q, g, bisel if o.D else 0, 0, not o.D), mat, M, **k)
def tornillos(o, p, pts, N, r=.0034, mat='M_Cromo'):
    for q in pts: p.pon(bm_torno([(r, 0), (r * .8, r * .6), (0, r * .85)], o.n(0, 7, 12)), mat, Matrix.Translation(Vector(q)) @ base_z(Vector(N)), sin_filo=True, fantasma=True)
def cuenta(o, tag):
    """R13_CUENTA=1: triangulos que lleva cada tramo (para repartir el presupuesto)"""
    if os.environ.get('R13_CUENTA'): t = sum(len(f.verts) - 2 for p in (o.C, o.V, o.F, o.E) for f in p.bm.faces); print('R13 cuenta', o.D, tag, t - getattr(o, '_t', 0), flush=True); o._t = t
def rayado(p, P, rr, n, fmat, **k):
    """tubo de una pieza con el material elegido por anillo: fmat(i) -> material (sin escalones entre colores)"""
    b = bm_tubo(P, 1, n, escala=rr); b.verts.index_update(); p.pon(b, lambda q: fmat(min(v.index for v in q.verts) // n if len(q.verts) < 5 or n < 5 else (0 if min(v.index for v in q.verts) < n else len(P) - 2)), sin_filo=True, **k)
def piel_uv(p, mat, corte, techo=(.110, .304, -.421, .525), w=.19, ym=-.05):
    """piel repetida sin costuras a la vista: da la vuelta al cuerpo por debajo de «corte» y sigue la curva del techo (la junta queda bajo la moldura)"""
    i = p.mat(mat); xi, yf, yb, zt = techo
    for f in p.bm.faces:
        if f.material_index == i:
            c0 = f.calc_center_median()
            for l in f.loops:
                c = l.vert.co; x = abs(c.x)
                if c0.z < corte: l[p.uv].uv = (c.y - x if c0.y > ym else c.y + x - 2 * w, c.z)
                else: dx = max(0, x - xi); dy = max(0, c.y - yf, yb - c.y); k = (zt - c.z) / max(1e-5, dx + dy) if dx + dy > 1e-4 else 0; l[p.uv].uv = (math.copysign(x + dx * k, c.x) + .13, c.y + (dy * k if c.y > 0 else -dy * k) + .31)
def faja(p, M, per, n, mat, caja, a0=-90, W=2048, H=1024, fantasma=False):
    """banda pintada que da la vuelta: per = [(radio, z)] de abajo a arriba; caja = (x0, y0, x1, y1) en px de la textura; la costura queda en a0"""
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); L = [0]
    for a, b in zip(per, per[1:]): L.append(L[-1] + math.dist(a, b))
    R_ = [[bm.verts.new((r * math.cos(math.radians(a0) + PI2 * i / n), r * math.sin(math.radians(a0) + PI2 * i / n), z)) for r, z in per] for i in range(n + 1)]; x0, y0, x1, y1 = caja
    for i in range(n):
        for j in range(len(per) - 1):
            f = bm.faces.new((R_[i][j], R_[i + 1][j], R_[i + 1][j + 1], R_[i][j + 1]))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[luv].uv = ((x0 + (x1 - x0) * a / n) / W, 1 - (y1 + (y0 - y1) * L[b] / L[-1]) / H)
    p.pon(bm, mat, M, uv=None, sin_filo=True, fantasma=fantasma)
def disco(p, M, r, n, mat, c, W=2048, H=1024, comba=0):
    """disco pintado mirando a +Z: c = (x, y, radio) en px; x de la imagen va a +X, y hacia abajo va a -Y"""
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = [bm.verts.new((r * math.cos(PI2 * i / n), r * math.sin(PI2 * i / n), 0)) for i in range(n)]; o_ = bm.verts.new((0, 0, comba))
    for i in range(n): bm.faces.new((A[i], A[(i + 1) % n], o_))
    for f in bm.faces:
        for l in f.loops: l[luv].uv = ((c[0] + l.vert.co.x / r * c[2]) / W, 1 - (c[1] - l.vert.co.y / r * c[2]) / H)
    p.pon(bm, mat, M, uv=None, sin_filo=True)
def mira_a(P, N, arriba=(0, 0, 1)):
    """matriz con +Z hacia N y +Y hacia arriba (para discos, letreros y placas); +X queda a la derecha del que mira"""
    z = Vector(N).normalized(); x = Vector(arriba).cross(z).normalized(); y = z.cross(x); return Matrix.Translation(Vector(P)) @ Matrix((x, y, z)).transposed().to_4x4()
def puntos(*P): return [Vector(p) for p in P]

# ------------------------------------------------------------------ caras al derecho
def endereza(o, paso=.011, dirs=30):
    """recalc_face_normals a veces deja del reves las piezas abiertas (en Blender no se nota, en Unity son huecos): mira el bus desde fuera y voltea las islas que ensenan la espalda"""
    from mathutils.bvhtree import BVHTree
    V, F, Q = [], [], []; DC = {k for k, v in json.load(open(os.path.join(os.path.dirname(TEX.rstrip('/')), 'materiales.json'))).items() if isinstance(v, dict) and v.get('doble_cara')}; isla = {}
    for p in (o.C, o.V, o.F, o.E):
        p.bm.faces.ensure_lookup_table(); p.bm.verts.index_update(); b = len(V); V += [v.co.copy() for v in p.bm.verts]
        for f in p.bm.faces: F.append([b + v.index for v in f.verts]); Q.append((p, f))
        for f0 in p.bm.faces:
            if f0 in isla: continue
            k = object(); pila = [f0]; isla[f0] = k
            while pila:
                f = pila.pop()
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in isla: isla[g] = k; pila.append(g)
    A = BVHTree.FromPolygons(V, F); c = Vector((0, 0, .36)); ga = math.pi * (3 - math.sqrt(5)); N = {}; m = int(.66 / paso)
    for k in range(dirs):
        z = -.10 + 1.08 * (k + .5) / dirs; a = k * ga; h = math.sqrt(max(0, 1 - z * z)); d = Vector((h * math.cos(a), h * math.sin(a), z)).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); w = d.cross(u)
        for i in range(-m, m + 1):
            for j in range(-m, m + 1):
                r = A.ray_cast(c + d * 3 + u * (i * paso) + w * (j * paso), -d)
                if r[0] is None: continue
                p, f = Q[r[2]]; q = N.setdefault(isla[f], [0, 0]); q[0 if f.normal.dot(d) >= 0 else 1] += 1
    malas = {k for k, (a, b) in N.items() if b > 3 and b > a * 1.5}; t = 0
    for p in (o.C, o.V, o.F, o.E):
        L = [f for f in p.bm.faces if isla[f] in malas and p.mats[f.material_index] not in DC]; t += len(L)
        if L: bmesh.ops.reverse_faces(p.bm, faces=L, flip_multires=False)
        p.bm.normal_update()
    print('R13 endereza', len(malas), 'islas', t, 'caras', flush=True)
def construye3(n, D): limpiar(); o = Obra(D); rs = BUSES[n](o); [p.bm.normal_update() for p in (o.C, o.V, o.F, o.E)]; endereza(o); return o.fin(rs)
FL.construye = construye3

# ------------------------------------------------------------------ hoja de muestra
def hoja(n, px=1000):
    """ArtSource/Renders/muestra_bus_<Nombre>.png: tres cuartos, de espaldas y desde arriba como en el tablero (grande y a tamano real)"""
    import r13_iconos as I
    J = []
    for k, D in (('a', 2), ('b', 2), ('t', 0)): J.append(_foto(I, n, k, D, px))
    W = np.hstack(J)
    t = J[2]; k = 6; a = t[:t.shape[0] // k * k, :t.shape[1] // k * k]; a = a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, 3).mean((1, 3)); W[-a.shape[0] - 12:-12, -a.shape[1] - 12:-12] = a      # a lo que mide en el telefono
    guardar_png(f'{RENDERS}/muestra_bus_{n}.png', W); print('R13 hoja', n, flush=True)
def _foto(I, n, k, D, px, faros=True):
    limpiar(); s = bpy.context.scene; I.trae(f'R13_Bus_{n}' + ('', '_Alta', '_Fino')[D]); luces_noche(0, (.10, .16, .34), .9); bpy.data.objects.remove(bpy.data.objects['Luna'])
    for p, e, c, t in (((-1.8, 1.6, 1.6), 44, (1, .84, .62), 1.0), ((1.8, 1.2, 1.2), 26, (.6, .74, 1), 1.2), ((0, -2, 1.6), 34, (.5, .66, 1), 1), ((1.5, -1.2, 1.4), 30, (1, .84, .66), 1)):
        L = bpy.data.lights.new('a', 'AREA'); L.energy = e; L.color = c; L.size = t; q = I.une(bpy.data.objects.new('a', L)); q.matrix_world = T(*p) @ (Vector(p) - Vector((0, 0, .3))).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bpy.ops.mesh.primitive_plane_add(size=8); m = bpy.data.materials.new('p'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .03, .06, 1); b.inputs['Roughness'].default_value = .3; bpy.context.object.data.materials.append(m)
    d = bpy.data.cameras.new('c'); c = I.une(bpy.data.objects.new('c', d)); s.camera = c; s.render.resolution_percentage = 100; s.cycles.max_bounces = 5; I.faros_vidrio(2.2)
    VV = {'a': ((-1.15, 1.75, .62), (0, .02, .34), 55), 'b': ((1.35, -1.55, .80), (0, 0, .34), 55), 'f': ((1.2, 1.75, .62), (0, .02, .34), 55), 'c': ((0, 1.9, .42), (0, .45, .34), 70), 'd': ((-2.1, 0, .42), (0, 0, .35), 62), 'D': ((2.1, 0, .42), (0, 0, .35), 62), 'e': ((.001, 0, 2.4), (0, 0, .36), 60), 't': ((0, -1.3, 2.2), (0, 0, .30), 60), 'p': ((-.62, 1.10, .50), (-.10, .10, .40), 70), 'q': ((.62, 1.10, .50), (.10, .10, .40), 70)}
    p, t, le = VV[k]; d.lens = le; c.matrix_world = T(*p) @ (Vector(p) - Vector(t)).to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.render.resolution_x, s.render.resolution_y = px, round(px * .86); r = os.environ.get('R13_SAL', '/tmp') + f'/_foto_{n}.png'; render(r, 'CYCLES', 72); a = leer_png(r)[..., :3]; os.remove(r); return a
def fotos(n, ks, D, px=800):
    import r13_iconos as I
    J = [_foto(I, n, k, D, px) for k in ks]; guardar_png(os.environ.get('R13_SAL', '/tmp') + f'/f_{n}{D}_{ks}.png', np.hstack(J)); print('R13 fotos', n, ks, D, flush=True)
