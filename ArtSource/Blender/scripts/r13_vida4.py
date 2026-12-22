# -*- coding: utf-8 -*-
"""Mundo mas colorido (1.1.0): arboles en flor, heliconias, cayenas, jardines y florecitas del suelo.
Uso: Blender -b -P r13_vida4.py -- [pieza...] [hoja]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_temporadas import *
from r13_fase2 import bm_hoja2
import r13_fase2 as F2

def copa4(p, c, r, n, sem, mats, alto=.80, hoja=.62):
    """copa ligera: corazon de color y hojas (o flores) por fuera que se aclaran arriba"""
    rnd = random.Random(sem); cx, cy, cz = c; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * .84); p.pon(bm, mats[0], T(*c) @ S(1, 1, alto), uv=3, ao=lambda q: .34 + .30 * max(0, (q.z - cz) / r), sin_filo=True)
    for i in range(n):
        z = 1 - 1.45 * (i + .5) / n; a = i * 2.399963 + cx * 9 + sem; q = math.sqrt(max(0, 1 - z * z)); v = Vector((q * math.cos(a), q * math.sin(a), z)); L = r * hoja * rnd.uniform(.88, 1.14); luz_ = max(0, min(1, .30 + .75 * z))
        pon_hoja(p, Matrix.Translation(Vector(c) + Vector((v.x, v.y, v.z * alto)) * r * .76) @ R('Z', rnd.uniform(0, 360) if z > .55 else math.degrees(a) - 90 + rnd.uniform(-65, 65)), L, L * .80, rnd.uniform(-5, 30) + 22 * max(0, z), .40, mats[1] if rnd.random() < luz_ else mats[0], ao=.58 + .42 * luz_, filas=(0, .30, .70, 1))
def tronco4(p, h, r=.032, ramas=(20, 150, 265), sem=1):
    p.pon(bm_tubo([(0, 0, -.01), (.012, 0, h * .28), (-.008, .01, h * .6), (.01, .015, h)], r, 7, escala=[1.35, 1, .85, .6]), 'M_Rama', uv=2)
    for a in ramas: d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); p.pon(bm_tubo([Vector((0, 0, h * .60)), d * .08 + Vector((0, 0, h * .86)), d * .15 + Vector((0, 0, h * 1.06))], r * .48, 5, escala=[1, .8, .5]), 'M_Rama', uv=2)
def caidas(p, r0, r1, n, sem, mats, L=.034):
    """flores caidas alrededor del tronco"""
    rnd = random.Random(sem)
    for i in range(n):
        a = i * 2.399963 + sem; q = mezcla(r0, r1, math.sqrt((i + .5) / n)); pon_hoja(p, T(q * math.cos(a), q * math.sin(a) * .92, .006) @ rz(rnd.uniform(0, 360)), L * rnd.uniform(.8, 1.2), L * .8, 6, .1, mats[i % len(mats)], ao=1, filas=(0, .5, 1))
def florido(nombre, mats, copas, sem, h=.34, caen=26):
    p = Pieza(nombre); tronco4(p, h, sem=sem)
    for i, (x, y, z, r, n) in enumerate(copas): copa4(p, (x, y, z), r, n, sem + i, mats)
    caidas(p, .10, .36, caen, sem, mats); mata(p, (.22, -.20, 0), .11, 6, sem + 3, .7); mata(p, (-.21, -.15, 0), .085, 5, sem + 5, .8); return fin(p, .18, .85, .42, 40, rayos=32)
def deco_guayacan(): return florido('Deco_Guayacan', ('M_HojaGuayacan', 'M_HojaGuayacanClara'), ((-.150, .03, .41, .138, 34), (.155, .05, .43, .134, 32), (.02, -.120, .38, .130, 32), (-.06, .13, .52, .138, 32), (.05, .0, .60, .142, 38)), 6)
def deco_ocobo(): return florido('Deco_Ocobo', ('M_HojaOcobo', 'M_HojaOcoboClara'), ((-.140, .05, .42, .140, 34), (.145, .02, .40, .130, 32), (-.01, -.115, .40, .126, 32), (.08, .12, .53, .136, 32), (-.05, .02, .60, .138, 38)), 14)
def deco_gualanday():
    """copa ancha y baja, morada"""
    return florido('Deco_Gualanday', ('M_HojaGualanday', 'M_HojaGualandayClara'), ((-.190, .02, .40, .128, 30), (.185, .05, .42, .126, 30), (.03, -.140, .41, .126, 30), (-.05, .16, .46, .128, 30), (.0, .02, .53, .140, 36)), 23, .33)
def deco_trupillo():
    """arbol del desierto: sombrilla ancha con motas amarillas"""
    p = Pieza('Deco_Trupillo'); p.pon(bm_tubo([(0, 0, -.01), (.03, .0, .10), (-.02, .01, .20), (.03, .015, .32)], .030, 7, escala=[1.4, 1, .85, .6]), 'M_Rama', uv=2)
    for a in (10, 130, 235, 310): d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); p.pon(bm_tubo([Vector((0, 0, .17)), d * .10 + Vector((0, 0, .28)), d * .21 + Vector((0, 0, .38))], .014, 5, escala=[1, .8, .5]), 'M_Rama', uv=2)
    m = ('M_HojaTrupillo', 'M_HojaTrupilloClara')
    for i, (x, y, z, r, n) in enumerate(((-.215, .0, .40, .125, 30), (.215, .04, .42, .125, 30), (.02, -.16, .40, .120, 28), (-.02, .17, .42, .125, 28), (.0, .0, .47, .150, 34))): copa4(p, (x, y, z), r, n, 31 + i, m, .46, .50)
    rnd = random.Random(8)
    for i in range(26): a = i * 2.399963; q = .32 * math.sqrt((i + .5) / 26); bolita(p, (q * math.cos(a), q * math.sin(a), .535 - q * .30 + rnd.uniform(-.01, .012)), .017, 'M_PetaloAmarillo')
    caidas(p, .08, .30, 14, 5, ('M_PetaloAmarillo',), .026); piedritas(p, ((.20, -.20, .046), (.27, -.13, .028))); return fin(p, .18, .85, .42, 40, rayos=32)
def deco_almendro():
    """almendro de playa: pisos de hojas grandes, verdes, naranjas y rojas"""
    p = Pieza('Deco_Almendro'); tronco4(p, .46, .028, (), 3); rnd = random.Random(5)
    for k, (z, R_, n) in enumerate(((.26, .27, 22), (.40, .22, 18), (.53, .15, 14))):
        for i in range(n):
            t = (i + .5) / n; a = i * 2.399963 + k; q = R_ * (.35 + .65 * math.sqrt(t)); c = Vector((q * math.cos(a) * .55, q * math.sin(a) * .55, z + .02 * (1 - t))); L = R_ * rnd.uniform(.48, .62); m = rnd.choice(('M_HojaPlatano', 'M_HojaPlatanoClara', 'M_HojaPlatano', 'M_HojaPlatanoClara', 'M_HojaAlmendroClara', 'M_HojaAlmendro')); pon_hoja(p, Matrix.Translation(c) @ rz(math.degrees(a) - 90 + rnd.uniform(-20, 20)), L, L * .56, rnd.uniform(0, 18), .30, m, ao=.62 + .38 * t, filas=(0, .30, .70, 1))
        for a in (30, 150, 270): d = Vector((math.cos(math.radians(a + k * 40)), math.sin(math.radians(a + k * 40)), 0)); p.pon(bm_tubo([Vector((0, 0, z - .03)), d * R_ * .5 + Vector((0, 0, z - .005))], .009, 4, escala=[1, .5]), 'M_Rama', uv=2)
    caidas(p, .10, .32, 12, 4, ('M_HojaAlmendro', 'M_HojaAlmendroClara'), .050); caracol(p, .22, -.19, 0, .022, 40); return fin(p, .16, .85, .42, 40, rayos=32)
def heliconia(p, x, y, alto, sem, hojas=7, tallos=3):
    rnd = random.Random(sem); B = Vector((x, y, 0)); gi = rnd.uniform(0, 360)
    for i in range(hojas):
        L = alto * rnd.uniform(.72, .96) * (1 - .25 * (i % 2)); a = gi + i * 360 / hojas + rnd.uniform(-14, 14); p.pon(bm_hoja2(L, L * .30, 64 + rnd.uniform(-16, 10), .56, 5, .016, .22, rnd.uniform(0, 6), .72), 'M_HojaPlatanoClara' if i % 3 == 0 else 'M_HojaPlatano', Matrix.Translation(B) @ rz(a) @ T(0, .012, 0) @ R('Y', rnd.uniform(-10, 10)), uv=None, ao=rnd.uniform(.80, 1))
    for k in range(tallos):                                                     # bracteas rojas con punta amarilla, alternas
        a = math.radians(-90 + (k - (tallos - 1) / 2) * 62 + rnd.uniform(-14, 14)); d = Vector((math.cos(a), math.sin(a), 0)); h = alto * rnd.uniform(.74, .92); P = suave([B + d * .02, B + d * .06 + Vector((0, 0, h * .55)), B + d * .13 + Vector((0, 0, h * .86)), B + d * .24 + Vector((0, 0, h))], 4); p.pon(bm_tubo(P, .0085, 5), 'M_PetaloRojo', uv=2); n = 6; s = Vector((-d.y, d.x, 0))
        for i in range(n):
            t = i / (n - 1); c = P[min(len(P) - 1, round(len(P) * (.52 + .46 * t)))]; e = 1 if i % 2 else -1; L = alto * mezcla(.21, .10, t); q = (s * e * .95 + d * .55 + Vector((0, 0, .55))).normalized(); M = Matrix.Translation(c) @ q.to_track_quat('Y', 'Z').to_matrix().to_4x4()
            pon_hoja(p, M, L, L * .50, 4, -.10, 'M_PetaloRojo' if (k + sem) % 2 == 0 else 'M_PetaloNaranja', ao=1, filas=(0, .32, .72, 1)); pon_hoja(p, M @ T(0, L * .52, .006), L * .60, L * .26, 6, -.12, 'M_PetaloAmarillo', ao=1, filas=(0, .5, 1))
def deco_heliconia():
    p = Pieza('Deco_Heliconia'); heliconia(p, -.09, .07, .50, 4, 8, 4); heliconia(p, .18, -.06, .36, 9, 7, 3); mata(p, (-.24, -.18, 0), .13, 7, 5, .7); p.pon(bm_roca(.060, 12, .75), 'M_Piedra', T(.06, -.24, .012), uv=1.6); return fin(p, .16, .8, .45, 45, rayos=32)
def estrella(p, M, r, mat, petalos=5, centro='M_PetaloAmarillo', copa=.22, ancho=.62):
    """flor abierta: petalos redondeados y boton"""
    bm = bmesh.new(); o_ = bm.verts.new((0, 0, 0)); g = math.pi / petalos
    for i in range(petalos):
        a = 2 * g * i; q = [bm.verts.new((r * k * math.cos(a + d), r * k * math.sin(a + d), r * h)) for k, d, h in ((.66, -g * ancho, copa * .7), (1, -g * ancho * .42, copa), (1, g * ancho * .42, copa), (.66, g * ancho, copa * .7))]; bm.faces.new((o_, *q))
    p.pon(bm, mat, M, uv=1, sin_filo=True); p.pon(bm_torno([(r * .30, 0), (r * .24, r * .16), (0, r * .22)], 6), centro, M, sin_filo=True)
def girada(c, rnd, k=26): return Matrix.Translation(c) @ rz(rnd.uniform(0, 360)) @ R('X', rnd.uniform(-k, k)) @ R('Y', rnd.uniform(-k, k))
def cayena(p, c, d, r, mat, sem):
    M = Matrix.Translation(c) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ rz(sem * 47); estrella(p, M, r, mat, 5, mat, .42, .92); p.pon(bm_tubo([(0, 0, 0), (0, r * .10, r * .55), (0, r * .28, r * .95)], r * .055, 4), 'M_PetaloAmarillo', M); bolita(p, M @ Vector((0, r * .28, r * .98)), r * .12, 'M_PetaloAmarillo', 0)
def deco_cayena():
    """matas de cayena: verde brillante con flores grandes rojas, rosadas y amarillas"""
    p = Pieza('Deco_Cayena')
    for x, y, r, h, s, cs in ((-.11, .08, .215, .30, 3, ('M_PetaloRojo', 'M_PetaloRojo', 'M_PetaloRosa')), (.20, -.10, .155, .22, 9, ('M_PetaloNaranja', 'M_PetaloAmarillo', 'M_PetaloNaranja'))):
        copa4(p, (x, y, h * .52), r, 44, s, ('M_HojaPlatano', 'M_HojaPlatanoClara'), .72, .50)
        for i in range(9 if r > .2 else 6): z = 1 - .82 * (i + .4) / 9; a = i * 2.399963 + s; q = math.sqrt(1 - z * z); v = Vector((q * math.cos(a), q * math.sin(a), z)); cayena(p, Vector((x, y, h * .52)) + Vector((v.x, v.y, v.z * .72)) * r * 1.10, v + Vector((0, 0, .35)), .060 if r > .2 else .052, cs[i % 3], i + s)
    mata(p, (-.24, -.20, 0), .11, 6, 7, .6); caidas(p, .24, .36, 8, 3, ('M_PetaloRojo', 'M_PetaloNaranja'), .030); return fin(p, .14, .8, .45, 42, rayos=32)
def deco_jardin():
    """jardin silvestre: margaritas, agapantos azules y lilas y flores naranjas entre pasto alto"""
    p = Pieza('Deco_Jardin'); rnd = random.Random(12)
    for i in range(9): a = i * 2.399963; q = .27 * math.sqrt((i + .5) / 9); pasto_seco(p, q * math.cos(a), q * math.sin(a), 0, .11, 7, 40 + i, 'M_Brizna' if i % 2 else 'M_HojaPlatanoClara')
    def tallo(x, y, h): P = [(x, y, 0), (x + rnd.uniform(-.02, .02), y + rnd.uniform(-.02, .01), h)]; p.pon(bm_tubo(P, .0045, 4), 'M_HojaPlatano', uv=2); return Vector(P[1])
    for i in range(16): a = i * 2.399963 + 1; q = .34 * math.sqrt((i + .5) / 16); c = tallo(q * math.cos(a), q * math.sin(a), rnd.uniform(.07, .15)); estrella(p, girada(c, rnd, 22), rnd.uniform(.052, .064), ('M_PetaloBlanco', 'M_PetaloNaranja', 'M_PetaloBlanco', 'M_PetaloRosa')[i % 4], 7, 'M_PetaloAmarillo' if i % 4 != 1 else 'M_PetaloRojo', .20, .70)
    for i, (x, y, h) in enumerate(((-.13, .13, .27), (.12, .10, .31), (.01, .22, .24), (.23, -.05, .22), (-.23, -.02, .21))):
        c = tallo(x, y, h); m = ('M_PetaloLila', 'M_PetaloAzul')[i % 2]
        for j in range(16): z = 1 - 1.5 * (j + .5) / 16; b = j * 2.399963; q = math.sqrt(max(0, 1 - z * z)); v = Vector((q * math.cos(b), q * math.sin(b), z)); L = .064; pon_hoja(p, Matrix.Translation(c + v * .016) @ v.to_track_quat('Y', 'Z').to_matrix().to_4x4(), L, L * .52, 0, .06, m, ao=.72 + .28 * max(0, z), filas=(0, .6, 1))
    for i, (x, y) in enumerate(((-.16, -.12), (.14, .02), (0, .14), (.10, -.20), (-.22, .10))): mata(p, (x, y, 0), .13, 6, 50 + i, .9)
    return fin(p, .12, .7, .50, 50, rayos=28)
def deco_lupino():
    """paramo en flor: espigas moradas y azules, macollas doradas y pompones naranja"""
    p = Pieza('Deco_Lupino'); rnd = random.Random(7)
    for i, (x, y, h) in enumerate(((-.12, .10, .30), (.05, .15, .36), (.20, .06, .27), (-.02, -.04, .29), (.13, -.12, .23), (-.20, -.05, .22), (-.07, -.18, .19), (.26, -.10, .18))):
        p.pon(bm_tubo([(x, y, 0), (x, y, h)], .0050, 4), 'M_HojaPlatano', uv=2); m = ('M_PetaloLila', 'M_PetaloAzul', 'M_PetaloLila', 'M_PetaloRosa')[i % 4]; n = 24
        for j in range(n): t = j / (n - 1); b = j * 2.399963; z = mezcla(h * .42, h * 1.06, t); r = .050 * (1 - .70 * t); d = Vector((math.cos(b), math.sin(b), .55)).normalized(); L = r * 1.25; pon_hoja(p, Matrix.Translation((x, y, z)) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4(), L, L * .74, 0, .08, m if t < .86 else 'M_PetaloBlanco', ao=.70 + .30 * t, filas=(0, .55, 1))
        for j in range(5): a = PI2 * j / 5 + i; pon_hoja(p, T(x, y, h * .10) @ rz(math.degrees(a)), .105, .040, 34, .35, 'M_HojaAgave', ao=.85, filas=(0, .5, 1))
    for i, (x, y, r) in enumerate(((-.24, .14, .12), (.10, .02, .11), (.24, .20, .11), (.02, -.24, .11))): pasto_seco(p, x, y, 0, r, 9, 60 + i, 'M_PajaSeca' if i % 2 else 'M_Brizna')
    for i in range(7): a = i * 2.4 + .6; q = .30 * math.sqrt((i + .5) / 7); c = Vector((q * math.cos(a), q * math.sin(a), rnd.uniform(.05, .09))); p.pon(bm_tubo([(c.x, c.y, 0), c], .004, 4), 'M_HojaPlatano'); estrella(p, girada(c, rnd, 20), .048, 'M_PetaloNaranja' if i % 2 else 'M_PetaloAmarillo', 7, 'M_PetaloAmarillo', .2, .7)
    return fin(p, .12, .7, .50, 50, rayos=28)
def deco_agave():
    """agave azul con su espiga amarilla y biznagas en flor"""
    p = Pieza('Deco_Agave'); rnd = random.Random(3)
    def roseta(x, y, r, n, s):
        for i in range(n): t = i / (n - 1); a = i * 137.5 + s; L = r * mezcla(1.05, .55, t); pon_hoja(p, T(x, y, .005) @ rz(a), L, L * .26, mezcla(14, 74, t), -.10, 'M_HojaAgaveClara' if t > .5 or i % 4 == 0 else 'M_HojaAgave', ao=mezcla(.70, 1, t), filas=(0, .22, .62, 1))
    roseta(-.09, .06, .25, 22, 5); roseta(.21, -.13, .15, 16, 40); P = [(-.09, .06, 0), (-.085, .06, .34), (-.06, .055, .62)]; p.pon(bm_tubo(suave(P, 3), .011, 6, escala=[1.2, 1.1, 1, .9, .8, .7, .6][:7]), 'M_HojaTrupillo', uv=2)
    for i in range(7):
        t = i / 6; z = mezcla(.34, .63, t); a = i * 137.5; L = mezcla(.11, .035, t); d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); c = Vector((-.085 + .03 * t, .058, z)); e = c + d * L + Vector((0, 0, .02)); p.pon(bm_tubo([c, e], .005, 4), 'M_HojaTrupillo')
        for j in range(5): v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), abs(rnd.gauss(0, 1)))).normalized() * .018; bolita(p, e + v, .0165, 'M_PetaloAmarillo' if j % 2 else 'M_PetaloNaranja', 0)
    for x, y, r, h, s in ((-.21, -.17, .075, .085, 3), (.05, -.23, .055, .065, 8)): cardon(p, [(x, y, -.01 + h * i / 5) for i in range(6)], r, 11, .17, sem=s, esp=3, forma=lambda t: math.sin(math.pi * min(1, .16 + .70 * t)) ** .7); [flor_cactus(p, Vector((x, y, h + r * .36)) + Vector((math.cos(a), math.sin(a), 0)) * r * .30, (math.cos(a) * .6, math.sin(a) * .6, 1), r * .46, s + int(a * 9), 'M_PetaloRosa') for a in (0, 2.1, 4.2)]
    piedritas(p, ((.10, .20, .050), (.18, .16, .030))); return fin(p, .14, .8, .45, 45, rayos=28)
def deco_hongos():
    """para la curva: hongos que alumbran bajito y helechos oscuros"""
    p = Pieza('Deco_Hongos'); rnd = random.Random(5)
    for i, (x, y, r, h) in enumerate(((-.08, .08, .080, .17), (.06, .02, .058, .12), (-.17, -.02, .046, .09), (.17, .12, .050, .11), (.0, -.14, .040, .07), (.14, -.12, .032, .055), (-.12, -.18, .028, .05))):
        q = Vector((rnd.uniform(-.02, .02), rnd.uniform(-.02, .02), 0)); p.pon(bm_tubo([(x, y, 0), Vector((x, y, h * .5)) + q * .6, Vector((x, y, h)) + q], r * .20, 6, escala=[1.3, 1, .8]), 'M_HongoPie', uv=2); p.pon(bm_torno([(r * .20, -.004), (r * .92, -r * .10), (r, r * .06), (r * .84, r * .36), (r * .48, r * .58), (0, r * .66)], 11), 'M_HongoLuz', Matrix.Translation(Vector((x, y, h)) + q) @ R('X', rnd.uniform(-14, 14)) @ R('Y', rnd.uniform(-14, 14)), sin_filo=True)
    for i, (x, y) in enumerate(((-.24, .12), (.24, -.02), (.02, .22), (-.05, -.05))): mata(p, (x, y, 0), .12, 6, 30 + i, .3)
    p.pon(bm_roca(.055, 71, .7), 'M_Piedra', T(.24, -.18, .01), uv=1.6); return fin(p, .14, .8, .42, 45, rayos=28)
def florecitas(nombre, mats, sem, n=12, hoja='M_HojaPlatanoClara', centro='M_PetaloAmarillo', r=.034):
    """florecitas al ras del suelo: se riegan por el campo"""
    p = Pieza(nombre); rnd = random.Random(sem)
    a1 = sem * 1.7; grupos = ((0, 0, n // 2, .092), (.23 * math.cos(a1), .23 * math.sin(a1), n // 4, .055), (.21 * math.cos(a1 + 2.3), .21 * math.sin(a1 + 2.3), n - n // 2 - n // 4, .055)); L = [(gx, gy, j, q, i) for i, (gx, gy, c, q) in enumerate(grupos) for j in range(c)]      # un corro y dos punados
    for i, (gx, gy, j, q, g) in enumerate(L):
        a = j * 2.399963 + g; d = q * math.sqrt(j + .35); d = min(d, q * 2.1); x, y = gx + d * math.cos(a) * .62, gy + d * math.sin(a) * .62; k = r * rnd.uniform(.80, 1.22); m = mats[g % len(mats)]
        estrella(p, girada(Vector((x, y, .020)), rnd, 12), k, m, 5 if i % 2 else 6, centro if m != centro else 'M_PetaloNaranja', .20, .72)
        for s in (0, 130): pon_hoja(p, T(x, y, .004) @ rz(rnd.uniform(0, 360) + s), k * 1.7, k * .8, 12, .3, hoja, ao=.9, filas=(0, .5, 1))
    return fin(p, .05, .3, .8, 50, rayos=12)
def flores_a(): return florecitas('Flores_Suelo_A', ('M_PetaloBlanco', 'M_PetaloAmarillo', 'M_PetaloBlanco'), 3)
def flores_b(): return florecitas('Flores_Suelo_B', ('M_PetaloRosa', 'M_PetaloLila', 'M_PetaloBlanco'), 8)
def flores_c(): return florecitas('Flores_Suelo_C', ('M_PetaloNaranja', 'M_PetaloAmarillo', 'M_PetaloRojo'), 13)
def flores_t(): return florecitas('Flores_Suelo_T', ('M_PetaloLuz', 'M_HongoPie', 'M_PetaloLuz'), 5, 8, 'M_HojaLuna', 'M_HongoPie', .024)
def flores_f(): return florecitas('Flores_Suelo_F', ('M_PetaloLuz', 'M_PetaloNeon', 'M_PetaloLuz'), 9, 10, 'M_HojaFuturo', 'M_HongoPie', .030)
def flores_p():
    """batatilla de playa: guias rastreras de hojas redondas con flores moradas, y una estrella de mar"""
    p = Pieza('Flores_Suelo_P'); rnd = random.Random(4); n = 0
    for a0, L in ((20, .30), (150, .27), (262, .24)):
        for i in range(5):
            t = (i + .7) / 5; a = math.radians(a0 + 34 * math.sin(t * 4 + a0)); x, y = L * t * math.cos(a), L * t * math.sin(a); g = rnd.uniform(.058, .076) * (1.1 - .35 * t); n += 1
            for s in (-1, 1): pon_hoja(p, T(x, y, .006 + .002 * i) @ rz(a0 + s * rnd.uniform(42, 78)), g, g * .92, 14, .25, 'M_HojaPlatano' if i % 2 else 'M_HojaPlatanoClara', ao=.92, filas=(0, .35, .75, 1))
            if n % 2: estrella(p, girada(Vector((x + .012, y + .016, .034)), rnd, 14), rnd.uniform(.036, .046), 'M_PetaloLila' if n % 3 else 'M_PetaloBlanco', 5, 'M_PetaloBlanco' if n % 3 else 'M_PetaloAmarillo', .20, .86)
    estrella_mar(p, .20, -.17, .006, .052, 20); return fin(p, .05, .3, .8, 50, rayos=12)
def flores_d():
    """desierto despues de la lluvia: macollas verdes con flor amarilla y fucsia"""
    p = Pieza('Flores_Suelo_D'); rnd = random.Random(9)
    for i, (x, y, k) in enumerate(((0, 0, 1.0), (.22, .10, .75), (-.18, .15, .70), (.05, -.22, .62))):
        for j in range(7 if i == 0 else 5): pon_hoja(p, T(x, y, .004) @ rz(j * 137.5 + i * 40), .105 * k * rnd.uniform(.8, 1.2), .030 * k, 48, .5, 'M_HojaAgaveClara' if j % 2 else 'M_HojaAgave', ao=.92, filas=(0, .5, 1))
        for j in range(3 if i == 0 else 2): a = j * 2.4 + i; estrella(p, girada(Vector((x + .042 * k * math.cos(a), y + .042 * k * math.sin(a), .072 * k)), rnd, 24), .036 * k ** .5, 'M_PetaloRosa' if i % 2 else 'M_PetaloAmarillo', 6, 'M_PetaloBlanco' if i % 2 else 'M_PetaloNaranja', .22, .78)
    return fin(p, .05, .3, .8, 50, rayos=12)
PIEZAS = {'Flores_Suelo_P': flores_p, 'Flores_Suelo_D': flores_d, 'Deco_Guayacan': deco_guayacan, 'Deco_Ocobo': deco_ocobo, 'Deco_Gualanday': deco_gualanday, 'Deco_Trupillo': deco_trupillo, 'Deco_Almendro': deco_almendro, 'Deco_Heliconia': deco_heliconia, 'Deco_Cayena': deco_cayena, 'Deco_Jardin': deco_jardin, 'Deco_Lupino': deco_lupino, 'Deco_Agave': deco_agave, 'Deco_Hongos': deco_hongos,
          'Flores_Suelo_A': flores_a, 'Flores_Suelo_B': flores_b, 'Flores_Suelo_C': flores_c, 'Flores_Suelo_T': flores_t, 'Flores_Suelo_F': flores_f}
if __name__ == '__main__': hacer(PIEZAS)
