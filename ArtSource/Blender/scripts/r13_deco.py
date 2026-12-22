# -*- coding: utf-8 -*-
"""Marcadores y rellenos de celda (FASE 1c). Uso: Blender -b -P r13_deco.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *

def bm_hoja(largo, ancho, sube=35, cae=.55, filas=(0, .16, .42, .72, 1), pliegue=.30):
    """hoja con nervio hundido, arqueada; nace en el origen y crece hacia +Y."""
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); e = math.radians(sube); V = []
    for t in filas:
        y = largo * (t * math.cos(e) + cae * .18 * t * t); z = largo * (t * math.sin(e) - cae * t * t)
        w = ancho / 2 * (math.sin(math.pi * t ** .80) ** .85 if 0 < t < 1 else 0)
        if w < 1e-6: V.append([(bm.verts.new((0, y, z)), .5, t)])
        else: V.append([(bm.verts.new((-w, y, z + w * pliegue)), 0, t), (bm.verts.new((0, y, z)), .5, t), (bm.verts.new((w, y, z + w * pliegue)), 1, t)])
    def cara(*q):
        f = bm.faces.new([a[0] for a in q])
        for l, a in zip(f.loops, q): l[luv].uv = (a[1], a[2])
    for a, b in zip(V, V[1:]):
        if len(a) == 1: cara(a[0], b[1], b[0]); cara(a[0], b[2], b[1])
        elif len(b) == 1: cara(a[0], a[1], b[0]); cara(a[1], a[2], b[0])
        else: cara(a[0], a[1], b[1], b[0]); cara(a[1], a[2], b[2], b[1])
    return bm

def pon_hoja(p, M, largo, ancho, sube, cae, mat, ao=1, filas=(0, .16, .42, .72, 1)):
    p.pon(bm_hoja(largo, ancho, sube, cae, filas), mat, M, uv=None, ao=ao)

def mata(p, pos, r, n, sem, clara=.4, ancho=.46):
    """roseta tropical de hojas anchas y brillantes"""
    rnd = random.Random(sem); x, y, z = pos; gi = rnd.uniform(0, 360)
    for i in range(n):
        t = i / max(1, n - 1); sube = 22 + 46 * t + rnd.uniform(-6, 6); L = r * (1.05 - .38 * t) * rnd.uniform(.88, 1.12)
        M = T(x, y, z) @ R('Z', gi + i * 137.5 + rnd.uniform(-12, 12)) @ T(0, r * .04, 0) @ R('Y', rnd.uniform(-12, 12))
        pon_hoja(p, M, L, L * ancho * rnd.uniform(.9, 1.1), sube, .62 - .15 * t, 'M_HojaClara' if rnd.random() < clara + .3 * t else 'M_Hoja', ao=.80 + .20 * t)

def bolita(p, co, r, mat, sub=1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); p.pon(bm, mat, T(*co), sin_filo=True)

def racimo(p, co, r, n, sem):
    rnd = random.Random(sem)
    for i in range(n):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(-.35, 1), rnd.gauss(.25, .7))).normalized() * r * rnd.uniform(.95, 1.45); bolita(p, Vector(co) + d, r * rnd.uniform(.80, .98), 'M_Cereza')

def cafeto(p, pos, r, alto, sem, ramas=9, pares=3, cerezas=5, hoja=.40):
    """arbusto de cafe: ramas arqueadas con hojas opuestas y cerezas en los nudos"""
    rnd = random.Random(sem); B = Vector(pos); gi = rnd.uniform(0, 360)
    p.pon(bm_tubo([B, B + Vector((0, 0, alto * .8))], r * .05, 5), 'M_Rama', uv=1, ao=.7)
    for i in range(ramas):
        t = i / (ramas - 1); a = math.radians(gi + i * 137.5); h0 = alto * (.12 + .72 * t); L = r * (1.02 - .52 * t) * rnd.uniform(.9, 1.1); sube = .25 + .9 * t
        dh = Vector((math.cos(a), math.sin(a), 0)); P = lambda u: B + Vector((0, 0, h0)) + dh * L * u + Vector((0, 0, L * (sube * u - .55 * u * u)))
        p.pon(bm_tubo([P(0), P(.35), P(.7), P(.95)], r * .022, 3), 'M_Rama', uv=1, ao=.7)
        for k in range(pares + 1):
            u = .28 + .70 * k / pares; c = P(u); ang = math.degrees(a) - 90
            Lh = r * hoja * (1.12 - .22 * u) * rnd.uniform(.9, 1.12); m = 'M_HojaClara' if rnd.random() < .10 + .95 * t else 'M_Hoja'; ka = .48 + .52 * min(1, .12 + .62 * t + .38 * u)
            lados = (0,) if k == pares else (-1, 1)
            for s in lados:
                pon_hoja(p, Matrix.Translation(c) @ R('Z', ang + s * rnd.uniform(48, 66)) @ R('Y', s * 14), Lh, Lh * .48, 24 + rnd.uniform(-8, 12), .50, m, ao=ka, filas=(0, .22, .60, 1))
        if i < cerezas:
            c = P(.62) + Vector((0, -.2 * r * .2, r * .06)); racimo(p, c, r * .078, 6, sem * 31 + i)

def arbusto(p, pos, r, alto, sem, n=46, racimos=6, por=5, hoja=.60):
    """mata de cafe tupida: corazon oscuro, capas de hojas grandes que se aclaran hacia arriba y racimos por fuera"""
    rnd = random.Random(sem); B = Vector(pos); k = alto / r; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * .66)
    p.pon(bm, 'M_Hoja', T(B.x, B.y, B.z + alto * .42) @ S(1, 1, k * .72), uv=3, ao=.16, sin_filo=True)
    for i in range(n):
        t = (i + .5) / n; z = 1 - 1.18 * t; a = i * 2.399963 + sem; q = math.sqrt(max(0, 1 - z * z)); luz = max(0, min(1, .10 + .95 * z + rnd.uniform(-.1, .1)))
        C = B + Vector((q * math.cos(a) * r * .60, q * math.sin(a) * r * .60, alto * (.42 + .50 * z))); L = r * hoja * rnd.uniform(.88, 1.14) * (1 - .12 * max(0, z))
        pon_hoja(p, Matrix.Translation(C) @ R('Z', math.degrees(a) - 90 + rnd.uniform(-52, 52)) @ R('Y', rnd.uniform(-26, 26)), L, L * .52, 4 + 46 * max(0, z) + rnd.uniform(-8, 8), .52, 'M_HojaClara' if rnd.random() < luz * 1.1 else 'M_Hoja', ao=.40 + .60 * luz, filas=(0, .22, .60, 1))
    for i in range(racimos):
        a = math.radians(-90 + (i - (racimos - 1) / 2) * 300 / racimos + rnd.uniform(-22, 22)); z = (.25, .80, .48)[i % 3] + rnd.uniform(-.08, .08); q = math.sqrt(1 - z * z)
        racimo(p, B + Vector((q * math.cos(a) * r * .90, q * math.sin(a) * r * .90, alto * (.46 + .50 * z) + r * .05)), r * .098, por, sem * 37 + i)

def mancha(r, rx=1, ry=1, x=0, y=0, n=20, z=.0022):
    k = Pieza('Contacto'); pon_mancha(k, r, rx, ry, x, y, n, z); return k

def pon_mancha(k, r, rx=1, ry=1, x=0, y=0, n=20, z=.0022):
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); c = bm.verts.new((x, y, z)); A = [bm.verts.new((x + math.cos(6.2832 * i / n) * r * rx * .55, y + math.sin(6.2832 * i / n) * r * ry * .55, z)) for i in range(n)]; B = [bm.verts.new((x + math.cos(6.2832 * i / n) * r * rx, y + math.sin(6.2832 * i / n) * r * ry, z)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((c, A[i], A[j])); g = bm.faces.new((A[i], B[i], B[j], A[j]))
        for l, v in zip(f.loops, (.06, .20, .20)): l[luv].uv = (.5, v)
        for l, v in zip(g.loops, (.20, .98, .98, .20)): l[luv].uv = (.5, v)
    k.pon(bm, 'M_Contacto', uv=None)

def cierra(piezas, dist=.16, fuerza=1.0, minimo=.35, angulo=40):
    ob = [q.objeto(angulo) for q in piezas]; s = [o for o in ob if not o.name.startswith('Contacto')]
    hornear_ao(s, dist=dist, fuerza=fuerza, minimo=minimo, suelo=0); k = [o for o in ob if o.name.startswith('Contacto')]
    if k: hornear_ao(k)
    return ob

# ------------------------------------------------------------------ rellenos
def cafetal_a():
    p = Pieza('Deco_Cafetal_A'); arbusto(p, (-.07, .04, 0), .295, .34, 4, 64, 9, 6, .56); mata(p, (.30, -.24, 0), .15, 8, 5); p.pon(bm_roca(.085, 12, .75), 'M_Piedra', T(.27, .20, .02), uv=1.6)
    p.pon(bm_roca(.040, 13, .7, 1), 'M_Piedra', T(.375, .12, .01), uv=1.6); k = mancha(.33, 1.05, .95, -.06, .0); pon_mancha(k, .14, x=.30, y=-.24); pon_mancha(k, .13, x=.28, y=.19); return cierra([p, k], .2)

def cafetal_b():
    p = Pieza('Deco_Cafetal_B'); k = Pieza('Contacto')
    for i, (x, y, r) in enumerate(((-.235, .20, .185), (.185, .23, .175), (-.16, -.19, .195), (.255, -.15, .180))): arbusto(p, (x, y, 0), r, r * 1.2, 21 + i * 7, 34, 5, 4, .66); pon_mancha(k, r * 1.22, x=x, y=y, n=16)
    p.pon(bm_roca(.040, 13, .7, 1), 'M_Piedra', T(.04, .01, .01), uv=1.6); return cierra([p, k], .18)

def roca_a():
    p = Pieza('Deco_Roca_A'); p.pon(bm_roca(.215, 41, .80, 3), 'M_Piedra', T(-.04, .05, .045) @ R('Z', 20), uv=1.3); p.pon(bm_roca(.095, 8, .75, 3), 'M_Piedra', T(.21, -.06, .02), uv=1.6); p.pon(bm_roca(.045, 9, .7, 1), 'M_Piedra', T(.10, -.19, .008), uv=1.6)
    mata(p, (-.25, -.14, 0), .15, 9, 3); mata(p, (.29, .12, 0), .10, 6, 9); k = mancha(.27, 1.05, .9, -.03, .04); pon_mancha(k, .13, x=.21, y=-.06); pon_mancha(k, .13, x=-.25, y=-.14); return cierra([p, k])

def roca_b():
    p = Pieza('Deco_Roca_B'); 
    for x, y, r, s, z in ((-.17, .10, .150, 52, .03), (.10, .16, .118, 57, .02), (.16, -.10, .135, 63, .025), (-.06, -.12, .062, 66, .01), (.31, .06, .050, 68, .008)): p.pon(bm_roca(r, s, .78, 3 if r > .1 else 1), 'M_Piedra', T(x, y, z) @ R('Z', s * 13), uv=1.5)
    mata(p, (-.27, -.16, 0), .12, 8, 15, .6); mata(p, (.02, .04, 0), .10, 6, 18, .6); k = mancha(.18, x=-.17, y=.09); pon_mancha(k, .15, x=.10, y=.15); pon_mancha(k, .17, x=.16, y=-.11); pon_mancha(k, .10, x=-.27, y=-.16); return cierra([p, k])

def flor(p, co, r, sem):
    rnd = random.Random(sem); M = Matrix.Translation(co) @ R('Z', rnd.uniform(0, 360)) @ R('X', rnd.uniform(-38, 20)) @ R('Y', rnd.uniform(-25, 25)); bm = bmesh.new(); c = bm.verts.new((0, 0, 0))
    for i in range(5):
        a = 2 * math.pi * i / 5; q = [bm.verts.new((r * k * math.cos(a + d), r * k * math.sin(a + d), r * h)) for k, d, h in ((.80, -.50, .24), (1.02, 0, .32), (.80, .50, .24))]; bm.faces.new((c, q[0], q[1], q[2]))
    p.pon(bm, 'M_Flor', M, uv=1, ao=rnd.uniform(.78, 1)); bolita(p, M @ Vector((0, 0, r * .22)), r * .17, 'M_FlorCentro')

def bugambilia(p, pos, r, n, sem, hojas=26):
    rnd = random.Random(sem); B = Vector(pos)
    for i in range(hojas):
        v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, .9)))).normalized(); M = Matrix.Translation(B + Vector((v.x, v.y, v.z * .85)) * r * .62) @ R('Z', math.degrees(math.atan2(v.y, v.x)) - 90); pon_hoja(p, M, r * .58, r * .30, 25 + 30 * v.z, .4, 'M_HojaClara' if rnd.random() < .4 else 'M_Hoja', ao=.7 + .3 * v.z, filas=(0, .25, .62, 1))
    for i in range(n):
        t = (i + .5) / n; z = 1 - t * .95; a = i * 2.399963; q = math.sqrt(max(0, 1 - z * z)); flor(p, B + Vector((q * math.cos(a), q * math.sin(a), z * .88 + .08)) * r * rnd.uniform(.90, 1.06), r * .27, sem * 100 + i)

def flores():
    p = Pieza('Deco_Flores'); bugambilia(p, (-.10, .08, .02), .20, 26, 3, 30); bugambilia(p, (.20, -.12, .01), .135, 16, 5, 20); mata(p, (-.24, -.20, 0), .13, 8, 7, .6); mata(p, (.24, .20, 0), .12, 7, 8); p.pon(bm_roca(.06, 71, .7), 'M_Piedra', T(.03, -.27, .01), uv=1.6)
    k = mancha(.26, x=-.10, y=.06); pon_mancha(k, .18, x=.20, y=-.13); pon_mancha(k, .12, x=-.24, y=-.20); pon_mancha(k, .11, x=.24, y=.2); return cierra([p, k], .14)

def arbol():
    p = Pieza('Deco_Arbol'); rnd = random.Random(6)
    p.pon(bm_tubo([(0, 0, -.01), (.012, .0, .09), (-.008, .01, .20), (.01, .015, .34)], .034, 7, escala=[1.35, 1, .85, .6]), 'M_Rama', uv=2)
    for a in (20, 150, 265): p.pon(bm_tubo([(0, 0, .20), (.07 * math.cos(math.radians(a)), .07 * math.sin(math.radians(a)), .29), (.13 * math.cos(math.radians(a)), .13 * math.sin(math.radians(a)), .36)], .016, 5, escala=[1, .8, .5]), 'M_Rama', uv=2)
    for cx, cy, cz, r, n in ((-.145, .03, .40, .130, 40), (.150, .06, .42, .125, 38), (.02, -.115, .37, .125, 38), (-.06, .13, .50, .130, 36), (.05, .00, .575, .135, 44)):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * .82); p.pon(bm, 'M_Hoja', T(cx, cy, cz) @ S(1, 1, .85), uv=3, ao=lambda c: .22 + .25 * max(0, (c.z - cz) / r), sin_filo=True)
        for i in range(n):
            t = (i + .5) / n; z = 1 - 1.55 * t; a = i * 2.399963 + cx * 9; q = math.sqrt(max(0, 1 - z * z)); v = Vector((q * math.cos(a), q * math.sin(a), z)); L = r * rnd.uniform(.50, .66); luz = max(0, min(1, .25 + .75 * z))
            M = Matrix.Translation(Vector((cx, cy, cz)) + Vector((v.x, v.y, v.z * .85)) * r * .80) @ R('Z', rnd.uniform(0, 360) if z > .55 else math.degrees(a) - 90 + rnd.uniform(-65, 65)); pon_hoja(p, M, L, L * .60, rnd.uniform(-5, 30) + 22 * max(0, z), .40, 'M_HojaClara' if rnd.random() < luz else 'M_Hoja', ao=.50 + .50 * luz, filas=(0, .30, .68, 1))
    mata(p, (.21, -.20, 0), .12, 7, 4); mata(p, (-.20, -.16, 0), .09, 6, 12, .7); p.pon(bm_roca(.055, 29, .7), 'M_Piedra', T(-.10, -.23, .008), uv=1.6)
    k = mancha(.30, 1.05, .95, 0, .02); pon_mancha(k, .11, x=.21, y=-.2); return cierra([p, k], .2, .95)

# ---- casa
def faldon(p, x0, x1, y0, z0, y1, z1, cols, filas, sem):
    """tejas de barro una a una sobre un faldon que baja de (y1,z1) cumbrera a (y0,z0) alero"""
    rnd = random.Random(sem); dx = (x1 - x0) / cols; V = Vector((0, y0 - y1, z0 - z1)); L = V.length; pend = math.degrees(math.atan2(z1 - z0, abs(y1 - y0))); sur = y0 < y1; lt = L / filas
    for c in range(cols):
        for f in range(filas):
            u = (f + .5) / filas; C = Vector((x0 + dx * (c + .5), y1, z1)) + V * u; r = dx * .60; bm = bmesh.new(); n = 5; a = []; b = []; a2 = []
            for i in range(n + 1):
                g = math.pi * i / n; a.append(bm.verts.new((r * math.cos(g), -lt * .62, r * .80 * math.sin(g) + .006))); b.append(bm.verts.new((r * .82 * math.cos(g), lt * .56, r * .60 * math.sin(g) - .004))); a2.append(bm.verts.new((r * .78 * math.cos(g), -lt * .62, r * .58 * math.sin(g) + .004)))
            for i in range(n): bm.faces.new((a[i], b[i], b[i + 1], a[i + 1])); bm.faces.new((a[i + 1], a2[i + 1], a2[i], a[i]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            if sum((q.normal.z for q in bm.faces[:]), 0) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
            M = Matrix.Translation(C) @ (Matrix() if sur else R('Z', 180)) @ R('X', pend) @ R('Z', rnd.uniform(-1.6, 1.6)); t = rnd.uniform(.72, 1.0)
            p.pon(bm, 'M_Teja', M, uv=2.2, ao=t, desfase=(rnd.random(), rnd.random()))
    bm = bmesh.new(); q = [bm.verts.new(v) for v in ((x0, y0, z0 - .004), (x1, y0, z0 - .004), (x1, y1, z1 - .004), (x0, y1, z1 - .004))]; bm.faces.new(q if sur else q[::-1]); p.pon(bm, 'M_Teja', uv=2, ao=.45)

def ventana_arco(p, x, y, z, w, h, con_marco=True, puerta=False):
    """ventana o puerta con arco, mirando al sur (-Y); z = base"""
    r = w / 2; pts = [(-r, 0), (r, 0)] + [(r * math.cos(math.pi * i / 8), h - r + r * math.sin(math.pi * i / 8)) for i in range(9)]; M = T(x, y, z) @ R('X', 90); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, b, .002)) for a, b in pts]); bmesh.ops.triangulate(bm, faces=[f])
    if puerta: p.pon(bm, 'M_MaderaOscura', M, uv=lambda co, n: ((co.z - z) * 2, (co.x - x) * 3 + .5)); p.pon(bm_caja(w * .60, h * .30, .004, .002, 1), 'M_VentanaLuz', M @ T(0, h * .66, .004), uv=lambda co, n: ((co.x - x) / w + .5, (co.z - z) / h)); bolita(p, (x + w * .33, y - .012, z + h * .42), .006, 'M_BordeParada')
    else: p.pon(bm, 'M_VentanaLuz', M, uv=lambda co, n: ((co.x - x) / w + .5, (co.z - z) / h))
    cont = [M @ Vector((a, b, .006)) for a, b in pts[1:] + pts[:1]]; p.pon(bm_tubo(cont, .0075, 4, cerrado=True), 'M_MaderaOscura', uv=2)
    if not puerta:
        for q in (-r * .02,): p.pon(bm_caja(.0065, h, .006), 'M_MaderaOscura', M @ T(0, h / 2, .006), uv=2)
        for k in (.36, .68): p.pon(bm_caja(w, .0065, .006), 'M_MaderaOscura', M @ T(0, h * k, .006), uv=2)
        p.pon(bm_caja(w + .035, .012, .022, .003, 1), 'M_ZocaloRojo', M @ T(0, -.006, .010), uv=2)

def maceta(p, x, y, r, sem, z=0):
    p.pon(bm_torno([(r * .62, 0), (r * .86, r * 1.0), (r * 1.02, r * 1.02), (r * 1.02, r * 1.28), (r * .84, r * 1.28), (r * .80, r * 1.05), (0, r * 1.05)], 10), 'M_Barro', T(x, y, z)); bugambilia(p, (x, y, z + r * 1.35), r * 1.55, 14, sem, 14)

def casita():
    import r13_carretera as C
    p = Pieza('Deco_Casita'); x0, x1, y0, y1, h = -.335, .325, -.075, .155, .50; zc = .640; yc = (y0 + y1) / 2
    # anden de ladrillo con bordillo
    p.pon(bm_caja(.80, .56, .030, .010, 1), 'M_Ladrillo', T(-.005, .00, .014), uv=lambda co, n: (co.x * 2.1, (co.y if abs(n.z) > .5 else co.z) * 2.1), ao=1)
    p.pon(bm_anillo(contorno_redondo(.83, .59, .02, 1), [(-.004, 0), (0, .026), (.004, .034), (.018, .034), (.022, .029)]), 'M_Bordillo', T(-.005, .00, 0), uv=1, ao=.72)
    # muros con hastiales, zocalo y esquinas
    bm = bmesh.new(); A = [bm.verts.new(v) for v in ((x0, y0, 0), (x1, y0, 0), (x1, y0, h), (x0, y0, h))]; bm.faces.new(A); B = [bm.verts.new(v) for v in ((x1, y1, 0), (x0, y1, 0), (x0, y1, h), (x1, y1, h))]; bm.faces.new(B); c1 = bm.verts.new((x1, yc, zc - .02)); c0 = bm.verts.new((x0, yc, zc - .02)); bm.faces.new((A[1], B[0], B[3], c1, A[2])); bm.faces.new((B[1], A[0], A[3], c0, B[2])); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); p.pon(bm, 'M_Pared', uv=1.4)
    p.pon(bm_caja(x1 - x0 + .012, y1 - y0 + .012, .085, .004, 1), 'M_ZocaloRojo', T((x0 + x1) / 2, yc, .060), uv=1.4)
    # tejado
    faldon(p, x0 - .050, x1 + .050, y0 - .038, h - .028, yc, zc, 14, 4, 3); faldon(p, x0 - .050, x1 + .050, y1 + .038, h - .028, yc, zc, 14, 3, 4)
    for i in range(11): x = x0 - .03 + (x1 - x0 + .06) * i / 10; p.pon(bm_torno([(.026, -.036), (.030, .036)], 5, math.pi), 'M_Teja', T(x, yc, zc + .002) @ R('Z', 90) @ R('X', 90), uv=2.2, ao=.82 + .18 * ((i * 7) % 5) / 4, desfase=(i * .37, 0))
    p.pon(bm_caja(x1 - x0 + .115, .014, .020, .003, 1), 'M_MaderaOscura', T((x0 + x1) / 2, y0 - .031, h - .034), uv=2)
    for i in range(8): p.pon(bm_caja(.014, .042, .014), 'M_MaderaOscura', T(x0 + (x1 - x0) * (i + .5) / 8, y0 - .018, h - .026), uv=2)
    # chimenea
    p.pon(bm_caja(.070, .070, .15, .005, 1), 'M_Pared', T(.19, yc + .05, zc - .005), uv=1.4); p.pon(bm_caja(.092, .092, .018, .005, 1), 'M_Teja', T(.19, yc + .05, zc + .077), uv=2); p.pon(bm_caja(.046, .046, .010), 'M_Hierro', T(.19, yc + .05, zc + .085), ao=.5)
    # fachada
    ventana_arco(p, -.185, y0 - .004, .145, .170, .265); ventana_arco(p, .225, y0 - .004, .145, .140, .255); ventana_arco(p, .035, y0 - .008, .030, .140, .375, puerta=True)
    for x in (x0 - .012, x1 + .012): p.pon(bm_torno([(.030, 0), (.030, .045), (.021, .052), (.019, .062), (.016, h - .080), (.023, h - .068), (.027, h - .050), (.027, h - .040)], 8), lambda f: 'M_AzulColonial' if f.calc_center_median().z > .048 else 'M_Bordillo', T(x, y0 - .030, .020), uv=1)
    # farol de pared, maceta, banca y escalon
    p.pon(bm_tubo([(.128, y0, .372), (.128, y0 - .036, .382), (.128, y0 - .044, .368)], .004, 4), 'M_Hierro'); C.farolito(p, .128, y0 - .048, .245, 1.25)
    p.pon(bm_caja(.15, .05, .018, .005, 1), 'M_Piedra', T(.03, y0 - .030, .034), uv=2)
    maceta(p, -.315, -.205, .046, 11, .028); maceta(p, .315, -.200, .048, 12, .028)
    k = Pieza('Contacto'); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); a = [bm.verts.new((x - .005, y, .0022)) for x, y in contorno_redondo(.83, .59, .02, 2)]; b = [bm.verts.new((x - .005, y, .0022)) for x, y in contorno_redondo(.95, .71, .08, 2)]
    for i in range(len(a)):
        j = (i + 1) % len(a); f = bm.faces.new((b[i], b[j], a[j], a[i]))
        for l, v in zip(f.loops, (.98, .98, .03, .03)): l[luv].uv = (.5, v)
    k.pon(bm, 'M_Contacto', uv=None); return cierra([p, k], .13, .75, .42)

def derrumbe():
    p = Pieza('Deco_Derrumbe'); rnd = random.Random(8); bm = bmesh.new(); N = 14; la = None
    from mathutils import noise as nz
    def noise(a, b): return nz.noise(Vector((a, b, 3.1)))
    def alt(x, y):
        d = math.hypot(x / .45, (y - .02) / .42); b = max(0, 1 - d ** 2.2); return .17 * b ** 1.1 * (1 + .30 * noise(x * 6, y * 6)) + .001
    n = 30; ant = None; cen = bm.verts.new((0, .02, alt(0, .02)))
    for k in range(1, 9):
        u = k / 8; ar = []
        for i in range(n): g = 2 * math.pi * i / n; w = u * (1 + .07 * u * noise(math.cos(g) * 2.2, math.sin(g) * 2.2) + .04 * u * math.sin(g * 5)); x = math.cos(g) * .45 * w; y = .02 + math.sin(g) * .42 * w; ar.append(bm.verts.new((x, y, alt(x, y) if k < 8 else .0)))
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((cen, ar[i], ar[j]) if ant is None else (ant[i], ar[i], ar[j], ant[j]))
        ant = ar
    p.pon(bm, 'M_Tierra', uv=1.0)
    for i in range(15):
        a = rnd.uniform(0, 6.283); d = rnd.uniform(.05, .40); x = math.cos(a) * d; y = .04 + math.sin(a) * d * .85; r = rnd.uniform(.035, .10) * (1.1 - d)
        if y < -.19 and abs(x) < .33: continue
        p.pon(bm_roca(r, 200 + i, .8, 2 if r > .055 else 1), 'M_Piedra', T(x, y, max(0, alt(x, y)) + r * .15) @ R('Z', rnd.uniform(0, 360)), uv=1.6, desfase=(rnd.random(), rnd.random()))
    p.pon(bm_roca(.135, 77, .85, 3), 'M_Piedra', T(.10, .12, .13), uv=1.4); p.pon(bm_tubo([(-.34, .22, .05), (-.12, .13, .165), (.02, .10, .15)], .022, 6, escala=[1, .9, .6]), 'M_Rama', uv=2); mata(p, (-.33, .18, .03), .12, 7, 6); mata(p, (.33, .24, .02), .11, 6, 7)
    # barrera de obra: dos patas en A, dos tablas a rayas y baliza
    for x in (-.24, .24):
        for s in (-1, 1): p.pon(bm_tubo([(x, -.27 + s * .055, .002), (x, -.27 + s * .006, .215)], .011, 4), 'M_MaderaOscura', uv=2)
    for z, al in ((.172, .062), (.092, .046)):
        n = 8; w = .60 / n
        for i in range(n):
            bm = bmesh.new(); x = -.30 + w * i; d = al * .5; y = -.292; e = .018
            f = [(x + (d if True else 0) * 0, 0), (x + w, 0), (x + w, al), (x, al)]; c = [bm.verts.new((a, yy, z - al / 2 + b)) for yy in (y, y + e) for a, b in f]
            bm.faces.new((c[0], c[1], c[2], c[3])); bm.faces.new((c[3], c[2], c[6], c[7]))
            if i == 0: bm.faces.new((c[4], c[0], c[3], c[7]))
            if i == n - 1: bm.faces.new((c[1], c[5], c[6], c[2]))
            bm.faces.new((c[5], c[4], c[7], c[6])); p.pon(bm, 'M_BarreraRoja' if i % 2 == 0 else 'M_BarreraBlanca', uv=1, liso=False)
    for x in (-.24, .24): p.pon(bm_cilindro(.020, .023, .012, 8), 'M_Hierro', T(x, -.27, .222)); p.pon(bm_torno([(.018, 0), (.019, .016), (.013, .030), (0, .035)], 8), 'M_FaroNaranja', T(x, -.27, .227))
    for i in range(16):                                      # cascotes que rompen el borde
        g = 2 * math.pi * i / 16 + rnd.uniform(-.12, .12); x = math.cos(g) * .445; y = .02 + math.sin(g) * .415
        if y < -.2 and abs(x) < .3: continue
        p.pon(bm_roca(rnd.uniform(.018, .034), 400 + i, .7, 1), 'M_Piedra', T(x, y, .004), uv=2)
    k = mancha(.53, 1, .94, 0, .015, 28); return cierra([p, k], .16)

# ------------------------------------------------------------------ marcadores (inclinados 28 grados hacia atras: en la camara del juego se ven de frente, sin achatar)
INCL = 28.1
def frente(x=0, y=0, z=0): return T(x, y, z) @ R('X', 90 - INCL)     # plano local XY -> placa que mira a la camara; +Z local hacia el jugador

def extruye(cont, g, bisel, zc=0, simple=False):
    """placa con canto redondeado a partir de un contorno CCW (plano XY), centrada en zc"""
    if simple: per = [(0, -g / 2), (0, g / 2 - bisel), (bisel, g / 2)]
    else: per = [(bisel, -g / 2), (bisel * .3, -g / 2 + bisel * .3), (0, -g / 2 + bisel), (0, g / 2 - bisel), (bisel * .12, g / 2 - bisel * .45), (bisel * .45, g / 2 - bisel * .12), (bisel, g / 2)]
    bm = bm_anillo(cont, [(d, z + zc) for d, z in per]); n = len(cont); vs = bm.verts[:]; f = bm.faces.new(vs[-n:]); bmesh.ops.triangulate(bm, faces=[f]); return bm

def pin():
    p = Pieza('Pin_Meta'); Rr = .255; yc = .60; M = frente(0, 0, .012)
    # gota: circulo + tangentes a la punta
    a = math.asin(Rr / yc); pts = []; n = 26
    b0 = -a; b1 = math.pi + a
    for i in range(n + 1): q = b0 + (b1 - b0) * i / n; pts.append((Rr * math.cos(q), yc + Rr * math.sin(q)))
    P0 = Vector(pts[-1]); 
    for t in (.35, .70, .93): pts.append(tuple(P0.lerp(Vector((-.006, .012)), t)))
    pts += [(0, 0)] 
    P1 = Vector(pts[0])
    for t in (.07, .30, .65): pts.append(tuple(Vector((.006, .012)).lerp(P1, t)))
    p.pon(extruye(pts, .085, .026), 'M_PinMenta', M, uv=1)
    # aro en relieve y bandera ondeando
    aro = [(math.cos(2 * math.pi * i / 28) * (Rr - .040), yc + math.sin(2 * math.pi * i / 28) * (Rr - .040), .043) for i in range(28)]; p.pon(bm_tubo(aro, .0065, 4, cerrado=True), 'M_PinOscuro', M, uv=1)
    p.pon(bm_tubo([(-.112, yc - .150, .060), (-.112, yc + .140, .060)], .0135, 8), 'M_PinOscuro', M); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.020); p.pon(bm, 'M_PinOscuro', M @ T(-.112, yc + .148, .060))
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); nx, ny = 12, 3; V = [[bm.verts.new((-.100 + .240 * i / nx, yc - .040 + .165 * j / ny + .016 * math.sin(i / nx * 5.2), .062 + .016 * math.sin(i / nx * 6.0))) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
            for l, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[luv].uv = (u / nx, v / ny)
    q = bm.copy(); p.pon(bm, 'M_Bandera', M, uv=None); bmesh.ops.solidify(q, geom=q.faces[:], thickness=.012); p.pon(q, 'M_PinOscuro', M @ T(.002, yc * .0 - .006, -.0055), uv=1)
    o = p.objeto(40); hornear_ao([o], dist=.06, fuerza=.6, minimo=.5); k = mancha(.13, 1, .8, 0, 0).objeto(); hornear_ao([k]); return [o, k]

def parada():
    import r13_carretera as C
    p = Pieza('Parada'); ZD = .500
    p.pon(bm_torno([(.074, 0), (.074, .012), (.064, .020), (.044, .024), (.034, .036), (.030, .046)], 14), 'M_Piedra', uv=2); p.pon(bm_torno([(.031, .042), (.044, .048), (.044, .056), (.034, .060)], 12), 'M_BordeParada')
    p.pon(bm_torno([(.040, .058), (.062, .072), (.070, .098), (.064, .128), (.046, .152), (.034, .160)], 12), 'M_FarolLuz')      # globo de vidrio: la luz que guia, visible desde arriba
    for i in range(6): g = math.radians(30 + 60 * i); p.pon(bm_tubo([(r * math.cos(g), r * math.sin(g), z) for r, z in ((.043, .057), (.065, .071), (.0735, .098), (.067, .130), (.047, .156))], .0034, 3), 'M_Hierro')
    p.pon(bm_torno([(.044, .154), (.045, .162), (.028, .176), (.016, .186), (.0135, .200), (.0135, ZD)], 10), 'M_Hierro'); p.pon(bm_torno([(.0145, .226), (.022, .234), (.022, .244), (.0145, .252)], 10), 'M_BordeParada')
    M = frente(0, -.010, ZD); r = .180; n = 32; cont = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    p.pon(extruye(cont, .040, .010), 'M_BordeParada', M); cont2 = [(x * .86, y * .86) for x, y in cont]; p.pon(extruye(cont2, .030, .006, .010, True), 'M_DiscoParada', M)
    o = p.objeto(40); hornear_ao([o], dist=.08, fuerza=.8, suelo=0); k = mancha(.13).objeto(); hornear_ao([k]); return [o, k]

PIEZAS = {'Pin_Meta': pin, 'Parada': parada, 'Deco_Cafetal_A': cafetal_a, 'Deco_Cafetal_B': cafetal_b, 'Deco_Roca_A': roca_a, 'Deco_Roca_B': roca_b, 'Deco_Flores': flores, 'Deco_Arbol': arbol, 'Deco_Casita': casita, 'Deco_Derrumbe': derrumbe}

if __name__ == '__main__':
    import r13_carretera as C
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    limpiar(); escribir_json()
    for i, (n, f) in enumerate(PIEZAS.items()):
        if arg and n not in arg: continue
        ob = f(); zm = max((o.matrix_world @ v.co).z for o in ob for v in o.data.vertices); exportar(n, ob); print(f'R13   altura {n} = {zm:.3f}'); c = C.coleccion(n, ob); off = Vector(((i % 5) * 1.3, -(i // 5) * 1.4, 0)); c.instance_offset = off
        for o in ob: o.name = n + '.' + o.name if o.name != n else n; o.location += off
    if not arg: guardar_blend('R13_Deco')
