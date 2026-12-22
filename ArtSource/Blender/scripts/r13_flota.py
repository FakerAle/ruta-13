# -*- coding: utf-8 -*-
"""Herramienta comun de los seis buses de la flota. Cada bus se escribe una vez y sale en tres niveles:
D = 0 tablero (hasta 6.000 triangulos) · 1 garaje (_Alta, hasta 45.000) · 2 imagenes (iconos y laminas).
Mismos ejes, pivotes, nombres de hijos y medidas que Bus_Ruta13: frente = +Y de Blender, ruedas en z = 0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_deco import extruye
import mathutils.noise as nz
RR, YD, YT, XR = .084, .300, -.275, .160
Y0, Y1, Z0, ZA = -.45, .45, .315, .165; FX, FZ, FA = .180, .318, .158          # recuadros de las texturas del interior
PI2 = 2 * math.pi
def cir(r, n, cx=0, cy=0, a0=0): return [(cx + r * math.cos(PI2 * i / n + a0), cy + r * math.sin(PI2 * i / n + a0)) for i in range(n)]
def suave(pts, n):
    if n < 2: return [Vector(p) for p in pts]
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; out += [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (k / n for k in range(n))]
    return out + [P[-2]]
def estrella(r, r2=.42, n=5, a0=math.pi / 2, cx=0, cy=0): return [(cx + (r if i % 2 == 0 else r * r2) * math.cos(a0 + math.pi * i / n), cy + (r if i % 2 == 0 else r * r2) * math.sin(a0 + math.pi * i / n)) for i in range(2 * n)]

class Forma:
    """proyecta dibujos planos sobre una carroceria"""
    def __init__(s, *bms):
        V, F = [], []
        for bm in bms: b = len(V); bm.verts.index_update(); V += [v.co.copy() for v in bm.verts]; F += [[b + v.index for v in f.verts] for f in bm.faces]
        s.a = BVHTree.FromPolygons(V, F)
    def rayo(s, o, d, e):
        h = s.a.ray_cast(Vector(o), Vector(d))
        if h[0] is None: raise RuntimeError(f'sin casco en {tuple(o)}')
        n = h[1] if h[1].dot(Vector(d)) < 0 else -h[1]; return h[0] + n * e
    def lado(s, sg, y, z, d=0): return s.rayo((sg, y, z), (-sg, 0, 0), d)
    def frente(s, x, z, d=0): return s.rayo((x, 1, z), (0, -1, 0), d)
    def atras(s, x, z, d=0): return s.rayo((x, -1, z), (0, 1, 0), d)
    def techo(s, x, y, d=0): return s.rayo((x, y, 1), (0, 0, -1), d)

class Obra:
    """un bus en construccion"""
    def __init__(s, D): s.D = D; s.C, s.V, s.F, s.E = (Pieza(n) for n in ('Carroceria', 'Vidrios', 'Faros', 'Equipaje')); s.MI, s.MF = 'M_BusInterior', 'M_BusFrente'; s.Q = None; s.mapa = lambda v: v; s.niv = None
    def n(s, a, b, c=None): return (a, b, c or b)[s.D]
    # ------------- casco por rebanadas horizontales: (z, medio ancho, frente, atras, radio delantero, radio trasero, material)
    def corte(s, a, f, b, rf, rr, comba=.013):
        nc, nf, nl, nr, nb = ((2, 4, 3, 3, 2), (6, 8, 30, 6, 5), (6, 16, 30, 12, 5))[s.D]; q = []; yf = lambda x: f - comba * (x / .19) ** 2
        for i in range(nc): q.append(((a - rf) * i / nc, yf((a - rf) * i / nc)))
        yc = yf(a - rf) - rf
        for i in range(nf + 1): g = math.pi / 2 * i / nf; q.append((a - rf + rf * math.sin(g), yc + rf * math.cos(g)))
        for i in range(1, nl): q.append((a, yc + (b + rr - yc) * i / nl))
        for i in range(nr + 1): g = math.pi / 2 * i / nr; q.append((a - rr + rr * math.cos(g), b + rr - rr * math.sin(g)))
        for i in range(1, nb + 1): q.append(((a - rr) * (1 - i / nb), b))
        return q + [(-x, y) for x, y in q[-2:0:-1]]
    def techo(s, z0, a, f, b, rf, rr, h, da, df, db, mat, n=None, comba=.006, e=1):
        """filas del techo redondeado desde z0"""
        n = n or s.n(3, 8, 16); L = []
        for k in range(1, n + 1): g = math.pi / 2 * k / n; c = (1 - math.cos(g)) ** e; L.append((z0 + h * math.sin(g), a - da * c, f - df * c, b + db * c, max(.004, min(rf, a - da * c - .002)), max(.004, min(rr, a - da * c - .002)), mat))
        a2, f2, b2 = a - da, f - df, b + db; z = z0 + h; ym = (f2 + b2) / 2
        for t, dz in ((.62, .62), (.30, .90), (0, 1)): L.append((z + comba * dz, a2 * t, ym + (f2 - ym) * (.72 + .28 * t), ym + (b2 - ym) * (.72 + .28 * t), max(0, min(rf, a2 * t * .9)), max(0, min(rr, a2 * t * .9)), mat))
        return L
    def casco(s, niv, ruedas=(YD, YT), rp=.1035, comba=.013, pon=True, mat=None, ao=None):
        bm = bmesh.new(); lm = bm.faces.layers.int.new('mat'); ms = ['M_Caucho']; ant = m0 = None
        for fila in niv:
            z, a, f, b, rf, rr, m = fila
            if m not in ms: ms.append(m)
            ar = [bm.verts.new(s.mapa(Vector((x, y, z)))) for x, y in s.corte(a, f, b, rf, rr, comba)]; n = len(ar)
            if ant:
                for i in range(n): j = (i + 1) % n; q = bm.faces.new((ant[j], ant[i], ar[i], ar[j])); q[lm] = ms.index(m0)
            else: q = bm.faces.new(ar); q[lm] = ms.index(m)
            ant, m0 = ar, m
        if niv[-1][1] > 1e-4: q = bm.faces.new(ant[::-1]); q[lm] = ms.index(m0)
        for f in bm.faces: f.material_index = f[lm]
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if s.D and ruedas: bm = s.resta(bm, ms, [(T(sg * .155, y, RR) @ R('Y', 90), bm_cilindro(rp, rp, .115, s.n(0, 40, 64))) for y in ruedas for sg in (-1, 1)])
        s.ms = ms; s.niv = niv if pon else s.niv; s.comba = comba; mugre = ao or (lambda c: .80 + .20 * min(1, max(0, (c.z - .07) / .10)))
        s.C.pon(bm, (lambda f: mat(f) or ms[f.material_index]) if mat else (lambda f: ms[f.material_index]), uv=1, ao=mugre, conservar=True); return bm
    def resta(s, bm, ms, moldes):
        sc = bpy.context.scene.collection.objects; me = bpy.data.meshes.new('casco'); [me.materials.append(material(m)) for m in ms]; bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('casco', me); sc.link(o); tmp = [o]
        for M, c in moldes:
            c.transform(M); mc = bpy.data.meshes.new('c'); [mc.materials.append(material(m)) for m in ms]
            for f in c.faces: f.material_index = 0
            c.to_mesh(mc); c.free(); oc = bpy.data.objects.new('c', mc); sc.link(oc); tmp.append(oc); md = o.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = oc; md.solver = 'EXACT'
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); bm = bmesh.new(); bm.from_mesh(r)
        for q in tmp: bpy.data.objects.remove(q)
        return bm
    def cinturon(s, z, g, mat, d=.0015, n=4, ao=1, niv=None):
        """moldura que abraza el casco a la altura z (sigue la curva de la franja)"""
        N = niv or s.niv; i = max(k for k in range(len(N)) if N[k][0] <= z + 1e-6); a, b = N[i], N[min(i + 1, len(N) - 1)]; t = (z - a[0]) / max(1e-6, b[0] - a[0]); v = [a[k] + (b[k] - a[k]) * t for k in range(1, 6)]
        s.C.pon(bm_tubo([s.mapa(Vector((x, y, z))) for x, y in s.corte(v[0] + d, v[1] + d, v[2] - d, v[3], v[4], s.comba)], g, n if s.D else 3, cerrado=True), mat, ao=ao, sin_filo=True, fantasma=True)
    # ------------- dibujos pegados al casco
    def parche(s, p, f, cx, cz, w, h, r, mat, uv, d=.0012, nu=6, nv=4, seg=5, ao=1, cont=None, giro=0, n0=None):
        """rectangulo redondeado (o contorno dado) pegado al casco; f(u, z, d) = punto. Se orienta solo hacia fuera."""
        c = cont or contorno_redondo(w, h, r, seg if s.D else (2 if r > .025 else 1)); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); ca, sa = math.cos(giro), math.sin(giro); bm.faces.new([bm.verts.new((x * ca - y * sa, x * sa + y * ca, 0)) for x, y in c])
        if not s.D: nu, nv = (3 if w > .12 else 2 if w > .09 else 1), (2 if w > .12 else 1); d += .0036
        if n0 and not s.D: nu, nv = n0
        W = max(abs(v.co.x) for v in bm.verts) * 2; H = max(abs(v.co.y) for v in bm.verts) * 2
        for k in range(1, nu): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(-W / 2 + W * k / nu, 0, 0), plane_no=(1, 0, 0))
        for k in range(1, nv): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -H / 2 + H * k / nv, 0), plane_no=(0, 1, 0))
        for q in bm.faces:
            for l in q.loops: l[luv].uv = uv(cx + l.vert.co.x, cz + l.vert.co.y) if uv else (l.vert.co.x, l.vert.co.y)
        m0 = f(cx, cz, 0); fuera = f(cx, cz, .05) - m0
        for v in bm.verts: v.co = f(cx + v.co.x, cz + v.co.y, d)
        bm.normal_update()
        if sum((q.normal * q.calc_area() for q in bm.faces), Vector()).dot(fuera) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        p.pon(bm, mat, uv=None, ao=ao, sin_filo=True, fantasma=True)
    def marco(s, p, f, cx, cz, w, h, r, g, mat, d=.001, seg=3, n=4, ao=1, lado=0, cont=None):
        c = cont or contorno_redondo(w, h, r, seg if s.D else (2 if r > .025 else 1)); q = []
        if not s.D:                                         # tablero: un solo bisel alrededor del vidrio
            bm = bmesh.new(); n = len(c); kx, ky = 1 - 2.6 * g / w, 1 - 2.6 * g / h; A = [bm.verts.new(f(cx + x * (1 + 1.4 * g / w), cz + y * (1 + 1.4 * g / h), -.0005)) for x, y in c]; B = [bm.verts.new(f(cx + x * kx, cz + y * ky, d + .0060)) for x, y in c]; [bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in range(n)]; bm.normal_update(); m0 = f(cx, cz, .05) - f(cx, cz, 0)
            if sum((q.normal * q.calc_area() for q in bm.faces), Vector()).dot(m0) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
            p.pon(bm, mat, ao=ao, fantasma=True); return
        for a, b in zip(c, c[1:] + c[:1]):
            L = math.dist(a, b); k = max(1, int(L * 100 / lado * 2)) if L > .03 and lado and s.D else 1
            for i in range(k): q.append((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k))
        P = [f(cx + x, cz + y, d) for x, y in q]; N = [(f(cx + x, cz + y, d + .02) - a).normalized() for (x, y), a in zip(q, P)]; s.aro(p, P, N, g, mat, n if s.D else 3, ao)
    def aro(s, p, P, N, g, mat, n=4, ao=1):
        bm = bmesh.new(); A = []; m = len(P)
        for i in range(m):
            t = (P[(i + 1) % m] - P[i - 1]).normalized(); l = t.cross(N[i]).normalized(); a, b = (P[i] - P[i - 1]).normalized(), (P[(i + 1) % m] - P[i]).normalized(); k = 1 / max(.6, math.cos(a.angle(b, 0) / 2)); A.append([bm.verts.new(P[i] + (l * math.cos(PI2 * (j + .5) / n) * k + N[i] * math.sin(PI2 * (j + .5) / n)) * g) for j in range(n)])
        for i in range(m):
            for j in range(n): bm.faces.new((A[i][j], A[(i + 1) % m][j], A[(i + 1) % m][(j + 1) % n], A[i][(j + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); p.pon(bm, mat, ao=ao, sin_filo=True, fantasma=True)
    def cinta(s, p, f, pts, ancho, mat, d=.0012, ao=1, uv=None):
        """banda plana pegada al casco que sigue pts (u, z); ancho = numero o funcion(t)"""
        bm = bmesh.new(); P = [Vector((a, b)) for a, b in pts]; m = len(P); ar = []; w = ancho if callable(ancho) else (lambda t: ancho); luv = bm.loops.layers.uv.new('UVMap')
        for i in range(m): t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-t.y, t.x)) * w(i / (m - 1)) / 2; ar.append([bm.verts.new(f(*(P[i] + n * k), d)) for k in (-1, 1)])
        fuera = f(*P[m // 2], .05) - f(*P[m // 2], 0); L = 0
        for i, (a, b) in enumerate(zip(ar, ar[1:])):
            q = bm.faces.new((a[0], b[0], b[1], a[1])); L2 = L + (P[i + 1] - P[i]).length
            for l, uvq in zip(q.loops, ((L, 0), (L2, 0), (L2, 1), (L, 1))): l[luv].uv = uv(*uvq) if uv else uvq
            L = L2
        bm.normal_update()
        if sum((q.normal * q.calc_area() for q in bm.faces), Vector()).dot(fuera) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        p.pon(bm, mat, uv=None, ao=ao, sin_filo=True, fantasma=True)
    # ------------- piezas de siempre
    def uvl(s, y, z): return ((y - Y0) / (Y1 - Y0), (z - Z0) / ZA)
    def uvf(s, x, z): return (x / (2 * FX) + .5, (z - FZ) / FA)
    def ventana(s, f, y, zc, w, h, r, filo, uv=None, mat=None, goma=.0034, borde=.0025, riel=True, nu=5, seg=5, nv=4):
        s.parche(s.V, f, y, zc, w, h, r, mat or s.MI, uv or s.uvl, nu=nu, seg=seg, nv=nv)
        if s.D: s.marco(s.C, f, y, zc, w + .003, h + .003, r + .001, goma, 'M_Caucho', seg=seg - 1 if seg > 3 else 3)
        s.marco(s.C, f, y, zc, w + (.0125 if s.D else .006), h + (.0125 if s.D else .006), r + .004, borde * (1 if s.D else 1.7), filo, .0006, ao=.96)
        if riel and s.D: s.C.pon(bm_tubo([f(y + k * w / 2, zc + h * .235, .0024) for k in (-1, 0, 1)], .0016, 4), 'M_Cromo')
    def faro(s, sg, hx, hz, mat='M_Cromo', k=1, gx=-9, luz='M_Faro', sal=-.008, y=None):
        M = T(sg * hx, (s.Q.frente(sg * hx, hz).y if y is None else y) + sal, hz) @ R('Z', sg * gx) @ R('X', -90) @ S(k); n = s.n(12, 28, 56)
        s.C.pon(bm_torno([(.0465, -.004), (.0455, .008), (.0420, .0135), (.0385, .0125), (.0365, .006), (.034, .004)] if s.D else [(.0465, -.004), (.0440, .012), (.0365, .006)], n), mat, M); s.F.pon(bm_torno([(.0358, .004), (.0325, .0125), (.023, .0185), (.0115, .0210), (0, .0218)] if s.D else [(.0365, .005), (.023, .0185), (0, .0218)], n), luz, M)
    def luz(s, P, N, r, mat, aro='M_Cromo', e=(1, 1, 1)):
        """calavera o direccional redonda en P mirando a N"""
        M = Matrix.Translation(P) @ N.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ S(*e); n = s.n(8, 18, 30)
        s.C.pon(bm_torno([(r + .004, -.004), (r + .004, .004), (r, .007)][:: 1 if s.D else 2], n), aro, M); s.F.pon(bm_torno([(r, .004), (r * .7, .0105), (0, .0125)][:: 1 if s.D else 2], n), mat, M)
    def paso(s, per_mat, sg, y0, per=None, g0=-6, g1=186, n=None, rr=RR, k=1):
        """aleta curva sobre la rueda: perfil (radio, saliente)"""
        per = per or [(.1015, -.004), (.1020, .004), (.1065, .0085), (.1130, .0075), (.1185, .0035), (.1200, -.002)]
        if not s.D: per = [per[0], per[len(per) // 2], per[-1]]
        n = n or s.n(9, 24, 48); ar = []; bm = bmesh.new()
        for i in range(n + 1): g = math.radians(g0 + (g1 - g0) * i / n); xb = abs(s.Q.lado(sg, y0 + .112 * math.cos(g), max(.080, rr + .112 * math.sin(g)), 0).x); ar.append([bm.verts.new((sg * (xb + x), y0 + r * math.cos(g), rr + r * math.sin(g))) for r, x in per])
        for a, b in zip(ar, ar[1:]):
            for i in range(len(per) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        bm.normal_update()
        if sum(q.normal.x for q in bm.faces) * sg < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        s.C.pon(bm, per_mat, uv=1, ao=lambda c: .80 + .20 * min(1, max(0, (c.z - .07) / .10)), sin_filo=True)
        if not s.D:                                         # tablero: hueco pintado en vez de recortado
            bm = bmesh.new(); bm.faces.new([bm.verts.new((0, y0 + .101 * math.cos(math.pi * i / 10), RR + .101 * math.sin(math.pi * i / 10))) for i in range(11)]); x = max(abs(s.Q.lado(sg, y0 + q, RR + w, 0).x) for q, w in ((0, .09), (-.08, .03), (.08, .03), (0, .02))); bm.normal_update()
            if bm.faces[:][0].normal.x * sg < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
            s.C.pon(bm, 'M_Caucho', T(sg * (x + .0012)), ao=.45)
    def rueda(s, nombre, sg, y, rin='M_BusAmarillo', banda=None, tapa='M_Cromo', radios=0, taco=1):
        x = sg * (XR if s.D else .1665); w = Pieza(nombre, (x, y, RR)); M = T(x, y, RR) @ R('Y', 90 * sg)
        if not s.D:
            w.pon(bm_torno([(.050, -.026), (.077, -.024), (RR, -.012), (RR, .013), (.078, .025), (.055, .029), (.052, .021)], 14), 'M_Caucho', M)
            if banda: w.pon(bm_torno([(.0765, .0268), (.0585, .0298)], 14), banda, M)
            w.pon(bm_torno([(.054, .021), (.046, .029), (.030, .022)], 12), rin, M); w.pon(bm_torno([(.030, .022), (.020, .038), (0, .043)], 12), tapa, M)
            if radios:
                for i in range(5): a = PI2 * i / 5; w.pon(bm_caja(.030, .007, .004), tapa, M @ R('Z', math.degrees(a)) @ T(.034, 0, .0285))
            return w
        n_ = s.n(0, 28, 56); bm = bm_torno([(.052, -.028), (.070, -.028), (.080, -.023), (RR, -.014), (RR, -.005), (RR, .005), (RR, .014), (.080, .024), (.074, .0275), (.066, .0285), (.054, .027)], n_)
        for v in bm.verts:
            if math.hypot(v.co.x, v.co.y) > .0835 and abs(abs(v.co.z) - .014) < .002 and round(math.atan2(v.co.y, v.co.x) / PI2 * n_) % 2: v.co.x *= 1 - .035 * taco; v.co.y *= 1 - .035 * taco
        w.pon(bm, 'M_Caucho', M)
        if banda: w.pon(bm_torno([(.0745, .0272), (.0740, .0292), (.0600, .0302), (.0590, .0280)], s.n(0, 32, 64)), banda, M)
        w.pon(bm_torno([(.0545, .021), (.0520, .0265), (.0480, .0265), (.0450, .019), (.036, .014), (.030, .017), (.027, .024), (.021, .026), (.020, .034), (.014, .038), (0, .039)], s.n(0, 28, 56)), lambda f: tapa if f.calc_center_median().xy.length < .022 or f.calc_center_median().xy.length > .046 else rin, M)
        for i in range(radios or 8):
            a = PI2 * i / (radios or 8)
            if radios: w.pon(bm_caja(.030, .0075, .006, .002, 1), tapa, M @ R('Z', math.degrees(a)) @ T(.034, 0, .0205) @ R('Y', -8)); continue
            w.pon(bm_cilindro(.0032, .0028, .006, 6), tapa, M @ T(.0245 * math.cos(a), .0245 * math.sin(a), .027)); w.pon(bm_cilindro(.0046, .0046, .002, 8), 'M_Caucho', M @ T(.0400 * math.cos(a + .39), .0400 * math.sin(a + .39), .0178), ao=.5)
        return w
    def ruedas(s, **k): return [s.rueda(n, sg, y, **k) for n, sg, y in (('Rueda_DI', -1, YD), ('Rueda_DD', 1, YD), ('Rueda_TI', -1, YT), ('Rueda_TD', 1, YT))]
    def parachoque(s, d, zb, y1=.507, mat='M_Cromo', k=1, topes=True, tope='M_Cromo', placa=True, w=.206, P=None):
        P = P or [(-w, d * (y1 - .080)), (-w + .0025, d * (y1 - .052)), (-w + .016, d * (y1 - .027)), (-w + .043, d * (y1 - .011)), (-.11, d * (y1 - .003)), (0, d * y1)]; P = P + [(-x, y) for x, y in P[-2::-1]]; P = [(q.x, q.y) for q in suave([(x, y, 0) for x, y in P], s.n(1, 3, 6))]
        bm = bmesh.new(); per = [(-.008, -.021), (.002, -.0205), (.006, -.012), (.0035, -.004), (.0035, .004), (.006, .012), (.002, .0205), (-.008, .021)] if s.D else [(-.008, -.021), (.005, -.018), (.005, .018), (-.008, .021)]; ar = []
        for i, (x, y) in enumerate(P): a, b = Vector(P[max(0, i - 1)]), Vector(P[min(len(P) - 1, i + 1)]); t = (b - a).normalized(); nn = Vector((-t.y, t.x)) * d; ar.append([bm.verts.new((x + nn.x * o, y + nn.y * o, zb + z * k)) for o, z in per])
        for a, b in zip(ar, ar[1:]):
            for i in range(len(per)): j = (i + 1) % len(per); bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(ar[0]); bm.faces.new(ar[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); s.C.pon(bm, mat)
        if topes: [s.C.pon(bm_caja(.015, .020, .058, .006, s.n(1, 3)), tope, T(x, d * (y1 + .006), zb + .003)) for x in (-.070, .070)]
        for x in (-.12, .12): s.C.pon(bm_caja(.020, .060, .014), 'M_Hierro', T(x, d * (y1 - .035), zb), ao=.5)
        if placa:
            s.C.pon(bm_caja(.082, .005, .032, .002 if s.D else 0, 2), 'M_BarreraBlanca', T(0, d * (y1 + .009), zb))
            if s.D: s.C.pon(bm_caja(.074, .0055, .024, .002, 1), 'M_LineaVia', T(0, d * (y1 + .0095), zb)); [s.C.pon(bm_caja(.007, .006, .013), 'M_Hierro', T(-.0245 + .0098 * i, d * (y1 + .0098), zb)) for i in (0, 1, 3, 4, 5)]
    def espejo(s, sg, y=.424, z=.46, x=.160, mat='M_Cromo', forma=(.036, .062, .012), dz=0):
        n = s.n(1, 3, 6); s.C.pon(bm_tubo(suave([(sg * x, y - .004, z), (sg * (x + .036), y + .028, z + .004), (sg * (x + .060), y + .043, z - .010), (sg * (x + .065), y + .040, z - .035)], n), .0040, s.n(3, 5, 10)), mat)
        if s.D and not dz: s.C.pon(bm_tubo(suave([(sg * (x + .018), y, z - .124), (sg * (x + .048), y + .028, z - .116), (sg * (x + .065), y + .040, z - .084)], n), .0032, s.n(3, 5, 10)), mat)
        M = T(sg * (x + .065), y + .040, z - .060 + dz) @ R('Z', sg * 8) @ R('X', 90); s.C.pon(extruye(contorno_redondo(*forma, s.n(1, 4, 8)), .014, .005, 0, not s.D), mat, M)
        if s.D: s.C.pon(bm_rect_redondo(forma[0] - .008, forma[1] - .008, forma[2] - .0045, 5), 'M_Espejo', M @ T(0, 0, -.0074) @ R('Y', 180))
    def letrero(s, M, w=.206, h=.084, fondo=.120, caja='M_BusAmarillo', aro='M_Cromo', mat='M_LetreroAlta', r=.030):
        w2, h2 = w - .022, h - .024; s.C.pon(extruye(contorno_redondo(w, h, r, s.n(2, 6, 12)), fondo, .014 if s.D else .008, 0, not s.D), caja, M @ T(0, 0, .015 - fondo / 2), ao=.98); s.C.pon(bm_tubo([(x, y, .0155) for x, y in contorno_redondo(w2, h2, r - .008, s.n(1, 6, 12))], .0034, s.n(3, 6), cerrado=True), aro, M)
        bm = bm_rect_redondo(w2, h2, r - .008, s.n(1, 6, 12)); luv = bm.loops.layers.uv.new('UVMap'); as_ = (w2 / h2) / 3.067
        for q in bm.faces:
            for l in q.loops: l[luv].uv = (l.vert.co.x / w2 * as_ + .5, l.vert.co.y / h2 + .5)
        s.C.pon(bm, mat, M @ T(0, 0, .0158), uv=None)
    def limpia(s, sg, x0=.046, z0=.333, x1=.100, z1=.384):
        f = s.Q.frente; a, b = f(sg * x0, z0, .005), f(sg * x1, z1, .0075); s.C.pon(bm_torno([(.006, 0), (.006, .005), (.003, .008), (0, .008)], 10), 'M_Hierro', Matrix.Translation(a) @ R('X', -90)); s.C.pon(bm_tubo([a, a.lerp(b, .5) + Vector((0, .003, 0)), b], .0020, 5), 'M_Hierro')
        d = Vector((sg * -.030, 0, .040)); p0, p1 = b - d * .8, b + d * .8; s.C.pon(bm_tubo([f(p0.x, p0.z, .0048), f(b.x, b.z, .0052), f(p1.x, p1.z, .0048)], .0024, 5), 'M_Caucho')
    def bajos(s, w=.26, y=.86, z=.058):
        s.C.pon(bm_caja(w, y, .030), 'M_Hierro', T(0, -.01, z), ao=.4)
        if s.D: [s.C.pon(bm_tubo([(-.14, y, RR), (.14, y, RR)], .012, 8), 'M_Hierro', ao=.5) for y in (YD, YT)]
    # ------------- carga
    def costal(s, M, lx, ly, lz, sem, lazos=(0,), p=None, tela='M_Costal'):
        p = p or s.E; rnd = random.Random(sem); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=s.n(8, 14, 32), v_segments=s.n(6, 9, 20), radius=1); q = lambda a, e: math.copysign(abs(a) ** e, a); cint = lambda y: 1 - sum(.15 * math.exp(-((y - l) / .13) ** 2) for l in lazos)
        for v in bm.verts:
            x, y, z = v.co.y, v.co.z, v.co.x; yy = q(y, .72); t = cint(yy); k = 1 + .07 * nz.noise(Vector((x * 1.8, y * 2.2, z * 1.8 + sem * 7))); v.co = Vector((q(x, .78) * lx * t, yy * ly, q(z, .80) * lz * t)) * k
        bm.normal_update()
        if sum(f.normal.dot(f.calc_center_median()) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        p.pon(bm, tela, M, uv=4, desfase=(rnd.random(), rnd.random()), sin_filo=True)
        if s.D:
            for l in lazos: p.pon(bm_tubo([(q(math.cos(g), .78) * lx * .88, l * ly, q(math.sin(g), .80) * lz * .88) for g in (PI2 * i / 14 for i in range(14))], .0050, 4, cerrado=True), 'M_Rama', M, uv=2, sin_filo=True)
    def maleta(s, M, sx, sy, sz, cuero='M_Cuero', correa='M_Rama'):
        p = s.E; p.pon(bm_caja(sx, sy, sz, .010 if s.D else .007, s.n(1, 2)), cuero, M, uv=3)
        for x in (-.30, .30): p.pon(bm_caja(.015, sy + .007, sz + .007, .003 if s.D else 0, 1), correa, M @ T(sx * x, 0, 0), uv=2)
        if not s.D: return
        for x in (-.30, .30): p.pon(bm_caja(.022, .005, .016, .002, 1), 'M_BordeParada', M @ T(sx * x, sy / 2 + .004, sz * .08))
        p.pon(bm_tubo([(x, y, sz * .22) for x, y in contorno_redondo(sx + .002, sy + .002, .011, 1)], .0022, 3, cerrado=True), correa, M)
        for x in (-1, 1):
            for z in (-1, 1): p.pon(bm_caja(.020, sy + .004, .020, .004, 1), correa, M @ T(x * (sx / 2 - .009), 0, z * (sz / 2 - .009)), uv=2)
        p.pon(bm_tubo([(-.028, sy / 2, 0), (-.024, sy / 2 + .013, 0), (-.012, sy / 2 + .018, 0), (.012, sy / 2 + .018, 0), (.024, sy / 2 + .013, 0), (.028, sy / 2, 0)], .0048, 6), correa, M)
    def canasta(s, M, h, r0, r1, filas, est, sem, colmo=True):
        p = s.E; rnd = random.Random(sem)
        if not s.D:
            p.pon(bm_torno([(r0, 0), (r0 + (r1 - r0) * .6, h * .5), (r1, h), (r1 + .008, h + .006), (r1 - .006, h)], 12), 'M_Canasto', M, uv=lambda co, n: (math.atan2(co.y, co.x) / PI2 * 3, co.z * 5))
            if colmo:
                p.pon(bm_torno([(r1 * .93, h * .9), (r1 * .60, h * 1.18), (0, h * 1.30)], 10), 'M_Cereza', M, ao=.5)
                for i in range(15): t = (i + .5) / 15; q = r1 * .86 * math.sqrt(t); a = i * 2.399963; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.0175); p.pon(bm, 'M_Cereza', M @ T(q * math.cos(a), q * math.sin(a), h * 1.34 - h * .36 * t * t), sin_filo=True)
            return
        N = est * 3; rf = lambda t: r0 + (r1 - r0) * t ** .75; p.pon(bm_torno([(0, .002), (r0 * .95, .002), (r1 * .90, h * .96)], 20), 'M_Cuero', M, ao=.5)
        for f in range(filas): t = (f + .5) / filas; p.pon(bm_tubo([((rf(t) + .0030 * math.cos(est * a / 2 + math.pi * f)) * math.cos(a), (rf(t) + .0030 * math.cos(est * a / 2 + math.pi * f)) * math.sin(a), h * t) for a in (PI2 * i / N for i in range(N))], h / filas * .55, 4, cerrado=True), 'M_Canasto', M, uv=3, ao=.95 if f % 3 else .72, sin_filo=True)
        for d in (0, math.pi): p.pon(bm_tubo([((r1 + .002 + .004 * math.cos(a * 7 + d)) * math.cos(a), (r1 + .002 + .004 * math.cos(a * 7 + d)) * math.sin(a), h + .003 + .004 * math.sin(a * 7 + d)) for a in (PI2 * i / 54 for i in range(54))], .0052, 3, cerrado=True), 'M_Canasto', M, uv=3, sin_filo=True)
        if colmo:
            p.pon(bm_torno([(r1 * .93, h * .9), (r1 * .60, h * 1.18), (0, h * 1.30)], 14), 'M_Cereza', M, ao=.45)
            for i in range(38): t = (i + .5) / 38; q = r1 * .90 * math.sqrt(t); a = i * 2.399963; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=s.n(0, 7, 14), v_segments=s.n(0, 5, 10), radius=.0135 * rnd.uniform(.9, 1.1)); p.pon(bm, 'M_Cereza', M @ T(q * math.cos(a), q * math.sin(a), h * 1.36 - h * .40 * t * t + rnd.uniform(-.002, .004)), sin_filo=True)
    def parrilla(s, ry0, ry1, rx, alturas, mat='M_Cromo', tabla='M_Madera', parales=8, r=.0046, rc=.045, n=7):
        """portaequipaje: barandas, parales hasta el techo y tablas"""
        p = s.E; z0 = alturas[0]; H = alturas if s.D else (alturas[0], alturas[-1])
        for i, z in enumerate(H): p.pon(bm_tubo([(x, (ry0 + ry1) / 2 + y, z) for x, y in contorno_redondo(2 * (rx + .001 * i), ry1 - ry0 + .002 * i, rc, s.n(1, 4, 8))], r * (1.15 if i == len(H) - 1 else 1) * s.n(1.35, 1), s.n(3, 5, 8), cerrado=True), mat, sin_filo=True)
        m = parales if s.D else 3
        for i in range(m):
            y = ry0 + .050 + (ry1 - ry0 - .10) * i / (m - 1)
            for sg in (-1, 1):
                zt = s.Q.techo(sg * (rx + .008), y).z; p.pon(bm_tubo([(sg * (rx + .008), y, zt - .001), (sg * (rx + .003), y, z0), (sg * (rx + .002), y, H[-1])], .0036 * s.n(1.4, 1), s.n(3, 5)), mat)
                if s.D: p.pon(bm_torno([(.007, 0), (.006, .004), (0, .005)], 8), mat, T(sg * (rx + .008), y, zt - .001))
            if s.D: p.pon(bm_tubo([(-rx, y, z0), (rx, y, z0)], .0036, 5), 'M_Hierro')
        if tabla and s.D:
            for i in range(n): x = -rx + .026 + (2 * rx - .052) * i / (n - 1); p.pon(bm_caja((2 * rx - .02) / n - .006, ry1 - ry0 - .03, .006, .0015, 1), tabla, T(x, (ry0 + ry1) / 2, z0 + .004), uv=lambda c, n, x=x: (c.y * 1.5, c.x * 2.5 + x * 9), ao=.85)
        elif tabla: p.pon(bm_caja(2 * rx - .02, ry1 - ry0 - .02, .006), tabla, T(0, (ry0 + ry1) / 2, z0 + .002), uv=lambda c, n: (c.y * 1.5, c.x * 2.5), ao=.8)
    def cuerdas(s, pares, rx, z, mat='M_Rama'):
        """cuerda tensa sobre la carga, de baranda a baranda"""
        s.E.bm.normal_update(); ca = BVHTree.FromBMesh(s.E.bm)
        for y0, y1 in pares:
            P = [(-rx, z)] + [(x, (ca.ray_cast(Vector((x, y0 + (y1 - y0) * (x / (2 * rx) + .5), 1)), Vector((0, 0, -1)))[0] or Vector((0, 0, z - .04))).z + .0022) for x in (-rx * .95 + rx * 1.9 * i / 28 for i in range(29))] + [(rx, z)]; H = []
            for q in P:
                while len(H) > 1 and (H[-1][0] - H[-2][0]) * (q[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (q[0] - H[-2][0]) >= 0: H.pop()
                H.append(q)
            s.E.pon(bm_tubo([(x, y0 + (y1 - y0) * (x / (2 * rx) + .5), zz) for x, zz in H], .0030, 4), mat, uv=2, sin_filo=True)
    def fin(s, ruedas, ang=34):
        ob = [s.C.objeto(ang), s.V.objeto(40), s.F.objeto(60), s.E.objeto(45)] + [w.objeto(38) for w in ruedas]; hornear_ao(ob, dist=.09 if s.D else .10, fuerza=.90, minimo=.34, suelo=0, rayos=48 if s.D else 64); return ob

BUSES = {}
INTERIOR = {'Orbita': ('#4A2E96', '#8A4CF0', '#5CE6F5', '#C08A50', '#F9DDA6'), 'Brisa': ('#158F92', '#F6EAD0', '#F4573C', '#D9C08C', '#FBEFD2'), 'Mirador': ('#8C4524', '#D9772E', '#F2C27A', '#B4703C', '#F7DFAE'), 'Lucero': ('#A8263E', '#2F4FC0', '#FFD566', '#B98A4A', '#F9E6B8'), 'Niebla': ('#7A4520', '#2F7A50', '#D9DCE2', '#8A5A30', '#EBDDB8')}
def interiores(n):
    if n not in INTERIOR or os.path.exists(f'{TEX}/BusInterior{n}_C.png'): return
    import r13_bus_alta as A; A.interior(n, *INTERIOR[n])
    if n == 'Orbita': os.remove(f'{TEX}/BusFrente{n}_C.png')
def construye(n, D):
    limpiar(); o = Obra(D); rs = BUSES[n](o); return o.fin(rs)
def todo(n, que=('tablero', 'alta', 'fino')):
    import r13_carretera as Q_
    for D, k in enumerate(('tablero', 'alta', 'fino')):
        if k not in que: continue
        ob = construye(n, D); L = [o.matrix_world @ v.co for o in ob for v in o.data.vertices]; tri = {o.name: triangulos(o) for o in ob}; nom = f'Bus_{n}' + ('', '_Alta', '_Fino')[D]
        print('R13', nom, sum(tri.values()), [round(min(v[i] for v in L), 3) for i in range(3)], [round(max(v[i] for v in L), 3) for i in range(3)], tri, flush=True)
        if D < 2: exportar(nom, ob); Q_.coleccion(nom, ob)
        guardar_blend('R13_' + nom)
def vista(n, sal, vistas='ab', D=1, px=900):
    """vista previa rapida (Cycles) de un nivel guardado"""
    import r13_iconos as I
    limpiar(); s = bpy.context.scene; I.trae(f'R13_Bus_{n}' + ('', '_Alta', '_Fino')[D]); luces_noche(0, (.10, .16, .34), .9); bpy.data.objects.remove(bpy.data.objects['Luna'])
    for p, e, c, t in (((-1.8, 1.6, 1.6), 40, (1, .8, .55), 1.0), ((1.8, 1.2, 1.2), 24, (.6, .74, 1), 1.2), ((0, -2, 1.6), 30, (.4, .6, 1), 1), ((1.5, -1.2, 1.4), 22, (1, .8, .6), 1)):
        L = bpy.data.lights.new('a', 'AREA'); L.energy = e; L.color = c; L.size = t; o = I.une(bpy.data.objects.new('a', L)); o.matrix_world = T(*p) @ (Vector(p) - Vector((0, 0, .3))).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bpy.ops.mesh.primitive_plane_add(size=8); m = bpy.data.materials.new('p'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .03, .06, 1); b.inputs['Roughness'].default_value = .3; bpy.context.object.data.materials.append(m)
    d = bpy.data.cameras.new('c'); c = I.une(bpy.data.objects.new('c', d)); s.camera = c; d.lens = 55; s.render.resolution_percentage = 100; s.cycles.max_bounces = 5; J = []
    VV = {'a': ((-1.15, 1.75, .62), (0, .02, .36)), 'b': ((1.35, -1.55, .80), (0, 0, .36)), 'c': ((0, 1.25, .36), (0, .45, .32)), 'd': ((-2.1, 0, .42), (0, 0, .35)), 'e': ((.2, -.35, 2.3), (0, 0, .36)), 't': ((0, -1.3, 2.2), (0, 0, .30))}
    I.faros_vidrio(2.2)
    for k in vistas:
        p, t = VV[k]; c.matrix_world = T(*p) @ (Vector(p) - Vector(t)).to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.render.resolution_x, s.render.resolution_y = px, round(px * .82); r = sal + f'_{k}.png'; render(r, 'CYCLES', 64); J.append(leer_png(r)[..., :3]); os.remove(r)
    guardar_png(sal + '.png', np.hstack(J)); print('R13 vista', sal, flush=True)

def principal():
    """-- Brisa tablero alta fino vista:ab  |  -- Brisa (todo)"""
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; nn = [a for a in arg if a in BUSES]; que = [a for a in arg if a in ('tablero', 'alta', 'fino')]; vis = [a for a in arg if a.startswith('vista')]
    escribir_json()
    for n in nn:
        interiores(n)
        if que or not vis: todo(n, que or ('tablero', 'alta', 'fino'))
        for v in vis: q = v.split(':'); vista(n, os.environ.get('R13_SAL', '/tmp') + f'/v_{n}' + (q[2] if len(q) > 2 else ''), q[1] if len(q) > 1 else 'ab', int(q[2]) if len(q) > 2 else 1)
