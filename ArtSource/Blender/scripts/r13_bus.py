# -*- coding: utf-8 -*-
"""Bus Ruta 13 para el tablero (LOD1). Frente = +Y de Blender (+Z de Unity). Largo 1,0; ruedas apoyadas en z = 0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_deco import bolita, mancha, extruye

A = .190            # medio ancho de la carroceria
RR = .084           # radio de rueda
YD, YT = .300, -.275; XR = .163

def seccion(medio, filas, r, n=4, comba=.010):
    """mitad izquierda del corte: (x, z) de abajo arriba; filas rectas y despues la curva del techo"""
    zt = filas[-1]; pts = [(-medio, z) for z in filas]
    for i in range(1, n + 1): a = math.pi / 2 * i / n; pts.append((-medio + r - r * math.cos(a), zt + r * math.sin(a)))
    pts.append((-(medio - r) * .5, zt + r + comba * .75)); pts.append((0, zt + r + comba)); return pts

def loft(sec, est, zc):
    """est: [(y, meter)] 'meter' encoge la seccion hacia dentro (esquinas redondas). Devuelve bm con capa 'fila'."""
    bm = bmesh.new(); lf = bm.faces.layers.int.new('fila'); todo = sec + [(-x, z) for x, z in sec[-2::-1]]; m = len(sec) - 1; aros = []
    W = max(abs(x) for x, z in sec); H0 = sec[0][1]; H1 = sec[-1][1]
    for y, k in est:
        fx = (W - k) / W; aros.append([bm.verts.new((x * fx, y, z if z < zc else zc + (z - zc) * ((H1 - zc - k) / (H1 - zc)))) for x, z in todo])
    n = len(todo)
    for a, b in zip(aros, aros[1:]):
        for i in range(n - 1):
            f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])); f[lf] = i if i < m else n - 2 - i
    for ar, s in ((aros[0], 1), (aros[-1], -1)):       # tapas por franjas horizontales
        for i in range(m):
            q = [ar[i], ar[n - 1 - i], ar[n - 2 - i], ar[i + 1]] if i < m - 1 else [ar[i], ar[n - 1 - i], ar[m]]
            f = bm.faces.new(q if s > 0 else q[::-1]); f[lf] = i
    q = [a[0] for a in aros] + [a[n - 1] for a in aros[::-1]]; f = bm.faces.new(q[::-1]); f[lf] = 0; f.normal_update()
    if f.normal.z > 0: f.normal_flip()
    bmesh.ops.triangulate(bm, faces=[f]); bm.normal_update(); return bm

def marco_ventana(carro, vidrio, M, w, h, r=.018, mat='M_BusVidrio', marco='M_BusAmarillo', seg=2, g=.0065, uv=None):
    c = contorno_redondo(w, h, r, seg); bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, .0016)) for x, y in c])
    luv = bm.loops.layers.uv.new('UVMap')
    for l in bm.faces[:][0].loops: co = l.vert.co; u = (co.x / w + .5, co.y / h + .5); l[luv].uv = uv(*u) if uv else u
    vidrio.pon(bm, mat, M, uv=None)
    ext = contorno_redondo(w + 2 * g, h + 2 * g, r + g, seg); carro.pon(bm_anillo(ext, [(0, 0), (.0022, .0046), (g, .0010)]), marco, M, ao=.93)

def costal(p, M, lx, ly, lz, sem, cuerda=True):
    """bulto de cafe gordo, apretado por una cuerda en el medio; eje largo = Y local"""
    rnd = random.Random(sem); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1); q = lambda a, e: math.copysign(abs(a) ** e, a); cint = lambda y: 1 - .17 * math.exp(-(y / .20) ** 2)
    for v in bm.verts:
        x, y, z = v.co.y, v.co.z, v.co.x; yy = q(y, .74); t = cint(yy); v.co = Vector((q(x, .78) * lx * t, yy * ly, q(z, .80) * lz * t)) * (1 + rnd.uniform(-.025, .025))
    p.pon(bm, 'M_Costal', M, uv=4, desfase=(rnd.random(), rnd.random()), sin_filo=True)
    if cuerda: p.pon(bm_tubo([(q(math.cos(g), .78) * lx * .85, 0, q(math.sin(g), .80) * lz * .85) for g in (6.2832 * i / 9 for i in range(9))], .0062, 3, cerrado=True), 'M_Rama', M, uv=2)

def maleta(p, M, sx, sy, sz):
    p.pon(bm_caja(sx, sy, sz, .011, 1), 'M_Cuero', M, uv=3)
    for x in (-.30, .30): p.pon(bm_caja(.016, sy + .006, sz + .006, 0, 1), 'M_Rama', M @ T(sx * x, 0, 0), uv=2); p.pon(bm_caja(.022, .005, .014), 'M_BordeParada', M @ T(sx * x, -sy / 2 - .004, sz * .10))
    p.pon(bm_tubo([(-.026, -sy / 2, 0), (-.020, -sy / 2 - .014, 0), (.020, -sy / 2 - .014, 0), (.026, -sy / 2, 0)], .0045, 3), 'M_Rama', M)

def bus():
    C = Pieza('Carroceria'); V = Pieza('Vidrios'); F = Pieza('Faros'); E = Pieza('Equipaje'); s1 = lambda *a: None
    # ---------------- cabina
    filas = [.078, .092, .212, .288, .318, .468]; sec = seccion(A, filas, .072, 4, .012); est = [(-.474, .052), (-.470, .030), (-.456, .011), (-.430, 0), (-.20, 0), (.02, 0), (.205, 0), (.222, .006), (.230, .020)]
    bm = loft(sec, est, .30); lf = bm.faces.layers.int.get('fila')
    for v in bm.verts:
        if v.co.y > .15 and v.co.z > .318: v.co.y -= (v.co.z - .318) * .26          # parabrisas inclinado
        if v.co.y < -.45 and v.co.z > .318: v.co.y += (v.co.z - .318) * .10
    mf = {0: 'M_Hierro', 2: 'M_BusVerde', 6: 'M_BusVerde', 7: 'M_BusVerde'}
    C.pon(bm, lambda f: mf.get(f[lf], 'M_BusAmarillo'), uv=1)
    for z in (.212, .288):                                                           # filetes de la franja
        for x in (-1, 1): C.pon(bm_tubo([(x * (A + .0005), -.43, z), (x * (A + .0005), .205, z)], .0042, 4), 'M_BusAmarillo', ao=.92)
    for x in (-1, 1): C.pon(bm_tubo([(x * (A - .001), -.435, .474), (x * (A + .004), -.42, .474), (x * (A + .004), .165, .474), (x * (A - .006), .18, .474)], .0060, 4), 'M_BusAmarillo', ao=.88)   # vierteaguas
    # ---------------- capo, parrilla y guardabarros
    secc = seccion(.122, [.085, .24], .062, 4, .010); bm = loft(secc, [(.200, 0), (.33, 0), (.425, .004), (.450, .014), (.463, .032)], .20); lf2 = bm.faces.layers.int.get('fila')
    for v in bm.verts:
        if v.co.y > .20: k = (v.co.y - .20) / .263; v.co.x *= 1 - .10 * k; v.co.z -= .022 * k * max(0, (v.co.z - .10) / .2)
    C.pon(bm, lambda f: 'M_BusVerde' if f[lf2] == len(secc) - 2 else 'M_BusAmarillo', uv=1)
    C.pon(bm_tubo([(0, .215, .318), (0, .33, .308), (0, .445, .282)], .0065, 5), 'M_Cromo')
    M = T(0, .4655, .178) @ R('X', 90) @ R('Y', 180)
    C.pon(extruye(contorno_redondo(.150, .128, .030, 2), .014, .004, 0, True), 'M_Cromo', M); C.pon(bm_rect_redondo(.126, .104, .020, 3), 'M_Hierro', M @ T(0, 0, .0078), ao=.5)
    for i in range(4): C.pon(bm_caja(.122, .010, .006, .002, 1), 'M_Cromo', M @ T(0, -.036 + .024 * i, .0095))
    for s in (-1, 1):
        # guardabarros delantero: arco que cae en estribo
        arc = []; 
        for i in range(10): g = math.radians(-14 + 208 * i / 9); arc.append((YD + .110 * math.cos(g) * (1.02 if math.cos(g) > 0 else 1.06), RR + .110 * math.sin(g)))
        per = [(.095, .0), (.150, .010), (.184, .006), (.200, -.008), (.203, -.022)]; bm = bmesh.new(); ar = []
        for j, (y, z) in enumerate(arc):
            a = Vector((0, y - YD, z - RR)).normalized(); ar.append([bm.verts.new((s * x, y + a.y * d, z + a.z * d)) for x, d in per])
        for a, b in zip(ar, ar[1:]):
            for i in range(len(per) - 1): f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]) if s < 0 else (b[i], b[i + 1], a[i + 1], a[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
        if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        C.pon(bm, 'M_BusAmarillo', uv=1, ao=lambda c: 1)
        # hueco oscuro de las ruedas y aleta trasera
        for y0 in (YT, YD):
            bm = bmesh.new(); n = 12; bm.faces.new([bm.verts.new((0, .100 * math.cos(math.pi * i / n), .100 * math.sin(math.pi * i / n))) for i in range(n + 1)]); bm.normal_update()
            if bm.faces[:][0].normal.x * s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
            C.pon(bm, 'M_Caucho', T(s * (A + .0012 if y0 < 0 else .124), y0, RR), ao=.45)
        per = [(.099, A - .002), (.100, A + .012), (.108, A + .016), (.119, A + .010), (.124, A - .002)]; bm = bmesh.new(); ar = []
        for i in range(9): g = math.radians(-8 + 196 * i / 8); ar.append([bm.verts.new((s * x, YT + r * math.cos(g), RR + r * math.sin(g))) for r, x in per])
        for a, b in zip(ar, ar[1:]):
            for i in range(len(per) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        bm.normal_update()
        if sum(f.normal.x for f in bm.faces) * s < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        C.pon(bm, 'M_BusAmarillo', uv=1)
        C.pon(bm_caja(.032, .325, .014, .004, 1), 'M_Hierro', T(s * .184, .030, .084))                                        # estribo
        # ventanas laterales
        MW = lambda y, z: T(s * A, y, z) @ R('Z', 90 * s) @ R('X', 90)
        for i in range(5): marco_ventana(C, V, MW(-.383 + .098 * i, .392), .080, .122, .010, seg=1)
        marco_ventana(C, V, MW(.108, .392), .066, .122, .009, seg=1); marco_ventana(C, V, MW(.172, .380), .030, .092, .007, seg=1)
        # puerta (junta y manija), placa con el 13 sobre el portaequipaje
        for y in (.066, .150): C.pon(bm_caja(.003, .0035, .215), 'M_Hierro', T(s * (A + .0012), y, .200), ao=.6)
        C.pon(bm_tubo([(s * (A + .002), .136, .262), (s * (A + .010), .136, .258), (s * (A + .010), .136, .236), (s * (A + .002), .136, .232)], .0035, 4), 'M_Cromo')
        MP = T(s * .158, -.02, .580) @ R('Z', 90 * s) @ R('X', 90 - 38); C.pon(extruye(contorno_redondo(.132, .070, .022, 2), .012, .003, 0, True), 'M_BordeParada', MP); bm = bm_rect_redondo(.116, .056, .016, 2); C.pon(bm, 'M_Letrero13', MP @ T(0, 0, .0068), uv=None); poner_uv(C, 4 * 3 - 0, .116, .056, MP @ T(0, 0, .0068))
        # espejo
        C.pon(bm_tubo([(s * .172, .195, .372), (s * .214, .214, .384), (s * .216, .214, .410)], .0042, 4), 'M_Hierro'); C.pon(extruye(contorno_redondo(.030, .046, .010, 1), .010, .003, 0, True), 'M_Cromo', T(s * .219, .212, .402) @ R('X', 90))
        # faros, direccionales y luces traseras
        MF = T(s * .148, .418, .226) @ R('X', -90)
        C.pon(bm_torno([(.016, -.050), (.030, -.030), (.037, -.004), (.039, .008), (.035, .014), (.030, .011)], 10), lambda f: 'M_Cromo' if f.calc_center_median().z > -.002 else 'M_BusAmarillo', MF)
        F.pon(bm_torno([(.031, .010), (.022, .021), (0, .027)], 10), 'M_Faro', MF)
        F.pon(bm_torno([(.012, 0), (0, .011)], 7), 'M_FaroNaranja', T(s * .166, .397, .155) @ R('X', -90))
        for z, r, m in ((.250, .0165, 'M_FaroRojo'), (.170, .0145, 'M_FaroRojo')):
            C.pon(bm_torno([(r + .006, -.002), (r, .007)], 9), 'M_Cromo', T(s * .140, -.4735, z) @ R('X', 90)); F.pon(bm_torno([(r, .004), (0, .013)], 9), m, T(s * .140, -.4735, z) @ R('X', 90))
    # ---------------- parabrisas, luneta y letrero
    inc = math.degrees(math.atan(.26))
    for s in (-1, 1):
        marco_ventana(C, V, T(s * .083, .2105, .394) @ R('Z', s * -2.5) @ R('X', 90 + inc) @ R('Y', 180) @ R('Z', 0), .148, .124, .024, 'M_BusParabrisas', seg=2)
        marco_ventana(C, V, T(s * .078, -.4665, .394) @ R('X', 90 - 5.5), .124, .104, .022, seg=2)
        C.pon(bm_tubo([(s * .030, .232, .335), (s * .075, .222, .380)], .0032, 3), 'M_Hierro')
    ML = T(0, .168, .562) @ R('X', 90 + 30) @ R('Y', 180)
    C.pon(extruye(contorno_redondo(.190, .084, .022, 2), .050, .010, 0, True), 'M_BusAmarillo', ML @ T(0, 0, -.014)); C.pon(extruye(contorno_redondo(.176, .070, .016, 2), .010, .003, 0, True), 'M_Cromo', ML @ T(0, 0, .009)); C.pon(bm_rect_redondo(.162, .060, .012, 3), 'M_Letrero13', ML @ T(0, 0, .0148), uv=None); poner_uv(C, 0, .162, .060, ML @ T(0, 0, .0148))
    # ---------------- parachoques
    for y, d, z in ((.486, 1, .118), (-.488, -1, .122)):
        for dz, r in ((0, .0165),): C.pon(bm_tubo([(-.196, y - d * .060, z), (-.186, y - d * .016, z), (-.12, y, z), (.12, y, z), (.186, y - d * .016, z), (.196, y - d * .060, z)], r, 6), 'M_Cromo')
        for x in (-.075, .075): C.pon(bm_caja(.016, .018, .050, .005, 1), 'M_Cromo', T(x, y + d * .006, z + .004))
        C.pon(bm_caja(.24, .05, .02), 'M_Hierro', T(0, y - d * .03, z - .004), ao=.6)
    C.pon(bm_caja(.085, .006, .036, .002, 1), 'M_BarreraBlanca', T(0, -.4765, .205)); C.pon(bm_caja(.30, .86, .05), 'M_Hierro', T(0, -.02, .062), ao=.5)
    # ---------------- portaequipaje
    ry0, ry1, rx = -.425, .095, .142
    for z, r in ((.566, .0062), (.606, .0072)): E.pon(bm_tubo([(x, (ry0 + ry1) / 2 + y, z) for x, y in contorno_redondo(2 * rx, ry1 - ry0, .022, 1)], r, 4, cerrado=True), 'M_Hierro')
    for y in (ry0 + .06, -.165, ry1 - .06):
        for s in (-1, 1): E.pon(bm_tubo([(s * (rx + .012), y, .536), (s * rx, y, .566), (s * rx, y, .606)], .0052, 3), 'M_Hierro')
        E.pon(bm_tubo([(-rx, y, .566), (rx, y, .566)], .0048, 4), 'M_Hierro')
    for x in (-.07, 0, .07): E.pon(bm_caja(.034, ry1 - ry0 - .02, .006), 'M_Madera', T(x, (ry0 + ry1) / 2, .566), uv=lambda co, n, x=x: (co.y * 1.5, co.x * 2.5), ao=.7)
    # ---------------- carga: costales atras, maletas en medio, canasto de cafe adelante
    costal(E, T(-.070, -.305, .616) @ R('Z', 3), .070, .112, .050, 1, False); costal(E, T(.070, -.303, .616) @ R('Z', -4), .070, .112, .050, 2, False); costal(E, T(.002, -.318, .690) @ R('Z', 84), .070, .118, .046, 3)
    maleta(E, T(.004, -.120, .608), .250, .120, .078); maleta(E, T(-.018, -.116, .676) @ R('Z', 8), .190, .100, .052)
    Mq = T(0, .016, .568); E.pon(bm_torno([(.056, 0), (.068, .050), (.076, .080), (.082, .090), (.072, .090)], 12), 'M_Canasto', Mq, uv=lambda co, n: (math.atan2(co.y - .016, co.x) / 6.2832 * 3, co.z * 5)); E.pon(bm_torno([(.074, .084), (.048, .108), (0, .118)], 10), 'M_Cereza', Mq, ao=.50)
    rnd = random.Random(2)
    for i in range(21): t = (i + .5) / 21; q = .066 * math.sqrt(t); a = i * 2.399963; bolita(E, (q * math.cos(a), .016 + q * math.sin(a), .568 + .121 - .034 * t * t + rnd.uniform(-.002, .004)), .0165 * rnd.uniform(.9, 1.1), 'M_Cereza')
    # ---------------- ruedas
    ruedas = []
    for n, x, y in (('Rueda_DI', -XR, YD), ('Rueda_DD', XR, YD), ('Rueda_TI', -XR, YT), ('Rueda_TD', XR, YT)):
        w = Pieza(n, (x, y, RR)); s = 1 if x > 0 else -1; M = T(x, y, RR) @ R('Y', 90 * s)
        w.pon(bm_torno([(.050, -.026), (.077, -.024), (RR, -.012), (RR, .013), (.078, .025), (.055, .029), (.052, .021)], 14), 'M_Caucho', M); w.pon(bm_torno([(.053, .021), (.046, .029), (.033, .025), (.022, .038), (0, .043)], 12), 'M_Cromo', M)
        ruedas.append(w)
    K = Pieza('Contacto'); K.pon(sombra_bus(), 'M_Contacto', uv=None)
    ob = [C.objeto(38), V.objeto(38), F.objeto(60), E.objeto(45)] + [w.objeto(38) for w in ruedas] + [K.objeto()]
    hornear_ao(ob[:-1], dist=.10, fuerza=.95, minimo=.35, suelo=0); hornear_ao(ob[-1:]); return ob

def poner_uv(p, _, w, h, M):
    """uv 0..1 sobre la ultima cara puesta (letreros)"""
    f = p.bm.faces[:][-1]; I = M.inverted()
    for l in f.loops: c = I @ l.vert.co; l[p.uv].uv = (c.x / w + .5, c.y / h + .5)

def sombra_bus():
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); n = 4; A0 = [bm.verts.new((x, y, .003)) for x, y in contorno_redondo(.36, .94, .05, n)]; B0 = [bm.verts.new((x, y, .003)) for x, y in contorno_redondo(.50, 1.09, .12, n)]; c = bm.faces.new(A0)
    for l in c.loops: l[luv].uv = (.5, .03)
    for i in range(len(A0)):
        j = (i + 1) % len(A0); f = bm.faces.new((B0[i], B0[j], A0[j], A0[i]))
        for l, v in zip(f.loops, (.98, .98, .03, .03)): l[luv].uv = (.5, v)
    return bm

if __name__ == '__main__':
    import r13_carretera as Q
    limpiar(); escribir_json(); ob = bus(); L = [o.matrix_world @ v.co for o in ob[:-1] for v in o.data.vertices]
    print('R13 bus caja', [round(min(v[i] for v in L), 3) for i in range(3)], [round(max(v[i] for v in L), 3) for i in range(3)], {o.name: triangulos(o) for o in ob})
    exportar('Bus_Ruta13', ob); Q.coleccion('Bus_Ruta13', ob); guardar_blend('R13_Bus')
