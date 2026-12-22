# -*- coding: utf-8 -*-
"""Escenario que rodea al tablero (FASE 2). Uso: Blender -b -P r13_fase2.py -- [pieza...]
DET: 1 = juego, 2 = laminas (mas segmentos)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_deco import *
import r13_carretera as C
from mathutils import noise as nz
DET = 1
def rz(a): return R('Z', a)
def ruidof(x, y, z=0): return nz.noise(Vector((x, y, z)))
def mezcla(a, b, t): return a + (b - a) * t

def fin(p, dist=.16, fuerza=1.0, minimo=.35, angulo=40, suelo=0, extra=(), rayos=56):
    ps = p if isinstance(p, (list, tuple)) else [p]; ob = [q.objeto(angulo) for q in ps]; hornear_ao(ob, dist=dist, fuerza=fuerza, minimo=minimo, suelo=suelo, rayos=rayos); return ob

# ------------------------------------------------------------------ piezas comunes
def bm_hoja2(L, W, sube=30, cae=.5, nf=6, onda=.03, pliegue=.24, fase=0.0, punta=.80):
    """hoja grande de cafe: cinco columnas, borde ondulado, punta larga"""
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); e = math.radians(sube); V = []; nf *= DET
    for i in range(nf + 1):
        t = i / nf; y = L * (t * math.cos(e) + cae * .18 * t * t); z = L * (t * math.sin(e) - cae * t * t)
        w = W / 2 * (math.sin(math.pi * t ** punta) ** .78 if 0 < i < nf else 0)
        if w == 0: V.append([(bm.verts.new((0, y, z)), .5, t)]); continue
        V.append([(bm.verts.new((s * w, y, z + abs(s) ** 1.3 * w * pliegue + onda * L * math.sin(t * 15 + fase + (1.7 if s > 0 else 0)) * s * s)), s / 2 + .5, t) for s in (-1, -.5, 0, .5, 1)])
    def cara(*q):
        f = bm.faces.new([a[0] for a in q])
        for l, a in zip(f.loops, q): l[luv].uv = (a[1], a[2])
    for a, b in zip(V, V[1:]):
        for j in range(4):
            if len(a) == 1: cara(a[0], b[j + 1], b[j])
            elif len(b) == 1: cara(a[j], a[j + 1], b[0])
            else: cara(a[j], a[j + 1], b[j + 1], b[j])
    return bm

def cereza(p, co, r):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8 * DET, v_segments=6 * DET, radius=r); p.pon(bm, 'M_Cereza', T(*co), sin_filo=True)
    if DET > 1: p.pon(bm_torno([(r * .20, r * .93), (r * .12, r * 1.02), (0, r * .99)], 8), 'M_Rama', T(*co))

def racimo2(p, co, r, n, sem):
    """racimo apretado de cerezas, cada una con su brillo"""
    rnd = random.Random(sem); H = []
    for i in range(n * 12):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(-.25, 1), rnd.gauss(.15, .75))).normalized() * r * rnd.uniform(.95, 1.75)
        if all((d - q).length > r * 1.45 for q in H): H.append(d)
        if len(H) >= n: break
    for d in H: cereza(p, Vector(co) + d, r * rnd.uniform(.92, 1.06))

def rama_cafe(p, B, az, L, alza, cae, pares, hoja, sem, racimos=1, nf=5, clara=.45, ao0=.55, r=.012):
    """rama arqueada con hojas opuestas grandes y racimos en los nudos. B = base, az = rumbo en grados (0 = este)"""
    rnd = random.Random(sem); a = math.radians(az); dh = Vector((math.cos(a), math.sin(a), 0)); P = lambda u: B + dh * L * u + Vector((0, 0, L * (alza * u - cae * u * u)))
    p.pon(bm_tubo([P(u / 6) for u in range(7)], r, 5 * DET, escala=[1.2, 1.1, 1, .9, .75, .6, .45]), 'M_Rama', uv=2, ao=.8)
    for k in range(pares + 1):
        u = .20 + .80 * k / pares; c = P(u); ul = k == pares; Lh = hoja * (1.05 - .22 * u) * rnd.uniform(.9, 1.1); pend = math.degrees(math.atan(alza - 2 * cae * u)) * .55
        for s in ((0,) if ul else (-1, 1)):
            luz = ao0 + (1 - ao0) * min(1, .25 + .75 * u + rnd.uniform(-.1, .1)); m = 'M_HojaCafe'
            p.pon(bm_hoja2(Lh, Lh * .46, pend + rnd.uniform(6, 24), .52, nf, .022, .26, rnd.uniform(0, 6)), m, Matrix.Translation(c) @ rz(az - 90 + s * rnd.uniform(48, 70)) @ R('Y', s * 16 + rnd.uniform(-8, 8)), uv=None, ao=luz)
        if not ul and pares - 1 - k < racimos: racimo2(p, c + Vector((0, 0, hoja * .05)) + dh * L * .04, hoja * .098, 8, sem * 41 + k)

def tejado(p, A0, A1, B0, B1, ancho=.054, largo=.085, sem=1, lisa=False, t0=.74):
    """faldon trapezoidal de tejas de barro: alero A0->A1, cumbrera B0->B1 (izquierda a derecha mirandolo de frente)"""
    A0, A1, B0, B1 = map(Vector, (A0, A1, B0, B1)); rnd = random.Random(sem); ex = (A1 - A0).normalized(); W = (A1 - A0).length; up = (B0 - A0) - ex * (B0 - A0).dot(ex); L = up.length; ey = up.normalized(); n = ex.cross(ey); b0 = (B0 - A0).dot(ex); b1 = (B1 - A0).dot(ex)
    F = Matrix((ex, ey, n)).transposed().to_4x4(); F.translation = A0
    bm = bmesh.new(); nx, ny = 10, 3; V = []
    for j in range(ny + 1): t = j / ny; V.append([bm.verts.new((mezcla(mezcla(0, b0, t), mezcla(W, b1, t), i / nx), L * t, -.003)) for i in range(nx + 1)])
    for j in range(ny):
        for i in range(nx):
            try: bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
            except ValueError: pass
    p.pon(bm, 'M_Teja', F, uv=lambda co, _: (co.x * 2, co.y * 2 + co.z * 2), ao=.45)
    if lisa: return
    filas = max(1, round(L / largo)); lt = L / filas; cols = max(1, round(W / ancho)); dx = W / cols; r = dx * .60; m = 4 * DET
    for f in range(filas):
        t = (f + .5) / filas; x0, x1 = mezcla(0, b0, t), mezcla(W, b1, t)
        for c in range(cols):
            x = dx * (c + .5)
            if x < x0 - dx * .25 or x > x1 + dx * .25: continue
            bm = bmesh.new(); a, b, a2 = [], [], []
            for i in range(m + 1): g = math.pi * i / m; a.append(bm.verts.new((r * math.cos(g), -lt * .62, r * .84 * math.sin(g) + .007))); b.append(bm.verts.new((r * .80 * math.cos(g), lt * .56, r * .60 * math.sin(g) - .004))); a2.append(bm.verts.new((r * .76 * math.cos(g), -lt * .62, r * .58 * math.sin(g) + .004)))
            for i in range(m):
                bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
                if f == 0 or DET > 1: bm.faces.new((a[i + 1], a2[i + 1], a2[i], a[i]))
            bm.normal_update()
            if sum(q.normal.z for q in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
            k = rnd.uniform(t0, 1.0) * (.80 if rnd.random() < .08 else 1)
            p.pon(bm, 'M_Teja', F @ T(x, lt * (f + .5), 0) @ rz(rnd.uniform(-1.8, 1.8)), uv=2.2, ao=k, desfase=(rnd.random(), rnd.random()))

def cumbrera(p, P, Q, r=.032, paso=.075, sem=3):
    """tejas de remate a lo largo de una arista (de abajo hacia arriba)"""
    P, Q = Vector(P), Vector(Q); d = Q - P; L = d.length; n = max(1, round(L / paso)); ey = d.normalized(); ex = ey.cross(Vector((0, 0, 1))).normalized(); ez = ex.cross(ey); rnd = random.Random(sem)
    F = Matrix((ex, ey, ez)).transposed().to_4x4()
    for i in range(n): M = F.copy(); M.translation = P + d * (i + .5) / n; p.pon(bm_torno([(r * .80, L / n * .56), (r * 1.06, -L / n * .60)][::-1], 6 * DET, math.pi), 'M_Teja', M @ R('X', -90) @ T(0, 0, 0), uv=2.2, ao=rnd.uniform(.8, 1), desfase=(rnd.random(), 0))

def arco_pts(w, h, n=8):
    r = w / 2; return [(-r, 0), (r, 0)] + [(r * math.cos(math.pi * i / n), h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]

def moldura_arco(p, x, y, z, w, h, r, mat, ao=1):
    """tubo que bordea un arco (sin la base)"""
    M = T(x, y, z) @ R('X', 90); q = arco_pts(w, h, 8 * DET)[1:] + [(-w / 2, 0)]; p.pon(bm_tubo([M @ Vector((a, b, 0)) for a, b in q], r, 4 * DET), mat, uv=2, ao=ao)

def puerta_doble(p, x, y, z, w, h):
    """portal de dos hojas: cristales encendidos arriba, tableros de madera abajo"""
    M = T(x, y, z) @ R('X', 90); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, b, .002)) for a, b in arco_pts(w, h, 8 * DET)]); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_VentanaLuz', M, uv=lambda co, n: ((co.x - x) / w + .5, (co.z - z) / h))
    zb = h * .34
    for s in (-1, 1):
        p.pon(bm_caja(w * .46, zb, .014, .003, 1), 'M_MaderaOscura', M @ T(s * w * .25, zb / 2, .006), uv=2); p.pon(bm_caja(w * .30, zb * .66, .010, .004, 1), 'M_Madera', M @ T(s * w * .25, zb / 2, .014), uv=2)
        p.pon(bm_caja(.012, h * .80, .012), 'M_MaderaOscura', M @ T(s * w * .25, h * .42, .006), uv=2); bolita(p, M @ Vector((s * w * .05, zb * 1.12, .020)), .008, 'M_BordeParada')
    p.pon(bm_caja(.016, h, .016), 'M_MaderaOscura', M @ T(0, h / 2, .008), uv=2)
    for k in (.36, .56, .74): p.pon(bm_caja(w * .96, .010, .012), 'M_MaderaOscura', M @ T(0, h * k, .006), uv=2)
    moldura_arco(p, x, y - .006, z, w, h, .011, 'M_MaderaOscura'); moldura_arco(p, x, y - .004, z, w + .045, h + .022, .014, 'M_Bordillo')

def ventanal(p, x, y, z, w, h):
    ventana_arco(p, x, y, z, w, h); moldura_arco(p, x, y - .002, z, w + .044, h + .022, .013, 'M_Bordillo')

def columna(p, x, y, z0, z1, r=.026, pie=.10, mat='M_AzulColonial'):
    n = 10 * DET; p.pon(bm_caja(.088, .088, .045, .006, 1), 'M_Bordillo', T(x, y, z0 + .022), uv=2)
    p.pon(bm_torno([(r * 1.65, z0 + .044), (r * 1.65, z0 + .056), (r * 1.30, z0 + .066), (r * 1.22, z0 + pie), (r * 1.42, z0 + pie + .006), (r * 1.42, z0 + pie + .016), (r * 1.10, z0 + pie + .024)], n), 'M_ZocaloRojo', T(x, y, 0), uv=2)
    p.pon(bm_torno([(r * 1.10, z0 + pie + .022), (r * 1.06, mezcla(z0 + pie, z1, .4)), (r * .92, z1 - .055), (r * 1.25, z1 - .045), (r * 1.25, z1 - .034), (r * 1.0, z1 - .028), (r * 1.5, z1 - .010), (r * 1.5, z1)], n), mat, T(x, y, 0))

def banca(p, x, y, z, giro=0, L=.34):
    M = T(x, y, z) @ rz(giro)
    for i in range(4): p.pon(bm_caja(L, .022, .012, .003, 1), 'M_Madera', M @ T(0, -.045 + .027 * i, .098), uv=2, desfase=(i * .3, 0))
    for i in range(3): p.pon(bm_caja(L, .010, .026, .003, 1), 'M_Madera', M @ T(0, .056 + .006 * i, .135 + .034 * i) @ R('X', -10), uv=2, desfase=(i * .23, .4))
    for s in (-1, 1):
        q = s * L * .40; p.pon(bm_tubo([(q, -.052, 0), (q, -.046, .085), (q, .046, .088), (q, .062, .0)], .0065, 4), 'M_Hierro', M); p.pon(bm_tubo([(q, .046, .088), (q, .074, .225)], .0065, 4), 'M_Hierro', M); p.pon(bm_tubo([(q, -.052, .096), (q, -.056, .135), (q, .050, .145)], .0055, 4), 'M_Hierro', M)

def farol_colgante(p, x, y, zt, k=1.5, cadena=.06):
    """farol que cuelga de la viga; el centro de la luz queda en zt - cadena - .06 k"""
    p.pon(bm_tubo([(x, y, zt), (x, y, zt - cadena)], .0035, 4), 'M_Hierro'); C.farolito(p, x, y, zt - cadena - .098 * k, k); return zt - cadena - .060 * k

# ------------------------------------------------------------------ Terminal
def terminal(atras=False):
    import r13_bus as Bu
    p = Pieza('Terminal'); yF, yB = -.25, .09; x0, x1 = -1.0, 1.0; h = .80; zs = .042
    # patio de ladrillo con bordillo y grada
    p.pon(bm_caja(2.30, .86, .040, .008, 1, 10), 'M_Ladrillo', T(0, -.13, .021), uv=lambda co, n: (co.x * 2.0, (co.y if abs(n.z) > .5 else co.z) * 2.0))
    p.pon(bm_anillo(contorno_redondo(2.34, .90, .05, 3), [(-.006, 0), (0, .034), (.006, .046), (.026, .046), (.032, .040)]), 'M_Bordillo', T(0, -.13, 0), uv=1)
    p.pon(bm_caja(.62, .10, .026, .008, 1), 'M_Bordillo', T(0, -.60, .012), uv=1)
    # cuerpo
    p.pon(bm_caja(x1 - x0, yB - yF, h, 0, 1, 11), 'M_Pared', T(0, (yF + yB) / 2, h / 2 + .02), uv=1.2)
    p.pon(bm_caja(x1 - x0 + .016, yB - yF + .016, .135, .005, 1, 5), 'M_ZocaloRojo', T(0, (yF + yB) / 2, zs + .066), uv=1.2)
    p.pon(bm_caja(x1 - x0 + .022, yB - yF + .022, .016, .003, 1), 'M_AzulColonial', T(0, (yF + yB) / 2, zs + .142)); p.pon(bm_caja(x1 - x0 + .03, yB - yF + .03, .020, .004, 1), 'M_Bordillo', T(0, (yF + yB) / 2, h - .035), uv=1)
    # ventanas, portal, columnas y viga
    for s in (-1, 1): ventanal(p, s * .715, yF - .006, zs + .165, .270, .400)
    puerta_doble(p, 0, yF - .010, zs, .330, .570); yc = -.325; zv = .742
    for x in (-1.0, -.365, .365, 1.0):
        columna(p, x, yc, zs, zv, .027, .20)
        for s in (-1, 1):
            if abs(x + s * .1) < 1.0: p.pon(bm_tubo([(x + s * .020, yc, zv - .085), (x + s * .055, yc, zv - .030), (x + s * .100, yc, zv - .002)], .011, 4), 'M_MaderaOscura', uv=2)
    p.pon(bm_caja(2.14, .046, .046, .006, 1), 'M_MaderaOscura', T(0, yc, zv + .022), uv=2)
    for i in range(17): p.pon(bm_caja(.022, .16, .024), 'M_MaderaOscura', T(-1.04 + 2.08 * i / 16, -.315, zv + .052), uv=2)
    # techo a cuatro aguas
    ex, ys, yn, za, yr, zr, xr = 1.13, -.405, .20, .816, -.105, 1.035, .88
    tejado(p, (-ex, ys, za), (ex, ys, za), (-xr, yr, zr), (xr, yr, zr), sem=3); tejado(p, (ex, ys, za), (ex, yn, za), (xr, yr, zr), (xr, yr + .001, zr), sem=5); tejado(p, (-ex, yn, za), (-ex, ys, za), (-xr, yr + .001, zr), (-xr, yr, zr), sem=6)
    tejado(p, (ex, yn, za), (-ex, yn, za), (xr, yr, zr), (-xr, yr, zr), sem=4, ancho=.075, largo=.10)
    cumbrera(p, (-xr, yr, zr + .006), (xr, yr, zr + .006), .036)
    for s in (-1, 1): cumbrera(p, (s * ex, ys, za + .012), (s * xr, yr, zr + .010), .032); cumbrera(p, (s * ex, yn, za + .012), (s * xr, yr, zr + .010), .032)
    p.pon(bm_caja(2 * ex - .02, .016, .022, .003, 1), 'M_MaderaOscura', T(0, ys + .012, za - .016), uv=2)
    # porton con frontis y reloj (23:57)
    w = .255; yp = -.475; zp = .735; zc = .955
    for s in (-1, 1): columna(p, s * .205, yp + .03, zs, zp, .024, .20)
    p.pon(bm_caja(.50, .040, .042, .005, 1), 'M_MaderaOscura', T(0, yp + .03, zp + .020), uv=2)
    bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-w + .02, yp + .012, zp + .035), (w - .02, yp + .012, zp + .035), (0, yp + .012, zc - .012))]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True); p.pon(bm, 'M_Pared', uv=1.4)
    tejado(p, (-w - .035, yr, zp + .030), (-w - .035, yp - .025, zp + .030), (0, yr, zc + .010), (0, yp - .025, zc + .010), sem=8); tejado(p, (w + .035, yp - .025, zp + .030), (w + .035, yr, zp + .030), (0, yp - .025, zc + .010), (0, yr, zc + .010), sem=9); cumbrera(p, (0, yp - .03, zc + .016), (0, yr, zc + .016), .032)
    for s in (-1, 1): p.pon(bm_tubo([(s * (w + .030), yp - .020, zp + .022), (0, yp - .020, zc + .002)], .010, 4), 'M_MaderaOscura', uv=2)
    Mr = T(0, yp + .006, zp + .092) @ R('X', 90); p.pon(bm_torno([(.062, -.006), (.062, .008), (.055, .014), (.051, .010)], 20), 'M_BordeParada', Mr); bm = bmesh.new(); bm.faces.new([bm.verts.new((.052 * math.cos(2 * math.pi * i / 20), .052 * math.sin(2 * math.pi * i / 20), .010)) for i in range(20)]); p.pon(bm, 'M_Reloj', Mr)
    for k in range(12): a = math.pi * k / 6; p.pon(bm_caja(.004, .009 if k % 3 == 0 else .005, .003), 'M_Hierro', Mr @ R('Z', math.degrees(a)) @ T(0, .043, .0115))
    for a, L, g in ((18, .040, .0055), (2, .030, .007)): p.pon(bm_caja(g, L, .003), 'M_Hierro', Mr @ R('Z', a) @ T(0, L * .42, .014))
    # chimenea
    p.pon(bm_caja(.11, .10, .20, .006, 1), 'M_Pared', T(-.60, -.02, 1.03), uv=1.4); p.pon(bm_caja(.14, .13, .024, .006, 1), 'M_Teja', T(-.60, -.02, 1.138), uv=2); p.pon(bm_caja(.07, .06, .02), 'M_Hierro', T(-.60, -.02, 1.148), ao=.4)
    # faroles colgados de la viga, macetas, banca, equipaje, bugambilia trepadora
    for s in (-1, 1): farol_colgante(p, s * .520, -.400, .775, 1.55, .045)
    for x, y, r, s in ((-.90, -.455, .062, 11), (-.30, -.515, .050, 12), (.30, -.515, .050, 13), (1.035, -.470, .058, 14)): maceta(p, x, y, r, s, zs)
    banca(p, .715, -.400, zs, 0, .36); banca(p, -.640, -.400, zs, 0, .30)
    Bu.costal(p, T(-.955, -.36, zs + .045) @ rz(80), .050, .080, .044, 3); Bu.costal(p, T(.455, -.500, zs + .045) @ rz(82), .052, .085, .045, 1); Bu.costal(p, T(.460, -.490, zs + .118) @ rz(98), .048, .078, .040, 2)
    rnd = random.Random(4); tr = [Vector((1.07, -.36, zs)), Vector((1.085, -.385, .30)), Vector((1.075, -.40, .58)), Vector((1.04, -.425, .80)), Vector((.93, -.36, .90)), Vector((.80, -.28, .96))]; p.pon(bm_tubo(tr, .012, 4, escala=[1.3, 1.1, 1, .9, .8, .5]), 'M_Rama', uv=2)
    for i, (t, r) in enumerate(((1.6, .060), (2.3, .075), (2.9, .095), (3.4, .105), (4.0, .100), (4.6, .080))): k = int(t); c = tr[k].lerp(tr[min(k + 1, 5)], t - k); bugambilia(p, c + Vector((rnd.uniform(-.02, .02), -.02, 0)), r, 13, 60 + i, 12)
    for x, y, r, s in ((-1.10, -.50, .13, 21), (1.13, -.34, .11, 22)): mata(p, (x, y, .01), r, 9, s)
    return fin(p, .15, .80, .42)

# ------------------------------------------------------------------ Loma con surcos de cafetal
def alto_loma(x, y):
    d = math.hypot(x / 1.75, y / 1.10); b = max(0, 1 - d * d); return .98 * b ** 1.25 * (1 + .16 * ruidof(x * 1.1 + 4, y * 1.3)) + .05 * ruidof(x * 3, y * 3 + 9) * b
def seto(p, pts, r, sem, lados=5):
    """surco de cafetal: cordon de matas con bultos, seccion de media cana"""
    rnd = random.Random(sem); n = len(pts); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); lao = bm.loops.layers.float.new('aoM'); A = []; L = 0
    for i, q in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); l = Vector((-t.y, t.x, 0)).normalized(); k = r * (1.22 if i % 2 else .74) * rnd.uniform(.88, 1.12) * (1 if 0 < i < n - 1 else .25); L += (q - pts[i - 1]).length if i else 0; lz = rnd.uniform(.80, 1)
        A.append([(bm.verts.new(q + l * math.cos(math.pi * j / lados) * k * 1.12 + Vector((0, 0, math.sin(math.pi * j / lados) * k * 1.45 - r * .10))), L * 2.4, j / lados * r * 2.8 * 2.4, lz * (.30 + .70 * math.sin(math.pi * j / lados))) for j in range(lados + 1)])
    for a, b in zip(A, A[1:]):
        for j in range(lados):
            q = (a[j], b[j], b[j + 1], a[j + 1]); f = bm.faces.new([v[0] for v in q])
            for l, v in zip(f.loops, q): l[luv].uv = (v[1], v[2]); l[lao] = v[3]
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    p.pon(bm, 'M_Follaje', uv=None, sin_filo=True)

def arbolito(p, x, y, z, r, sem, copas=4):
    rnd = random.Random(sem); p.pon(bm_tubo([(x, y, z - .02), (x + .01, y, z + r * 1.2)], r * .12, 4), 'M_Rama', uv=2)
    for k in range(copas):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2 if DET == 1 else 3, radius=r * rnd.uniform(.58, .80))
        for v in bm.verts: v.co *= 1 + .22 * ruidof(*(v.co * (2.6 / r) + Vector((sem, k, 0)))) + rnd.uniform(-.04, .04)
        q = Vector((x + rnd.uniform(-.6, .6) * r, y + rnd.uniform(-.4, .4) * r, z + r * rnd.uniform(1.1, 1.75))); p.pon(bm, 'M_Follaje', T(*q) @ S(1.12, 1, .82), uv=.30 / r, ao=lambda c, z0=z + r: .34 + .66 * max(0, min(1, (c.z - z0) / (1.35 * r))), sin_filo=True, desfase=(rnd.random(), rnd.random()))

def loma():
    p = Pieza('Loma'); rnd = random.Random(12); bm = bmesh.new(); nr, na = 10 * DET, 36 * DET; c = bm.verts.new((0, 0, alto_loma(0, 0))); ant = None
    for k in range(1, nr + 1):
        u = (k / nr) ** .85; ar = [bm.verts.new((1.75 * u * math.cos(2 * math.pi * i / na), 1.10 * u * math.sin(2 * math.pi * i / na), alto_loma(1.75 * u * math.cos(2 * math.pi * i / na), 1.10 * u * math.sin(2 * math.pi * i / na)) - (.10 if k == nr else 0))) for i in range(na)]
        for i in range(na): j = (i + 1) % na; bm.faces.new((c, ar[i], ar[j]) if ant is None else (ant[i], ar[i], ar[j], ant[j]))
        ant = ar
    p.pon(bm, 'M_Hierba', uv=1.0, ao=lambda q: .95 - .42 * min(1, max(0, q.z) * 4), sin_filo=True)
    for f in range(12):                                         # surcos por curvas de nivel, abiertos por atras
        u0 = .20 + .058 * f; a0, a1 = (math.radians(-212), math.radians(32)) if DET == 1 else (math.radians(-250), math.radians(70)); n = int((a1 - a0) * u0 * 1.45 / (.052 / DET ** .5)); P = []
        for i in range(n + 1):
            a = mezcla(a0, a1, i / n); u = u0 + .030 * math.sin(a * 3 + .4) + .016 * ruidof(math.cos(a) * 3, math.sin(a) * 3, f * .15); x, y = 1.75 * u * math.cos(a), 1.10 * u * math.sin(a); P.append(Vector((x, y, alto_loma(x, y))))
        corte = rnd.randint(int(n * .3), int(n * .7)); seto(p, P[:corte], .034, 50 + f, 4); seto(p, P[corte + 2:], .034, 80 + f, 4)
    for x, y, r in ((-.42, .16, .15), (-.18, .22, .19), (.10, .16, .15), (.34, .24, .12), (.78, .16, .13), (1.10, -.10, .10), (-1.12, .02, .12)): arbolito(p, x, y, alto_loma(x, y), r, int(x * 100 + 300))
    return fin(p, .12, .45, .30, rayos=32)

# ------------------------------------------------------------------ Risco con cascada
def penasco(p, x, y, z, r, alto, sem, giro=0, ao=1, mat='M_Piedra', sub=3):
    """columna de roca: penasco tallado estirado hacia arriba; z = base"""
    bm = bm_roca(r, sem, alto / r * .56, sub); lo = min(v.co.z for v in bm.verts); hi = max(v.co.z for v in bm.verts)
    p.pon(bm, mat, T(x, y, z - lo * (alto / (hi - lo))) @ rz(giro) @ S(1, 1, alto / (hi - lo)), uv=1.25, ao=ao, desfase=(sem * .37, sem * .21)); return z + alto

def cinta(p, filas, mat='M_Cascada', v0=0, ao=1):
    """lamina de agua: filas = [(centro Vector, medio ancho, lateral Vector)] de abajo a arriba; v crece hacia arriba para que el agua caiga"""
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); V = []; v = v0; n = 6
    for i, (c, w, l) in enumerate(filas):
        if i: v += (c - filas[i - 1][0]).length
        V.append([(bm.verts.new(c + l * w * (2 * j / n - 1) + Vector((0, -.030 * (1 - (2 * j / n - 1) ** 2), 0))), w * (2 * j / n - 1), v) for j in range(n + 1)])
    for a, b in zip(V, V[1:]):
        for j in range(n):
            q = (a[j], a[j + 1], b[j + 1], b[j]); f = bm.faces.new([t[0] for t in q])
            for l, t in zip(f.loops, q): l[luv].uv = (t[1], t[2])
    p.pon(bm, mat, uv=None, ao=ao); return v

def risco():
    p = Pieza('Risco'); w = Pieza('Cascada'); e = Pieza('Espuma'); rnd = random.Random(31); X = Vector((1, 0, 0))
    za, zb, zc = .10, 1.02, 2.15                          # poza, repisa y cima
    # pared de atras (detras del agua) y macizos laterales por pisos
    for x, r, s in ((-.26, .20, 1), (.02, .21, 2), (.28, .19, 3)): penasco(p, x, .80, zb - .25, r, zc - zb + .20 - abs(x) * .2, 300 + s, 13 * s, .60)
    for x, r, s in ((-.26, .20, 4), (.00, .20, 5), (.27, .20, 6)): penasco(p, x, .27, -.05, r, zb - .01, 310 + s, 29 * s, .60)
    for s in (-1, 1):
        for i, (x, y, r, z, a) in enumerate(((.46, .74, .25, .35, zc - .20), (.40, .46, .20, .30, zc - .78), (.62, .44, .22, .0, zc - .62), (.44, .16, .20, -.05, zb + .34), (.66, .08, .21, -.05, zb - .10), (.42, -.14, .16, -.05, .62), (.62, -.22, .18, -.05, .48), (.40, -.40, .13, -.05, .28), (.58, -.52, .15, -.05, .25), (.36, -.68, .10, -.05, .17), (.50, -.80, .11, -.05, .17))):
            penasco(p, s * x + rnd.uniform(-.03, .03), y + rnd.uniform(-.03, .03), z, r * rnd.uniform(.95, 1.1), a * rnd.uniform(.9, 1.08), 400 + i + (50 if s > 0 else 0), rnd.uniform(0, 360), .95)
    for x, y, r, z in ((-.10, 1.02, .28, 1.75), (.22, 1.05, .25, 1.78), (-.38, 1.06, .24, 1.70), (.48, 1.02, .22, 1.62)): penasco(p, x, y, z, r, .45, int(700 + x * 100), 40, .9)
    for x, y, r, s in ((-.14, -.52, .080, 1), (.17, -.36, .070, 2), (.05, -.80, .060, 3), (-.21, -.26, .070, 4), (.16, -.64, .045, 5), (.10, -1.32, .085, 6)): p.pon(bm_roca(r, 800 + s, .8, 3), 'M_Piedra', T(x, y, za - .01), uv=1.5, ao=.85)
    # agua: arroyo de la cima, salto alto, repisa, salto bajo, poza y salida
    f = [(Vector((.01, .490, zb + .02)), .205, X), (Vector((.015, .485, zb + .25)), .190, X), (Vector((.01, .490, zb + .60)), .165, X), (Vector((.0, .505, zb + .95)), .150, X), (Vector((-.005, .545, zc - .04)), .150, X), (Vector((-.01, .62, zc + .02)), .155, X), (Vector((-.02, .80, zc + .03)), .16, X), (Vector((-.06, 1.05, zc + .04)), .15, X)]
    b = [(Vector((-.015, -.015, za + .01)), .245, X), (Vector((-.01, -.020, za + .25)), .225, X), (Vector((-.005, -.015, za + .55)), .205, X), (Vector((.0, .010, zb - .10)), .200, X), (Vector((.005, .060, zb - .01)), .205, X), (Vector((.01, .20, zb + .012)), .24, X), (Vector((.01, .40, zb + .018)), .25, X), (Vector((.01, .51, zb + .020)), .22, X)]
    r = [(Vector((.10, -1.30, .010)), .06, X), (Vector((.08, -1.12, .020)), .12, X), (Vector((.02, -.85, .045)), .17, X), (Vector((-.01, -.62, .075)), .24, X), (Vector((-.02, -.38, za - .005)), .30, X), (Vector((-.02, -.14, za)), .30, X), (Vector((-.015, .02, za)), .26, X)]
    for x, y0, z0, z1, an in ((-.27, .475, zb + .05, zc - .50, .035), (.26, .47, zb + .05, zc - .34, .030), (.295, -.06, za + .02, zb - .24, .030)): cinta(w, [(Vector((x + .01 * math.sin(k), y0 - .01 * k, mezcla(z0, z1, k / 4))), an * (1.25 - .12 * k), X) for k in range(5)])
    cinta(w, f); cinta(w, b, ao=.95); cinta(w, r, ao=.85)
    for x, y, r0, r1, z in ((-.015, -.07, .012, .36, za + .014), (-.015, -.09, .010, .22, za + .020), (.01, .42, .010, .27, zb + .034)): C.aro(e, x, y, z, r0, r1, 'M_Espuma', 18, (1.05, .55))
    # orilla del arroyo de salida y verde colgante
    for i in range(16):
        s = 1 if i % 2 else -1; y = -1.28 + .042 * i; p.pon(bm_roca(rnd.uniform(.045, .075), 900 + i, .75, 2), 'M_Piedra', T(s * (.13 + .16 * max(0, (y + 1.25))) + rnd.uniform(-.01, .02) * s + .03, y, .01) @ rz(rnd.uniform(0, 360)), uv=1.6, ao=.95)
    V = ((-.45, .70, zc + .02, .24), (.50, .72, zc - .04, .22), (-.62, .40, 1.50, .20), (.62, .40, 1.52, .20), (-.40, .36, 1.32, .15), (.42, .10, 1.28, .17), (-.46, .06, 1.30, .18), (.66, .02, .92, .17), (-.67, .04, .95, .17), (-.46, -.22, .56, .15), (.60, -.28, .44, .16), (-.62, -.36, .40, .16), (.40, -.46, .22, .12), (-.55, -.64, .18, .16), (.54, -.74, .13, .15), (-.34, -.86, .10, .12), (.36, -.98, .02, .13), (-.22, -1.14, .0, .11))
    for i, (x, y, z, q) in enumerate(V): mata(p, (x, y, z - .02), q, 10, 60 + i, .5)
    for x, y, z, q in ((-.20, 1.10, 2.10, .20), (.30, 1.10, 2.08, .19), (-.62, .95, 1.85, .20), (.66, .92, 1.80, .18)): arbusto(p, (x, y, z), q, q * 1.2, int(90 + x * 20), 26, 0, 0, .62)
    return fin([p, w, e], .22, 1.0, .30, 42, rayos=40)

# ------------------------------------------------------------------ Farol, cerca, roca, cafeto
def farol_pie():
    p = Pieza('Farol'); n = 10 * DET
    p.pon(bm_torno([(.085, 0), (.085, .020), (.070, .030), (.050, .036), (.046, .050), (.052, .058), (.052, .070), (.034, .082), (.026, .13), (.030, .145), (.030, .155), (.021, .165), (.0155, .40), (.0145, .66), (.022, .668), (.022, .682), (.014, .690), (.014, .735), (.030, .748), (.030, .758)], n), lambda f: 'M_Piedra' if f.calc_center_median().z < .033 else 'M_Hierro', uv=2)
    for a in range(4):                                                         # volutas que sostienen el farol
        M = rz(45 + 90 * a); p.pon(bm_tubo([(.014, 0, .600), (.050, 0, .615), (.066, 0, .650), (.050, 0, .680), (.034, 0, .664), (.042, 0, .648)], .0052, 4 * DET), 'M_Hierro', M); p.pon(bm_tubo([(.030, 0, .700), (.052, 0, .722), (.050, 0, .752)], .0050, 4), 'M_Hierro', M)
    C.farolito(p, 0, 0, .752, 2.1); bolita(p, (0, 0, .970), .012, 'M_BordeParada', 2)
    mata(p, (-.10, -.05, 0), .10, 7, 4); mata(p, (.11, .02, 0), .08, 6, 5); p.pon(bm_roca(.035, 6, .7, 1), 'M_Piedra', T(.07, -.09, .006), uv=2); return fin(p, .10, .85, .40)

def cerca():
    p = Pieza('Cerca'); rnd = random.Random(5)
    for x in (-.25, .25):
        h = rnd.uniform(.35, .38); p.pon(bm_tubo([(x, 0, -.02), (x + rnd.uniform(-.008, .008), 0, h * .6), (x + rnd.uniform(-.01, .01), 0, h)], .030, 7, escala=[1.1, 1, .92]), 'M_MaderaOscura', uv=2); p.pon(bm_torno([(.028, 0), (.020, .016), (0, .022)], 7), 'M_Madera', T(x, 0, h - .002), uv=2)
    for z, d in ((.120, .006), (.255, -.006)): p.pon(bm_tubo([(-.5, -.030, z), (-.25, -.034, z + d), (0, -.030, z - d * .5), (.25, -.034, z + d * .8), (.5, -.030, z)], .023, 6, tapas=False), 'M_Madera', uv=lambda co, n: (co.x * 1.6, co.z * 3 + co.y * 3))
    for x in (-.25, .25):
        for z in (.125, .260): p.pon(bm_tubo([(x + .036 * math.cos(g), -.004 + .050 * math.sin(g), z + .006 * math.cos(g)) for g in (6.2832 * i / 8 for i in range(8))], .006, 3, cerrado=True), 'M_Rama', uv=2)
    mata(p, (-.25, -.085, 0), .085, 6, 8, .6); mata(p, (.31, -.07, 0), .075, 6, 9, .6); return fin(p, .10, .9, .40)

def roca_grande():
    p = Pieza('Roca_Grande'); penasco(p, -.10, .10, -.05, .34, .58, 41, 20); penasco(p, .24, .06, -.05, .22, .36, 8, 75); penasco(p, -.36, -.06, -.04, .17, .25, 77, 10); penasco(p, .06, -.20, -.04, .15, .19, 63, 120)
    for x, y, r, s in ((.36, -.18, .065, 1), (-.20, -.30, .050, 2), (.22, -.33, .038, 3)): p.pon(bm_roca(r, 500 + s, .75, 2), 'M_Piedra', T(x, y, .012), uv=1.6)
    for x, y, z, r, s in ((-.42, -.22, 0, .19, 3), (.42, .00, 0, .17, 4), (-.06, -.38, 0, .12, 5), (.12, .16, .33, .13, 6), (-.30, .22, .20, .15, 7)): mata(p, (x, y, z), r, 9, s, .5)
    return fin(p, .22, 1.0, .35, 42)

def cafeto_grande():
    p = Pieza('Cafeto_Grande'); rnd = random.Random(9); B = Vector((0, 0, .05)); n = 10
    for i in range(n):
        az = i * 137.5 + rnd.uniform(-10, 10); t = i / (n - 1); L = mezcla(.80, .42, t) * rnd.uniform(.92, 1.08); rama_cafe(p, B + Vector((0, 0, .06 + .16 * t)), az, L, mezcla(.42, 1.15, t), mezcla(.40, .50, t), 3, mezcla(.46, .40, t), 70 + i, 2 if i % 3 != 2 else 1, 4, .30 + .30 * t, .40 + .25 * t)
    for i in range(7): a = math.radians(i * 51 + 8); mata(p, (.16 * math.cos(a), .16 * math.sin(a), .0), .34, 3, 20 + i, .2, .44)
    return fin(p, .22, .85, .32, 50, rayos=40)

# ------------------------------------------------------------------ Palma de cera
def palma(nombre, alto, sem, frondas=14, curva=.06):
    p = Pieza(nombre); rnd = random.Random(sem); n = 9 * DET; N = 14; dx, dy = rnd.uniform(-curva, curva), rnd.uniform(-curva, curva)
    eje = lambda t: Vector((dx * math.sin(t * 2.2) * alto * .5, dy * t * t * alto * .5, alto * t)); rr = lambda t: .052 * (1 - .42 * t + .16 * math.exp(-((t - .34) / .20) ** 2)) + .028 * math.exp(-t * 26)
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []
    for i in range(N + 1): t = i / N; c = eje(t); A.append([(bm.verts.new(c + Vector((math.cos(6.2832 * j / n), math.sin(6.2832 * j / n), 0)) * rr(t)), j / n, alto * t) for j in range(n + 1)])
    for a, b in zip(A, A[1:]):
        for j in range(n):
            q = (a[j], a[j + 1], b[j + 1], b[j]); f = bm.faces.new([v[0] for v in q])
            for l, v in zip(f.loops, q): l[luv].uv = (v[1], v[2] * 1.3)
    p.pon(bm, 'M_TroncoPalma', uv=None); K = eje(1); p.pon(bm_torno([(.030, -.16), (.040, -.10), (.036, -.02), (.020, .05), (0, .08)], 8), 'M_HojaPalma', Matrix.Translation(K), uv=2, ao=.8)
    for i in range(frondas):
        t = i / (frondas - 1); az = i * 137.5 + rnd.uniform(-9, 9); L = rnd.uniform(.50, .60) * (1 - .18 * t) * (alto / 2.8) ** .5; alza = mezcla(-.10, 1.35, t ** 1.2); cae = mezcla(.72, .62, t); M = Matrix.Translation(K) @ rz(az); m = 9 * DET + 1; vis = mezcla(.46, 1, min(1, t * 1.5))
        P = [Vector((L * u * (1 - .10 * u), 0, L * (alza * u - cae * u * u))) for u in (k / m for k in range(m + 1))]; p.pon(bm_tubo(P, .0075, 3, escala=[1.4 - 1.1 * k / m for k in range(m + 1)]), 'M_HojaPalma', M, uv=2, ao=vis * .9)
        bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap')
        for k in range(1, m + 1):
            u = k / m; ll = L * .40 * math.sin(math.pi * min(1, .10 + .86 * u)) ** .7 + .02; T0 = (P[k] - P[k - 1]).normalized(); w = L / m * .44
            for s in (-1, 1):
                d = (T0 * .62 + Vector((0, s, 0)) * .80 + Vector((0, 0, -.30 - .20 * u))).normalized(); a, b = bm.verts.new(P[k] - T0 * w), bm.verts.new(P[k] + T0 * w * .5); md = P[k] + d * ll * .55 + Vector((0, 0, .012)); c = bm.verts.new(md + T0 * w * .75); c2 = bm.verts.new(md - T0 * w * .75); e = bm.verts.new(P[k] + d * ll + Vector((0, 0, -ll * .22)))
                for q, uvs in (((a, b, c, c2), ((.5, 0), (.6, 0), (.8, .5), (.4, .5))), ((c2, c, e), ((.4, .5), (.8, .5), (.5, 1)))):
                    f = bm.faces.new(q if s > 0 else q[::-1]); 
                    for l, v in zip(f.loops, uvs if s > 0 else uvs[::-1]): l[luv].uv = v
        bm.normal_update(); fl = [f for f in bm.faces if f.normal.z < 0]; bmesh.ops.reverse_faces(bm, faces=fl); p.pon(bm, 'M_HojaPalma', M, uv=None, ao=vis * rnd.uniform(.85, 1))
    return fin(p, .12, .5, .34, 60, rayos=28)

# ------------------------------------------------------------------ Puente roto lejano
def puente_roto():
    p = Pieza('Puente_Roto'); rnd = random.Random(2); H = 1.15; prof = .30
    def tramo(x0, x1, rota):
        n = max(2, int(abs(x1 - x0) / .16)); s = 1 if x1 > x0 else -1
        p.pon(bm_caja(abs(x1 - x0), prof, .10, .010, 1, 3), 'M_Concreto', T((x0 + x1) / 2, 0, H), uv=1)
        for y in (-prof / 2 + .015, prof / 2 - .015):
            p.pon(bm_caja(abs(x1 - x0), .022, .020, .004, 1), 'M_Concreto', T((x0 + x1) / 2, y, H + .135), uv=1)
            for i in range(n + 1): p.pon(bm_caja(.020, .020, .09), 'M_Concreto', T(mezcla(x0, x1, i / n), y, H + .085), uv=1)
        # borde roto: escalones, varillas torcidas
        for i in range(7):
            y = -prof / 2 + prof * (i + .5) / 7; L = rnd.uniform(.04, .16); p.pon(bm_caja(L, prof / 7 * .96, rnd.uniform(.05, .09), .006, 1), 'M_Concreto', T(x1 + s * L / 2, y, H + rnd.uniform(-.012, .008)) @ R('Y', s * rnd.uniform(2, 12)), uv=1.4, ao=.9)
            p.pon(bm_tubo([(x1, y, H), (x1 + s * L, y, H - .005), (x1 + s * (L + .06), y + rnd.uniform(-.02, .02), H + rnd.uniform(-.05, .02)), (x1 + s * (L + .10), y + rnd.uniform(-.03, .03), H - rnd.uniform(.03, .12))], .005, 3), 'M_Hierro')
    tramo(-2.3, -.42, 1); tramo(2.3, .62, 1)
    # arcos y pilas
    for x in (-1.85, -.95, 1.15, 1.95):
        for y in (-.095, .095): p.pon(bm_caja(.10, .075, H, .010, 1, 2), 'M_Concreto', T(x, y, H / 2 - .05), uv=1)
        p.pon(bm_caja(.16, prof - .02, .06, .012, 1), 'M_Concreto', T(x, 0, H - .075), uv=1); p.pon(bm_caja(.085, .16, .045, .006, 1), 'M_Concreto', T(x, 0, H * .52), uv=1); p.pon(bm_caja(.20, prof, .10, .015, 1), 'M_Concreto', T(x, 0, .02), uv=1)
    for a, b in ((-1.80, -1.00), (1.20, 1.90), (-2.65, -1.90), (2.0, 2.65)):
        for y in (-.10, .10):
            n = 12; P = [(mezcla(a, b, i / n), H - .085 - .20 * (2 * i / n - 1) ** 2) for i in range(n + 1)]
            for (xa, zc0), (xb, zc1) in zip(P, P[1:]):
                if max(abs(xa), abs(xb)) > 2.3: continue
                bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((xa, y - .03, zc0), (xb, y - .03, zc1), (xb, y - .03, H - .04), (xa, y - .03, H - .04))]); bm.faces.new([bm.verts.new(v) for v in ((xa, y + .03, zc0), (xb, y + .03, zc1), (xb, y - .03, zc1), (xa, y - .03, zc0))]); p.pon(bm, 'M_Concreto', uv=1)
    # losa caida, escombros y baliza roja
    p.pon(bm_caja(.56, prof * .9, .08, .010, 1, 2), 'M_Concreto', T(.02, .0, .30) @ R('Y', 52) @ rz(8), uv=1.2)
    for i in range(9): p.pon(bm_roca(rnd.uniform(.05, .12), 640 + i, .8, 2), 'M_Concreto', T(rnd.uniform(-.45, .55), rnd.uniform(-.2, .2), .03), uv=1.6)
    p.pon(bm_tubo([(.86, -.10, H + .05), (.86, -.10, H + .30)], .010, 5), 'M_Hierro'); p.pon(bm_torno([(.030, 0), (.034, .030), (.022, .052), (0, .060)], 10), 'M_BalizaRoja', T(.86, -.10, H + .295))
    for x, r in ((-2.1, .20), (-1.4, .18), (-.55, .16), (.40, .15), (1.5, .20), (2.15, .18)): arbolito(p, x, -.14, -.06, r, int(50 + x * 10), 5)
    return fin(p, .18, .9, .35)

PIEZAS = {'Terminal': terminal, 'Loma': loma, 'Risco_Cascada': risco, 'Farol': farol_pie, 'Palma_Cera_A': lambda: palma('Palma_Cera_A', 2.9, 3, 15), 'Palma_Cera_B': lambda: palma('Palma_Cera_B', 2.4, 8, 13, .12), 'Palma_Cera_C': lambda: palma('Palma_Cera_C', 3.3, 15, 16, .03),
          'Cafeto_Grande': cafeto_grande, 'Roca_Grande': roca_grande, 'Cerca': cerca, 'Puente_Roto': puente_roto}

if __name__ == '__main__':
    import time
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    escribir_json()
    for n, f in PIEZAS.items():
        if arg and n not in arg: continue
        limpiar(); t = time.time(); ob = f(); V = [o.matrix_world @ v.co for o in ob for v in o.data.vertices]; exportar(n, ob)
        print(f'R13   {n}: x {min(v.x for v in V):+.2f}..{max(v.x for v in V):+.2f}  y {min(v.y for v in V):+.2f}..{max(v.y for v in V):+.2f}  alto {max(v.z for v in V):.2f}  ({time.time() - t:.0f} s)', flush=True)
        C.coleccion(n, ob); guardar_blend('R13_F2_' + n)
