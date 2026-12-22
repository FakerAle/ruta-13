# -*- coding: utf-8 -*-
"""Bus Ruta 13 en alta (LOD0): el de las pantallas de Inicio, Radio y Garaje. Mismo reparto de piezas y mismos pivotes que el del tablero.
Frente = +Y de Blender (+Z de Unity). Largo 1,0 aprox.; ruedas apoyadas en z = 0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_deco import extruye
import mathutils.noise as nz
FINO = 2 if 'fino' in sys.argv else 1              # 2 = version para imagenes (icono de la app, laminas); el juego usa 1
RR, YD, YT, XR = .084, .300, -.275, .160
Y0, Y1 = -.45, .45; Z0, ZA = .315, .165          # recuadro lateral de la textura del interior
FX, FZ, FA = .180, .318, .158                     # recuadro frontal
V1, VP, VW = .318, .1035, .088                    # primera ventana lateral, paso y ancho

# ------------------------------------------------------------------ casco: rebanadas horizontales
NIV = [  # z, medio ancho, frente, atras, radio delantero, radio trasero, material de la franja que empieza aqui
 (.066, .166, .455, -.466, .050, .045, 'M_Hierro'), (.076, .180, .474, -.480, .060, .050, 'M_BusAmarillo'), (.090, .187, .482, -.487, .066, .052, 'M_BusAmarillo'), (.125, .190, .486, -.490, .070, .055, 'M_BusAmarillo'), (.180, .1905, .488, -.491, .072, .055, 'M_BusAmarillo'),
 (.232, .1905, .488, -.491, .072, .055, 'M_BusVerde'), (.264, .1905, .488, -.491, .072, .055, 'M_BusVerde'), (.296, .1905, .487, -.491, .072, .055, 'M_BusAmarillo'), (.322, .190, .485, -.490, .074, .055, 'M_BusAmarillo'), (.350, .189, .480, -.489, .076, .056, 'M_BusAmarillo'),
 (.385, .188, .472, -.487, .078, .056, 'M_BusAmarillo'), (.420, .1865, .464, -.485, .080, .057, 'M_BusAmarillo'), (.455, .185, .456, -.482, .082, .058, 'M_BusAmarillo'), (.468, .184, .453, -.481, .083, .058, 'M_BusAmarillo')]
for k in range(1, 8 * FINO + 1): g = math.pi / 2 * k / (8 * FINO); NIV.append((.468 + .070 * math.sin(g), .184 - .100 * (1 - math.cos(g)), .453 - .120 * (1 - math.cos(g)), -.481 + .080 * (1 - math.cos(g)), .083 - .010 * (1 - math.cos(g)), .058, 'M_BusAmarillo'))
NIV += [(.5425, .060, .312, -.385, .050, .045, 'M_BusAmarillo'), (.5445, .030, .290, -.365, .028, .028, 'M_BusAmarillo'), (.5450, .0, .270, -.345, 0, 0, 'M_BusAmarillo')]

def corte(a, f, b, rf, rr, comba=.013):
    """media planta (x >= 0) de adelante hacia atras y su espejo"""
    q = []; yf = lambda x: f - comba * (x / .19) ** 2
    for i in range(6): q.append(((a - rf) * i / 6, yf((a - rf) * i / 6)))
    yc = yf(a - rf) - rf
    for i in range(8 * FINO + 1): g = math.pi / 2 * i / (8 * FINO); q.append((a - rf + rf * math.sin(g), yc + rf * math.cos(g)))
    for i in range(1, 30): q.append((a, yc + (b + rr - yc) * i / 30))
    for i in range(6 * FINO + 1): g = math.pi / 2 * i / (6 * FINO); q.append((a - rr + rr * math.cos(g), b + rr - rr * math.sin(g)))
    for i in range(1, 6): q.append(((a - rr) * (1 - i / 5), b))
    return q + [(-x, y) for x, y in q[-2:0:-1]]

def casco():
    sc = bpy.context.scene.collection.objects; bm = bmesh.new(); lm = bm.faces.layers.int.new('mat'); ms = ['M_Hierro', 'M_BusAmarillo', 'M_BusVerde', 'M_Caucho']; ant = None; m0 = None
    for z, a, f, b, rf, rr, m in NIV:
        ar = [bm.verts.new((x, y, z)) for x, y in corte(a, f, b, rf, rr)]; n = len(ar)
        if ant:
            for i in range(n): j = (i + 1) % n; q = bm.faces.new((ant[j], ant[i], ar[i], ar[j])); q[lm] = ms.index(m0)
        else: q = bm.faces.new(ar); q[lm] = 0
        ant, m0 = ar, m
    for f in bm.faces: f.material_index = f[lm]
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('casco'); [me.materials.append(material(m)) for m in ms]; bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('casco', me); sc.link(o); tmp = [o]
    for y in (YD, YT):                                          # pasos de rueda: hueco de verdad
        for s in (-1, 1):
            c = bm_cilindro(.1035, .1035, .115, 40); c.transform(T(s * .155, y, RR) @ R('Y', 90)); mc = bpy.data.meshes.new('c'); [mc.materials.append(material(m)) for m in ms]
            for f in c.faces: f.material_index = 3
            c.to_mesh(mc); c.free(); oc = bpy.data.objects.new('c', mc); sc.link(oc); tmp.append(oc); md = o.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = oc; md.solver = 'EXACT'
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); bm = bmesh.new(); bm.from_mesh(r)
    for q in tmp: bpy.data.objects.remove(q)
    return bm, ms

def suave(pts, n):
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; out += [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (k / n for k in range(n))]
    return out + [P[-2]]

class Forma:
    """proyecta dibujos planos sobre el casco"""
    def __init__(s, bm): bm.normal_update(); s.a = BVHTree.FromBMesh(bm)
    def rayo(s, o, d, e):
        h = s.a.ray_cast(Vector(o), Vector(d))
        if h[0] is None: raise RuntimeError(f'sin casco en {o}')
        return h[0] + h[1] * e
    def lado(s, sg, y, z, d=0): return s.rayo((sg, y, z), (-sg, 0, 0), d)
    def frente(s, x, z, d=0): return s.rayo((x, 1, z), (0, -1, 0), d)
    def atras(s, x, z, d=0): return s.rayo((x, -1, z), (0, 1, 0), d)
    def techo(s, x, y): return s.rayo((x, y, 1), (0, 0, -1), 0)

def parche(p, f, cx, cz, w, h, r, mat, uv, d=.0012, nu=6, nv=4, seg=5, volteo=False, ao=1):
    """vidrio: rectangulo redondeado pegado al casco. f(u, z, d) = punto"""
    c = contorno_redondo(w, h, r, seg); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); bm.faces.new([bm.verts.new((x, y, 0)) for x, y in c])
    for k in range(1, nu): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(-w / 2 + w * k / nu, 0, 0), plane_no=(1, 0, 0))
    for k in range(1, nv): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -h / 2 + h * k / nv, 0), plane_no=(0, 1, 0))
    for q in bm.faces:
        for l in q.loops: l[luv].uv = uv(cx + l.vert.co.x, cz + l.vert.co.y)
    for v in bm.verts: v.co = f(cx + v.co.x, cz + v.co.y, d)
    if volteo: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    p.pon(bm, mat, uv=None, ao=ao, sin_filo=True)
def marco(p, f, cx, cz, w, h, r, g, mat, d=.001, seg=3, n=4, ao=1, lado=0):
    c = contorno_redondo(w, h, r, seg); q = []
    for a, b in zip(c, c[1:] + c[:1]):
        L = math.dist(a, b); k = max(1, int(L * 100 / lado * 2)) if L > .03 and lado else 1
        for i in range(k): q.append((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k))
    P = [f(cx + x, cz + y, d) for x, y in q]; N = [(f(cx + x, cz + y, d + .02) - a).normalized() for (x, y), a in zip(q, P)]; bm = bmesh.new(); A = []; m = len(P)      # el marco se orienta con la normal del casco: sin torsiones en las esquinas
    for i in range(m):
        t = (P[(i + 1) % m] - P[i - 1]).normalized(); l = t.cross(N[i]).normalized(); a, b = (P[i] - P[i - 1]).normalized(), (P[(i + 1) % m] - P[i]).normalized(); k = 1 / max(.6, math.cos(a.angle(b, 0) / 2)); A.append([bm.verts.new(P[i] + (l * math.cos(6.28318 * (j + .5) / n) * k + N[i] * math.sin(6.28318 * (j + .5) / n)) * g) for j in range(n)])
    for i in range(m):
        for j in range(n): bm.faces.new((A[i][j], A[(i + 1) % m][j], A[(i + 1) % m][(j + 1) % n], A[i][(j + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); p.pon(bm, mat, ao=ao, sin_filo=True)
def cinturon(p, z, g, mat, d=.0015, n=4, ao=1):
    """moldura que abraza el casco a la altura z"""
    i = max(k for k in range(len(NIV)) if NIV[k][0] <= z + 1e-6); a, b = NIV[i], NIV[min(i + 1, len(NIV) - 1)]; t = (z - a[0]) / max(1e-6, b[0] - a[0]); v = [a[k] + (b[k] - a[k]) * t for k in range(1, 6)]
    p.pon(bm_tubo([(x, y, z) for x, y in corte(v[0] + d, v[1] + d, v[2] - d, v[3], v[4])], g, n, cerrado=True), mat, ao=ao, sin_filo=True)

def costalon(p, M, lx, ly, lz, sem, lazos=(0,)):
    """costal de fique lleno de cafe, con cuerda"""
    rnd = random.Random(sem); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14 if FINO == 1 else 32, v_segments=9 if FINO == 1 else 20, radius=1); q = lambda a, e: math.copysign(abs(a) ** e, a); cint = lambda y: 1 - sum(.15 * math.exp(-((y - l) / .13) ** 2) for l in lazos)
    for v in bm.verts:
        x, y, z = v.co.y, v.co.z, v.co.x; yy = q(y, .72); t = cint(yy); k = 1 + .07 * nz.noise(Vector((x * 1.8, y * 2.2, z * 1.8 + sem * 7))); v.co = Vector((q(x, .78) * lx * t, yy * ly, q(z, .80) * lz * t)) * k
    bm.normal_update()
    if sum(f.normal.dot(f.calc_center_median()) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    p.pon(bm, 'M_Costal', M, uv=4, desfase=(rnd.random(), rnd.random()), sin_filo=True)
    for l in lazos: p.pon(bm_tubo([(q(math.cos(g), .78) * lx * .88, l * ly, q(math.sin(g), .80) * lz * .88) for g in (6.2832 * i / 14 for i in range(14))], .0050, 4, cerrado=True), 'M_Rama', M, uv=2, sin_filo=True)
def maletin(p, M, sx, sy, sz):
    p.pon(bm_caja(sx, sy, sz, .010, 2), 'M_Cuero', M, uv=3); p.pon(bm_tubo([(x, y, sz * .22) for x, y in contorno_redondo(sx + .002, sy + .002, .011, 1)], .0022, 3, cerrado=True), 'M_Rama', M)
    for x in (-.30, .30): p.pon(bm_caja(.015, sy + .007, sz + .007, .003, 1), 'M_Rama', M @ T(sx * x, 0, 0), uv=2); p.pon(bm_caja(.022, .005, .016, .002, 1), 'M_BordeParada', M @ T(sx * x, sy / 2 + .004, sz * .08))
    for x in (-1, 1):
        for z in (-1, 1): p.pon(bm_caja(.020, sy + .004, .020, .004, 1), 'M_Rama', M @ T(x * (sx / 2 - .009), 0, z * (sz / 2 - .009)), uv=2)
    p.pon(bm_tubo([(-.028, sy / 2, 0), (-.024, sy / 2 + .013, 0), (-.012, sy / 2 + .018, 0), (.012, sy / 2 + .018, 0), (.024, sy / 2 + .013, 0), (.028, sy / 2, 0)], .0048, 6), 'M_Rama', M)
def canasta(p, M, h, r0, r1, filas, est, sem, colmo=True):
    N = est * 3; rf = lambda t: r0 + (r1 - r0) * t ** .75
    p.pon(bm_torno([(0, .002), (r0 * .95, .002), (r1 * .90, h * .96)], 20), 'M_Cuero', M, ao=.5)
    for f in range(filas): t = (f + .5) / filas; p.pon(bm_tubo([((rf(t) + .0030 * math.cos(est * a / 2 + math.pi * f)) * math.cos(a), (rf(t) + .0030 * math.cos(est * a / 2 + math.pi * f)) * math.sin(a), h * t) for a in (6.28318 * i / N for i in range(N))], h / filas * .55, 4, cerrado=True), 'M_Canasto', M, uv=3, ao=.95 if f % 3 else .72, sin_filo=True)
    for d in (0, math.pi): p.pon(bm_tubo([((r1 + .002 + .004 * math.cos(a * 7 + d)) * math.cos(a), (r1 + .002 + .004 * math.cos(a * 7 + d)) * math.sin(a), h + .003 + .004 * math.sin(a * 7 + d)) for a in (6.28318 * i / 54 for i in range(54))], .0052, 3, cerrado=True), 'M_Canasto', M, uv=3, sin_filo=True)
    if colmo:
        rnd = random.Random(sem); p.pon(bm_torno([(r1 * .93, h * .9), (r1 * .60, h * 1.18), (0, h * 1.30)], 14), 'M_Cereza', M, ao=.45)
        for i in range(38): t = (i + .5) / 38; q = r1 * .90 * math.sqrt(t); a = i * 2.399963; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=7 * FINO, v_segments=5 * FINO, radius=.0135 * rnd.uniform(.9, 1.1)); p.pon(bm, 'M_Cereza', M @ T(q * math.cos(a), q * math.sin(a), h * 1.36 - h * .40 * t * t + rnd.uniform(-.002, .004)), sin_filo=True)

def rueda(n, x, y):
    w = Pieza(n, (x, y, RR)); s = 1 if x > 0 else -1; M = T(x, y, RR) @ R('Y', 90 * s); n_ = 28 * FINO; bm = bm_torno([(.052, -.028), (.070, -.028), (.080, -.023), (RR, -.014), (RR, -.005), (RR, .005), (RR, .014), (.080, .024), (.074, .0275), (.066, .0285), (.054, .027)], n_)
    for v in bm.verts:                                        # taco del caucho
        if math.hypot(v.co.x, v.co.y) > .0835 and abs(abs(v.co.z) - .014) < .002 and round(math.atan2(v.co.y, v.co.x) / 6.28318 * n_) % 2: v.co.x *= .965; v.co.y *= .965
    w.pon(bm, 'M_Caucho', M); w.pon(bm_torno([(.0545, .021), (.0520, .0265), (.0480, .0265), (.0450, .019), (.036, .014), (.030, .017), (.027, .024), (.021, .026), (.020, .034), (.014, .038), (0, .039)], 28), lambda f: 'M_Cromo' if f.calc_center_median().xy.length < .022 or f.calc_center_median().xy.length > .046 else 'M_BusAmarillo', M)
    for i in range(8): a = 6.28318 * i / 8; w.pon(bm_cilindro(.0032, .0028, .006, 6), 'M_Cromo', M @ T(.0245 * math.cos(a), .0245 * math.sin(a), .027)); w.pon(bm_cilindro(.0046, .0046, .002, 8), 'M_Caucho', M @ T(.0400 * math.cos(a + .39), .0400 * math.sin(a + .39), .0178), ao=.5)
    return w

def bus_alta():
    C = Pieza('Carroceria'); V = Pieza('Vidrios'); F = Pieza('Faros'); E = Pieza('Equipaje'); bm, ms = casco(); Q = Forma(bm); mugre = lambda c: .80 + .20 * min(1, max(0, (c.z - .07) / .10))
    C.pon(bm, lambda f: ms[f.material_index], uv=1, ao=mugre); cir = lambda r, n: [(r * math.cos(6.28318 * i / n), r * math.sin(6.28318 * i / n)) for i in range(n)]
    for z in (.232, .296): cinturon(C, z, .0032, 'M_Cromo', .0010, 3)
    cinturon(C, .4685, .0062, 'M_BusAmarillo', .0030, 5); cinturon(C, .327, .0028, 'M_BusAmarillo', .0008, 3)
    for x in (-.075, 0, .075): C.pon(bm_tubo([Q.techo(x, y) + Vector((0, 0, .0006)) for y in (.30, .18, .02, -.14, -.30, -.38)], .0030, 4), 'M_BusAmarillo', ao=.95)      # nervaduras del techo
    uvl = lambda y, z: ((y - Y0) / (Y1 - Y0), (z - Z0) / ZA); uvf = lambda x, z: (x / (2 * FX) + .5, (z - FZ) / FA)
    for s in (-1, 1):
        # ---- ventanas laterales
        f = lambda y, z, d, s=s: Q.lado(s, y, z, d)
        for i in range(-1, 8):
            if s > 0 and i == 2: continue
            y, w = (.3885, .036) if i < 0 else (V1 - VP * i, VW)
            if i == 7: y, w = y + .006, .076
            zc, h = .3975, .104; parche(V, f, y, zc, w, h, .013, 'M_BusInterior', uvl, volteo=s < 0, nu=5 if i >= 0 else 3); marco(C, f, y, zc, w + .003, h + .003, .014, .0034, 'M_Caucho'); marco(C, f, y, zc, w + .0125, h + .0125, .018, .0025, 'M_BusAmarillo', .0006, ao=.96)
            if i >= 0: C.pon(bm_tubo([f(y + k * w / 2, .422, .0024) for k in (-1, 0, 1)], .0016, 4), 'M_Cromo')
        # faldon: uniones de lamina y remaches
        for y in (.165, .060, -.045, -.142, -.408):
            if s > 0 and y == .060: continue
            C.pon(bm_tubo([f(y, z, .0002) for z in (.092, .16, .230)], .0011, 4), 'M_Hierro', ao=.6)
            for z in (.105, .135, .165, .195, .220): C.pon(bm_torno([(.0026, 0), (0, .0022)], 5), 'M_BusAmarillo', Matrix.Translation(f(y - .007, z, 0)) @ R('Y', 90 * s))
        for k in range(25):
            y = -.42 + .035 * k
            if not (s > 0 and abs(y - .111) < .062) and y < .40: C.pon(bm_torno([(.0024, 0), (0, .0021)], 5), 'M_BusAmarillo', Matrix.Translation(f(y, .311, 0)) @ R('Y', 90 * s))
        # aletas de las ruedas
        for y0 in (YD, YT):
            per = [(.1015, -.004), (.1020, .004), (.1065, .0085), (.1130, .0075), (.1185, .0035), (.1200, -.002)]; ar = []; bm = bmesh.new()
            for i in range(25): g = math.radians(-6 + 192 * i / 24); xb = abs(f(y0 + .112 * math.cos(g), max(.080, RR + .112 * math.sin(g)), 0).x); ar.append([bm.verts.new((s * (xb + x), y0 + r * math.cos(g), RR + r * math.sin(g))) for r, x in per])
            for a, b in zip(ar, ar[1:]):
                for i in range(len(per) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
            bm.normal_update()
            if sum(q.normal.x for q in bm.faces) * s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
            C.pon(bm, 'M_BusAmarillo', uv=1, ao=mugre, sin_filo=True)
        # espejo retrovisor con brazo
        C.pon(bm_tubo(suave([(s * .160, .420, .460), (s * .196, .452, .464), (s * .220, .467, .450), (s * .225, .464, .425)], 3 * FINO), .0040, 5 * FINO), 'M_Cromo'); C.pon(bm_tubo(suave([(s * .178, .424, .336), (s * .208, .452, .344), (s * .225, .464, .376)], 3 * FINO), .0032, 5 * FINO), 'M_Cromo')
        Me = T(s * .225, .464, .400) @ R('Z', s * 8) @ R('X', 90); C.pon(extruye(contorno_redondo(.036, .062, .012, 4 * FINO), .014, .005), 'M_Cromo', Me); C.pon(bm_rect_redondo(.028, .054, .009, 4), 'M_BusInterior', Me @ T(0, 0, .0074), uv=lambda c, n: (.05, .95))
        # luces: posicion en el techo, faro, direccional y calaveras
        Mp = T(s * .128, .424, .492) @ R('Z', s * -16) @ R('X', -58); C.pon(bm_torno([(.0105, -.004), (.0105, .003), (.0080, .005)], 12), 'M_Cromo', Mp); F.pon(bm_torno([(.0080, .003), (.0055, .0080), (0, .0095)], 10), 'M_FaroNaranja', Mp)
        hx, hz = .1185, .177; ph = Q.frente(s * hx, hz); Mf = T(s * hx, ph.y - .008, hz) @ R('Z', s * -9) @ R('X', -90)
        C.pon(bm_torno([(.0465, -.004), (.0455, .008), (.0420, .0135), (.0385, .0125), (.0365, .006), (.034, .004)], 28 * FINO), 'M_Cromo', Mf); F.pon(bm_torno([(.0358, .004), (.0325, .0125), (.023, .0185), (.0115, .0210), (0, .0218)], 28 * FINO), 'M_Faro', Mf)
        p2 = Q.frente(s * .1705, .2085); M2 = Matrix.Translation(p2) @ R('Z', s * -50) @ R('X', -90); C.pon(bm_torno([(.0135, -.004), (.0135, .004), (.011, .007)], 18), 'M_Cromo', M2); F.pon(bm_torno([(.011, .004), (.0075, .0105), (0, .0125)], 14), 'M_FaroNaranja', M2)
        for z, r, m in ((.266, .0150, 'M_FaroRojo'), (.200, .0175, 'M_FaroRojo'), (.153, .0120, 'M_FaroNaranja')): Mr = Matrix.Translation(Q.atras(s * .146, z)) @ R('Z', s * 10) @ R('X', 90); C.pon(bm_torno([(r + .005, -.003), (r + .004, .004), (r, .006)], 18), 'M_Cromo', Mr); F.pon(bm_torno([(r, .003), (r * .7, .0095), (0, .012)], 16), m, Mr)
    # ---- puerta de pasajeros (costado derecho)
    f = lambda y, z, d: Q.lado(1, y, z, d); yc = V1 - VP * 2
    marco(C, f, yc, .272, .100, .368, .012, .0034, 'M_Caucho', seg=3); C.pon(bm_tubo([f(yc, z, .001) for z in (.092, .18, .27, .36, .455)], .0022, 4), 'M_Caucho')
    for d in (-.0245, .0245):
        for zc, h in ((.372, .150), (.195, .140)): parche(V, f, yc + d, zc, .036, h, .008, 'M_BusInterior', (lambda y, z: uvl(y, max(Z0 + .012, z))) if zc > .28 else (lambda y, z: ((y - Y0) / (Y1 - Y0), .04 + (z - .12) * .5)), nu=2, nv=4, seg=3); marco(C, f, yc + d, zc, .039, h + .003, .009, .0026, 'M_Caucho', seg=3)
    C.pon(bm_tubo([f(yc - .058, .30, .002), f(yc - .058, .295, .014), f(yc - .058, .15, .014), f(yc - .058, .145, .002)], .0034, 6), 'M_Cromo'); C.pon(bm_caja(.045, .104, .010, .003, 2), 'M_Hierro', T(.184, yc, .066)); C.pon(bm_caja(.030, .100, .004, .001, 1), 'M_Cromo', T(.196, yc, .0725))
    # ---- frente: parabrisas partido, limpiabrisas, letrero, parrilla, emblema
    f = Q.frente
    for s in (-1, 1):
        cx = s * .0800; parche(V, f, cx, .3955, .146, .114, .028, 'M_BusFrente', uvf, nu=9, nv=5, seg=6, volteo=True, d=.0016); marco(C, f, cx, .3955, .150, .118, .029, .0046, 'M_Caucho', seg=5, n=5, lado=3); marco(C, f, cx, .3955, .1605, .130, .033, .0030, 'M_BusAmarillo', .0004, seg=5, lado=3)
        a, b = f(s * .046, .333, .005), f(s * .100, .384, .0075); C.pon(bm_torno([(.006, 0), (.006, .005), (.003, .008), (0, .008)], 10), 'M_Hierro', Matrix.Translation(a) @ R('X', -90)); C.pon(bm_tubo([a, a.lerp(b, .5) + Vector((0, .003, 0)), b], .0020, 5), 'M_Hierro')
        d = Vector((s * -.030, 0, .040)); p0, p1 = b - d * .8, b + d * .8; C.pon(bm_tubo([f(p0.x, p0.z, .0048), f(b.x, b.z, .0052), f(p1.x, p1.z, .0048)], .0024, 5), 'M_Caucho')
    Ml = T(0, .4345, .5150) @ R('X', 90 + 12) @ R('Y', 180); C.pon(extruye(contorno_redondo(.206, .084, .030, 6), .120, .014), 'M_BusAmarillo', Ml @ T(0, 0, -.045), ao=.98); C.pon(bm_tubo([(x, y, .0155) for x, y in contorno_redondo(.184, .060, .022, 6)], .0034, 6, cerrado=True), 'M_Cromo', Ml)
    bm = bm_rect_redondo(.184, .060, .022, 6); luv = bm.loops.layers.uv.new('UVMap')
    for q in bm.faces:
        for l in q.loops: l[luv].uv = (l.vert.co.x / .184 + .5, l.vert.co.y / .060 + .5)
    C.pon(bm, 'M_LetreroAlta', Ml @ T(0, 0, .0158), uv=None)
    gz, gw, gh = .171, .116, .084; Mg = T(0, f(0, gz).y - .003, gz) @ R('X', 90) @ R('Y', 180); C.pon(extruye(contorno_redondo(gw + .020, gh + .020, .020, 6 * FINO), .018, .005), 'M_Cromo', Mg); C.pon(bm_rect_redondo(gw, gh, .012, 5), 'M_Caucho', Mg @ T(0, 0, .0093), ao=.5)
    for i in range(8): C.pon(bm_caja(gw - .004, .0050, .0075, .0018, 1), 'M_Cromo', Mg @ T(0, -gh / 2 + gh * (i + .5) / 8, .0115))
    for x in (-.029, 0, .029): C.pon(bm_caja(.0045, gh - .002, .006, .0012, 1), 'M_Cromo', Mg @ T(x, 0, .0105))
    C.pon(bm_torno([(.0155, 0), (.0155, .003), (.013, .005), (0, .006)], 20), 'M_BordeParada', T(0, f(0, .264).y, .264) @ R('X', 90) @ R('Y', 180))
    for s in (-1, 1): C.pon(bm_tubo([f(s * .016, .264, .0025), f(s * .034, .266, .0025), f(s * .054, .270, .0022)], .0026, 5, escala=[1.4, 1, .4]), 'M_Cromo')
    # ---- parachoques envolventes con topes
    for d, zb in ((1, .108), (-1, .110)):
        y1 = .507; P = [(-.206, d * (y1 - .080)), (-.2035, d * (y1 - .052)), (-.190, d * (y1 - .027)), (-.163, d * (y1 - .011)), (-.11, d * (y1 - .003)), (0, d * y1)]; P = P + [(-x, y) for x, y in P[-2::-1]]; P = [(q.x, q.y) for q in suave([(x, y, 0) for x, y in P], 3 * FINO)]
        bm = bmesh.new(); per = [(-.008, -.021), (.002, -.0205), (.006, -.012), (.0035, -.004), (.0035, .004), (.006, .012), (.002, .0205), (-.008, .021)]; ar = []
        for i, (x, y) in enumerate(P): a, b = Vector(P[max(0, i - 1)]), Vector(P[min(len(P) - 1, i + 1)]); t = (b - a).normalized(); nn = Vector((-t.y, t.x)) * d; ar.append([bm.verts.new((x + nn.x * o, y + nn.y * o, zb + z)) for o, z in per])
        for a, b in zip(ar, ar[1:]):
            for i in range(len(per)): j = (i + 1) % len(per); bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(ar[0]); bm.faces.new(ar[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); C.pon(bm, 'M_Cromo')
        for x in (-.070, .070): C.pon(bm_caja(.015, .020, .058, .006, 3), 'M_Cromo', T(x, d * (y1 + .006), zb + .003))
        for x in (-.12, .12): C.pon(bm_caja(.020, .060, .014, .002, 1), 'M_Hierro', T(x, d * (y1 - .035), zb), ao=.5)
        C.pon(bm_caja(.082, .005, .032, .002, 2), 'M_BarreraBlanca', T(0, d * (y1 + .009), zb)); C.pon(bm_caja(.074, .0055, .024, .002, 1), 'M_LineaVia', T(0, d * (y1 + .0095), zb)); [C.pon(bm_caja(.007, .006, .013), 'M_Hierro', T(-.0245 + .0098 * i, d * (y1 + .0098), zb)) for i in (0, 1, 3, 4, 5)]
    # ---- atras: lunetas, rejilla del motor, escalera al techo
    f = Q.atras
    for s in (-1, 1): parche(V, f, s * .070, .398, .118, .096, .022, 'M_BusInterior', lambda x, z: (.5 + x * .9, (z - Z0) / ZA), nu=6, seg=5); marco(C, f, s * .070, .398, .122, .100, .023, .0036, 'M_Caucho', seg=5)
    for i in range(6): C.pon(bm_caja(.15, .007, .0042, .001, 1), 'M_Hierro', T(-.02, f(0, .20).y - .001, .165 + .010 * i), ao=.7)
    for x in (.085, .125): C.pon(bm_tubo([(x, -.505, .13), (x, -.507, .32), (x, -.505, .46), (x, -.485, .530), (x, -.440, .600)], .0038, 6), 'M_Cromo')
    for i in range(7): z = .155 + .052 * i; C.pon(bm_tubo([(.085, -.506, z), (.125, -.506, z)], .0030, 5), 'M_Cromo')
    # ---- bajos
    C.pon(bm_caja(.26, .86, .030), 'M_Hierro', T(0, -.01, .058), ao=.4)
    for y in (YD, YT): C.pon(bm_tubo([(-.14, y, RR), (.14, y, RR)], .012, 8), 'M_Hierro', ao=.5)
    C.pon(bm_tubo([(-.12, -.30, .052), (-.12, -.44, .052), (-.12, -.515, .048)], .0075, 8), 'M_Cromo', ao=.8)
    # ---------------- portaequipaje: tres barandas, parales y tablas
    ry0, ry1, rx = -.395, .270, .146; n = 8
    for z, r, e in ((.572, .0046, 0), (.596, .0040, .001), (.622, .0056, .002)): E.pon(bm_tubo([(x, (ry0 + ry1) / 2 + y, z) for x, y in contorno_redondo(2 * (rx + e), ry1 - ry0 + 2 * e, .045, 4)], r, 5, cerrado=True), 'M_Cromo', sin_filo=True)
    for i in range(n):
        y = ry0 + .050 + (ry1 - ry0 - .10) * i / (n - 1)
        for s in (-1, 1): z0 = Q.techo(s * (rx + .010), y).z; E.pon(bm_tubo([(s * (rx + .010), y, z0 - .001), (s * (rx + .004), y, .572), (s * (rx + .003), y, .622)], .0036, 5), 'M_Cromo'); E.pon(bm_torno([(.007, 0), (.006, .004), (0, .005)], 8), 'M_Cromo', T(s * (rx + .010), y, z0 - .001))
        E.pon(bm_tubo([(-rx, y, .572), (rx, y, .572)], .0036, 5), 'M_Hierro')
    for y in (ry0, ry1): E.pon(bm_tubo([(0, y, Q.techo(0, y).z), (0, y, .622)], .0036, 5), 'M_Cromo')
    for i in range(7): x = -.120 + .040 * i; E.pon(bm_caja(.031, ry1 - ry0 - .03, .006, .0015, 1), 'M_Madera', T(x, (ry0 + ry1) / 2, .576), uv=lambda c, n, x=x: (c.y * 1.5, c.x * 2.5 + x * 9), ao=.85)
    # carga: costales adelante, maletas en medio, canasta de cerezas y costalitos atras (como el concepto)
    costalon(E, T(-.066, .168, .628) @ R('Z', 4), .070, .094, .050, 1, (-.35, .35)); costalon(E, T(.068, .165, .628) @ R('Z', -5), .070, .092, .050, 2, (-.35, .35)); costalon(E, T(.004, .170, .705) @ R('Z', 86), .074, .112, .045, 3, (-.3, .3)); costalon(E, T(-.070, .020, .618) @ R('Z', -8), .058, .068, .040, 4)
    maletin(E, T(.040, -.020, .625) @ R('Z', 90), .150, .130, .094); maletin(E, T(.000, -.105, .620) @ R('Z', 178), .230, .070, .082); maletin(E, T(.028, -.030, .698) @ R('Z', 82), .132, .096, .050); maletin(E, T(-.045, -.104, .684) @ R('Z', 172), .120, .058, .044)
    canasta(E, T(-.006, -.262, .580), .098, .078, .100, 7, 14, 2); costalon(E, T(.098, -.350, .612) @ R('Z', 70), .042, .050, .034, 6); costalon(E, T(-.100, -.352, .612) @ R('Z', 100), .042, .048, .034, 8)
    E.bm.normal_update(); ca = BVHTree.FromBMesh(E.bm)
    for y0, y1 in ((.118, .112), (.222, .226), (-.085, -.060), (-.010, .012)):      # cuerda tensa: envolvente superior de la carga entre las dos barandas
        P = [(-.150, .624)] + [(x, (ca.ray_cast(Vector((x, y0 + (y1 - y0) * (x / .3 + .5), 1)), Vector((0, 0, -1)))[0] or Vector((0, 0, .58))).z + .0022) for x in (-.142 + .284 * i / 28 for i in range(29))] + [(.150, .624)]; H = []
        for q in P:
            while len(H) > 1 and (H[-1][0] - H[-2][0]) * (q[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (q[0] - H[-2][0]) >= 0: H.pop()
            H.append(q)
        E.pon(bm_tubo([(x, y0 + (y1 - y0) * (x / .3 + .5), z) for x, z in H], .0030, 4), 'M_Rama', uv=2, sin_filo=True)
    ruedas = [rueda(*q) for q in (('Rueda_DI', -XR, YD), ('Rueda_DD', XR, YD), ('Rueda_TI', -XR, YT), ('Rueda_TD', XR, YT))]
    ob = [C.objeto(34), V.objeto(40), F.objeto(60), E.objeto(45)] + [w.objeto(38) for w in ruedas]; hornear_ao(ob, dist=.09, fuerza=.90, minimo=.34, suelo=0, rayos=48); return ob

# ------------------------------------------------------------------ interior pintado con Cycles: asientos, cortinas y luz calida
def interior(suf='', sil_='#A8501F', cor_='#C23A2A', fle_='#E9B020', mad_='#E9B876', cre_='#F7DFAE'):
    import r13_iconos as I
    def cuarto(frente):
        limpiar(); s = bpy.context.scene; s.render.resolution_percentage = 100; sil, cor, ma, cr = I.im('asiento', sil_, 0, .5, .4), I.im('cortina', cor_, 0, .7, .1), I.im('forro', mad_, 0, .7, .1), I.im('crema', cre_, 0, .6, .1)
        def asiento(x, y): I.caja(.15, .035, .135, .016, sil, T(x, y, .345)); I.caja(.15, .10, .03, .012, sil, T(x, y + .05, .285)); I.tubo([(x - .06, y, .408), (x - .05, y, .422), (x + .05, y, .422), (x + .06, y, .408)], .0045, I.plata(), None, 8)
        for i in range(8):
            for x in (-.09, .09): asiento(x, .27 - .10 * i)
        I.caja(.40, .95, .01, .002, I.im('piso bus', '#4A2A16', 0, .8, 0), T(0, 0, .24)); I.caja(.36, .95, .01, .002, cr, T(0, 0, .483))
        for i in range(5): I.malla(bm_torno([(0, 0), (.020, 0), (.024, .006), (0, .006)], 20), I.im('bombillo', '#FFE7B0', 0, .4, 0, '#FFC766', 9, 0), T(0, .36 - .18 * i, .470)); L = bpy.data.lights.new('l', 'POINT'); L.energy = .55; L.color = (1, .72, .38); L.shadow_soft_size = .02; o = I.une(bpy.data.objects.new('l', L)); o.location = (0, .36 - .18 * i, .455)
        arg_ = I.im('argolla', '#F2E2C0', 0, .4, .4)
        for x in (-.05, .05):
            I.tubo([(x, -.45, .462), (x, .40, .462)], .0035, I.plata(), None, 8)
            for y in (.30, .17, .04, -.09, -.22, -.35): I.tubo([(x, y + .011 * math.cos(g), .440 + .011 * math.sin(g)) for g in (6.28318 * k / 14 for k in range(14))], .0030, arg_, None, 6, True)
        d = bpy.data.cameras.new('c'); c = I.une(bpy.data.objects.new('c', d)); s.camera = c; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .34, .10, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
        if not frente:
            I.caja(.01, .95, .10, .002, ma, T(-.17, 0, .285)); [I.caja(.012, .014, .16, .002, ma, T(-.17, V1 + VP / 2 - VP * i, .40)) for i in range(9)]
            for i in range(8):                                  # cortinas recogidas del lado de la camara
                for q in range(4): y = V1 - VP * i; I.tubo([(.165 - .004 * (q % 2), y + .040 - .006 * q, .46), (.165, y + .041 - .005 * q, .40), (.165, y + .042 - .003 * q, .345)], .0042, cor, None, 8)
            c.matrix_world = T(2, (Y0 + Y1) / 2, Z0 + ZA / 2) @ R('Z', 90) @ R('X', 90); d.type = 'ORTHO'; d.ortho_scale = Y1 - Y0; s.render.resolution_x = 2048; s.render.resolution_y = round(2048 * ZA / (Y1 - Y0))
        else:
            ne = I.im('negro', '#2A2320', 0, .5, .4); I.caja(.36, .05, .05, .015, I.im('tablero', '#6A3A1E', 0, .5, .4), T(0, .425, .315)); I.tubo([(-.085 + .042 * math.cos(g), .395 + .012 * math.sin(g), .350 + .036 * math.sin(g)) for g in (6.28318 * k / 32 for k in range(32))], .0042, ne, None, 8, True); I.tubo([(-.085, .40, .31), (-.085, .395, .35)], .005, ne, None, 8); I.tubo([(-.125, .395, .350), (-.045, .395, .350)], .0035, ne, None, 8)
            I.caja(.10, .03, .12, .018, sil, T(-.085, .30, .355)); I.caja(.075, .012, .022, .006, I.plata(), T(0, .42, .440)); I.malla(I.esfera(.008, 16), I.im('cereza', '#E3141C', 0, .2, .8), T(0, .42, .400)); I.tubo([(0, .42, .435), (0, .42, .405)], .0012, ne, None, 6); fl = I.im('fleco', fle_, 0, .6, .1)
            for k in range(15): x = -.168 + .024 * k; I.malla(I.esfera(.0095, 14, (1.2, .5, 1.2)), fl, T(x, .425, .456)); I.malla(I.esfera(.0055, 12), cor, T(x, .425, .443))
            c.matrix_world = T(0, 2, FZ + FA / 2) @ R('Z', 180) @ R('X', 90); d.type = 'PERSP'; d.lens = 36 / (2 * FX) * 1.56; d.sensor_width = 36; s.render.resolution_x = 1024; s.render.resolution_y = round(1024 * FA / (2 * FX))
        n = ('BusFrente' if frente else 'BusInterior') + suf; r = TEX + f'/{n}_C.png'; render(r, 'CYCLES', 160); a = leer_png(r)[..., :3]; h, w_ = a.shape[:2]
        if frente: a = a[:, ::-1]                                # u crece con +X; la camara mira desde delante
        y, x = np.mgrid[0:h, 0:w_]; x = x / w_; y = y / h; refl = np.clip(1 - np.abs((x * (2.2 if frente else 6) + y * .55) % 1 - .5) / .10, 0, 1) * .10 * (1 - y); a = np.clip(a * 1.12 + refl[..., None] * np.array([.6, .8, 1]) + (1 - y)[..., None] ** 3 * np.array([.02, .05, .10]), 0, 1)
        guardar_png(r, a); print('R13 textura', n, a.shape, flush=True)
    cuarto(False); cuarto(True)
def letrero():
    import r13_iconos as I
    limpiar(); s = bpy.context.scene; s.render.resolution_percentage = 100; I.texto('13', .66, .04, .008, I.im('ambar', '#FFE2A0', 0, .5, 0, '#FFCB66', 1.6, 0), T(0, 0, .05), .98, 1.06); fo = I.im('tela', '#171A24', 0, .6, .2, '#0C0E16', .3, 0); I.malla(bm_caja(4, 2, .02), fo)
    d = bpy.data.cameras.new('c'); c = I.une(bpy.data.objects.new('c', d)); s.camera = c; c.location = (0, 0, 3); d.type = 'ORTHO'; d.ortho_scale = 3.067; s.render.resolution_x = 768; s.render.resolution_y = 250; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .6
    r = TEX + '/LetreroAlta_C.png'; render(r, 'CYCLES', 64); a = leer_png(r)[..., :3]; b = np.dstack([I.borron(a[..., k], 14) for k in range(3)]); guardar_png(r, np.clip(a + b * .35, 0, 1)); print('R13 textura LetreroAlta', flush=True)

if __name__ == '__main__':
    import r13_carretera as Q_
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if 'interior' in arg or not os.path.exists(TEX + '/BusFrente_C.png'): interior()
    if 'interior' in arg or not os.path.exists(TEX + '/LetreroAlta_C.png'): letrero()
    limpiar(); escribir_json(); ob = bus_alta(); L = [o.matrix_world @ v.co for o in ob for v in o.data.vertices]
    print('R13 bus alta', [round(min(v[i] for v in L), 3) for i in range(3)], [round(max(v[i] for v in L), 3) for i in range(3)], {o.name: triangulos(o) for o in ob})
    if FINO > 1: guardar_blend('R13_BusFino')
    else: exportar('Bus_Ruta13_Alta', ob); Q_.coleccion('Bus_Ruta13_Alta', ob); guardar_blend('R13_BusAlta')
