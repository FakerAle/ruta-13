# -*- coding: utf-8 -*-
"""Bloque E, paisajes de las temporadas que se compran: 2 «Hasta el mar» (Caribe), 3 «La saca del correo» (paramo) y 4 «La ruta nueva» (la Tatacoa).
Uso: Blender -b -P r13_temporadas.py -- [pieza...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_deco import *
from r13_fase2 import tejado, cumbrera, rz, ruidof, mezcla, fin, moldura_arco, arco_pts, penasco, columna, ventanal, puerta_doble, banca, farol_colgante, palma
import r13_tablero2 as T2
from r13_tablero2 import hacer, base_isla, cuerpo_casa, ventanita, balcon, portal, chimenea, mini_palma
import r13_terror as Te
from r13_terror import rama_
from r13_flota import suave
PI2 = 2 * math.pi
def pasto_seco(p, x, y, z, r, n, sem, mat='M_PajaSeca'): Te.pasto_seco(p, x, y, z, r, n, sem, mat)

# ------------------------------------------------------------------ comunes
def paja(p, A0, A1, B0, B1, filas=5, sem=1, paso=.050, vuela=.022, grueso=.016):
    """faldon de palma: capas de flecos que se montan; alero A0->A1, cumbrera B0->B1"""
    A0, A1, B0, B1 = map(Vector, (A0, A1, B0, B1)); rnd = random.Random(sem); ex = (A1 - A0).normalized(); up = (B0 - A0) - ex * (B0 - A0).dot(ex); L = up.length; ey = up.normalized(); n = ex.cross(ey); W = (A1 - A0).length; b0, b1 = (B0 - A0).dot(ex), (B1 - A0).dot(ex)
    P = lambda u, t: A0 + ex * mezcla(mezcla(0, b0, t), mezcla(W, b1, t), u) + ey * L * t; bm = bmesh.new(); bm.faces.new([bm.verts.new(v - n * .004) for v in (A0, A1, B1, B0)] if (B1 - B0).length > .002 else [bm.verts.new(v - n * .004) for v in (A0, A1, B0)]); p.pon(bm, 'M_Paja', uv=lambda co, nn: ((co - A0).dot(ex) * 1.6, (co - A0).dot(ey) * 1.6), ao=.55)
    for f in range(filas):
        t0, t1 = f / filas, min(1, (f + 1.35) / filas); w = (P(1, t0) - P(0, t0)).length; k = max(2, round(w / paso)); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); d0 = rnd.random(); ab = []
        for i in range(k + 1):
            u = i / k; q = vuela * rnd.uniform(.3, 1.35) if f else vuela * rnd.uniform(.8, 1.7); lo = P(u, t0) - ey * q + n * (grueso * 1.15) + Vector((0, 0, -.004)); ab.append((bm.verts.new(P(u, t1) + n * .003), bm.verts.new(P(u, t0) + n * grueso * 1.25), bm.verts.new(lo), bm.verts.new(lo - n * grueso * .9 + ey * .006)))
        for i in range(k):
            for j, (va, vb) in enumerate(((.30, .06), (.06, 0), (0, -.02))):
                q = (ab[i][j], ab[i][j + 1], ab[i + 1][j + 1], ab[i + 1][j]); g = bm.faces.new(q)
                for l, (uu, vv) in zip(g.loops, ((i, va), (i, vb), (i + 1, vb), (i + 1, va))): l[luv].uv = (uu * paso * 1.8 + d0, vv * 1.5 + d0)
        zo = {}; p.pon(bm, 'M_Paja', uv=None, ao=lambda co, zo=zo, f=f: zo.setdefault(round((co - A0).dot(ex) / paso), rnd.uniform(.80, 1)))
def paja_cono(p, c, R_, h, filas=5, sem=1, n=20, vuela=.022):
    """sombrero de palma redondo"""
    c = Vector(c); rnd = random.Random(sem); rr = lambda t: R_ * (1 - t) ** .92 + .004; zz = lambda t: h * t ** .95
    p.pon(bm_torno([(R_ * .97, -.004), (0, h * .80)], n), 'M_Paja', Matrix.Translation(c), uv=2, ao=.5)
    for f in range(filas):
        t0, t1 = f / filas, min(1, (f + 1.4) / filas); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []; m = max(9, round(n * (1 - t0 * .55)))
        for i in range(m):
            a = PI2 * i / m + f * .4; d = Vector((math.cos(a), math.sin(a), 0)); q = vuela * rnd.uniform(.4, 1.5); A.append((bm.verts.new(c + d * rr(t1) + Vector((0, 0, zz(t1) + .003))), bm.verts.new(c + d * rr(t0) + Vector((0, 0, zz(t0) + .018))), bm.verts.new(c + d * (rr(t0) + q) + Vector((0, 0, zz(t0) + .012 - q * .8))), bm.verts.new(c + d * (rr(t0) + q * .6 - .006) + Vector((0, 0, zz(t0) - .006 - q * .5)))))
        for i in range(m):
            b = A[(i + 1) % m]
            for j, (va, vb) in enumerate(((.30, .06), (.06, 0), (0, -.02))):
                g = bm.faces.new((A[i][j], A[i][j + 1], b[j + 1], b[j]))
                for l, (uu, vv) in zip(g.loops, ((i, va), (i, vb), (i + 1, vb), (i + 1, va))): l[luv].uv = (uu * .11 + f * .3, vv * 1.5 + f * .2)
        zo = {}; p.pon(bm, 'M_Paja', uv=None, ao=lambda co, zo=zo: zo.setdefault(round(math.atan2(co.y, co.x) * m / PI2), rnd.uniform(.80, 1)))
    p.pon(bm_torno([(.020, -.03), (.026, 0), (.012, .030), (0, .034)], 8), 'M_Paja', Matrix.Translation(c + Vector((0, 0, h))), uv=2)
def fronda(p, K, az, L, alza, cae, m, rnd, ao=1, mat='M_HojaCoco', r=.0065, tuerce=0):
    """hoja de palma de coco: nervio arqueado y foliolos que cuelgan"""
    M = Matrix.Translation(K) @ rz(az); P = [Vector((L * u * (1 - .10 * u), tuerce * L * u * u, L * (alza * u - cae * u * u))) for u in (k / m for k in range(m + 1))]; p.pon(bm_tubo(P, r, 3, escala=[1.4 - 1.1 * k / m for k in range(m + 1)]), mat, M, uv=2, ao=ao * .9); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap')
    for k in range(1, m + 1):
        u = k / m; ll = L * .42 * math.sin(math.pi * min(1, .12 + .84 * u)) ** .7 + .015; T0 = (P[k] - P[k - 1]).normalized(); w = L / m * .40
        for s in (-1, 1):
            d = (T0 * .60 + Vector((0, s, 0)) * .80 + Vector((0, 0, -.32 - .24 * u))).normalized(); a, b = bm.verts.new(P[k] - T0 * w), bm.verts.new(P[k] + T0 * w * .5); md = P[k] + d * ll * .55 + Vector((0, 0, .010)); c, c2 = bm.verts.new(md + T0 * w * .75), bm.verts.new(md - T0 * w * .75); e = bm.verts.new(P[k] + d * ll + Vector((0, 0, -ll * .24)))
            for q, uvs in (((a, b, c, c2), ((.5, 0), (.6, 0), (.8, .5), (.4, .5))), ((c2, c, e), ((.4, .5), (.8, .5), (.5, 1)))):
                f = bm.faces.new(q if s > 0 else q[::-1])
                for l, v in zip(f.loops, uvs if s > 0 else uvs[::-1]): l[luv].uv = v
    bm.normal_update(); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.z < 0]); p.pon(bm, mat, M, uv=None, ao=ao * rnd.uniform(.85, 1))
def palma_coco(p, x, y, z, alto, sem, inc=(.25, -.10), frondas=14, L=.43, r=.034, cocos=5, m=8, lados=8):
    """tronco anillado que se inclina y se endereza, penacho abierto y racimo de cocos"""
    rnd = random.Random(sem); N = 15; eje = lambda t: Vector((x + inc[0] * math.sin(t * 1.9) * t ** .5, y + inc[1] * math.sin(t * 1.9) * t ** .5, z + alto * t)); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []
    for i in range(N * 2 + 1):
        t = i / (N * 2); c = eje(t); q = r * (1 - .36 * t + .65 * math.exp(-t * 16)) * (1.09 if i % 2 else .95); A.append([(bm.verts.new(c + Vector((math.cos(PI2 * j / lados), math.sin(PI2 * j / lados), 0)) * q), j / lados, alto * t * 1.6) for j in range(lados + 1)])
    for a, b in zip(A[::1], A[1:]):
        for j in range(lados):
            q = (a[j], a[j + 1], b[j + 1], b[j]); f = bm.faces.new([v[0] for v in q])
            for l, v in zip(f.loops, q): l[luv].uv = (v[1], v[2])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0002); p.pon(bm, 'M_TroncoPalma', uv=None); K = eje(1)
    p.pon(bm_torno([(r * .7, -.05), (r * 1.05, -.02), (r * .8, .02), (0, .05)], 7), 'M_HojaCoco', Matrix.Translation(K), uv=2, ao=.8)
    for i in range(frondas): t = i / (frondas - 1); fronda(p, K + Vector((0, 0, .012)), i * 137.5 + rnd.uniform(-9, 9), L * rnd.uniform(.88, 1.08) * (1 - .22 * t), mezcla(-.02, 1.25, t ** 1.3), mezcla(.66, .58, t), m, rnd, mezcla(.62, 1, min(1, t * 1.6)), tuerce=rnd.uniform(-.12, .12))
    for i in range(cocos): a = PI2 * i / cocos + .3; b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=8, v_segments=6, radius=r * rnd.uniform(.72, .86)); p.pon(b, 'M_Coco' if i % 2 else 'M_HojaCoco', Matrix.Translation(K + Vector((math.cos(a) * r * 1.25, math.sin(a) * r * 1.25, -.030 - .012 * (i % 2)))) @ S(1, 1, 1.15), uv=2, sin_filo=True)
    return K
def copa(p, c, r, n, sem, mats=('M_Hoja', 'M_HojaClara')):
    """bola de hojas: corazon oscuro y hojas por fuera que se aclaran arriba"""
    rnd = random.Random(sem); cx, cy, cz = c; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * .80); p.pon(bm, mats[0], T(*c) @ S(1, 1, .80), uv=3, ao=lambda q: .24 + .25 * max(0, (q.z - cz) / r), sin_filo=True)
    for i in range(n):
        z = 1 - 1.5 * (i + .5) / n; a = i * 2.399963 + cx * 9; q = math.sqrt(max(0, 1 - z * z)); v = Vector((q * math.cos(a), q * math.sin(a), z)); L = r * rnd.uniform(.52, .68); luz_ = max(0, min(1, .25 + .75 * z))
        pon_hoja(p, Matrix.Translation(Vector(c) + Vector((v.x, v.y, v.z * .80)) * r * .78) @ R('Z', rnd.uniform(0, 360) if z > .55 else math.degrees(a) - 90 + rnd.uniform(-65, 65)), L, L * .72, rnd.uniform(-5, 30) + 22 * max(0, z), .40, mats[1] if rnd.random() < luz_ else mats[0], ao=.50 + .50 * luz_, filas=(0, .30, .70, 1))
def estrella_mar(p, x, y, z, r, giro=0, mat='M_EstrellaMar'):
    bm = bmesh.new(); c = bm.verts.new((0, 0, r * .30)); A = [bm.verts.new((r * (1 if i % 2 == 0 else .42) * math.cos(PI2 * i / 10), r * (1 if i % 2 == 0 else .42) * math.sin(PI2 * i / 10), r * (.04 if i % 2 == 0 else .12))) for i in range(10)]; [bm.faces.new((c, A[i], A[(i + 1) % 10])) for i in range(10)]; p.pon(bm, mat, T(x, y, z) @ rz(giro))
def caracol(p, x, y, z, r, giro=0):
    """caracol de mar: espira que se abre"""
    P = []; e = []
    for i in range(20): t = i / 19; a = t * 4.2 * math.pi; q = r * .62 * (1 - t) ** 1.2; P.append((q * math.cos(a), r * (1.15 * t - .25), q * math.sin(a) + r * .45)); e.append(max(.10, (1 - t) ** .9))
    p.pon(bm_tubo(P, r * .52, 7, escala=e), 'M_Caracol', T(x, y, z) @ rz(giro), uv=2, sin_filo=True)
def tina(p, x, y, r, mat='M_Barro', z=0, borde=None):
    """tinaja de barro"""
    p.pon(bm_torno([(r * .50, 0), (r * .92, r * .55), (r * 1.0, r * 1.0), (r * .80, r * 1.50), (r * .55, r * 1.72), (r * .66, r * 1.90), (r * .50, r * 1.90), (r * .44, r * 1.60), (0, r * 1.5)], 12), mat, T(x, y, z), uv=2)
    if borde: p.pon(bm_torno([(r * .99, r * .86), (r * 1.03, r * .92), (r * 1.03, r * 1.04), (r * .98, r * 1.10)], 12), borde, T(x, y, z), uv=2)
def bombillos(p, A, B, cm, n, mats=('M_Bombillo', 'M_FaroNaranja'), r=.0090):
    A, B = Vector(A), Vector(B); f = lambda t: A.lerp(B, t) - Vector((0, 0, cm * 4 * t * (1 - t))); p.pon(bm_tubo([f(i / 10) for i in range(11)], .0022, 3), 'M_Caucho')
    for i in range(n): b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=r); p.pon(b, mats[i % len(mats)], Matrix.Translation(f((i + .5) / n) - Vector((0, 0, r * 1.1))), sin_filo=True)
def banderines(p, A, B, cm, n, mats, h=.034):
    A, B = Vector(A), Vector(B); f = lambda t: A.lerp(B, t) - Vector((0, 0, cm * 4 * t * (1 - t))); p.pon(bm_tubo([f(i / 10) for i in range(11)], .0018, 3), 'M_PintaBlanca')
    for i in range(n): a, b = f((i + .08) / n), f((i + .92) / n); bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in (a, b, (a + b) / 2 + Vector((0, -.004, -h)))]); p.pon(bm, mats[i % len(mats)], uv=1, sin_filo=True)
def patio(p, mat, uv=2.0, borde='M_Bordillo'):
    """la misma huella de la Terminal"""
    p.pon(bm_caja(2.30, .86, .040, .008, 1, 10), mat, T(0, -.13, .021), uv=lambda co, n: (co.x * uv, (co.y if abs(n.z) > .5 else co.z) * uv)); p.pon(bm_anillo(contorno_redondo(2.34, .90, .05, 3), [(-.006, 0), (0, .034), (.006, .046), (.026, .046), (.032, .040)]), borde, T(0, -.13, 0), uv=1); p.pon(bm_caja(.62, .10, .026, .008, 1), borde, T(0, -.60, .012), uv=1)
def cuatro_aguas(p, ex, ys, yn, za, yr, zr, xr, ancho=.054, largo=.085, xc=0, f=tejado, **k):
    """faldones norte, sur, este y oeste; con xr = ex queda a dos aguas"""
    a, b = xc - ex, xc + ex; c, d = xc - xr, xc + xr; f(p, (a, ys, za), (b, ys, za), (c, yr, zr), (d, yr, zr), sem=3, **k); f(p, (b, yn, za), (a, yn, za), (d, yr, zr), (c, yr, zr), sem=4, **k)
    if xr < ex - .02: f(p, (b, ys, za), (b, yn, za), (d, yr, zr), (d, yr + .001, zr), sem=5, **k); f(p, (a, yn, za), (a, ys, za), (c, yr + .001, zr), (c, yr, zr), sem=6, **k)

# ------------------------------------------------------------------ temporada 2: hasta el mar
def palma_coco_a():
    p = Pieza('Palma_Coco_A'); palma_coco(p, -.10, .04, -.01, .92, 3, (.18, -.06), 14, .375); rnd = random.Random(2)
    for x, y, r in ((.16, -.20, .030), (.235, -.15, .026)): b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=9, v_segments=6, radius=r); p.pon(b, 'M_Coco', T(x, y, r * .75) @ S(1, 1, .92), uv=2, sin_filo=True)
    for i, (x, y, r) in enumerate(((-.20, -.06, .11), (-.02, .14, .10))): pasto_seco(p, x, y, 0, r, 9, 20 + i, 'M_Brizna')
    caracol(p, -.17, -.22, .002, .030, 35); return fin(p, .16, .8, .42, 50, rayos=28)
def palma_coco_b():
    """dos palmas de la misma cepa que se abren"""
    p = Pieza('Palma_Coco_B'); palma_coco(p, -.03, .03, -.01, 1.00, 8, (-.17, .06), 12, .345, .032, 4, 7); palma_coco(p, .05, -.02, -.01, .66, 15, (.20, -.11), 11, .30, .028, 4, 7)
    for i, (x, y, r) in enumerate(((-.16, -.10, .12), (.14, .10, .10), (.02, -.18, .10))): pasto_seco(p, x, y, 0, r, 9, 30 + i, 'M_Brizna')
    estrella_mar(p, -.20, -.22, .004, .036, 15); return fin(p, .16, .8, .42, 50, rayos=28)
def mangle():
    """mangle rojo: raices en zancos que se abren sobre el agua y copa verde brillante"""
    p = Pieza('Mangle'); rnd = random.Random(7); tr = [Vector(v) for v in ((.00, .00, .21), (.015, .005, .31), (-.005, .015, .42), (.01, .02, .52))]; rama_(p, tr, .040, .026, 8, 'M_Rama')
    for i in range(11):
        a = PI2 * i / 11 + rnd.uniform(-.2, .2); d = Vector((math.cos(a), math.sin(a), 0)); q = rnd.uniform(.17, .31); z0 = rnd.uniform(.20, .33); P = suave([d * .020 + Vector((0, 0, z0)), d * q * .52 + Vector((0, 0, z0 * .98)), d * q * .88 + Vector((0, 0, z0 * .52)), d * q + Vector((0, 0, -.02))], 3); p.pon(bm_tubo(P, .0145, 5, escala=[1.15 - .45 * k / (len(P) - 1) for k in range(len(P))]), 'M_Rama', uv=2)
        if i % 3 == 0: e = Vector((-d.y, d.x, 0)); c = P[5]; p.pon(bm_tubo([c, c + d * .03 + e * .05 + Vector((0, 0, -.05)), d * q * 1.1 + e * .08 + Vector((0, 0, -.02))], .0090, 4), 'M_Rama', uv=2)
    C_ = ((-.15, .03, .56, .135, 34), (.155, .05, .58, .130, 32), (.02, -.105, .54, .125, 32), (-.03, .13, .62, .120, 26), (.02, .02, .70, .130, 34))
    for i, (x, y, z, r, n) in enumerate(C_): p.pon(bm_tubo([tr[2], (tr[2] + Vector((x, y, z))) / 2 + Vector((0, 0, .02)), Vector((x, y, z))], .016, 5, escala=[1, .8, .5]), 'M_Rama', uv=2); copa(p, (x, y, z), r, n, 70 + i, ('M_Hoja', 'M_HojaCoco'))
    for i in range(6): x, y, z, r, n = C_[i % 5]; a = i * 2.2; c = Vector((x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), z - r * .45)); p.pon(bm_tubo([c, c + Vector((0, 0, -.045)), c + Vector((.004, 0, -.085))], .0052, 4, escala=[.7, 1.2, .5]), 'M_HojaClara')          # propagulos que cuelgan
    return fin(p, .18, .9, .36, 55, rayos=32)
def casco(p, L, W, H, M, bandas, dentro='M_Madera', sube=.07):
    """canoa labrada: bandas = [(s0, s1, material)] de la quilla (0) a la borda (1)"""
    n = 18; w = lambda t: W * max(0, 1 - abs(t) ** 2.4) ** .75 + .003; zk = lambda t: .006 + .055 * abs(t) ** 4; zt = lambda t: H + sube * abs(t) ** 2.4
    def pt(t, s, e=0): a = s * math.pi / 2; q = max(.001, w(t) - e); return Vector((q * math.sin(a) ** .85 if a > 0 else 0, t * (L / 2 - e * .8), zk(t) + e + (zt(t) - zk(t) - e) * (1 - math.cos(a)) ** .9))
    for (s0, s1, mat), e, inv in [(b, 0, False) for b in bandas] + [((0, 1, dentro), .011, True)]:
        k = max(1, round((s1 - s0) * 7)); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap')
        for lado in (-1, 1):
            V = [[(bm.verts.new((lado * q.x, q.y, q.z)), q.y * 2, s * .4) for q, s in ((pt(-1 + 2 * i / n, s0 + (s1 - s0) * j / k, e), s0 + (s1 - s0) * j / k) for j in range(k + 1))] for i in range(n + 1)]
            for a, b in zip(V, V[1:]):
                for j in range(k):
                    q = (a[j], b[j], b[j + 1], a[j + 1]); q = q if (lado > 0) != inv else q[::-1]; f = bm.faces.new([v[0] for v in q])
                    for l, v in zip(f.loops, q): l[luv].uv = v[1:]
        p.pon(bm, mat, M, uv=None, ao=(lambda co: .62) if inv else 1)
    for lado in (-1, 1): p.pon(bm_tubo([M @ (lambda q: Vector((lado * (q.x - .004), q.y, q.z)))(pt(-1 + 2 * i / n, 1)) for i in range(n + 1)], .0090, 5), 'M_PintaBlanca', uv=2)
    return pt, zt
def canoa():
    """canoa pintada, varada sobre dos troncos, con remo, atarraya y canasto"""
    p = Pieza('Canoa'); M = T(0, .03, .040) @ rz(-70) @ R('Y', -9); pt, zt = casco(p, .90, .112, .140, M, ((0, .42, 'M_PintaRoja'), (.42, .60, 'M_PintaBlanca'), (.60, 1, 'M_PintaAzul')), 'M_CvAmarillo')
    for y in (-.20, .16): p.pon(bm_caja(.195, .048, .014, .003, 1), 'M_PintaRoja', M @ T(0, y, .112), uv=2)
    for s in (-1, 1):                                                         # ojo pintado en la proa
        c = pt(.80, .80); Mo = M @ T(s * (c.x + .004), c.y, c.z) @ R('Z', s * -24) @ R('Y', s * 78); p.pon(bm_torno([(.024, 0), (.022, .004), (0, .005)], 12), 'M_PintaBlanca', Mo, fantasma=True); p.pon(bm_torno([(.012, .005), (.010, .008), (0, .009)], 10), 'M_Caucho', Mo, fantasma=True)
    for y in (-.22, .20): p.pon(bm_tubo([M @ Vector((-.17, y, -.022)), M @ Vector((.17, y + .02, -.022))], .023, 7), 'M_Rama', uv=2)
    p.pon(bm_tubo([M @ Vector(v) for v in ((.05, -.36, .118), (.07, .05, .150), (.085, .30, .168))], .0085, 5), 'M_Madera', uv=2); p.pon(bm_caja(.052, .130, .010, .004, 1), 'M_CvAmarillo', M @ T(.088, .355, .172) @ R('X', 3) @ rz(-4), uv=2)
    rnd = random.Random(4); c = Vector((-.012, -.03, .075))                                                    # atarraya
    for i in range(7): a = rnd.uniform(0, 6.28); p.pon(bm_tubo([M @ (c + Vector((.052 * math.cos(a + t * 5) * (1 - .12 * i / 7), .062 * math.sin(a + t * 5), .008 * i + .006 * math.sin(t * 9)))) for t in (k / 9 for k in range(10))], .0105, 5, cerrado=False), 'M_Costal', uv=3, ao=rnd.uniform(.7, 1))
    for i in range(5): a = i * 1.3; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=.0125); p.pon(b, ('M_CvNaranja', 'M_PintaBlanca')[i % 2], M @ T(c.x + .055 * math.cos(a), c.y + .066 * math.sin(a), .118 + .010 * (i % 2)), sin_filo=True)
    q = M @ T(0, .265, .042); p.pon(bm_torno([(.040, 0), (.052, .040), (.056, .062), (.050, .062), (.044, .040), (0, .036)], 12), 'M_Canasto', q, uv=2)
    for i in range(4): pe = q @ T(.018 * math.cos(i * 1.6), .018 * math.sin(i * 1.6), .066) @ rz(i * 80) @ R('X', 24); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=7, v_segments=5, radius=.016); p.pon(b, 'M_Cromo', pe @ S(.62, 2.0, .9), sin_filo=True); t = bmesh.new(); t.faces.new([t.verts.new(v) for v in ((0, .028, 0), (-.012, .048, .002), (.012, .048, .002))]); p.pon(t, 'M_CvNaranja', pe, sin_filo=True)
    p.pon(bm_tubo(suave([M @ Vector((0, -.44, .15)), Vector((-.43, -.20, .05)), Vector((-.36, -.30, .006)), Vector((-.27, -.27, .006)), Vector((-.31, -.22, .008))], 4), .0055, 4), 'M_Costal', uv=3); estrella_mar(p, .20, -.28, .004, .034, 40); caracol(p, .30, -.18, .002, .026, -30); return fin(p, .14, .9, .40, 45)
def deco_costa_a():
    """quitasol de palma, silla de playa, mesita con coco y bateas"""
    p = Pieza('Deco_Costa_A'); p.pon(bm_tubo([(.02, .06, -.01), (.026, .058, .24), (.02, .06, .50)], .0175, 7), 'M_Madera', uv=3); paja_cono(p, (.02, .06, .385), .295, .165, 5, 4, 22)
    for i in range(6): a = PI2 * i / 6; p.pon(bm_tubo([(.02, .06, .46), (.02 + .25 * math.cos(a), .06 + .25 * math.sin(a), .388)], .0060, 3), 'M_MaderaOscura')
    M = T(-.15, -.15, 0) @ rz(24)                                              # silla
    for s in (-1, 1): p.pon(bm_tubo([(s * .062, -.10, 0), (s * .062, -.085, .060), (s * .062, .07, .046), (s * .062, .13, .175)], .0075, 4), 'M_MaderaOscura', M); p.pon(bm_tubo([(s * .062, .085, .0), (s * .062, .060, .05)], .0075, 4), 'M_MaderaOscura', M)
    Q = [(-.095, .066), (-.04, .046), (.03, .040), (.07, .054), (.10, .110), (.13, .180)]; bm = bmesh.new()
    for i, (y, z) in enumerate(Q): [bm.verts.new((x, y, z)) for x in (-.060, -.036, -.012, .012, .036, .060)]
    bm.verts.ensure_lookup_table(); [bm.faces.new([bm.verts[i * 6 + j], bm.verts[i * 6 + j + 1], bm.verts[i * 6 + j + 7], bm.verts[i * 6 + j + 6]]) for i in range(5) for j in range(5)]; p.pon(bm, lambda f: ('M_CvRosa', 'M_CvBlanco')[int((f.calc_center_median().x + .060) / .024) % 2], M, uv=2)
    M = T(.17, -.12, 0); p.pon(bm_cilindro(.054, .054, .012, 14, .003, 1), 'M_Madera', M @ T(0, 0, .088), uv=2); p.pon(bm_tubo([(0, 0, 0), (0, 0, .085)], .010, 6), 'M_MaderaOscura', M); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=10, v_segments=7, radius=.028); p.pon(b, 'M_HojaCoco', M @ T(0, 0, .118) @ S(1, 1, .95), uv=2, sin_filo=True); p.pon(bm_torno([(.016, .020), (.018, .026), (0, .025)], 10), 'M_CvBlanco', M @ T(0, 0, .118)); p.pon(bm_tubo([M @ Vector(v) for v in ((.004, 0, .135), (.012, 0, .175), (.028, -.004, .185))], .0034, 4), 'M_PintaRoja')
    estrella_mar(p, .05, -.27, .004, .036, 10); caracol(p, .27, .16, .002, .034, 130); caracol(p, -.28, .10, .002, .024, 20)
    for i, (x, y, r) in enumerate(((.24, .23, .11), (-.22, .20, .12))): pasto_seco(p, x, y, 0, r, 9, 40 + i, 'M_Brizna')
    return fin(p, .16, .9, .40, 45)
def deco_costa_b():
    """piedras de orilla con uvita de playa, un tronco que trajo el mar, caracol y estrellas"""
    p = Pieza('Deco_Costa_B'); p.pon(bm_roca(.150, 61, .72, 3), 'M_Piedra', T(-.13, .12, .03) @ rz(30), uv=1.4); p.pon(bm_roca(.095, 18, .70, 2), 'M_Piedra', T(.05, .20, .015), uv=1.5); p.pon(bm_roca(.060, 23, .70, 2), 'M_Piedra', T(-.28, -.02, .008), uv=1.6)
    rnd = random.Random(5); c = Vector((.17, .05, 0))                                                                 # uvita: hojas redondas
    for i in range(5): a = i * 1.26; p.pon(bm_tubo([c, c + Vector((.05 * math.cos(a), .05 * math.sin(a), .09)), c + Vector((.11 * math.cos(a), .11 * math.sin(a), .17))], .0095, 5, escala=[1, .8, .5]), 'M_Rama', uv=2)
    copa(p, (.17, .05, .155), .150, 34, 5, ('M_Hoja', 'M_HojaClara')); copa(p, (.265, -.03, .095), .085, 18, 6, ('M_Hoja', 'M_HojaCoco'))
    for i in range(3): a = -1.9 + i * .9; b0 = c + Vector((.135 * math.cos(a), .135 * math.sin(a), .13)); [bolita(p, b0 + Vector((.010 * math.cos(k * 2.1), .010 * math.sin(k * 2.1), -.011 * k)), .0100, 'M_CvMorado') for k in range(6)]
    P = suave([(-.34, -.20, .030), (-.16, -.245, .046), (.04, -.20, .040), (.20, -.23, .052)], 5); p.pon(bm_tubo(P, .033, 8, escala=[.55 + .5 * math.sin(math.pi * (.15 + .75 * i / (len(P) - 1))) for i in range(len(P))]), 'M_MaderaSeca', uv=lambda co, n: (co.x * 1.6, co.z * 3 + co.y)); p.pon(bm_tubo([(-.10, -.23, .05), (-.07, -.20, .115), (-.03, -.21, .150)], .014, 5, escala=[1.2, .8, .4]), 'M_MaderaSeca', uv=2)
    caracol(p, -.02, -.07, .002, .046, 60); estrella_mar(p, -.16, -.10, .004, .040, 20); estrella_mar(p, .30, -.12, .004, .028, 50, 'M_CvAmarillo'); return fin(p, .16, .9, .40, 45)
def tira_blanca(p, x, y, z0, z1, e=.018): p.pon(bm_caja(e, e, z1 - z0, .003, 1), 'M_PintaBlanca', T(x, y, (z0 + z1) / 2))
def posada():
    """posada de tablas de colores: cuerpo alto coral con balcon y dos alas con corredor, techo de palma y bombillos"""
    p = Pieza('Posada'); yF, yB, zs = -.25, .09, .052; rnd = random.Random(9)
    for i in range(9): p.pon(bm_caja(2.32, .0935, .020, .004, 1, 3), 'M_Madera', T(0, -.13 + (i - 4) * .0975, .042), uv=lambda co, n, i=i: (co.x * 1.3 + i * .37, co.y * 2 + i * .21), ao=rnd.uniform(.86, 1))             # tarima de tablas
    p.pon(bm_anillo(contorno_redondo(2.34, .90, .02, 2), [(0, 0), (0, .050), (.004, .054), (.022, .054), (.026, .048)]), 'M_MaderaOscura', T(0, -.13, 0), uv=2); p.pon(bm_caja(.62, .10, .026, .006, 1), 'M_Madera', T(0, -.60, .012), uv=2)
    # alas
    for s, mat, hoja_, b_ in ((-1, 'M_TablaCielo', 'M_PintaAzul', 'M_CvRosa'), (1, 'M_TablaAmarilla', 'M_CvTurquesa', 'M_CvNaranja')):
        x0, x1 = (.34, 1.0); p.pon(bm_caja(x1 - x0, yB - yF, .66, 0, 1, 6), mat, T(s * (x0 + x1) / 2, (yF + yB) / 2, zs + .33), uv=2.0); tira_blanca(p, s * 1.0, yF, zs, .71); p.pon(bm_caja(x1 - x0, .016, .030, .003, 1), 'M_PintaBlanca', T(s * .67, yF - .004, zs + .016))
        for xx in (.50, .82): ventanita(p, s * xx, yF - .004, zs + .170, .125, .265, 'M_PintaBlanca', hoja_, 'M_PintaBlanca')
        yc = -.345; zv = .630
        for xx in (.40, .70, 1.0): p.pon(bm_caja(.030, .030, zv - zs, .004, 1), 'M_PintaBlanca', T(s * xx, yc, (zs + zv) / 2)); [p.pon(bm_tubo([(s * xx + e * .012, yc, zv - .075), (s * xx + e * .034, yc, zv - .026), (s * xx + e * .080, yc, zv - .004)], .0085, 4), 'M_PintaBlanca') for e in (-1, 1) if abs(xx + s * e * .05 - .70) < .34]
        p.pon(bm_caja(.66, .034, .034, .004, 1), 'M_PintaBlanca', T(s * .70, yc, zv + .014))
        for a, b in ((.40, .70), (.70, 1.0)):                                    # barandal
            p.pon(bm_caja(b - a, .014, .014, .003, 1), hoja_, T(s * (a + b) / 2, yc, zs + .150)); p.pon(bm_caja(b - a, .010, .010), hoja_, T(s * (a + b) / 2, yc, zs + .040)); [p.pon(bm_caja(.009, .009, .115), 'M_PintaBlanca', T(s * (a + (b - a) * k / 6), yc, zs + .095)) for k in range(1, 6)]
        paja(p, (.30 if s > 0 else -1.11, -.385, .650), (1.11 if s > 0 else -.30, -.385, .650), (.30 if s > 0 else -1.11, -.06, .905), (1.11 if s > 0 else -.30, -.06, .905), filas=5, sem=3 + s)
        paja(p, (1.11 if s > 0 else -.30, .195, .700), (.30 if s > 0 else -1.11, .195, .700), (1.11 if s > 0 else -.30, -.06, .905), (.30 if s > 0 else -1.11, -.06, .905), filas=4, sem=6 + s, paso=.07); p.pon(bm_tubo([(s * .30, -.06, .917), (s * 1.12, -.06, .917)], .026, 7), 'M_Paja', uv=lambda co, n: (co.y * 3 + co.z * 3, co.x * 2)); [p.pon(bm_tubo([(s * xx, -.10, .905), (s * xx, -.06, .951), (s * xx, -.02, .905)], .0080, 4), 'M_MaderaOscura') for xx in (.50, .78, 1.05)]
        bm = bmesh.new(); bm.faces.new([bm.verts.new((s * 1.0, y, z)) for y, z in ((yF, .70), (yB, .70), (yB, .78), (-.06, .895), (yF, .75))]); p.pon(bm, mat, uv=2.0, invertir=s < 0)
        bombillos(p, (s * .40, yc - .022, .615), (s * 1.0, yc - .022, .615), .045, 6)
    # cuerpo central de dos pisos con frente en punta
    h, zc, x = .98, 1.205, .325; y0 = -.285; bm = bmesh.new(); F_ = [(-x, zs), (x, zs), (x, h), (0, zc), (-x, h)]; f0 = [bm.verts.new((a, y0, b)) for a, b in F_]; f1 = [bm.verts.new((a, yB, b)) for a, b in F_]; bm.faces.new(f0); bm.faces.new(f1[::-1]); [bm.faces.new((f0[(i + 1) % 5], f0[i], f1[i], f1[(i + 1) % 5])) for i in (1, 4)]; bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True); p.pon(bm, 'M_TablaCoral', uv=2.0)
    for s in (-1, 1): tira_blanca(p, s * x, y0, zs, h + .01, .024)
    e = x + .070; za = h - .070 * (zc - h) / x + .010; ys, yn = y0 - .060, .150
    paja(p, (-e, yn, za), (-e, ys, za), (0, yn, zc + .020), (0, ys, zc + .020), filas=5, sem=11); paja(p, (e, ys, za), (e, yn, za), (0, ys, zc + .020), (0, yn, zc + .020), filas=5, sem=12); p.pon(bm_tubo([(0, ys - .012, zc + .034), (0, yn + .01, zc + .034)], .028, 7), 'M_Paja', uv=lambda co, n: (co.x * 3 + co.z * 3, co.y * 2)); [p.pon(bm_tubo([(-.040, yy, zc + .016), (0, yy, zc + .070), (.040, yy, zc + .016)], .0085, 4), 'M_MaderaOscura') for yy in (ys + .05, -.10, yn - .05)]
    for s in (-1, 1): p.pon(bm_tubo([(s * (e - .004), ys + .004, za + .000), (0, ys + .004, zc + .008)], .0125, 4), 'M_PintaBlanca', uv=2)
    portal(p, 0, y0 - .006, zs, .200, .430, 'M_CvTurquesa'); [ventanita(p, s * .210, y0 - .004, zs + .170, .105, .215, 'M_PintaBlanca', None, 'M_PintaBlanca') for s in (-1, 1)]
    balcon(p, -.315, .315, y0, .560, .080, 'M_PintaBlanca', 13, .100, 6, 3); ventanita(p, 0, y0 - .005, .575, .160, .310, 'M_PintaBlanca', 'M_CvTurquesa', arco=True); [ventanita(p, s * .225, y0 - .004, .650, .090, .170, 'M_PintaBlanca') for s in (-1, 1)]
    M = T(0, y0 - .004, 1.035) @ R('X', 90); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((.046 * math.cos(PI2 * i / 16), .046 * math.sin(PI2 * i / 16), .003)) for i in range(16)]); p.pon(bm, 'M_VentanaLuz', M, uv=lambda co, n: (.5 + co.x * 4, .55)); p.pon(bm_torno([(.046, 0), (.060, .004), (.058, .014), (.046, .012)], 16), 'M_PintaBlanca', M)
    # aviso de pez que cuelga del balcon
    pez = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in ((.105, .0), (.060, .042), (0, .050), (-.060, .022), (-.085, .012), (-.125, .050), (-.118, 0), (-.125, -.050), (-.085, -.012), (-.060, -.022), (0, -.050), (.060, -.042), (.105, 0))], 4)][:-1]; Mp = T(0, -.415, .490) @ R('X', 90); p.pon(extruye(pez, .016, .003), 'M_PintaAzul', Mp); p.pon(bm_torno([(.013, .008), (.012, .012), (0, .012)], 10), 'M_PintaBlanca', Mp @ T(.058, .012, 0)); p.pon(bm_torno([(.006, .012), (0, .015)], 8), 'M_Caucho', Mp @ T(.060, .012, 0)); [p.pon(bm_tubo([Mp @ Vector((xx + .012 * math.cos(q), .034 * math.sin(q), .011)) for q in (-1.2, -.6, 0, .6, 1.2)], .0040, 4), 'M_CvAmarillo') for xx in (.014, -.018, -.048)]; [p.pon(bm_tubo([(xx, -.415, .536), (xx, -.370, .570)], .0026, 3), 'M_Hierro') for xx in (-.045, .045)]
    # salvavidas, hamaca, matas y faroles
    for k in range(8): a0 = PI2 * k / 8; p.pon(bm_tubo([(.350 + .038 * math.cos(a0 + PI2 / 8 * t) + .02, yF - .016, .420 + .038 * math.sin(a0 + PI2 / 8 * t)) for t in (0, .5, 1)], .0130, 6), ('M_PintaRoja', 'M_PintaBlanca')[k % 2])
    bm = bmesh.new(); V = [[bm.verts.new((.735 + .230 * i / 8, -.365 + .030 + .045 * (j / 4 - .5) * 2 * math.sin(math.pi * (.08 + .84 * i / 8)), .330 - .135 * math.sin(math.pi * i / 8) + .045 * abs(j / 4 - .5) * 2 * math.sin(math.pi * i / 8))) for j in range(5)] for i in range(9)]; [bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1])) for i in range(8) for j in range(4)]; p.pon(bm, lambda f: ('M_CvRosa', 'M_CvAmarillo', 'M_CvTurquesa', 'M_CvNaranja')[int((f.calc_center_median().x - .735) / .0288) % 4], uv=2)
    for xx, yy, r, s in ((-.26, -.47, .040, 3), (.26, -.47, .040, 5), (-1.06, -.49, .044, 7)): maceta(p, xx, yy, r, s, zs)
    palma_coco(p, 1.045, -.46, zs - .01, .40, 5, (-.05, -.03), 11, .20, .019, 3, 5, 6); tina(p, .56, -.46, .034, 'M_Barro', zs, 'M_CvTurquesa'); [farol_colgante(p, xx, -.375, .618, 1.25, .030) for xx in (-.70, .70)]; caracol(p, -.46, -.50, zs, .030, 30)
    return fin(p, .18, .9, .36, 42, rayos=40)
def isla_casita_costa():
    """casita celeste sobre arena, techo de palma y una palma al lado"""
    p = Pieza('Isla_Casita_Costa'); base_isla(p, .214, 'M_Arena', .034, 36, .003); x, y0, y1, h, zc = .118, -.060, .100, .270, .395; q = -.024; p.pon(bm_caja(.262, .250, .020, .004, 1), 'M_Madera', T(q, -.002, .046), uv=2.4)
    bm = bmesh.new(); F_ = [(-x, .05), (x, .05), (x, h), (0, zc), (-x, h)]; f0 = [bm.verts.new((a + q, y0, b)) for a, b in F_]; f1 = [bm.verts.new((a + q, y1, b)) for a, b in F_]; bm.faces.new(f0); bm.faces.new(f1[::-1]); [bm.faces.new((f0[(i + 1) % 5], f0[i], f1[i], f1[(i + 1) % 5])) for i in (1, 4)]; bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); p.pon(bm, 'M_TablaCielo', uv=3)
    [tira_blanca(p, q + s * x, y0, .05, h, .014) for s in (-1, 1)]; e = x + .038; za = h - .038 * (zc - h) / x + .006; ys, yn = y0 - .058, y1 + .020
    paja(p, (q - e, yn, za), (q - e, ys, za), (q, yn, zc + .010), (q, ys, zc + .010), 4, 2, .040, .014, .011); paja(p, (q + e, ys, za), (q + e, yn, za), (q, ys, zc + .010), (q, yn, zc + .010), 4, 5, .040, .014, .011); p.pon(bm_tubo([(q, ys - .006, zc + .018), (q, yn + .004, zc + .018)], .016, 6), 'M_Paja', uv=2)
    for s in (-1, 1): p.pon(bm_tubo([(q + s * (e - .004), ys + .002, za), (q, ys + .002, zc + .002)], .0070, 4), 'M_PintaBlanca'); p.pon(bm_caja(.013, .013, h - .055, .002, 1), 'M_PintaBlanca', T(q + s * (x - .004), ys + .012, (h + .055) / 2 - .004))
    portal(p, q, y0 - .004, .056, .064, .146, 'M_CvRosa'); [ventanita(p, q + s * .076, y0 - .003, .110, .044, .068, 'M_PintaBlanca', None, 'M_CvRosa') for s in (-1, 1)]; ventanita(p, q, y0 - .003, .262, .050, .062, 'M_PintaBlanca', arco=True); palma_coco(p, .150, -.070, .028, .330, 9, (.035, -.02), 11, .155, .014, 3, 5, 6); caracol(p, .060, -.165, .034, .020, 30); estrella_mar(p, -.110, -.155, .036, .020); bombillos(p, (q - x, ys + .002, .250), (q + x, ys + .002, .250), .026, 5, r=.0070)
    return fin(p, .10, .9, .42, 42)

# ------------------------------------------------------------------ temporada 3: la saca del correo
def frailejon(p, x, y, z, alto, r, sem, flores=4, hojas=40, inc=(0, 0)):
    """tronco abrigado con sus hojas secas, corona de hojas afelpadas y flores amarillas"""
    rnd = random.Random(sem); B = Vector((x, y, z)); K = B + Vector((inc[0], inc[1], alto)); w = r * .30; p.pon(bm_torno([(w * .95, 0), (w * 1.05, alto * .5), (w * .95, alto)], 8), 'M_FrailejonSeco', Matrix((( 1, 0, inc[0] / max(alto, .01), x), (0, 1, inc[1] / max(alto, .01), y), (0, 0, 1, z), (0, 0, 0, 1))), uv=2, ao=.45)
    f = max(1, round(alto / .042)); n = 11
    for i in range(f):
        c = B.lerp(K, (i + .8) / f)
        for j in range(n): a = PI2 * (j + .5 * (i % 2)) / n + rnd.uniform(-.15, .15); L = r * rnd.uniform(.42, .60); pon_hoja(p, Matrix.Translation(c + Vector((math.cos(a), math.sin(a), 0)) * w * .75) @ rz(math.degrees(a) - 90), L, L * .30, rnd.uniform(-62, -38), .15, 'M_FrailejonSeco', ao=rnd.uniform(.62, 1), filas=(0, .5, 1))
    for i in range(hojas):
        t = i / (hojas - 1); a = i * 2.399963; L = r * mezcla(1.05, .42, t ** 1.3) * rnd.uniform(.92, 1.08); pon_hoja(p, Matrix.Translation(K + Vector((math.cos(a), math.sin(a), 0)) * w * .5 * (1 - t) + Vector((0, 0, .012 * t))) @ rz(math.degrees(a) - 90), L, L * mezcla(.23, .30, t), mezcla(-8, 80, t ** .85), .30 * (1 - t), 'M_FrailejonClaro' if t > .52 or rnd.random() < .18 else 'M_Frailejon', ao=mezcla(.68, 1, min(1, t * 2)), filas=(0, .30, .68, 1))
    for i in range(flores):
        a = PI2 * i / max(1, flores) + rnd.uniform(-.4, .4); d = Vector((math.cos(a), math.sin(a), 0)); q = r * rnd.uniform(.55, .80); P = [K, K + d * q * .45 + Vector((0, 0, r * .62)), K + d * q + Vector((0, 0, r * rnd.uniform(.72, .98)))]; p.pon(bm_tubo(suave(P, 3), .0048 * r / .15, 4), 'M_FrailejonClaro'); rf = r * .155; M = Matrix.Translation(P[-1]) @ (d * .7 + Vector((0, 0, 1))).to_track_quat('Z', 'Y').to_matrix().to_4x4(); bm = bmesh.new(); m = 9; o_ = bm.verts.new((0, 0, rf * .10)); A = [bm.verts.new((rf * (1 if k % 2 == 0 else .72) * math.cos(PI2 * k / (2 * m)), rf * (1 if k % 2 == 0 else .72) * math.sin(PI2 * k / (2 * m)), rf * .25)) for k in range(2 * m)]; [bm.faces.new((o_, A[k], A[(k + 1) % (2 * m)])) for k in range(2 * m)]; p.pon(bm, 'M_CvAmarillo', M, sin_filo=True); p.pon(bm_torno([(rf * .42, rf * .12), (rf * .30, rf * .34), (0, rf * .40)], 7), 'M_CvNaranja', M, sin_filo=True)
def musgo(p, x, y, r, sem, z=0):
    """cojines de musgo apretados, bajitos"""
    rnd = random.Random(sem); n = 3 if r < .045 else 7
    for i in range(n):
        a = i * 2.4 + sem; q = r * .62 * math.sqrt(i / n); k = r * rnd.uniform(.42, .60) * (1.25 if i == 0 else 1); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1 if r < .045 else 2, radius=k); p.pon(bm, 'M_MusgoClaro', T(x + q * math.cos(a), y + q * math.sin(a), z + k * .05 - q * .12) @ S(1, 1, rnd.uniform(.42, .60)), uv=3, ao=lambda co, k=k: .55 + .45 * min(1, max(0, (co.z - z + q * .1) / (k * .42))), sin_filo=True)
class Fria(Pieza):
    """tierra fria: la teja sale azul verdosa"""
    def pon(s, bm, mat, *a, **k): return super().pon(bm, 'M_TejaParamo' if mat == 'M_Teja' else mat, *a, **k)
def frailejon_a():
    p = Pieza('Frailejon_A'); frailejon(p, -.04, .04, 0, .44, .215, 4, 5, 46, (.02, -.02)); frailejon(p, .20, -.13, 0, .10, .135, 9, 3, 28); [musgo(p, *q) for q in ((-.20, -.14, .055, 3), (.10, .20, .050, 5))]
    for i, (x, y, r) in enumerate(((-.20, .10, .11), (.02, -.20, .10), (.26, .08, .09))): pasto_seco(p, x, y, 0, r, 9, 80 + i)
    return fin(p, .14, .8, .42, 55, rayos=28)
def frailejon_b():
    """familia de tres"""
    p = Pieza('Frailejon_B'); frailejon(p, .10, .10, 0, .58, .185, 14, 4, 40, (-.02, 0)); frailejon(p, -.15, .02, 0, .30, .175, 21, 4, 38); frailejon(p, .08, -.17, 0, .07, .140, 27, 0, 30); p.pon(bm_roca(.062, 12, .75, 2), 'M_Piedra', T(-.06, -.24, .010), uv=1.6); musgo(p, -.06, -.245, .040, 8, .028)
    for i, (x, y, r) in enumerate(((.24, -.06, .10), (-.24, -.14, .10))): pasto_seco(p, x, y, 0, r, 9, 90 + i)
    return fin(p, .14, .8, .42, 55, rayos=28)
def pino_(p, x, y, z, H, R_, sem, pisos=8, ramas=11):
    """pino de ramas caidas, oscuro por dentro y claro en las puntas"""
    rnd = random.Random(sem); p.pon(bm_torno([(R_ * .17, -.01), (R_ * .11, H * .12), (R_ * .08, H * .6), (0, H * .97)], 7), 'M_Rama', T(x, y, z), uv=2, ao=.8)
    for i in range(pisos):
        t = i / (pisos - 1); zc = z + H * mezcla(.20, .93, t ** .92); r = R_ * (1 - t * .90) ** .92; n = max(6, round(ramas * (1 - .42 * t))); g = rnd.uniform(0, 6)
        for capa in (0, 1):
            for j in range(n):
                a = g + PI2 * (j + .5 * capa) / n + rnd.uniform(-.10, .10); L = r * rnd.uniform(.90, 1.10) * (1 - .28 * capa); w = L * math.tan(math.pi / n) * 1.12; dz = H * .035 * capa; c = L * (.34 + .10 * (1 - t)); bm = bmesh.new(); V = [bm.verts.new(v) for v in ((0, 0, .012), (w * .62, L * .52, -c * .34), (w * .98, L * .84, -c * .86), (w * .36, L * .80, -c * .62), (0, L, -c * 1.05), (-w * .36, L * .80, -c * .62), (-w * .98, L * .84, -c * .86), (-w * .62, L * .52, -c * .34), (0, L * .55, -c * .22))]
                for q in ((0, 8, 1), (1, 8, 3), (1, 3, 2), (3, 8, 4), (4, 8, 5), (5, 8, 7), (5, 7, 6), (0, 7, 8)): bm.faces.new([V[k] for k in q[::-1]])
                M = T(x, y, zc + dz) @ rz(math.degrees(a) - 90); p.pon(bm, 'M_PinoClaro' if capa and rnd.random() < .55 else 'M_Pino', M, uv=2, ao=lambda co, r=r: mezcla(.42, 1, min(1, math.hypot(co.x - x, co.y - y) / r) ** 1.2), sin_filo=True)
    p.pon(bm_torno([(R_ * .075, 0), (R_ * .05, H * .05), (0, H * .10)], 6), 'M_PinoClaro', T(x, y, z + H * .93), sin_filo=True)
def pino():
    p = Pieza('Pino'); pino_(p, -.04, .05, 0, 1.06, .270, 4); pino_(p, .20, -.14, 0, .46, .140, 9, 6, 9); p.pon(bm_roca(.058, 31, .72, 2), 'M_Piedra', T(-.20, -.18, .008), uv=1.6); musgo(p, -.11, -.21, .045, 4)
    for i, (x, y, r) in enumerate(((-.24, .00, .10), (.06, -.24, .09))): pasto_seco(p, x, y, 0, r, 9, 100 + i)
    return fin(p, .10, .6, .50, 60, rayos=24)
def roca_paramo():
    """piedras con musgo y liquen, un ojo de agua y frailejones recien nacidos"""
    p = Pieza('Roca_Paramo'); p.pon(bm_roca(.200, 44, .86, 3), 'M_Piedra', T(-.07, .10, .05) @ rz(15), uv=1.3); p.pon(bm_roca(.115, 9, .80, 3), 'M_Piedra', T(.17, .12, .025), uv=1.5); p.pon(bm_roca(.066, 14, .72, 2), 'M_Piedra', T(-.27, -.04, .010), uv=1.6); musgo(p, -.09, .10, .118, 6, .172); musgo(p, .18, .125, .066, 9, .088); musgo(p, .03, .02, .050, 12, .02)
    c = [(v.x, v.y) for v in suave([(a, b, 0) for a, b in ((-.10, -.20), (.02, -.25), (.16, -.21), (.19, -.12), (.08, -.08), (-.06, -.11), (-.10, -.20))], 4)][:-1]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, b, .010)) for a, b in c]); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_Agua', uv=2); m = len(c)
    for i in range(13): a, b = c[int(i * m / 13)]; rr = .019 + .010 * ((i * 7) % 5) / 5; p.pon(bm_roca(rr, 50 + i, .7, 1), 'M_Piedra' if i % 3 else 'M_MusgoClaro', T(a * 1.06, (b + .165) * 1.08 - .165, .006) @ rz(i * 40), uv=2.4)
    frailejon(p, .27, -.03, 0, .04, .105, 5, 2, 24); frailejon(p, -.21, -.20, 0, .03, .085, 8, 0, 20)
    for i, (x, y, r) in enumerate(((.06, .24, .10), (-.24, .16, .10), (-.16, -.08, .08))): pasto_seco(p, x, y, 0, r, 9, 110 + i)
    return fin(p, .16, .9, .40, 50)
def sobre(p, M, w=.032, sello='M_PintaRoja', g=.004):
    """carta con solapa y lacre"""
    h = w * .66; p.pon(bm_caja(w, h, g, .0008, 1), 'M_PintaBlanca', M, sin_filo=True); p.pon(bm_tubo([(-w * .48, h * .46, g * .7), (0, -h * .04, g * .7), (w * .48, h * .46, g * .7)], w * .026, 3), 'M_MaderaOscura', M, fantasma=True); p.pon(bm_torno([(w * .10, g * .5), (w * .08, g * 1.2), (0, g * 1.3)], 7), sello, M @ T(0, -h * .04, 0), fantasma=True)
def saca(p, M, r, h, sem, cartas=5):
    """saca de lona blanda, abierta y llena: las cartas se abren en abanico"""
    rnd = random.Random(sem); per = [(r * .70, 0), (r * .98, h * .10), (r * 1.10, h * .34), (r * 1.02, h * .62), (r * .90, h * .82), (r * .98, h * .96), (r * .90, h), (r * .80, h * .90), (0, h * .80)]; bm = bm_torno(per, 16)
    for v in bm.verts: a = math.atan2(v.co.y, v.co.x); k = 1 + .07 * math.sin(a * 3 + sem) + .045 * math.sin(a * 5 + sem * 2) * (v.co.z / h); v.co.x *= k; v.co.y *= k; v.co.z *= 1 + .05 * math.sin(a * 2 + sem)
    p.pon(bm, 'M_Costal', M, uv=3)
    for q in (-1, 1): p.pon(bm_caja(r * .30, .006, h * .30, .002, 1), 'M_PintaAzul', M @ rz(q * 34) @ T(0, -r * 1.08, h * .40), fantasma=True)
    for i in range(cartas): q = i / max(1, cartas - 1) - .5; sobre(p, M @ T(r * 1.05 * q, r * .22 * math.sin(i * 2.3), h * (1.10 - .30 * q * q)) @ R('Y', q * 62) @ rz(rnd.uniform(-10, 10)) @ R('X', 48 + rnd.uniform(-10, 10)), r * 1.05, ('M_PintaRoja', 'M_PintaAzul')[i % 2])
def casa_correo():
    """casa de correos de pueblo frio: piedra, cal y madera verde, techo parado, buhardillas, buzon rojo y la carretilla de las sacas"""
    p = Fria('Casa_Correo'); yF, yB, zs, h = -.25, .09, .042, .830; patio(p, 'M_Adoquin', 1.6)
    p.pon(bm_caja(2.0, yB - yF, h - .20, 0, 1, 11), 'M_Pared', T(0, (yF + yB) / 2, .22 + (h - .20) / 2), uv=1.2); p.pon(bm_caja(2.016, yB - yF + .018, .205, .005, 1, 8), 'M_MuroPiedra', T(0, (yF + yB) / 2, zs + .102), uv=2.1); p.pon(bm_caja(2.030, yB - yF + .032, .018, .004, 1), 'M_PintaVerde', T(0, (yF + yB) / 2, zs + .212))
    for s in (-1, 1): p.pon(bm_caja(.030, .030, h - .24, .003, 1), 'M_PintaVerde', T(s * .995, yF + .002, (h + .24) / 2))
    for xx in (-.84, -.52, .52, .84): ventanita(p, xx, yF - .006, zs + .265, .150, .300, 'M_PintaBlanca', 'M_PintaVerde'); p.pon(bm_caja(.210, .046, .040, .004, 1), 'M_PintaVerde', T(xx, yF - .030, zs + .245), uv=2); bugambilia(p, (xx - .045, yF - .034, zs + .272), .040, 9, int(xx * 100) + 200, 8); bugambilia(p, (xx + .050, yF - .034, zs + .272), .038, 8, int(xx * 100) + 300, 8)
    # techo parado a dos aguas con buhardillas
    ex, ys, yn, za, yr, zr = 1.12, -.345, .200, .785, -.085, 1.110; cuatro_aguas(p, ex, ys, yn, za, yr, zr, ex); cumbrera(p, (-ex, yr, zr + .006), (ex, yr, zr + .006), .036)
    for s in (-1, 1):
        bm = bmesh.new(); bm.faces.new([bm.verts.new((s * 1.0, y, z)) for y, z in ((yF, h - .01), (yB, h - .01), (yr, zr - .03))]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); p.pon(bm, 'M_Pared', uv=1.2, invertir=s < 0); p.pon(bm_tubo([(s * ex, ys, za - .010), (s * ex, yr, zr - .006), (s * ex, yn, za - .010)], .0120, 4), 'M_PintaVerde', uv=2)
        xb, w, yb, z0, z1, z2 = s * .655, .092, -.285, .850, .985, 1.075; bm = bmesh.new(); A = [bm.verts.new((xb + a, yb, z)) for a, z in ((-w, z0 - .02), (w, z0 - .02), (w, z1), (0, z2), (-w, z1))]; bm.faces.new(A); B = [bm.verts.new((v.co.x, -.12, v.co.z)) for v in A]; bm.faces.new((A[1], B[1], B[2], A[2])); bm.faces.new((B[0], A[0], A[4], B[4])); p.pon(bm, 'M_Pared', uv=1.6); ventanita(p, xb, yb - .004, .868, .096, .140, 'M_PintaVerde', arco=True)
        e = w + .034; zb = z1 - .034 * (z2 - z1) / w + .004; tejado(p, (xb - e, -.115, zb), (xb - e, yb - .032, zb), (xb, -.085, z2 + .006), (xb, yb - .032, z2 + .006), .050, .066, 8); tejado(p, (xb + e, yb - .032, zb), (xb + e, -.115, zb), (xb, yb - .032, z2 + .006), (xb, -.085, z2 + .006), .050, .066, 9); cumbrera(p, (xb, yb - .036, z2 + .012), (xb, -.085, z2 + .012), .024, .06); [p.pon(bm_tubo([(xb + q * e, yb - .030, zb - .006), (xb, yb - .030, z2 - .002)], .0085, 4), 'M_PintaVerde') for q in (-1, 1)]
    # porton con frontis y la carta
    w, yp, zp, zc = .300, -.460, .690, .975; puerta_doble(p, 0, yF - .010, zs, .310, .560)
    for s in (-1, 1): p.pon(bm_caja(.085, .085, .240, .008, 1, 2), 'M_MuroPiedra', T(s * .250, yp + .035, zs + .120), uv=2.6); p.pon(bm_caja(.046, .046, zp - zs - .24, .005, 1), 'M_PintaVerde', T(s * .250, yp + .035, (zp + zs + .24) / 2), uv=2); p.pon(bm_tubo([(s * .232, yp + .035, zp - .100), (s * .190, yp + .035, zp - .030), (s * .120, yp + .035, zp)], .012, 4), 'M_PintaVerde')
    p.pon(bm_caja(.60, .046, .046, .005, 1), 'M_PintaVerde', T(0, yp + .035, zp + .020), uv=2); bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-w + .02, yp + .012, zp + .038), (w - .02, yp + .012, zp + .038), (0, yp + .012, zc - .010))]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True); p.pon(bm, 'M_Pared', uv=1.4)
    tejado(p, (-w - .04, yr, zp + .020), (-w - .04, yp - .028, zp + .020), (0, yr, zc + .010), (0, yp - .028, zc + .010), sem=8); tejado(p, (w + .04, yp - .028, zp + .020), (w + .04, yr, zp + .020), (0, yp - .028, zc + .010), (0, yr, zc + .010), sem=9); cumbrera(p, (0, yp - .034, zc + .016), (0, yr, zc + .016), .032)
    for s in (-1, 1): p.pon(bm_tubo([(s * (w + .034), yp - .024, zp + .012), (0, yp - .024, zc + .000)], .0115, 4), 'M_PintaVerde', uv=2)
    p.pon(bm_torno([(.074, -.004), (.074, .006), (.066, .012), (0, .012)], 22), 'M_PintaAzul', T(0, yp + .008, zp + .116) @ R('X', 90)); p.pon(bm_torno([(.080, -.004), (.080, .010), (.072, .016), (.066, .010)], 22), 'M_BordeParada', T(0, yp + .008, zp + .116) @ R('X', 90)); sobre(p, T(0, yp - .008, zp + .116) @ R('X', 90), .092, 'M_PintaRoja', .008); farol_colgante(p, 0, yp + .035, zp - .004, 1.45, .040)
    # chimenea de piedra
    p.pon(bm_caja(.105, .105, .36, .006, 1, 3), 'M_MuroPiedra', T(.36, -.020, 1.060), uv=2.6); p.pon(bm_caja(.130, .130, .024, .005, 1), 'M_Bordillo', T(.36, -.020, 1.240), uv=2); p.pon(bm_torno([(.026, 0), (.026, .046), (.020, .046), (.018, .02)], 8), 'M_Barro', T(.36, -.020, 1.250))
    # buzon rojo, carretilla con sacas, banca, faroles
    M = T(-.375, -.455, zs); p.pon(bm_torno([(.052, 0), (.052, .020), (.042, .026), (.042, .165), (.050, .172), (.050, .186), (.040, .200), (.018, .214), (0, .217)], 18), 'M_PintaRoja', M); p.pon(bm_caja(.050, .014, .010), 'M_Caucho', M @ T(0, -.040, .138)); sobre(p, M @ T(0, -.043, .090) @ R('X', 90), .036, 'M_PintaAzul'); p.pon(bm_torno([(.053, 0), (.054, .014), (.050, .020)], 18), 'M_Hierro', M)
    M = T(.440, -.475, zs) @ rz(10); p.pon(bm_caja(.230, .130, .014, .003, 1), 'M_Madera', M @ T(0, 0, .060), uv=2.4); [p.pon(bm_caja(.230, .010, .030, .002, 1), 'M_PintaVerde', M @ T(0, q * .064, .076), uv=2) for q in (-1, 1)]; [p.pon(bm_tubo([(-.115, q * .050, .066), (-.185, q * .050, .100), (-.215, q * .050, .104)], .0070, 4), 'M_MaderaOscura', M) for q in (-1, 1)]
    for q in (-1, 1): Mr = M @ T(.030, q * .078, .046) @ R('X', 90); p.pon(bm_tubo([(.044 * math.cos(PI2 * i / 16), .044 * math.sin(PI2 * i / 16), 0) for i in range(16)], .0065, 4, cerrado=True), 'M_Hierro', Mr); [p.pon(bm_tubo([(0, 0, 0), (.042 * math.cos(PI2 * i / 8), .042 * math.sin(PI2 * i / 8), 0)], .0035, 3), 'M_MaderaOscura', Mr) for i in range(8)]
    saca(p, M @ T(-.054, .004, .066) @ R('Y', -5), .056, .110, 3, 5); saca(p, M @ T(.062, -.004, .066) @ R('Y', 7), .054, .096, 6, 4); saca(p, T(.645, -.455, zs) @ R('Y', 9), .060, .108, 9, 5)
    banca(p, -.690, -.400, zs, 0, .300); [farol_colgante(p, s * .68, -.315, .770, 1.25, .030) for s in (-1, 1)]; sobre(p, T(-.64, -.39, zs + .108) @ rz(20), .046); frailejon(p, -1.04, -.455, zs, .06, .105, 4, 3, 26); frailejon(p, 1.035, -.455, zs, .10, .110, 7, 3, 26)
    return fin(p, .18, .9, .36, 42, rayos=40)
def isla_casita_paramo():
    """casita de piedra y cal con frente en punta, chimenea y un frailejon"""
    p = Fria('Isla_Casita_Paramo'); base_isla(p, .214, 'M_Paramo', .034, 36, .003); x, y0, y1, h, zc = .128, -.078, .096, .285, .455; cuerpo_casa(p, x, y0, y1, h, zc, 'M_Pared', 'M_PintaVerde', 'y'); p.pon(bm_caja(2 * x + .012, y1 - y0 + .012, .088, .004, 1, 3), 'M_MuroPiedra', T(0, (y0 + y1) / 2, .074), uv=3.6)
    ex = x + .036; ys, yn = y0 - .030, y1 + .024; za = h - .036 * (zc - h) / x + .004; tejado(p, (-ex, yn, za), (-ex, ys, za), (0, yn, zc + .006), (0, ys, zc + .006), .052, .068, 3); tejado(p, (ex, ys, za), (ex, yn, za), (0, ys, zc + .006), (0, yn, zc + .006), .052, .068, 4); cumbrera(p, (0, ys - .004, zc + .012), (0, yn, zc + .012), .023, .06); [p.pon(bm_tubo([(s * ex, ys - .001, za - .006), (0, ys - .001, zc - .002)], .0085, 4), 'M_PintaVerde', uv=2) for s in (-1, 1)]
    portal(p, 0, y0 - .008, .036, .074, .162, 'M_PintaVerde'); [ventanita(p, s * .084, y0 - .007, .126, .052, .078, 'M_PintaBlanca', None, 'M_PintaVerde') for s in (-1, 1)]; ventanita(p, 0, y0 - .004, .268, .060, .088, 'M_PintaVerde', arco=True); p.pon(bm_caja(.050, .050, .170, .004, 1, 2), 'M_MuroPiedra', T(.082, .040, .430), uv=3.6); p.pon(bm_caja(.064, .064, .014, .003, 1), 'M_Bordillo', T(.082, .040, .518), uv=2)
    frailejon(p, -.158, -.090, .030, .080, .080, 5, 3, 22); frailejon(p, .168, -.085, .030, .030, .060, 8, 0, 18); p.pon(bm_torno([(.018, 0), (.018, .046), (.021, .050), (.013, .060), (0, .062)], 10), 'M_PintaRoja', T(.066, -.140, .034)); musgo(p, -.05, -.170, .020, 5, .036); return fin(p, .10, .9, .42, 42)

# ------------------------------------------------------------------ temporada 4: la ruta nueva
def cardon(p, P, r, k=9, hondo=.20, mat='M_Cactus', esp=6, sem=1, forma=None, remate=True):
    """tallo con costillas a lo largo de P; forma(t) cambia el grueso; espinas claras en los filos"""
    P = [Vector(v) for v in P]; n = len(P); forma = forma or (lambda t: 1); m = 2 * k; bm = bmesh.new(); A = []; ex = None; es = bmesh.new(); L = sum((b - a).length for a, b in zip(P, P[1:])); rnd = random.Random(sem); u = 0; filas = []
    for i, c in enumerate(P): u += (c - P[i - 1]).length if i else 0; filas.append((c, (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(), r * forma(u / L)))
    if remate: c, t, q = filas[-1]; filas += [(c + t * q * .42, t, q * .86), (c + t * q * .74, t, q * .55), (c + t * q * .90, t, q * .18)]
    for c, t, q in filas:
        ex = (t.orthogonal() if ex is None else ex - t * ex.dot(t)).normalized(); ey = t.cross(ex); A.append(([bm.verts.new(c + (ex * math.cos(PI2 * j / m) + ey * math.sin(PI2 * j / m)) * q * (1 if j % 2 == 0 else 1 - hondo)) for j in range(m)], c, t, ex.copy(), ey, q))
    for (a, *_), (b, *_) in zip(A, A[1:]): [bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j])) for j in range(m)]
    bm.faces.new(A[-1][0]); D = {}
    for a, c, t, x_, y_, q in A:
        for j, v in enumerate(a): D[tuple(round(w, 3) for w in v.co)] = 1 if j % 2 == 0 else .50
    A = [([v.co.copy() for v in q[0]], *q[1:]) for q in A]
    p.pon(bm, mat, uv=2, ao=lambda co: D.get(tuple(round(w, 3) for w in co), 1), sin_filo=True)
    for j in range(k):
        for i in range(esp):
            f = (i + .5 + .3 * (j % 2)) / esp * (len(A) - (4 if remate else 1)); q = min(len(A) - 2, int(f)); g = f - q; a, b = A[q][0][2 * j], A[q + 1][0][2 * j]; c = a.lerp(b, g); d = (c - A[q][1].lerp(A[q + 1][1], g)).normalized(); t = A[q][2]; l = d.cross(t)
            for v in (t * .8 + l * .5, -t * .8 + l * .5, -l): es.faces.new([es.verts.new(w) for w in (c - d * .002 + t * .0022, c - d * .002 - t * .0022, c + d * .012 + v * .0105)])
    p.pon(es, 'M_Espina', uv=1, sin_filo=True, fantasma=True)
def flor_cactus(p, c, d, r, sem, mat='M_CvRosa'):
    M = Matrix.Translation(c) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for q, k, n in ((1, .55, 8), (.62, .80, 6)):
        bm = bmesh.new(); o_ = bm.verts.new((0, 0, 0))
        for i in range(n): a = PI2 * (i + .5 * (q < 1)) / n; e = PI2 / n * .42; V = [bm.verts.new((r * q * w * math.cos(a + g), r * q * w * math.sin(a + g), r * k * z)) for w, g, z in ((.62, -e, .55), (1, 0, 1), (.62, e, .55))]; bm.faces.new((o_, *V))
        p.pon(bm, mat, M, uv=1, sin_filo=True)
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=r * .26); p.pon(b, 'M_CvAmarillo', M @ T(0, 0, r * .34), sin_filo=True)
def piedritas(p, L, mat='M_RocaRoja'):
    for i, (x, y, r) in enumerate(L): p.pon(bm_roca(r, 70 + i * 3, .70, 2 if r > .04 else 1), mat, T(x, y, r * .12) @ rz(i * 50), uv=1.8)
def cactus_a():
    """cardon candelabro con flores"""
    p = Pieza('Cactus_A'); cardon(p, [(0, .02, -.02 + .105 * i) for i in range(9)], .078, 10, .22, sem=2, esp=8, forma=lambda t: .90 + .16 * math.sin(t * 2.6)); tips = [((0, .02, .89), (0, 0, 1))]
    for i, (a, z, ab, H, r) in enumerate(((200, .34, .165, .40, .050), (-18, .46, .155, .33, .047), (95, .52, .14, .24, .042))):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); B = Vector((0, .02, z)); P = suave([B + d * .05, B + d * ab * .70 + Vector((0, 0, .000)), B + d * ab + Vector((0, 0, .065)), B + d * ab * 1.02 + Vector((0, 0, H * .62)), B + d * ab + Vector((0, 0, H))], 3); cardon(p, P, r, 8, .22, sem=5 + i, esp=6, forma=lambda t: .86 + .16 * min(1, t * 3)); tips.append((P[-1] + Vector((0, 0, r * .86)), (0, 0, 1)))
    for i, (c, d) in enumerate(tips):
        for j in range(3 if i < 2 else 2): a = j * 2.2 + i; e = Vector((math.cos(a), math.sin(a), 0)); flor_cactus(p, Vector(c) + e * .026 - Vector((0, 0, .012)), e * .6 + Vector((0, 0, 1)), .036, i * 7 + j, ('M_CvRosa', 'M_CvRosa', 'M_CvAmarillo')[(i + j) % 3])
    piedritas(p, ((.17, -.16, .052), (.24, -.10, .030), (-.16, -.14, .034))); [pasto_seco(p, x, y, 0, r, 9, 120 + i) for i, (x, y, r) in enumerate(((-.12, -.20, .10), (.12, .18, .10), (-.22, .10, .09)))]; return fin(p, .12, .8, .45, 55, rayos=28)
def penca(p, M, w, h, sem, g=.022, mat='M_CactusClaro'):
    """paleta de nopal: ovalo gordo con puntos de espina"""
    b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=14, v_segments=8, radius=1)
    for v in b.verts: v.co = Vector((v.co.x * w / 2 * (1 - .16 * -v.co.z), v.co.y * g, (v.co.z * .5 + .5) * h))
    p.pon(b, mat, M, uv=2, sin_filo=True); es = bmesh.new()
    for s in (-1, 1):
        for i in range(9): a = i * 2.4; q = .72 * math.sqrt((i + .5) / 9); x_, z_ = q * math.cos(a), q * math.sin(a); c = Vector((x_ * w / 2, s * g * math.sqrt(max(.05, 1 - x_ * x_ - z_ * z_)), (z_ * .5 + .5) * h)); [es.faces.new([es.verts.new(c + Vector(v)) for v in ((-.0022, 0, 0), (.0022, 0, 0), (e * .009, s * .012, .006 * (1 - abs(e))))]) for e in (-1, 0, 1)]
    p.pon(es, 'M_Espina', M, uv=1, sin_filo=True, fantasma=True)
def cactus_b():
    """dos bolas con flor y un nopal cargado de tunas"""
    p = Pieza('Cactus_B'); bola = lambda t: math.sin(math.pi * min(1, .16 + .70 * t)) ** .7
    for x, y, r, h, s in ((-.16, -.10, .120, .175, 3), (.03, -.205, .080, .110, 8)): cardon(p, [(x, y, -.01 + h * i / 7) for i in range(8)], r, 14, .17, sem=s, esp=5, forma=bola); [flor_cactus(p, Vector((x, y, h + r * .42)) + Vector((math.cos(a), math.sin(a), 0)) * r * .26, (math.cos(a) * .6, math.sin(a) * .6, 1), r * .34, s + int(a * 9), 'M_CvRosa' if s == 3 else 'M_CvNaranja') for a in (0, 2.1, 4.2)]
    M0 = T(.13, .08, -.015); Q = [(M0 @ rz(12), .175, .235)]; Q.append((Q[0][0] @ T(-.050, 0, .200) @ R('Y', -24) @ rz(22), .150, .205)); Q.append((Q[0][0] @ T(.048, 0, .195) @ R('Y', 17) @ rz(-18), .145, .195)); Q.append((Q[1][0] @ T(-.030, 0, .175) @ R('Y', -20) @ rz(-25), .120, .165)); Q.append((Q[1][0] @ T(.045, 0, .170) @ R('Y', 26) @ rz(16), .118, .160)); Q.append((Q[2][0] @ T(.020, 0, .172) @ R('Y', 6) @ rz(28), .118, .160)); Q.append((M0 @ T(-.02, -.02, .02) @ R('Y', -52) @ rz(-20), .120, .170))
    for i, (M, w, h) in enumerate(Q): penca(p, M, w, h, i, mat='M_Cactus' if i in (0, 6) else 'M_CactusClaro')
    for i in (2, 3, 4, 5):
        M, w, h = Q[i]
        for a in (50, 85, 118): q = M @ Vector((w * .48 * math.cos(math.radians(a)), 0, h * .5 + h * .50 * math.sin(math.radians(a)))); d = (M.to_3x3() @ Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))).normalized(); p.pon(bm_torno([(.008, 0), (.0150, .014), (.0135, .030), (.006, .034), (0, .030)], 7), 'M_Tuna', Matrix.Translation(q) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), sin_filo=True)
    piedritas(p, ((.25, -.12, .046), (-.27, .08, .055), (-.05, .04, .026))); [pasto_seco(p, x, y, 0, r, 9, 130 + i) for i, (x, y, r) in enumerate(((-.12, .16, .11), (.18, -.21, .09)))]; return fin(p, .12, .8, .45, 55, rayos=28)
def carcava(p, x, y, r, H, sem, cima=.16, na=34, nr=15, alarga=1.0, giro=0, puesto=0):
    """torre de la Tatacoa: capas en escalon y canales que bajan y se abren en el pie"""
    g = rz(giro); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []; nz = lambda a, b, c: ruidof(a + sem * 3.1, b + sem * 1.7, c)
    for i in range(nr + 1):
        u = i / nr; z = H * (1 - u ** 1.15); f = []
        for j in range(na + 1):
            a = PI2 * (j % na) / na; ca = .5 + .5 * math.cos(a * 7 + 1.6 * nz(math.cos(a) * 2, math.sin(a) * 2, 0)); q = r * (cima + (1 - cima) * (u ** 1.35)) * (1 + .13 * nz(math.cos(a) * 1.6, math.sin(a) * 1.6, z * 2.0)) * (1 - .26 * u ** .8 * (1 - ca) ** 1.5); cap = (z / H * 7.2 + .25 * nz(math.cos(a), math.sin(a), 5)) % 1; q *= 1 + .10 * (1 - u * .6) * (1 if cap < .55 else -.25)
            f.append((bm.verts.new((q * math.cos(a) * alarga, q * math.sin(a), z - .012)), a / PI2 * 2, z * 2.2))
        A.append(f)
    for a, b in zip(A, A[1:]):
        for j in range(na):
            q = (a[j], b[j], b[j + 1], a[j + 1]); fa = bm.faces.new([v[0] for v in q])
            for l, v in zip(fa.loops, q): l[luv].uv = v[1:]
    fa = bm.faces.new([v[0] for v in A[0][:-1]][::1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0003); bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update(); alto = {f for f in bm.faces if f.normal.z > .72}
    for f in alto:
        for l in f.loops: l[luv].uv = (l.vert.co.x * 1.1 + sem * .3, l.vert.co.y * 1.1 + .4)
    p.pon(bm, lambda f: 'M_TierraRoja' if f in alto else 'M_RocaRoja', T(x, y, puesto) @ g, uv=None)
def roca_roja_a():
    """tres torres"""
    p = Pieza('Roca_Roja_A'); carcava(p, -.07, .09, .235, .78, 3); carcava(p, .16, -.04, .175, .46, 8, .20); carcava(p, -.17, -.15, .145, .28, 13, .22); piedritas(p, ((.06, -.24, .040), (.24, -.21, .026), (-.02, -.20, .020))); [pasto_seco(p, x, y, 0, r, 9, 140 + i) for i, (x, y, r) in enumerate(((.05, -.17, .09), (.26, .14, .10)))]; return fin(p, .20, .9, .40, 60)
def roca_roja_b():
    """mesa baja con una piedra en equilibrio y un cardon chico"""
    p = Pieza('Roca_Roja_B'); carcava(p, -.04, .09, .285, .30, 21, .42, 40, 11, 1.12); carcava(p, -.07, .10, .060, .13, 25, .55, 14, 6, 1, 0, .270); p.pon(bm_roca(.098, 33, .62, 3), 'M_RocaRoja', T(-.065, .10, .445) @ rz(25), uv=2.2); carcava(p, .22, -.13, .115, .20, 29, .24, 24, 9); cardon(p, [(-.21, -.18, -.01 + .045 * i) for i in range(6)], .036, 8, .22, sem=4, esp=4); flor_cactus(p, (-.21, -.18, .247), (0, 0, 1), .026, 2, 'M_CvAmarillo'); piedritas(p, ((.05, -.23, .036), (-.10, -.23, .020), (.30, .04, .030))); pasto_seco(p, .08, -.18, 0, .09, 9, 150); return fin(p, .20, .9, .40, 60)
def estacion_nueva():
    """la estacion nueva: cal blanca, arcadas encendidas y un sol de vidrios sobre la puerta"""
    p = Pieza('Estacion_Nueva'); yF, yB, zs, h = -.25, .09, .042, .760; patio(p, 'M_Ladrillo', 2.0); RAY = ('M_VitralRojo', 'M_VitralNaranja', 'M_VitralAmarillo', 'M_VitralNaranja', 'M_VitralRosa')
    p.pon(bm_caja(2.0, yB - yF, h, 0, 1, 11), 'M_ParedBlanca', T(0, (yF + yB) / 2, h / 2 + .02), uv=1.2); p.pon(bm_caja(2.016, yB - yF + .016, .110, .005, 1, 5), 'M_CvTurquesa', T(0, (yF + yB) / 2, zs + .054)); p.pon(bm_caja(2.024, yB - yF + .024, .014, .003, 1), 'M_PintaBlanca', T(0, (yF + yB) / 2, zs + .116))
    for s in (-1, 1):
        for xx in (.56, .85): ventana_sol(p, s * xx, yF - .006, zs + .150, .205, .400)
        yc = -.335; zv = .700
        for xx in (.415, .705, 1.0): columna(p, s * xx, yc, zs, zv, .025, .16, 'M_PintaBlanca')
        for a, b in ((.415, .705), (.705, 1.0)):                                # arcos del corredor
            m = (a + b) / 2; q = (b - a) / 2 - .020; pts = [(a, zv)] + [(m - q * math.cos(math.pi * i / 10), zv - .125 + .105 * math.sin(math.pi * i / 10)) for i in range(11)] + [(b, zv), (b, zv + .045), (a, zv + .045)]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((s * u, yc - .020, v)) for u, v in pts]); e = bmesh.ops.extrude_face_region(bm, geom=[f]); [setattr(v, 'co', v.co + Vector((0, .040, 0))) for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]; bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); p.pon(bm, 'M_ParedBlanca', uv=1.4)
        x0, x1 = (0, 1.12) if s > 0 else (-1.12, 0); ys, yn, za, yr, zr = -.380, .195, .755, -.08, .990; tejado(p, (x0, ys, za), (x1, ys, za), (x0, yr, zr), (x1, yr, zr), sem=3 + s); tejado(p, (x1, yn, za), (x0, yn, za), (x1, yr, zr), (x0, yr, zr), sem=6 + s, ancho=.075, largo=.10); cumbrera(p, (x0, yr, zr + .006), (x1, yr, zr + .006), .034); p.pon(bm_tubo([(s * 1.12, ys, za - .010), (s * 1.12, yr, zr - .006), (s * 1.12, yn, za - .010)], .011, 4), 'M_CvTurquesa'); p.pon(bm_caja(.80, .014, .020, .003, 1), 'M_CvTurquesa', T(s * .71, ys + .010, za - .014))
        bm = bmesh.new(); bm.faces.new([bm.verts.new((s * 1.0, y, z)) for y, z in ((yF, h), (yB, h), (yr, zr - .03))]); p.pon(bm, 'M_ParedBlanca', uv=1.2, invertir=s < 0)
        banderines(p, (s * .36, -.410, .860), (s * 1.10, -.410, .730), .030, 11, ('M_CvAmarillo', 'M_CvRosa', 'M_CvTurquesa', 'M_CvNaranja', 'M_CvMorado')); farol_colgante(p, s * .56, yc, zv - .012, 1.2, .020) if False else None
    # espadana: frontis alto de remate redondo
    x, y0, y1, zh, rr = .345, -.395, .060, .830, .300; pts = [(-x, zs), (x, zs), (x, zh)] + [(.318, zh + .018)] + [(rr * math.cos(math.pi * i / 22), zh + .030 + rr * 1.06 * math.sin(math.pi * i / 22)) for i in range(23)] + [(-.318, zh + .018), (-x, zh)]
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, y0, b)) for a, b in pts]); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_ParedBlanca', uv=1.2, sin_filo=False); bm = bmesh.new(); m = len(pts); A = [bm.verts.new((a, y0, b)) for a, b in pts]; B = [bm.verts.new((a, y1 if b < zh + .02 else y0 + .16, b)) for a, b in pts]; [bm.faces.new((A[(i + 1) % m], A[i], B[i], B[(i + 1) % m])) for i in range(m) if i]; p.pon(bm, 'M_ParedBlanca', uv=1.2); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, y0 + .16, b)) for a, b in pts[2:]]); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_ParedBlanca', uv=1.2, invertir=True)
    arco_ = [Vector(((rr + .012) * math.cos(math.pi * i / 22), y0 + .08, zh + .038 + (rr + .012) * 1.06 * math.sin(math.pi * i / 22))) for i in range(23)]
    for i in range(22):                                                        # tejas de canto sobre el arco
        c = (arco_[i] + arco_[i + 1]) / 2; d = arco_[i + 1] - arco_[i]; a = math.degrees(math.atan2(d.z, d.x)); p.pon(bm_torno([(.034, -.096), (.028, .102)], 6, math.pi), 'M_Teja', Matrix.Translation(c) @ R('Y', -a + 180) @ R('X', 90) @ S(.80, .62, 1), uv=2.2, ao=.82 + .18 * ((i * 7) % 5) / 5)
    for s in (-1, 1): p.pon(bm_caja(.085, .20, .026, .005, 1), 'M_CvTurquesa', T(s * (x - .015), y0 + .080, zh + .004)); p.pon(bm_torno([(.020, 0), (.014, .012), (.030, .034), (.030, .046), (.012, .070), (.004, .096), (0, .098)], 12), 'M_MarcoDorado', T(s * (x - .015), y0 + .050, zh + .016)); p.pon(bm_caja(.052, .030, zh - zs - .03, .005, 1), 'M_CvTurquesa', T(s * (x - .020), y0 - .008, (zh + zs) / 2))
    # sol de vidrios
    cz, r0, r1 = zh + .022, .090, .238; k = 9; M = T(0, y0 - .006, cz) @ R('X', 90)
    for i in range(k):
        a0, a1 = math.pi * i / k + .022, math.pi * (i + 1) / k - .022; q = 4; bm = bmesh.new(); f = bm.faces.new([bm.verts.new((r1 * math.cos(a0 + (a1 - a0) * j / q), r1 * math.sin(a0 + (a1 - a0) * j / q), .004)) for j in range(q + 1)] + [bm.verts.new(((r0 + .010) * math.cos(a1 - (a1 - a0) * j / 2), (r0 + .010) * math.sin(a1 - (a1 - a0) * j / 2), .004)) for j in range(3)]); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, RAY[(i if i < 5 else 8 - i) % 5], M, uv=2, fantasma=True)
        a = math.pi * i / k; i and p.pon(bm_tubo([((r0) * math.cos(a), (r0) * math.sin(a), .008), (r1 * math.cos(a), r1 * math.sin(a), .008)], .0055, 4), 'M_MarcoDorado', M)
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((r0 * math.cos(math.pi * i / 14), r0 * math.sin(math.pi * i / 14), .006)) for i in range(15)]); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_VitralAmarillo', M, uv=2, fantasma=True); [p.pon(bm_tubo([(q * math.cos(math.pi * i / 18), q * math.sin(math.pi * i / 18), .008) for i in range(19)], g, 5), 'M_MarcoDorado', M) for q, g in ((r0, .0060), (r1 + .004, .0100))]; p.pon(bm_caja(.530, .030, .024, .004, 1), 'M_MarcoDorado', T(0, y0 - .010, cz - .012))
    # letrero 13 y puerta
    p.pon(bm_caja(.250, .030, .100, .012, 2), 'M_PintaAzul', T(0, y0 - .012, .735)); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, y0 - .0290, .735 + b)) for a, b in ((-.105, -.038), (.105, -.038), (.105, .038), (-.105, .038))]); p.pon(bm, 'M_Letrero13', uv=lambda co, n: ((co.x + .105) / .21, (co.z - .697) / .076), fantasma=True); p.pon(bm_tubo([(a, y0 - .028, .735 + b) for a, b in contorno_redondo(.232, .088, .012, 3)], .0050, 4, cerrado=True), 'M_MarcoDorado')
    puerta_doble(p, 0, y0 - .008, zs, .330, .570); moldura_arco(p, 0, y0 - .010, zs, .378, .594, .0130, 'M_CvTurquesa')
    for s in (-1, 1): z = farol_colgante(p, s * .262, y0 - .055, .600, 1.15, .010); p.pon(bm_tubo([(s * .262, y0 + .01, .625), (s * .262, y0 - .04, .630), (s * .262, y0 - .055, .600)], .0055, 4), 'M_Hierro')
    # bancas, materas con cactus y faroles
    for s in (-1, 1): banca(p, s * .700, -.440, zs, 0, .280); M = T(s * 1.060, -.470, zs); p.pon(bm_torno([(.036, 0), (.050, .056), (.056, .058), (.056, .074), (.046, .074), (.044, .060), (0, .060)], 12), 'M_Barro', M); p.pon(bm_torno([(.0445, .024), (.0500, .028), (.0520, .042), (.0490, .046)], 12), 'M_CvTurquesa', M); cardon(p, [M @ Vector((0, 0, .050 + .030 * i)) for i in range(6)], .027, 7, .22, sem=3, esp=3); flor_cactus(p, M @ Vector((0, 0, .222)), (0, 0, 1), .024, 1)
    for s, xx in ((-1, .445), (1, .445)): tina(p, s * xx, -.500, .034, 'M_Barro', zs, 'M_CvAmarillo')
    return fin(p, .18, .9, .36, 42, rayos=40)
def ventana_sol(p, x, y, z, w, h):
    ventanal(p, x, y, z, w, h); p.pon(bm_caja(w + .05, .022, .016, .003, 1), 'M_CvTurquesa', T(x, y - .004, z - .008))
def isla_casita_desierto():
    """casa de adobe de dos cubos, vigas afuera, ramada de palma, tinajas y cardon"""
    p = Pieza('Isla_Casita_Desierto'); base_isla(p, .214, 'M_TierraRoja', .034, 36, .003)
    def cubo(x0, x1, y0, y1, z0, z1):
        bm = bm_caja(x1 - x0, y1 - y0, z1 - z0, .012, 2, 3); p.pon(bm, 'M_ParedAdobe', T((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), uv=2); p.pon(bm_anillo(contorno_redondo(x1 - x0 + .004, y1 - y0 + .004, .012, 2), [(0, -.004), (0, .018), (.005, .022), (.016, .022), (.020, -.002)]), 'M_ParedAdobe', T((x0 + x1) / 2, (y0 + y1) / 2, z1), uv=2); p.pon(bm_caja(x1 - x0 - .03, y1 - y0 - .03, .004), 'M_TierraRoja', T((x0 + x1) / 2, (y0 + y1) / 2, z1 + .002), uv=3, ao=.8)
    cubo(-.150, .100, -.060, .110, .030, .225); cubo(-.140, -.010, -.030, .105, .225, .365)
    for i in range(5): p.pon(bm_tubo([(-.130 + .052 * i, -.040, .205), (-.130 + .052 * i, -.082, .203)], .0070, 6), 'M_MaderaOscura', uv=2)
    for i in range(3): p.pon(bm_tubo([(-.118 + .043 * i, -.010, .345), (-.118 + .043 * i, -.048, .343)], .0062, 6), 'M_MaderaOscura', uv=2)
    portal(p, -.034, -.064, .034, .068, .140, 'M_CvTurquesa'); ventanita(p, -.110, -.063, .094, .046, .062, 'M_CvTurquesa', None, 'M_CvTurquesa'); ventanita(p, .050, -.063, .094, .046, .062, 'M_CvTurquesa', None, 'M_CvTurquesa'); ventanita(p, -.075, -.033, .262, .046, .064, 'M_CvTurquesa', arco=True)
    for x, y in ((.092, -.130), (.178, -.085), (.170, .060)): p.pon(bm_tubo([(x, y, .030), (x, y, .170)], .0075, 5), 'M_Madera', uv=3)               # ramada
    paja(p, (.080, -.150, .166), (.192, -.150, .166), (.080, .085, .208), (.192, .085, .208), 5, 3, .034, .012, .010); tina(p, .120, -.050, .022, 'M_Barro', .034, 'M_CvAmarillo'); tina(p, .150, -.085, .017, 'M_Barro', .034); tina(p, .050, .060, .016, 'M_Barro', .230)
    cardon(p, [(-.172, -.085, .028 + .034 * i) for i in range(7)], .021, 7, .22, sem=3, esp=4); cardon(p, suave([(-.172, -.085, .110), (-.200, -.095, .118), (-.206, -.097, .150), (-.206, -.097, .185)], 2), .013, 6, .22, sem=4, esp=3); flor_cactus(p, (-.172, -.085, .250), (0, 0, 1), .017, 3); piedritas(p, ((-.060, -.165, .018), (.030, -.170, .012))); bombillos(p, (-.150, -.085, .218), (.092, -.135, .172), .022, 6, r=.0065)
    return fin(p, .10, .9, .42, 42)

PIEZAS = {'Palma_Coco_A': palma_coco_a, 'Palma_Coco_B': palma_coco_b, 'Mangle': mangle, 'Canoa': canoa, 'Deco_Costa_A': deco_costa_a, 'Deco_Costa_B': deco_costa_b, 'Posada': posada, 'Isla_Casita_Costa': isla_casita_costa,
          'Frailejon_A': frailejon_a, 'Frailejon_B': frailejon_b, 'Pino': pino, 'Roca_Paramo': roca_paramo, 'Casa_Correo': casa_correo, 'Isla_Casita_Paramo': isla_casita_paramo,
          'Cactus_A': cactus_a, 'Cactus_B': cactus_b, 'Roca_Roja_A': roca_roja_a, 'Roca_Roja_B': roca_roja_b, 'Estacion_Nueva': estacion_nueva, 'Isla_Casita_Desierto': isla_casita_desierto}
if __name__ == '__main__': hacer(PIEZAS)
