# -*- coding: utf-8 -*-
"""Bloque C, «La curva 32»: un pueblo borrado del mapa. Arboles secos con barba de viejo, cerca rota, lampara, casona con una sola ventana encendida y el bus que nunca llego.
Uso: Blender -b -P r13_terror.py -- [pieza...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_deco import *
from r13_fase2 import tejado, cumbrera, rz, ruidof, mezcla, fin, moldura_arco, arco_pts, penasco
import r13_carretera as C, r13_tablero2 as T2, r13_rio as Ri
from r13_tablero2 import hacer, ss, base_isla, cuerpo_casa, ventanita, balcon

VIEJO = {'M_Teja': 'M_TejaVieja', 'M_Pared': 'M_ParedVieja', 'M_Hierba': 'M_HierbaSeca', 'M_HierbaClara': 'M_HierbaSeca', 'M_Piedra': 'M_PiedraMusgo', 'M_Bordillo': 'M_PiedraMusgo', 'M_Madera': 'M_MaderaSeca', 'M_MaderaOscura': 'M_MaderaSeca', 'M_AzulColonial': 'M_PintaVieja', 'M_PintaBlanca': 'M_MaderaSeca', 'M_ZocaloRojo': 'M_PiedraMusgo', 'M_VentanaLuz': 'M_VentanaMuerta', 'M_Hoja': 'M_PajaSeca', 'M_HojaClara': 'M_PajaSeca', 'M_Ladrillo': 'M_LosaPiedra', 'M_Adoquin': 'M_LosaPiedra', 'M_FarolLuz': 'M_FarolRojo', 'M_BordeParada': 'M_Oxido', 'M_Hierro': 'M_Hierro'}
class Vieja(Pieza):
    """todo lo que se le ponga sale envejecido; con '=M_X' el material pasa tal cual"""
    def pon(s, bm, mat, *a, **k):
        f = lambda q: q[1:] if q[0] == '=' else VIEJO.get(q, q); return super().pon(bm, f(mat) if isinstance(mat, str) else (lambda c: f(mat(c))), *a, **k)

# ------------------------------------------------------------------ arboles y matas
def pasto_seco(p, x, y, z, r, n, sem, mat='=M_PajaSeca'):
    """macolla de paja: hojas finas que se abren y se doblan"""
    rnd = random.Random(sem)
    for i in range(n):
        a = i * 2.4 + rnd.uniform(-.4, .4); L = r * rnd.uniform(.7, 1.2); d = Vector((math.cos(a), math.sin(a), 0)); lat = Vector((-d.y, d.x, 0)) * r * .060; B = Vector((x, y, z)) + d * r * .10; ab = rnd.uniform(.35, .85); bm = bmesh.new(); ant = None
        for t, w in ((0, 1), (.5, .85), (1, 0)):
            c = B + d * L * ab * t ** 1.5 + Vector((0, 0, L * (1.05 - ab * .5) * math.sin(t * 1.9) * .85)); q = (bm.verts.new(c - lat * w), bm.verts.new(c + lat * w)) if w else (bm.verts.new(c),)
            if ant: bm.faces.new((*ant, *q[::-1]))
            ant = q
        p.pon(bm, mat, uv=2, ao=rnd.uniform(.65, 1))
def barba(p, c, L, sem, n=6, ancho=.010, T_=(0, .35, .75), abre=.022):
    """barba de viejo: hilachas palidas que cuelgan de la rama"""
    rnd = random.Random(sem); c = Vector(c)
    for i in range(n):
        a = rnd.uniform(0, 6.28); l = L * rnd.uniform(.45, 1.1); B = c + Vector((rnd.uniform(-abre, abre), rnd.uniform(-abre, abre) * .55, 0)); d = Vector((math.cos(a), math.sin(a), 0)) * ancho * rnd.uniform(.7, 1.2); on = rnd.uniform(-.14, .14) * l; bm = bmesh.new(); ant = None
        for t, w in (*((t, .6 + .4 * math.sin(3.1 * min(1, t * 1.3))) for t in T_), (1, 0)):
            q = B + Vector((on * math.sin(t * 4), -.02 * t * l / .1, -l * t)); e = (bm.verts.new(q - d * w), bm.verts.new(q + d * w)) if w else (bm.verts.new(q),)
            if ant: bm.faces.new((*ant, *e[::-1]))
            ant = e
        p.pon(bm, '=M_BarbaViejo', uv=2, ao=lambda co, z=c.z: mezcla(.70, 1, min(1, (z - co.z) / L)))
def rama_(p, P, r0, r1, lados=6, mat='=M_TroncoSeco'):
    """rama como tubo con uv a lo largo y bultos"""
    n = len(P); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []; L = 0; ex = None
    for i, c in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); ex = (t.orthogonal() if ex is None else ex - t * ex.dot(t)).normalized(); ey = t.cross(ex); L += (c - P[i - 1]).length if i else 0; k = i / (n - 1); r = mezcla(r0, r1, k ** .85)
        A.append([(bm.verts.new(c + (ex * math.cos(2 * math.pi * j / lados) + ey * math.sin(2 * math.pi * j / lados)) * r * (1 + (.16 * ruidof(c.x * 9 + j, c.y * 9, c.z * 7) if r > .012 else 0))), j / lados * max(1, round(r0 * 16)) * .5, L * 1.6) for j in range(lados)])
    for a, b in zip(A, A[1:]):
        for j in range(lados):
            q = (a[j], a[(j + 1) % lados], b[(j + 1) % lados], b[j]); f = bm.faces.new([v[0] for v in q])
            for l, v, u in zip(f.loops, q, (j, j + 1, j + 1, j)): l[luv].uv = (u / lados * max(1, round(r0 * 16)) * .5, v[2])
    f = bm.faces.new([v[0] for v in A[-1]]); p.pon(bm, mat, uv=None)
def tuerce(O, d, L, n, sem, tuer=.35, gr=.0):
    """camino que se retuerce: cada paso gira un poco; gr = cuanto tira hacia arriba"""
    rnd = random.Random(sem); P = [Vector(O)]; d = Vector(d).normalized()
    for i in range(n): d = (d + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.8, .8))) * tuer + Vector((0, 0, gr))).normalized(); P.append(P[-1] + d * L / n)
    return P
def arbol_muerto(p, x, y, z, H, sem, inclina=(0, 0), k=1.0, ramas=6, barbas=7, r=None, ganchos=2, raices=5):
    """tronco retorcido, ramas en plano abierto (la camara mira desde arriba) y ramillas en garra"""
    rnd = random.Random(sem); r = r or H * .062; tr = tuerce((x, y, z - .02), (inclina[0], inclina[1], 1), H * .66, 6, sem, .20, .16); rama_(p, tr, r, r * .45, 8); cu = []
    for i in range(raices):
        a = 6.283 * i / raices + rnd.uniform(-.4, .4); d = Vector((math.cos(a), math.sin(a), 0)); rama_(p, [Vector((x, y, z + r * 1.5)) + d * r * .45, Vector((x, y, z + r * .55)) + d * r * 1.7, Vector((x, y, z - .012)) + d * r * rnd.uniform(3.0, 4.2)], r * .50, r * .10, 5)
    a0 = rnd.uniform(0, 6.28)
    for i in range(ramas):
        t = mezcla(.42, 1.0, i / (ramas - 1)); j = min(5, int(t * 6)); B = tr[j].lerp(tr[j + 1], t * 6 - j) if t < 1 else tr[-1]; a = a0 + i * 2.399 + rnd.uniform(-.3, .3); al = mezcla(.25, 1.1, t ** 2); L = H * mezcla(.52, .40, t) * rnd.uniform(.85, 1.15) * k; r1 = mezcla(r * .50, r * .36, t); P = tuerce(B, (math.cos(a), math.sin(a), al), L, 5, sem * 10 + i, .34, .05); rama_(p, P, r1, r1 * .20, 6); cu.append((P, r1))
        for g in range(ganchos + (i % 2)):
            u = rnd.uniform(.35, .85); q = min(4, int(u * 5)); B2 = P[q].lerp(P[q + 1], u * 5 - q); s = 1 if g % 2 else -1; d = (P[q + 1] - P[q]).normalized(); lat = Vector((-d.y, d.x, 0)) * s; Q = tuerce(B2, d * .55 + lat + Vector((0, 0, .35)), L * rnd.uniform(.28, .50), 3, sem * 100 + i * 10 + g, .30, .08); rama_(p, Q, r1 * .42, r1 * .08, 4); cu.append((Q, r1 * .4))
    for i in range(barbas): P, _ = cu[(i * 3 + 1) % len(cu)]; q = rnd.uniform(.30, .95) * (len(P) - 1); j = min(len(P) - 2, int(q)); barba(p, P[j].lerp(P[j + 1], q - j), H * rnd.uniform(.13, .24), sem * 7 + i, 5, H * .010)
    return tr, cu
def hongo(p, c, d, r):
    bm = bm_torno([(r, 0), (r * .9, r * .35), (0, r * .45)], 8, math.pi); p.pon(bm, '=M_BarbaViejo', Matrix.Translation(c) @ rz(math.degrees(math.atan2(d[1], d[0])) - 90), uv=2)
def arbol_a():
    p = Vieja('Arbol_Seco_A'); arbol_muerto(p, 0, .02, 0, 1.10, 4, (.12, -.06), 1.0, 7, 8)
    for i, (x, y, r) in enumerate(((-.16, -.12, .13), (.18, -.06, .11), (.04, .17, .10))): pasto_seco(p, x, y, 0, r, 9, 40 + i)
    p.pon(bm_roca(.045, 12, .7, 1), 'M_Piedra', T(.13, -.17, .006), uv=2); return fin(p, .16, .9, .40, 50)
def arbol_b():
    p = Vieja('Arbol_Seco_B'); arbol_muerto(p, -.03, 0, 0, .92, 11, (-.55, -.25), 1.2, 6, 9, .066)          # vencido por el viento
    for i, (x, y, r) in enumerate(((.12, -.12, .12), (-.20, -.10, .12))): pasto_seco(p, x, y, 0, r, 9, 50 + i)
    return fin(p, .16, .9, .40, 50)
def arbol_c():
    """dos troncos que salen de la misma cepa y un tocon"""
    p = Vieja('Arbol_Seco_C'); arbol_muerto(p, -.05, .05, 0, 1.22, 23, (-.30, .05), .85, 5, 5, .062, 2, 4); arbol_muerto(p, .07, -.01, 0, .86, 31, (.50, -.10), 1.0, 5, 5, .046, 2, 3); p.pon(bm_torno([(.072, -.01), (.060, .05), (.056, .10), (.050, .105), (0, .098)], 9), '=M_TroncoSeco', T(-.26, -.16, 0) @ R('X', 6), uv=2)
    for i, (x, y, r) in enumerate(((.20, -.17, .11), (-.12, -.20, .10), (.02, .22, .11))): pasto_seco(p, x, y, 0, r, 9, 60 + i)
    return fin(p, .16, .9, .40, 50)

# ------------------------------------------------------------------ cosas del camino
def valla_rota():
    p = Vieja('Valla_Rota'); rnd = random.Random(5); uv = lambda co, n: (co.z * 2, (co.x + co.y) * 2)
    for x, h, gi, in_ in ((-.40, .36, 4, 3), (-.02, .31, -7, -11), (.36, .22, 5, 22)):
        M = T(x, 0, 0) @ R('Y', in_) @ rz(gi); p.pon(bm_tubo([(0, 0, -.02), (.004, 0, h * .5), (0, 0, h)], .027, 6, escala=[1.1, 1, .9]), 'M_Madera', M, uv=uv); p.pon(bm_cilindro(.022, .004, .040, 5), 'M_Madera', M @ T(0, 0, h + .012) @ R('X', 10), uv=2)
    for a, b, z in (((-.50, -.030, .235), (.02, -.036, .205), 0), ((-.50, -.030, .115), (-.04, -.032, .125), 0), ((-.02, -.034, .105), (.46, -.060, .012), 0)): p.pon(bm_tubo([a, tuple((Vector(a) + Vector(b)) / 2 + Vector((0, 0, .006))), b], .020, 5, escala=[1, 1.05, .75]), 'M_Madera', uv=lambda co, n: (co.x * 1.6, co.z * 3 + co.y * 3))
    p.pon(bm_tubo([(.14, -.150, .016), (.30, -.215, .020), (.50, -.190, .016)], .018, 5), 'M_Madera', uv=lambda co, n: (co.x * 1.6, co.y * 3))                                                              # un travesano en el suelo
    for k, (q, z) in enumerate((((-.40, 0), .290), ((-.02, 0), .250))): pass
    al = [Vector((-.40, -.028, .300)), Vector((-.26, -.034, .262)), Vector((-.10, -.030, .268)), Vector((.00, -.028, .262)), Vector((.08, -.07, .215)), Vector((.12, -.10, .24)), Vector((.10, -.13, .19)), Vector((.17, -.12, .16))]; p.pon(bm_tubo(al, .0045, 3), '=M_Oxido', uv=2)          # alambre que ya no cerca nada
    for i in range(5): c = al[0].lerp(al[3], (i + .5) / 5); p.pon(bm_tubo([c + Vector((-.008, 0, -.012)), c + Vector((.008, -.004, .012))], .0028, 3), '=M_Oxido', uv=2)
    for i, (x, y, r) in enumerate(((-.36, -.09, .12), (.02, -.08, .11), (.34, .07, .12), (-.18, .06, .08))): pasto_seco(p, x, y, 0, r, 9, 70 + i)
    barba(p, (-.25, -.032, .222), .10, 5, 5, .008); return fin(p, .10, .9, .42)
def lampara_vieja():
    """poste torcido de madera con un farol rojo que todavia prende"""
    p = Vieja('Lampara_Vieja'); P = [Vector(v) for v in ((.06, .03, -.02), (.055, .03, .22), (.030, .03, .48), (.0, .03, .74), (-.012, .03, .86))]; p.pon(bm_tubo(P, .030, 7, escala=[1.25, 1.1, 1, .9, .85]), '=M_TroncoSeco', uv=lambda co, n: (co.x * 3 + co.y * 3, co.z * 1.6)); p.pon(bm_tubo([(.010, .03, .78), (-.080, .0, .815), (-.185, -.03, .800)], .015, 5, escala=[1.1, 1, .8]), 'M_Madera', uv=2); p.pon(bm_tubo([(.022, .03, .62), (-.060, .006, .74), (-.100, -.006, .806)], .010, 4), 'M_Madera', uv=2)
    p.pon(bm_tubo([(-.165, -.024, .790), (-.165, -.024, .745)], .0045, 4), 'M_Hierro'); Mf = T(-.165, -.024, .548) @ R('Y', 7); C.farolito(p, 0, 0, 0, .001) if False else None
    class _M:                                                                              # farolito del juego inclinado, con vidrio rojo
        def pon(s, bm, mat, M=None, **k): p.pon(bm, mat, Mf @ (M or Matrix()), **k)
    C.farolito(_M(), 0, 0, 0, 2.05)
    for i, (x, y, r, s) in enumerate(((-.03, -.05, .050, 5), (.14, -.02, .060, 8), (.06, .11, .050, 9), (.10, -.10, .036, 11))): p.pon(bm_roca(r, s, .75, 1), 'M_Piedra', T(x, y, .012), uv=2)
    pasto_seco(p, -.07, .05, 0, .12, 9, 80); pasto_seco(p, .16, .08, 0, .10, 8, 81); barba(p, (-.06, .006, .800), .13, 3, 5, .008); return fin(p, .10, .85, .42)
def piedra_musgo():
    p = Vieja('Piedra_Musgo'); L = [(-.10, .05, -.04, .21, .33, 41, 20), (.15, .02, -.04, .15, .22, 8, 75), (-.02, -.15, -.03, .11, .14, 63, 120)]
    for x, y, z, r, h, s, g in L: penasco(p, x, y, z, r, h, s, g, mat='M_Piedra')
    for x, y, z, r, s in ((-.11, .05, .27, .155, 3), (.15, .025, .165, .105, 5), (-.03, -.15, .098, .075, 7)):               # casquete de musgo
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3 if r > .1 else 2, radius=r); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.12 * r], context='VERTS')
        for v in bm.verts: k = 1 + .30 * ruidof(*(v.co * (2.2 / r) + Vector((s, 0, 0)))); v.co.x *= k; v.co.y *= k; v.co.z = v.co.z * .34 - (0 if v.co.z > .15 * r else .09 * r)
        p.pon(bm, '=M_Musgo', T(x, y, z), uv=2.2, sin_filo=True)
    for i, (x, y, r) in enumerate(((.25, -.10, .12), (-.27, -.10, .13), (.10, .20, .10))): pasto_seco(p, x, y, 0, r, 9, 90 + i)
    for x, y, r, s in ((.20, -.20, .035, 1), (-.16, -.24, .028, 2)): p.pon(bm_roca(r, 500 + s, .75, 1), 'M_Piedra', T(x, y, .010), uv=2)
    return fin(p, .16, 1.0, .38, 45)
def loma_t():
    """la misma loma, pelada: terrazas viejas sin cafetal, piedras, arboles secos y una cerca que sube"""
    from r13_fase2 import alto_loma
    p = Vieja('Loma_T'); bm = bmesh.new(); nr, na = 14, 44; H = lambda x, y: (lambda u: alto_loma(x, y) + .018 * math.sin(u * 46) * (u < .92))(math.hypot(x / 1.75, y / 1.10)); c = bm.verts.new((0, 0, H(0, 0))); ant = None
    for k in range(1, nr + 1):
        u = (k / nr) ** .85; ar = [bm.verts.new((1.75 * u * math.cos(2 * math.pi * i / na), 1.10 * u * math.sin(2 * math.pi * i / na), H(1.75 * u * math.cos(2 * math.pi * i / na), 1.10 * u * math.sin(2 * math.pi * i / na)) - (.10 if k == nr else 0))) for i in range(na)]
        for i in range(na): j = (i + 1) % na; bm.faces.new((c, ar[i], ar[j]) if ant is None else (ant[i], ar[i], ar[j], ant[j]))
        ant = ar
    p.pon(bm, 'M_Hierba', uv=1.0, sin_filo=True); rnd = random.Random(7)
    for x, y, h, s, i in ((-.35, .10, .62, 3, (.2, -.2)), (.42, .02, .52, 8, (-.3, -.1)), (-.95, -.15, .44, 14, (.3, 0)), (1.02, -.10, .40, 19, (.2, -.2))): arbol_muerto(p, x, y, H(x, y) - .01, h, s, i, 1.0, 5, 3, None, 1, 3)
    for k in range(26): a = rnd.uniform(0, 6.28); u = math.sqrt(rnd.uniform(.05, .80)); x, y = 1.75 * u * math.cos(a), 1.10 * u * math.sin(a); pasto_seco(p, x, y, H(x, y) - .01, rnd.uniform(.09, .14), 7, 200 + k)
    for x, y, r, s in ((.12, -.42, .11, 3), (-.55, -.50, .085, 5), (.80, -.45, .09, 9), (.02, -.50, .06, 12), (-1.20, -.35, .07, 14)): p.pon(bm_roca(r, s, .8, 2), 'M_Piedra', T(x, y, H(x, y) + r * .10), uv=1.6)
    ant = None
    for i in range(8):                                     # estacas que suben torcidas hacia la cumbre
        t = i / 7; x, y = mezcla(-1.15, -.10, t), mezcla(-.62, -.28, t) + .05 * math.sin(i * 2); q = Vector((x, y, H(x, y))); d = Vector((rnd.uniform(-.05, .05), rnd.uniform(-.04, .04), .15)); p.pon(bm_tubo([q - d * .2, q + d], .013, 5), 'M_Madera', uv=2)
        if ant is not None and i not in (3, 6): p.pon(bm_tubo([ant, q + d * .72], .0055, 3), 'M_Madera', uv=2)
        ant = q + d * .72
    return fin(p, .16, .85, .34, 45, rayos=40)

# ------------------------------------------------------------------ islas de la glorieta
def isla_arbol():
    p = Vieja('Isla_Arbol_Seco'); base_isla(p); arbol_muerto(p, 0, .01, .03, .74, 17, (.15, -.1), .62, 6, 6, .040, 2, 5)
    for i, (x, y, r) in enumerate(((-.085, -.06, .085), (.09, -.045, .075), (.02, .10, .07))): pasto_seco(p, x, y, .030, r, 8, 30 + i)
    for x, y, r, s in ((.045, -.10, .026, 5), (-.10, .045, .030, 7)): p.pon(bm_roca(r, s, .8, 1), 'M_Piedra', T(x, y, .042), uv=2)
    return fin(p, .10, .85, .40)
def tablas_cruz(p, x, y, z, w, h, sem=1):
    """ventana tapiada: hueco oscuro, marco y dos tablas mal clavadas"""
    M = T(x, y, z) @ R('X', 90); bm = bmesh.new(); bm.faces.new([bm.verts.new((a, b, .002)) for a, b in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))]); p.pon(bm, '=M_VentanaMuerta', M, uv=1); p.pon(bm_tubo([M @ Vector((a, b, .004)) for a, b in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))], max(.0055, w * .07), 4, cerrado=True), 'M_Madera', uv=2); rnd = random.Random(sem)
    for k, (b, g) in enumerate(((.30, rnd.uniform(8, 16)), (.68, rnd.uniform(-18, -8)))): p.pon(bm_caja(w * 1.22, h * .17, .010, .002, 1), '=M_Madera' if k else 'M_Madera', M @ T(0, h * b, .012 + .004 * k) @ R('Z', g), uv=2, desfase=(sem * .3 + k * .4, 0))
def isla_casa():
    """casita que nadie volvio a abrir: techo vencido con un hueco, puerta entornada y ventanas tapiadas"""
    p = Vieja('Isla_Casa_Abandonada'); base_isla(p, .214); x, y0, y1, h, zc = .140, -.100, .090, .372, .505; cuerpo_casa(p, x, y0, y1, h, zc, 'M_Pared'); ex = x + .040; ys, yn = y0 - .030, y1 + .024; za = h - .040 * (zc - h) / x + .004
    tejado(p, (-ex, yn, za), (-ex, ys, za), (0, yn, zc + .004), (0, ys, zc + .004), .054, .072, 3); ym = -.010                              # el faldon del este se hundio a la mitad
    tejado(p, (ex, ym, za), (ex, yn, za), (0, ym, zc + .004), (0, yn, zc + .004), .054, .072, 4); tejado(p, (ex, ys, za - .012), (ex, ys + .055, za - .012), (.03, ys, zc - .016), (.03, ys + .055, zc - .016), .054, .072, 9); bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((.005, ys + .05, zc - .02), (ex - .03, ys + .05, za + .008), (ex - .03, ym, za + .008), (.005, ym, zc - .02))]); p.pon(bm, '=M_VentanaMuerta', uv=1, ao=.6)
    for yy in (ys + .062, ym - .012): p.pon(bm_tubo([(.0, yy, zc - .004), (ex, yy, za + .006)], .0075, 4), 'M_Madera', uv=2)
    cumbrera(p, (0, ys - .003, zc + .006), (0, yn, zc + .012), .022, .06); M = T(0, y0 - .004, .034) @ R('X', 90); bm = bmesh.new(); bm.faces.new([bm.verts.new((a, b, .002)) for a, b in ((-.044, 0), (.044, 0), (.044, .150), (-.044, .150))]); p.pon(bm, '=M_VentanaMuerta', M, uv=1); p.pon(bm_tubo([M @ Vector(v) for v in ((-.046, 0, .004), (-.046, .152, .004), (.046, .152, .004), (.046, 0, .004))], .008, 4), 'M_Madera', uv=2)
    p.pon(bm_caja(.080, .146, .010, .002, 1), '=M_PintaVieja', M @ T(-.044, .073, .004) @ R('Y', -52) @ T(.040, 0, 0), uv=2); tablas_cruz(p, -.094, y0 - .004, .110, .058, .082, 2); tablas_cruz(p, .094, y0 - .004, .110, .058, .082, 5); tablas_cruz(p, 0, y0 - .004, .262, .076, .096, 7)
    T2.chimenea(p, -.072, .045, .420, .060); arbol_muerto(p, .165, .045, .03, .50, 29, (.35, -.1), .75, 4, 3, .022, 1, 3)
    for i, (a, b, r) in enumerate(((-.165, -.085, .080), (.155, -.095, .075), (-.05, -.165, .055), (.075, -.165, .050), (-.175, .04, .07))): pasto_seco(p, a, b, .030, r, 7, 20 + i)
    for a, b, r, s in ((.115, -.150, .020, 5), (-.115, -.145, .016, 8)): p.pon(bm_roca(r, s, .8, 1), 'M_Piedra', T(a, b, .038), uv=2)
    return fin(p, .10, .85, .40)

# ------------------------------------------------------------------ la casona
def hiedra(p, P, r, n, sem, mat='=M_Musgo'):
    """enredadera seca: bejuco con parches de musgo"""
    rnd = random.Random(sem); p.pon(bm_tubo(P, .011, 4, escala=[1.3] + [1] * (len(P) - 2) + [.5]), '=M_TroncoSeco', uv=2)
    for i in range(n):
        t = (i + .5) / n * (len(P) - 1); k = int(t); c = P[k].lerp(P[k + 1], t - k) + Vector((rnd.uniform(-.5, .5) * r, -.4 * r, rnd.uniform(-.5, .5) * r)); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r * rnd.uniform(.6, 1))
        for v in bm.verts: v.co *= 1 + .25 * ruidof(*(v.co * (2.6 / r) + Vector((sem, i, 0))))
        p.pon(bm, mat, Matrix.Translation(c) @ S(1, .55, 1), uv=2.4, sin_filo=True)
def puerta_balcon(p, x, y, z, w, h, luz=False, abierta=0):
    """puerta-ventana con contraventanas de persiana; solo una en toda la casa tiene luz"""
    M = T(x, y, z) @ R('X', 90); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, b, .002)) for a, b in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))]); p.pon(bm, '=M_VentanaSola' if luz else '=M_VentanaMuerta', M, uv=lambda co, n: ((co.x - x) / w + .5, (co.z - z) / h)); p.pon(bm_tubo([M @ Vector((a, b, .004)) for a, b in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))], .010, 4, cerrado=True), 'M_Madera', uv=2)
    if luz:
        p.pon(bm_caja(.008, h, .010), 'M_Madera', M @ T(0, h / 2, .006)); p.pon(bm_caja(w, .008, .010), 'M_Madera', M @ T(0, h * .56, .006))
        for s in (-1, 1):                                # dos cortinas recogidas
            bm = bmesh.new(); q = [bm.verts.new(v) for v in ((s * w * .46, h * .98, .004), (s * w * .06, h * .98, .004), (s * w * .30, h * .46, .004), (s * w * .34, h * .06, .004), (s * w * .46, h * .04, .004))]; bm.faces.new(q if s < 0 else q[::-1]); p.pon(bm, '=M_ParedCoral', M, uv=2)
        for s in (-1, 1): p.pon(bm_caja(w * .50, h * 1.02, .010, .002, 1), '=M_PintaVieja', M @ T(s * (w * .5 + w * .20), h * .5, .012) @ R('Y', -s * 34), uv=2)
    else:
        for s in (-1, 1):
            Mh = M @ T(s * w * .5, h * .5, .010) @ R('Y', -s * (abierta if s > 0 else 0)); p.pon(bm_caja(w * .48, h * .98, .010, .002, 1), '=M_PintaVieja', Mh @ T(-s * w * .25, 0, 0), uv=2)
            for k in range(5): p.pon(bm_caja(w * .36, h * .05, .006), '=M_PintaVieja', Mh @ T(-s * w * .25, h * (-.34 + .17 * k), .007) @ R('X', 24), uv=2, ao=.80)
def casona():
    """llegada del modo: casona de balcon, dos pisos, con UNA ventana encendida. Huella y frente como Terminal"""
    p = Vieja('Casona'); yF, yB = -.26, .10; x1 = .98; h = 1.12; zs = .042; z2 = .560; rnd = random.Random(3)
    p.pon(bm_caja(2.30, .86, .040, .008, 1, 10), 'M_Ladrillo', T(0, -.13, .021), uv=1.0); p.pon(bm_anillo(contorno_redondo(2.34, .90, .05, 3), [(-.006, 0), (0, .034), (.006, .046), (.026, .046), (.032, .040)]), 'M_Bordillo', T(0, -.13, 0), uv=1.5); p.pon(bm_caja(.62, .10, .026, .008, 1), 'M_Bordillo', T(0, -.60, .012), uv=1.5)
    p.pon(bm_caja(2 * x1, yB - yF, h, 0, 1, 11), 'M_Pared', T(0, (yF + yB) / 2, h / 2 + .02), uv=.85); p.pon(bm_caja(2 * x1 + .018, yB - yF + .018, .125, .006, 1, 5), 'M_ZocaloRojo', T(0, (yF + yB) / 2, zs + .060), uv=1.4); p.pon(bm_caja(2 * x1 + .02, yB - yF + .02, .022, .004, 1), 'M_Madera', T(0, (yF + yB) / 2, z2 - .015), uv=2)
    for x in (-x1, x1): p.pon(bm_caja(.050, .050, h - .06, .006, 1), 'M_Madera', T(x * .995, yF, h / 2 + .03), uv=2)
    # planta baja: portal entornado a lo oscuro y ventanas tapiadas
    M = T(0, yF - .006, zs) @ R('X', 90); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((a, b, .002)) for a, b in arco_pts(.300, .420, 8)]); bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, '=M_VentanaMuerta', M, uv=1); moldura_arco(p, 0, yF - .010, zs, .330, .436, .016, 'M_Bordillo'); p.pon(bm_caja(.145, .395, .014, .003, 1), '=M_PintaVieja', M @ T(-.075, .198, .006), uv=2); p.pon(bm_caja(.145, .360, .014, .003, 1), '=M_PintaVieja', M @ T(.148, .190, .006) @ R('Y', 48) @ T(-.072, 0, 0), uv=2)
    for s in (-1, 1): tablas_cruz(p, s * .62, yF - .004, zs + .155, .215, .250, 3 + s); moldura_arco(p, s * .62, yF - .002, zs + .10, .270, .360, .010, 'M_Bordillo')
    tablas_cruz(p, -.335, yF - .004, zs + .200, .130, .190, 9)
    # balcon corrido: unos balaustres faltan y un tramo se descolgo
    yb = yF - .135; p.pon(bm_caja(1.90, .150, .020, .004, 1, 6), 'M_Madera', T(0, yF - .070, z2), uv=2)
    for i in range(9): x = -.90 + 1.80 * i / 8; p.pon(bm_tubo([(x, yF, z2 - .085), (x, yF - .060, z2 - .040), (x, yb + .012, z2 - .012)], .010, 4), 'M_Madera', uv=2)
    falta = {5, 6, 17, 23, 24, 25, 33}
    for i in range(38):
        x = -.93 + 1.86 * i / 37
        if i not in falta: p.pon(bm_caja(.013, .013, .105, .002, 1), 'M_Madera', T(x, yb, z2 + .062) @ R('Y', rnd.uniform(-4, 4)), uv=2)
    for a, b in ((-.945, .215), (.375, .945)): p.pon(bm_caja(b - a, .022, .018, .003, 1), 'M_Madera', T((a + b) / 2, yb, z2 + .120), uv=2)
    p.pon(bm_caja(.190, .020, .016, .003, 1), 'M_Madera', T(.292, yb - .006, z2 + .078) @ R('Y', 34), uv=2)
    for x in (-.94, -.47, 0, .47, .94): p.pon(bm_caja(.034, .034, h - z2 - .035, .005, 1), 'M_Madera', T(x, yb + .004, (h + z2) / 2 - .010) @ R('Y', rnd.uniform(-1.2, 1.2)), uv=2)
    p.pon(bm_caja(1.96, .034, .034, .005, 1), 'M_Madera', T(0, yb + .004, h - .018), uv=2)
    # piso alto: cinco puertas; la segunda desde la derecha esta encendida
    for i, x in enumerate((-.705, -.235, .235, .705)): puerta_balcon(p, x, yF - .005, z2 + .014, .215, .410, i == 2, 22 if i == 0 else 0)
    # techo vencido a cuatro aguas con la cumbrera hundida
    ex, ys, yn, za, yr, zr, xr = 1.10, -.362, .185, h + .006, -.090, h + .190, .84
    for q, s in ((((-ex, ys, za), (-.02, ys - .006, za - .014), (-xr, yr, zr), (-.02, yr, zr - .026)), 3), (((-.02, ys - .006, za - .014), (ex, ys, za), (-.02, yr, zr - .026), (xr, yr, zr)), 13), (((ex, ys, za), (ex, yn, za), (xr, yr, zr), (xr, yr + .001, zr)), 5), (((-ex, yn, za), (-ex, ys, za), (-xr, yr + .001, zr), (-xr, yr, zr)), 6)): tejado(p, *q, .058, .088, s)
    tejado(p, (ex, yn, za), (-ex, yn, za), (xr, yr, zr - .010), (-xr, yr, zr - .010), .080, .105, 4); cumbrera(p, (-xr, yr, zr + .006), (-.02, yr, zr - .020), .034); cumbrera(p, (-.02, yr, zr - .020), (xr, yr, zr + .006), .034)
    for s in (-1, 1): cumbrera(p, (s * ex, ys, za + .012), (s * xr, yr, zr + .010), .032); cumbrera(p, (s * ex, yn, za + .012), (s * xr, yr, zr + .010), .032)
    Mh = T(-.52, -.235, h + .095) @ R('X', math.degrees(math.atan2(zr - za, yr - ys))); bm = bmesh.new(); f = bm.faces.new([bm.verts.new((.16 * math.cos(a) * (1 + .22 * math.sin(a * 3 + 1)), .085 * math.sin(a) * (1 + .25 * math.cos(a * 4)), .024)) for a in (2 * math.pi * i / 14 for i in range(14))]); p.pon(bm, '=M_VentanaMuerta', Mh, uv=1, ao=.5)          # hueco del techo con los cabios a la vista
    for k in (-.07, .03, .11): p.pon(bm_caja(.014, .165, .010), 'M_Madera', Mh @ T(k, 0, .030) @ R('Z', k * 40), uv=2)
    p.pon(bm_caja(.115, .105, .24, .008, 1), 'M_Pared', T(.56, -.02, h + .20) @ R('Y', 7), uv=1.4); p.pon(bm_caja(.145, .135, .024, .006, 1), 'M_Teja', T(.575, -.02, h + .325) @ R('Y', 7), uv=2); p.pon(bm_caja(.07, .06, .02), 'M_Hierro', T(.577, -.02, h + .338) @ R('Y', 7), ao=.4)
    # en el frente: dos faroles rojos en la grada, una mecedora quieta, maleza y bejucos
    for s in (-1, 1): p.pon(bm_caja(.080, .080, .20, .008, 1), 'M_Bordillo', T(s * .36, -.535, .14), uv=2); C.farolito(p, s * .36, -.535, .240, 1.25)
    Mm = T(-.80, -.455, zs) @ rz(16) @ S(1.1)
    for s in (-1, 1): p.pon(bm_tubo([(s * .050, -.085, .022), (s * .050, -.03, .004), (s * .050, .04, .004), (s * .050, .10, .026)], .0065, 4), 'M_Madera', Mm, uv=2); p.pon(bm_tubo([(s * .050, -.045, .006), (s * .050, -.050, .115), (s * .050, .050, .125)], .0060, 4), 'M_Madera', Mm, uv=2); p.pon(bm_tubo([(s * .050, .035, .006), (s * .050, .050, .10), (s * .050, .085, .235)], .0070, 4), 'M_Madera', Mm, uv=2)
    p.pon(bm_caja(.105, .105, .010, .003, 1), 'M_Madera', Mm @ T(0, .0, .075), uv=2)
    for k in range(5): p.pon(bm_tubo([(-.036 + .018 * k, .054, .082), (-.036 + .018 * k, .084, .225)], .0045, 3), 'M_Madera', Mm, uv=2)
    p.pon(bm_caja(.112, .012, .018, .003, 1), 'M_Madera', Mm @ T(0, .088, .232), uv=2)
    hiedra(p, [Vector(v) for v in ((1.03, -.30, zs), (1.02, -.30, .35), (.98, -.31, .66), (.90, -.38, .95), (.76, -.37, 1.14))], .070, 9, 4); hiedra(p, [Vector(v) for v in ((-1.02, -.28, zs), (-1.00, -.29, .30), (-.93, -.28, .52))], .060, 5, 8)
    for i in range(7): x = (-.86, -.60, -.30, -.05, .44, .62, .86)[i]; barba(p, (x, ys + .010, za - .010), .12 + .05 * (i % 3), 60 + i, 5, .010)
    for i, (x, y, r) in enumerate(((-1.06, -.50, .16), (-.55, -.54, .11), (.60, -.53, .13), (.98, -.50, .16), (.80, -.40, .09), (-.22, -.50, .07), (1.12, -.10, .14), (-1.13, -.12, .13))): pasto_seco(p, x, y, .030 if abs(x) < 1.1 else 0, r, 10, 110 + i)
    return fin(p, .15, .80, .40)

# ------------------------------------------------------------------ el bus que no llego
def bus_abandonado():
    """el mismo bus de la ruta, comido de oxido y de musgo, hundido de un lado"""
    p = Vieja('Bus_Abandonado'); cam = {'M_BusAmarillo': 'M_BusViejo', 'M_BusVerde': 'M_BusViejoFranja', 'M_BusVidrio': 'M_VidrioSucio', 'M_BusParabrisas': 'M_VidrioSucio', 'M_Cromo': 'M_Oxido', 'M_Faro': 'M_VidrioSucio', 'M_FaroRojo': 'M_Oxido', 'M_FaroNaranja': 'M_Oxido', 'M_Letrero13': 'M_LetreroViejo', 'M_FarolLuz': 'M_VidrioSucio', 'M_LetreroAlta': 'M_LetreroViejo', 'M_BusInterior': 'M_VidrioSucio', 'M_Cereza': 'M_Musgo', 'M_Costal': 'M_Musgo', 'M_Canasto': 'M_Musgo', 'M_Cuero': 'M_Oxido', 'M_Hierro': 'M_Oxido'}
    with bpy.data.libraries.load(f'{BLEND}/R13_Bus.blend') as (a, b): b.objects = a.objects
    M = T(0, .02, -.012) @ R('Y', 5) @ R('X', -2.5); conserva = {'M_BusVidrio', 'M_BusParabrisas', 'M_Letrero13'}
    for o in b.objects:
        if not o or o.type != 'MESH' or 'Contacto' in o.name or 'Rueda_DD' in o.name: continue
        mw = o.matrix_basis.copy(); mats = [m.name.split('.')[0] for m in o.data.materials]; W = M @ mw @ (T(0, 0, -.018) if 'Rueda' in o.name else Matrix())
        for k, n in enumerate(mats):
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != k], context='FACES')
            if bm.faces: p.pon(bm, '=' + cam.get(n, VIEJO.get(n, n)), W, uv=None if n in conserva else 1.4, desfase=(len(o.name) * .13, k * .21))
            else: bm.free()
    for i, (x, y, z, r) in enumerate(((-.07, .12, .402, .075), (.06, -.06, .405, .090), (-.05, -.30, .395, .070), (.02, .36, .372, .050), (.09, .24, .392, .045))):        # musgo sobre el techo
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        for v in bm.verts: k = 1 + .30 * ruidof(*(v.co * (2.4 / r) + Vector((i, 0, 0)))); v.co.x *= k; v.co.y *= k; v.co.z *= .30
        p.pon(bm, '=M_Musgo', M @ T(x, y, z), uv=2.4, sin_filo=True)
    hiedra(p, [Vector(v) for v in ((-.24, -.10, 0), (-.215, -.08, .14), (-.205, -.05, .28), (-.16, -.04, .40))], .045, 6, 3); hiedra(p, [Vector(v) for v in ((.23, -.34, 0), (.205, -.32, .16), (.195, -.28, .31))], .040, 5, 6)
    for i, (x, y, r) in enumerate(((-.25, .30, .14), (.25, .34, .15), (.26, .05, .12), (-.26, -.34, .13), (.10, .58, .12), (-.12, .60, .10), (.20, -.52, .11))): pasto_seco(p, x, y, 0, r, 9, 130 + i)
    for x, y, r, s in ((.24, .24, .050, 4), (-.30, .10, .040, 6), (.16, .62, .036, 9)): p.pon(bm_roca(r, s, .75, 1), 'M_Piedra', T(x, y, .006), uv=2)
    return fin(p, .10, .85, .40, rayos=44)

# ------------------------------------------------------------------ rio negro
def rio_t(): return Ri.celda_rio('Rio_T', 8, [(-.33, .07, .046), (.31, -.06, .050), (.385, .075, .030)], [(-.05, -.07, .30, .0040, 0), (.16, .10, .26, .0035, 2), (-.22, -.135, .20, .0030, 1)], viejo=True)

PIEZAS = {'Arbol_Seco_A': arbol_a, 'Arbol_Seco_B': arbol_b, 'Arbol_Seco_C': arbol_c, 'Valla_Rota': valla_rota, 'Lampara_Vieja': lampara_vieja, 'Piedra_Musgo': piedra_musgo, 'Loma_T': loma_t, 'Isla_Arbol_Seco': isla_arbol, 'Isla_Casa_Abandonada': isla_casa, 'Casona': casona, 'Bus_Abandonado': bus_abandonado, 'Rio_T': rio_t}
if __name__ == '__main__': hacer(PIEZAS)
