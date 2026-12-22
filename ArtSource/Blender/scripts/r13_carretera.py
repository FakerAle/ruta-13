# -*- coding: utf-8 -*-
"""Kit de carretera (FASE 1a). Uso: Blender -b -P r13_carretera.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *

# alturas de referencia (unidades = celdas)
ALTO_LOSA = .09          # cara de hierba de la losa movil
ALTO_MARCO = .0985       # filo mas alto del marco dorado (la via, a .101 o mas, lo tapa entero: calzada continua)
Z_ASF = .011; Z_EJE = .014; Z_BORD = .028; Z_LINEA = .0165
H_CRUCE = .195           # altura del tablero del cruce en el centro

# perfil del bordillo, de dentro (asfalto) a fuera: (distancia al eje, altura, AO)
BORD = [(.160, Z_ASF, .62), (.1625, .0235, .9), (.1665, Z_BORD, 1), (.1825, Z_BORD, 1), (.187, .0245, .92), (.1885, .0150, .52), (.1965, .0125, .50), (.200, 0, .40)]
ASF = [(-.160, Z_ASF, .66), (-.142, .0115, .88), (-.085, .013, 1), (0, Z_EJE, 1), (.085, .013, 1), (.142, .0115, .88), (.160, Z_ASF, .66)]

def plana(co, n=None): return (co.x + .5, co.y + .5)

def recto(p0, p1, n=8, alto=None):
    """camino recto: lista de (P, derecha, s)"""
    p0 = Vector(p0); p1 = Vector(p1); t = (p1 - p0).normalized(); d = Vector((t.y, -t.x, 0)); L = (p1 - p0).length; r = []
    for i in range(n + 1):
        p = p0.lerp(p1, i / n)
        r.append((Vector((p.x, p.y, alto(p) if alto else 0)), d, L * i / n))
    return r

def arco(c, R0, a0, a1, n=18):
    r = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); d = Vector((math.cos(a), math.sin(a), 0)); r.append((Vector((c[0], c[1], 0)) + d * R0, d, R0 * math.radians(abs(a1 - a0)) * i / n))
    return r

def barrer(perfil, camino, uv='largo', signo=1, u0=0):
    """perfil ordenado de izquierda a derecha del avance. uv 'largo' = (s, desarrollo del perfil); 'plana' = cenital."""
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); la = bm.loops.layers.float.new('aoM')
    des = [0]
    for a, b in zip(perfil, perfil[1:]): des.append(des[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    aros = [[bm.verts.new(P + D * q[0] + Vector((0, 0, q[1]))) for q in perfil] for P, D, s in camino]
    for j in range(len(camino) - 1):
        for i in range(len(perfil) - 1):
            idx = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            f = bm.faces.new([aros[a][b] for a, b in idx])
            for l, (a, b) in zip(f.loops, idx):
                co = l.vert.co; l[luv].uv = (co.x + .5, co.y + .5) if uv == 'plana' else (camino[a][2] + u0, des[b] * 4)
                l[la] = perfil[b][2] if len(perfil[b]) > 2 else 1
    return bm

def tapa(pieza, camino_fin, hacia, zmin=0):
    """cierra el extremo de la via (cara vertical) mirando a 'hacia'."""
    P, D, s = camino_fin
    pts = [(-r, z) for r, z, _ in BORD[::-1]] + [(r, z) for r, z, _ in ASF[1:-1]] + [(r, z) for r, z, _ in BORD]
    bm = bmesh.new(); arr = [bm.verts.new(P + D * r + Vector((0, 0, z))) for r, z in pts]; aba = [bm.verts.new(P + D * r + Vector((0, 0, zmin))) for r, z in pts]
    for i in range(len(pts) - 1):
        if pts[i][1] <= zmin + 1e-6 and pts[i + 1][1] <= zmin + 1e-6: continue
        v = [aba[i], aba[i + 1], arr[i + 1], arr[i]]
        if pts[i][1] <= zmin + 1e-6: v = [aba[i], aba[i + 1], arr[i + 1]]
        elif pts[i + 1][1] <= zmin + 1e-6: v = [aba[i], aba[i + 1], arr[i]]
        bm.faces.new(v)
    bm.normal_update()
    if bm.faces[:][0].normal.dot(Vector(hacia)) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for f in [f for f in bm.faces if f.calc_area() < 1e-9]: bm.faces.remove(f)
    pieza.pon(bm, 'M_Bordillo', liso=False, ao=.55)

def via(pieza, camino, rayas, contacto=True, tapas=((0, None), (-1, None))):
    """calzada completa sobre un camino. rayas: lista de (s0, s1) para la linea central."""
    izq = [(-r, z, a) for r, z, a in BORD[::-1]]
    pieza.pon(barrer(ASF, camino, 'plana'), 'M_Asfalto', uv=None)
    pieza.pon(barrer(izq, camino), 'M_Bordillo', uv=None); pieza.pon(barrer(BORD, camino), 'M_Bordillo', uv=None)
    linea(pieza, camino, rayas)
    for k, h in tapas:
        if h: tapa(pieza, camino[k], h)

def en(camino, s):
    """punto interpolado del camino a la distancia s"""
    for a, b in zip(camino, camino[1:]):
        if s <= b[2] + 1e-9:
            t = (s - a[2]) / max(1e-9, b[2] - a[2]); return (a[0].lerp(b[0], t), a[1].lerp(b[1], t).normalized(), s)
    return camino[-1]

def linea(pieza, camino, rayas, ancho=.0095):
    for s0, s1 in rayas:
        k = [en(camino, s0 + (s1 - s0) * i / 4) for i in range(5)]
        pieza.pon(barrer([(-ancho, Z_LINEA - .0015), (-ancho * .75, Z_LINEA), (ancho * .75, Z_LINEA), (ancho, Z_LINEA - .0015)], k), 'M_LineaVia', uv=1)

def contacto(pieza, camino, lados=(-1, 1), r0=.196, ancho=.055, z=.0022):
    for s in lados:
        bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); an = None
        for P, D, d in camino:
            a = bm.verts.new(P + D * s * r0 + Vector((0, 0, z))); b = bm.verts.new(P + D * s * (r0 + ancho) + Vector((0, 0, z)))
            if an:
                f = bm.faces.new((an[0], a, b, an[1]) if s < 0 else (an[1], b, a, an[0]))
                for l in f.loops: l[luv].uv = (l.vert.co.x * 2, .02 if l.vert in (a, an[0]) else .98)
            an = (a, b)
        bm.normal_update()
        if bm.faces[:][0].normal.z < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        pieza.pon(bm, 'M_Contacto', uv=None)

RAYAS_RECTA = [(i * .25 + .06, i * .25 + .19) for i in range(4)]

def suelo_fijo():
    p = Pieza('Suelo_Fijo'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=4, y_segments=4, size=.5); p.pon(bm, 'M_Hierba', uv=plana)
    o = p.objeto(); hornear_ao([o]); return [o]

def losa():
    p = Pieza('Losa_Movil'); W = .97; R0 = .085; ext = contorno_redondo(W, W, R0, 6)
    # base de madera, tierra y labio de hierba
    u = lambda co, n: ((co.x if abs(n.y) > abs(n.x) else co.y) * 1.5, co.z * 1.5 + .04)
    p.pon(bm_anillo(ext, [(.016, 0), (.006, .004), (.002, .010), (.002, .026), (.007, .030)]), 'M_MaderaOscura', uv=u, ao=lambda c: .55 + 10 * min(c.z, .03))
    p.pon(bm_anillo(ext, [(.007, .030), (.010, .036), (.006, .052), (.009, .066)]), 'M_Tierra', uv=lambda co, n: ((co.x if abs(n.y) > abs(n.x) else co.y) * 1.0, co.z), ao=lambda c: .62 if c.z < .032 or c.z > .068 else 1)
    p.pon(bm_anillo(ext, [(.009, .066), (.001, .069), (-.001, .075), (.002, .080)]), 'M_HierbaClara', uv=lambda co, n: ((co.x if abs(n.y) > abs(n.x) else co.y) + .5, co.z), ao=lambda c: .62 if c.z < .071 else .9)
    # marco dorado biselado
    p.pon(bm_anillo(ext, [(.002, .078), (-.003, .081), (-.005, .089), (-.002, .0955), (.004, ALTO_MARCO), (.017, ALTO_MARCO), (.0230, .0958), (.0255, .0915), (.0260, .0885)]), 'M_MarcoDorado', uv=1)
    # cara de hierba: rejilla interior + franja hasta el marco, con borde algo mas oscuro
    bm = bmesh.new(); borde = [(.023, .55), (.040, .82), (.075, 1)]
    aros = []
    for d, a in borde: aros.append(([bm.verts.new((x, y, ALTO_LOSA)) for x, y in contorno_redondo(W - 2 * d, W - 2 * d, max(.012, R0 - d), 6)], a))
    la = bm.loops.layers.float.new('aoM')
    for (a, ka), (b, kb) in zip(aros, aros[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a); f = bm.faces.new((a[i], a[j], b[j], b[i]))
            for l, k in zip(f.loops, (ka, ka, kb, kb)): l[la] = k
    f = bm.faces.new(aros[-1][0])
    for l in f.loops: l[la] = 1
    bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_HierbaClara', uv=plana)
    b = bmesh.new(); b.faces.new([b.verts.new((x, y, 0)) for x, y in contorno_redondo(W - .032, W - .032, R0 - .016, 6)][::-1]); p.pon(b, 'M_MaderaOscura', uv=1, ao=.4)
    o = p.objeto(); hornear_ao([o], dist=.05, fuerza=.5, suelo=None); return [o]

def recta():
    p = Pieza('Via_Recta'); c = recto((0, -.5, 0), (0, .5, 0), 8); via(p, c, RAYAS_RECTA, tapas=((0, (0, -1, 0)), (-1, (0, 1, 0))))
    o = p.objeto(); hornear_ao([o], dist=.06, fuerza=.6, suelo=0)
    k = Pieza('Contacto'); contacto(k, c); q = k.objeto(); hornear_ao([q]); return [o, q]

def codo():
    p = Pieza('Via_Codo'); c = arco((.5, .5), .5, 180, 270, 20); L = c[-1][2]; g = L / 3
    via(p, c, [(i * g + g * .24, i * g + g * .76) for i in range(3)], tapas=((0, (0, 1, 0)), (-1, (1, 0, 0))))
    o = p.objeto(); hornear_ao([o], dist=.06, fuerza=.6, suelo=0)
    k = Pieza('Contacto'); contacto(k, c); q = k.objeto(); hornear_ao([q]); return [o, q]

# ---- tope: contorno = rectas + acuerdos + glorieta, desplazable hacia dentro sin deformarse
R_TOPE = .275; R_AC = .10
def contorno_tope(d, n1=8, n2=34):
    """contorno abierto desde (-(.2-d), .5) hasta ((.2-d), .5) pasando por el fondo; d = cuanto hacia dentro."""
    x0 = .2 + R_AC; y0 = math.sqrt((R_TOPE + R_AC) ** 2 - x0 ** 2)      # centro del acuerdo (tangente exterior a la recta y al circulo)
    a = math.atan2(y0, -x0); pts = []
    for i in range(5): pts.append((-(.2 - d), .5 + (y0 - .5) * i / 4))
    r = R_AC + d
    a1 = math.atan2(-y0, x0)                                             # del centro del acuerdo hacia el circulo
    for i in range(1, n1 + 1): q = a1 * i / n1; pts.append((-x0 + r * math.cos(q), y0 + r * math.sin(q)))
    R1 = R_TOPE - d; b0 = a; b1 = 2 * math.pi + math.atan2(y0, x0)
    for i in range(1, n2): q = b0 + (b1 - b0) * i / n2; pts.append((R1 * math.cos(q), R1 * math.sin(q)))
    izq = pts[:5 + n1]; return pts + [(-x, y) for x, y in izq[::-1]]

def tope():
    p = Pieza('Via_Tope'); per = [(.2 - r, z, a) for r, z, a in BORD[::-1]]         # (dentro, z, ao) de fuera a dentro
    aros = [[(x, y, z) for x, y in contorno_tope(d)] for d, z, a in per]
    s = [0]
    for a, b in zip(aros[3], aros[3][1:]): s.append(s[-1] + math.dist(a, b))
    des = [0]
    for a, b in zip(per, per[1:]): des.append(des[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); la = bm.loops.layers.float.new('aoM'); V = [[bm.verts.new(q) for q in a] for a in aros]
    for i in range(len(V) - 1):
        for j in range(len(s) - 1):
            idx = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; f = bm.faces.new([V[a][b] for a, b in idx])
            for l, (a, b) in zip(f.loops, idx): l[luv].uv = (s[b], des[a] * 4); l[la] = per[a][2]
    p.pon(bm, 'M_Bordillo', uv=None)
    bm = bmesh.new(); la = bm.loops.layers.float.new('aoM'); ds = [(.040, Z_ASF, .66), (.058, .0115, .88), (.115, .013, 1)]; V = [[bm.verts.new((x, y, z)) for x, y in contorno_tope(d)] for d, z, a in ds]
    for i in range(len(V) - 1):
        for j in range(len(V[0]) - 1):
            f = bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
            for l, k in zip(f.loops, (ds[i][2], ds[i][2], ds[i + 1][2], ds[i + 1][2])): l[la] = k
    f = bm.faces.new(V[-1])
    for l in f.loops: l[la] = 1
    bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, 'M_Asfalto', uv=plana)
    c = recto((0, .5, 0), (0, 0, 0), 4); linea(p, c, [(.06, .19)]); tapa(p, c[0], (0, 1, 0))
    # tapa de alcantarilla: ancla el final del camino
    M = T(0, 0, Z_EJE - .001)
    p.pon(bm_torno([(.052, 0), (.052, .0022), (.046, .003), (.043, .0012), (0, .0012)][0:5], 20), 'M_Hierro', M, uv=1)
    for i in (-1, 0, 1): p.pon(bm_caja(.056 - abs(i) * .012, .0055, .002), 'M_Hierro', M @ T(0, i * .018, .002), ao=1.0)
    o = p.objeto(); hornear_ao([o], dist=.06, fuerza=.6, suelo=0)
    k = Pieza('Contacto'); bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = [bm.verts.new((x, y, .0022)) for x, y in contorno_tope(.004)]; B = [bm.verts.new((x, y, .0022)) for x, y in contorno_tope(-.055)]
    for j in range(len(A) - 1):
        f = bm.faces.new((B[j], B[j + 1], A[j + 1], A[j]))
        for l in f.loops: l[luv].uv = (l.vert.co.x * 2, .02 if l.vert in (A[j], A[j + 1]) else .98)
    k.pon(bm, 'M_Contacto', uv=None); q = k.objeto(); hornear_ao([q]); return [o, q]

def hc(x): return H_CRUCE * .5 * (1 + math.cos(2 * math.pi * max(-.5, min(.5, x))))

def cruce():
    p = Pieza('Via_Cruce'); c = recto((0, -.5, 0), (0, .5, 0), 24); via(p, c, [RAYAS_RECTA[0], RAYAS_RECTA[3]], tapas=((0, (0, -1, 0)), (-1, (0, 1, 0))))
    alto = lambda q: hc(q.x); e = recto((-.5, 0, 0), (.5, 0, 0), 28, alto); sub = [(a[0], a[1], a[2]) for a in e]
    via(p, e, [(.06, .19), (.31, .44), (.56, .69), (.81, .94)], tapas=((0, (-1, 0, 0)), (-1, (1, 0, 0))))
    # estribos, losa del puente y muros laterales de concreto
    xs = [i / 40 - .5 for i in range(41)]; xa = .206; gro = .030
    for s in (-1, 1):                                     # caras laterales (sur y norte)
        bm = bmesh.new(); la = bm.loops.layers.float.new('aoM'); y = s * .2
        def baja(x): return 0 if abs(x) >= xa - 1e-6 else hc(x) - gro - .010 * (abs(x) / xa) ** 2
        puntos = sorted(set([round(x, 4) for x in xs] + [-xa, xa, -xa + .0005, xa - .0005])); an = None
        for x in puntos:
            z1 = hc(x) + .001; z0 = baja(x); zm = z0 + (z1 - z0) * .5
            v = [bm.verts.new((x, y, z)) for z in ((z0, zm, z1) if z1 - z0 > .004 else (z0, z0 + .0003, z0 + .0006))]
            if an and abs(x - an[0]) > .0006:
                for i in range(2):
                    q = (an[1][i], v[i], v[i + 1], an[1][i + 1]); bm.faces.new(q if s < 0 else q[::-1])
            an = (x, v)
        p.pon(bm, 'M_Concreto', uv=lambda co, n: (co.x * 1.5, co.z * 1.5))
    bm = bmesh.new(); an = None                           # vientre
    for i in range(13):
        x = -xa + 2 * xa * i / 12; z = hc(x) - gro - .010 * (abs(x) / xa) ** 2; v = (bm.verts.new((x, -.2, z)), bm.verts.new((x, .2, z)))
        if an: bm.faces.new((an[0], an[1], v[1], v[0]))
        an = v
    p.pon(bm, 'M_Concreto', uv=1.5, ao=.5)
    for s in (-1, 1):                                     # caras interiores de los estribos
        bm = bmesh.new(); z = hc(xa) - gro - .01; q = [bm.verts.new((s * xa, y, k)) for y, k in ((-.2, 0), (.2, 0), (.2, z), (-.2, z))]; bm.faces.new(q if s < 0 else q[::-1]); p.pon(bm, 'M_Concreto', uv=1.5, ao=.6)
        p.pon(bm_caja(.030, .016, z + .004, .004, 1), 'M_Concreto', T(s * (xa + .010), -.204, z / 2), uv=1.5); p.pon(bm_caja(.030, .016, z + .004, .004, 1), 'M_Concreto', T(s * (xa + .010), .204, z / 2), uv=1.5)
    # imposta que marca el arco sobre la calzada de abajo
    for s in (-1, 1):
        k = [(x, s * .203, hc(x) - .012) for x in [-.40 + .8 * i / 20 for i in range(21)]]; p.pon(bm_tubo(k, .0105, 4), 'M_Bordillo', uv=1.5)
    # barandas: postes con remate y dos pasamanos
    for s in (-1, 1):
        for i in range(7):
            x = -.36 + .12 * i; fin = i in (0, 6); h = .060 if fin else .050; a = .030 if fin else .017
            p.pon(bm_caja(a, .018, h, .003, 1), 'M_Concreto', T(x, s * .186, hc(x) + Z_BORD - .004 + h / 2), uv=1.5)
            if fin: p.pon(bm_caja(a + .008, .026, .008, .002, 1), 'M_Bordillo', T(x, s * .186, hc(x) + Z_BORD + h - .002), uv=1.5)
        for z, r in ((.046, .0082), (.026, .0052)):
            p.pon(bm_tubo([(x, s * .186, hc(x) + Z_BORD + z) for x in [-.36 + .72 * i / 18 for i in range(19)]], r, 6), 'M_Bordillo', uv=1.5)
    for f in p.bm.faces:                                   # penumbra del paso inferior
        for l in f.loops:
            co = l.vert.co
            if co.z < .030 and abs(co.x) < .2035: q = max(0, min(1, (abs(co.y + .02) - .13) / .17)); l[p.ao] *= .16 + .84 * q * q * (3 - 2 * q)
    o = p.objeto(35); hornear_ao([o], dist=.22, fuerza=1.05, suelo=0, minimo=.16)
    k = Pieza('Contacto'); contacto(k, recto((0, -.5, 0), (0, -.2, 0), 2)); contacto(k, recto((0, .2, 0), (0, .5, 0), 2))
    for a, b in ((-.5, -.2), (.2, .5)): contacto(k, recto((a, 0, 0), (b, 0, 0), 2), ancho=.07)
    q = k.objeto(); hornear_ao([q]); return [o, q]

# ------------------------------------------------------------------ rio y puente de madera
Z_AGUA = -.085
def orilla(x, s): return .232 + .016 * math.sin(2 * math.pi * x + (0 if s > 0 else 2.1)) + .010 * math.sin(4 * math.pi * x + (1 if s > 0 else .3))

def rio(nombre='Rio', sem=3, quita_centro=False):
    """celda de rio este-oeste: hierba, talud de tierra, piedras de orilla y agua (objeto aparte)"""
    p = Pieza(nombre); n = 20; rnd = random.Random(sem)
    for s in (-1, 1):
        bm = bmesh.new(); la = bm.loops.layers.float.new('aoM'); fil = []
        for i in range(n + 1):
            x = -.5 + i / n; b = orilla(x, s); fil.append([bm.verts.new((x, s * y, z)) for y, z in ((.5, 0), (b + .085, 0), (b + .03, -.001), (b + .006, -.010))])
        K = (1, 1, .9, .7)
        for a, b in zip(fil, fil[1:]):
            for i in range(3):
                q = [(a, i), (a, i + 1), (b, i + 1), (b, i)] if s < 0 else [(a, i + 1), (a, i), (b, i), (b, i + 1)]
                # orientar hacia arriba
                f = bm.faces.new([v[k] for v, k in q]); f.normal_update()
                if f.normal.z < 0: f.normal_flip()
                for l in f.loops: l[la] = K[[k for v, k in q if v[k] is l.vert][0]]
        p.pon(bm, 'M_Hierba', uv=plana)
        bm = bmesh.new(); fil = []
        for i in range(n + 1):
            x = -.5 + i / n; b = orilla(x, s); fil.append([bm.verts.new((x, s * y, z)) for y, z in ((b + .006, -.010), (b - .012, -.035), (b - .022, -.068), (b - .045, -.11))])
        for a, b in zip(fil, fil[1:]):
            for i in range(3):
                f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])); f.normal_update()
                if f.normal.y * s > 0: f.normal_flip()
        p.pon(bm, 'M_Tierra', uv=1.0, ao=.9)
    # piedras de orilla (no cruzan la arista de la celda)
    for s in (-1, 1):
        x = -.46
        while x < .46:
            r = rnd.uniform(.026, .048)
            if x + r < .49: p.pon(bm_roca(r, rnd.randint(0, 9999), rnd.uniform(.6, .85), 1), 'M_Piedra', T(x, s * (orilla(x, s) - rnd.uniform(.004, .022)), rnd.uniform(-.055, -.018)) @ R('Z', rnd.uniform(0, 360)), uv=2, desfase=(rnd.random(), rnd.random()))
            x += r * rnd.uniform(1.5, 2.4)
    med = [(-.33, .06, .050), (-.24, -.09, .034), (.30, -.05, .052), (.37, .09, .032), (.05, .12, .028), (-.02, -.12, .030)]
    for x, y, r in med:
        if quita_centro and abs(x) < .2: continue
        p.pon(bm_roca(r, int(x * 1000) + 77, .75, 2), 'M_Piedra', T(x, y, Z_AGUA + r * .12), uv=2, desfase=(x * 3, y))
    a = Pieza('Agua'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=12, y_segments=6, size=.5, matrix=S(1, .56, 1)); a.pon(bm, 'M_Agua', T(0, 0, Z_AGUA), uv=lambda co, n: (co.x + .5, co.y * 1.0 + .5))
    esp = Pieza('Espuma'); 
    for x, y, r in med:
        if quita_centro and abs(x) < .2: continue
        aro(esp, x, y, Z_AGUA + .002, r * .80, r * 1.45, 'M_Espuma', estira=(1.5, 1), dx=r * .42)
    return p, a, esp

def aro(pieza, x, y, z, r0, r1, mat, n=16, estira=(1, 1), dx=0):
    bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []; B = []
    for i in range(n):
        c = math.cos(2 * math.pi * i / n); s = math.sin(2 * math.pi * i / n); A.append(bm.verts.new((x + c * r0, y + s * r0, z))); B.append(bm.verts.new((x + dx + c * r1 * estira[0], y + s * r1 * estira[1], z)))
    for i in range(n):
        j = (i + 1) % n; f = bm.faces.new((A[i], B[i], B[j], A[j]))
        for l, uv in zip(f.loops, ((i / 4, .02), (i / 4, .98), ((i + 1) / 4, .98), ((i + 1) / 4, .02))): l[luv].uv = uv
    pieza.pon(bm, mat, uv=None)

def tapa_rio(nombre, s, sem):
    """remate del rio cuando la celda vecina no es rio: penas por donde sale o se esconde el agua"""
    import r13_deco as D
    p = Pieza(nombre); rnd = random.Random(sem)
    bm = bmesh.new(); q = [bm.verts.new((s * .4995, y, z)) for y, z in ((-.262, 0), (.262, 0), (.262, -.14), (-.262, -.14))]; bm.faces.new(q if s < 0 else q[::-1]); bm.normal_update()
    if bm.faces[:][0].normal.x * s > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    p.pon(bm, 'M_Tierra', uv=1, ao=.7)
    for y, r, x, z in ((-.185, .062, .452, -.030), (-.085, .055, .458, -.050), (.005, .066, .450, -.045), (.105, .054, .460, -.045), (.190, .066, .448, -.030), (-.045, .030, .400, -.080), (.065, .026, .405, -.082)):
        p.pon(bm_roca(r, rnd.randint(0, 9999), .85, 2), 'M_Piedra', T(s * min(x, .497 - r * .95), y, z) @ R('Z', rnd.uniform(0, 360)), uv=1.6, desfase=(rnd.random(), rnd.random()))
    D.mata(p, (s * .42, .262, -.002), .085, 7, sem + 1, .6); D.mata(p, (s * .43, -.262, -.002), .070, 6, sem + 2, .6)
    return p

def puente(con_agua=True):
    p_rio, p_agua, p_esp = rio('Rio', 3, True); p_te = tapa_rio('Tapa_E', 1, 11); p_to = tapa_rio('Tapa_O', -1, 23)
    p = Pieza('Puente'); comba = lambda y: .020 * max(0, 1 - (abs(y) / .33) ** 2)
    # accesos de asfalto que casan con las vias vecinas + estribo de piedra
    for s in (-1, 1):
        c = recto((0, -.5, 0), (0, -.325, 0), 3) if s < 0 else recto((0, .325, 0), (0, .5, 0), 3)
        via(p, c, [(.05, .15)] if s < 0 else [(.025, .125)], tapas=((0, (0, -1, 0)), (-1, (0, 1, 0))))
        p.pon(bm_caja(.46, .075, .125, .012, 1), 'M_Piedra', T(0, s * .305, -.061), uv=2, liso=False)
        for x in (-1, 1): p.pon(bm_caja(.062, .062, .115, .010, 1), 'M_Piedra', T(x * .212, s * .335, .030), uv=2, liso=False); p.pon(bm_caja(.074, .074, .014, .005, 1), 'M_Bordillo', T(x * .212, s * .335, .092), uv=2)
    # largueros, pilotes y cruces
    for x in (-.155, .155): p.pon(bm_tubo([(x, y, -.018 + comba(y)) for y in (-.32, -.2, -.1, 0, .1, .2, .32)], .017, 4), 'M_MaderaOscura', uv=lambda co, n: (co.y * 2, co.x * 2 + co.z * 2), ao=.8)
    for y in (-.135, .135):
        for x in (-.165, .165):
            p.pon(bm_cilindro(.020, .017, .17, 8), 'M_MaderaOscura', T(x, y, -.085 + comba(y)), uv=lambda co, n: (co.z * 2, co.x * 2)); p.pon(bm_roca(.042, int(x * 100 + y * 1000), .6, 1), 'M_Piedra', T(x, y, Z_AGUA), uv=2, liso=False)
        for q in (-1, 1): p.pon(bm_tubo([(-.165 * q, y, -.09), (.165 * q, y, -.020)], .010, 4), 'M_MaderaOscura', uv=lambda co, n: (co.x * 2, co.z * 2), ao=.8)
    # tablas una a una, con holgura, largo y tono distintos
    rnd = random.Random(5); n = 15; paso = .654 / n
    for i in range(n):
        y = -.327 + paso * (i + .5); largo = .395 + rnd.uniform(-.008, .020); v = rnd.random()
        p.pon(bm_caja(largo, paso - .0055, .016, .0035, 1), 'M_Madera', T(rnd.uniform(-.005, .005), y, .006 + comba(y)) @ R('Z', rnd.uniform(-.9, .9)) @ R('Y', rnd.uniform(-.5, .5)), uv=lambda co, nn, v=v, i=i: (co.x * 1.2 + v, ((i * 5) % 6 + .5) / 6 + (co.y - y) * 2.2 + co.z * .5), ao=rnd.uniform(.80, 1.0))
        for x in (-.155, .155): p.pon(bm_cilindro(.0042, .0042, .003, 5), 'M_Hierro', T(x, y, .0155 + comba(y)))
    # rodadas: dos tablones a lo largo
    for x in (-.088, .088):
        bm = barrer([(x - .030, .0140), (x - .028, .0205), (x + .028, .0205), (x + .030, .0140)], recto((0, -.325, 0), (0, .325, 0), 10, lambda q: comba(q.y))); p.pon(bm, 'M_Madera', uv=lambda co, nn: (co.y * 1.3 + x, .25 + (co.x - x) * 1.3), ao=.92)
    # barandas con riostras
    py = [-.30, -.15, 0, .15, .30]
    for s in (-1, 1):
        x = s * .190
        for i, y in enumerate(py): p.pon(bm_caja(.020, .020, .135, .004, 1), 'M_MaderaOscura', T(x, y, .045 + comba(y)), uv=lambda co, nn: (co.z * 2, (co.x + co.y) * 2))
        p.pon(bm_tubo([(x, y, .115 + comba(y)) for y in (-.325, -.2, -.1, 0, .1, .2, .325)], .0135, 4), 'M_Madera', uv=lambda co, nn: (co.y * 1.5, .25 + co.x + co.z))
        p.pon(bm_tubo([(x, y, .058 + comba(y)) for y in (-.31, -.15, 0, .15, .31)], .0080, 4), 'M_MaderaOscura', uv=lambda co, nn: (co.y * 1.5, .25 + co.x + co.z))
        for a, b in zip(py, py[1:]):
            q = (a, b) if (a < -.01) else (b, a); p.pon(bm_tubo([(x, q[0], .022 + comba(q[0])), (x, q[1], .108 + comba(q[1]))], .0070, 4), 'M_MaderaOscura', uv=lambda co, nn: (co.y * 2, co.z * 2))
    # dos farolitos en diagonal
    for x, y in ((-.212, -.335), (.212, .335)): farolito(p, x, y, .099, 1.0)
    k = Pieza('Contacto'); contacto(k, recto((0, -.5, 0), (0, -.34, 0), 1)); contacto(k, recto((0, .34, 0), (0, .5, 0), 1))
    if not con_agua: P = p.objeto(35); RI, AG = (q.objeto(35) for q in (p_rio, p_agua)); hornear_ao([P], dist=.22, fuerza=1.05, minimo=.32, extra=[RI, AG]); [bpy.data.objects.remove(o) for o in (RI, AG)]; return [P]
    ob = [q.objeto(35) for q in (p, p_rio, p_agua, p_esp, p_te, p_to, k)]; P, RI, AG, ES, TE, TO, K = ob
    hornear_ao([P, RI], dist=.22, fuerza=1.05, minimo=.32, extra=[AG]); hornear_ao([AG], dist=.16, fuerza=.75, extra=[P, RI]); hornear_ao([TE, TO], dist=.15, extra=[RI, AG]); hornear_ao([ES, K])
    return ob

def deco_rio():
    r, a, e = rio('Rio', 8); te = tapa_rio('Tapa_E', 1, 31); to = tapa_rio('Tapa_O', -1, 43); ob = [q.objeto(35) for q in (r, a, e, te, to)]; RI, AG, ES, TE, TO = ob
    hornear_ao([RI], dist=.18, extra=[AG]); hornear_ao([AG], dist=.14, fuerza=.7, extra=[RI]); hornear_ao([TE, TO], dist=.15, extra=[RI, AG]); hornear_ao([ES]); return ob

def farolito(p, x, y, z, k=1):
    """farol colonial: plato, vidrio encendido ancho, varillas y sombrerete pequeno (desde arriba se tiene que ver la luz)"""
    M = T(x, y, z) @ S(k)
    p.pon(bm_cilindro(.042, .038, .010, 6), 'M_Hierro', M @ T(0, 0, .005), liso=False); p.pon(bm_cilindro(.037, .024, .058, 6), 'M_FarolLuz', M @ T(0, 0, .039), liso=False)
    for i in range(6): a = math.radians(60 * i); p.pon(bm_tubo([(.038 * math.cos(a), .038 * math.sin(a), .010), (.025 * math.cos(a), .025 * math.sin(a), .068)], .0026, 3), 'M_Hierro', M)
    p.pon(bm_torno([(.030, .066), (.030, .071), (.016, .082), (.009, .088), (.010, .094), (0, .100)], 6), 'M_Hierro', M, liso=False)

PIEZAS = {'Suelo_Fijo': suelo_fijo, 'Losa_Movil': losa, 'Via_Recta': recta, 'Via_Codo': codo, 'Via_Tope': tope, 'Via_Cruce': cruce, 'Puente_Madera': puente, 'Deco_Rio': deco_rio}

def coleccion(nombre, obs):
    c = bpy.data.collections.new(nombre); bpy.context.scene.collection.children.link(c)
    for o in obs: bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
    return c

if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if not os.path.exists(TEX + '/Espuma_C.png'):
        y, x = np.mgrid[0:128, 0:128] / 127; t = np.random.default_rng(4).random((128, 128)); guardar_png(TEX + '/Espuma_C.png', np.dstack([np.ones((128, 128, 3)), y ** 1.6 * (.75 + .25 * t)]))
    limpiar(); escribir_json()
    for i, (n, f) in enumerate(PIEZAS.items()):
        if arg and n not in arg: continue
        ob = f(); exportar(n, ob); c = coleccion(n, ob); off = Vector(((i % 4) * 1.3, -(i // 4) * 1.4, 0)); c.instance_offset = off
        for o in ob: o.name = n + '.' + o.name if o.name != n else n; o.location += off
    if not arg: guardar_blend('R13_Carretera')
