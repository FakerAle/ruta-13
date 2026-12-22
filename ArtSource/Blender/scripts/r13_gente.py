# -*- coding: utf-8 -*-
"""Pasajeros de la ruta: ocho vecinos de alto .34 que miran al sur. Objetos Cuerpo y Brazo (pivote en el hombro). Un solo material con atlas.
Uso: Blender -b -P r13_gente.py -- [Gente_Nombre...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_fase2 import rz, ruidof, mezcla
from r13_tablero2 import hacer, ss
from r13_atlas_gente import CAS, CARA, FONDO
MAT = 'M_Gente'
def celda(n, a=.5, b=.5): i = CAS.index(n); a = min(.97, max(.03, a)); b = min(.97, max(.03, b)); return ((i % 8 + a) / 8, 1 - (i // 8 + 1 - b) / 8)
def liso(n): u = celda(n, *FONDO.get(n, (.5, .5))); return lambda co, no: u
def alrededor(n, z0, z1, giros=1.0, cx=0, cy=0):
    """estampado enrollado al cuerpo: la costura queda atras"""
    def f(co, no):
        a = math.atan2(co.x - cx, -(co.y - cy)); g = math.atan2(no.x, -no.y)
        if a - g > math.pi: a -= 2 * math.pi
        elif g - a > math.pi: a += 2 * math.pi
        return celda(n, .5 + a / (2 * math.pi) * giros, (co.z - z0) / (z1 - z0))
    return f
def frente(n, x0, x1, z0, z1): return lambda co, no: celda(n, (co.x - x0) / (x1 - x0), (co.z - z0) / (z1 - z0))
def cenital(n, r, cx=0, cy=0): return lambda co, no: celda(n, .5 + (co.x - cx) / (2 * r), .5 + (co.y - cy) / (2 * r))

def esfera(n=12, m=8, arriba=1.0):
    """bola de torno de radio 1 (menos caras que una icosfera y con polo arriba)"""
    return bm_torno([(math.sin(math.pi * i / m) if 0 < i < m else 0, -math.cos(math.pi * i / m)) for i in range(m + 1)], n)

class Persona:
    def __init__(s, cara, alto=1.0, z_cab=.250, radio=.067, hombro=(-.050, -.002, .176)):
        s.k = alto; s.c = Pieza('Cuerpo'); s.b = Pieza('Brazo', tuple(v * alto for v in hombro)); s.h = Vector(hombro); s.M = S(alto); s.cara = [q for _, q in CARA].index(cara); s.piel = CARA[s.cara][0]; s.zc = z_cab; s.R = radio
    def pon(s, bm, uv, M=None, brazo=False, **k): (s.b if brazo else s.c).pon(bm, MAT, s.M @ (M or Matrix()), uv=s._uv(uv), **k)
    def _uv(s, uv):
        if isinstance(uv, str): uv = liso(uv)
        k = s.k; return lambda co, no: uv(Vector((co.x / k, co.y / k, co.z / k)), no)
    INCL = -26
    def cabeza(s, x=0, y=0, orejas=True):
        """la cara mira un poco hacia arriba: desde la camara del juego se ve de frente"""
        k, r0 = s.cara, s.R; piel = celda(s.piel); s.H = T(x, y, s.zc) @ R('X', s.INCL); I = s.H.inverted(); N = s.H.to_3x3().inverted()
        def uv(co, no):
            if (N @ no).y > -.05: return piel
            q = I @ co; a = .5 + q.x / (2.12 * r0); b = .5 + q.z / (2.12 * r0); return ((k % 4 + a) / 4, .5 - (k // 4) * .25 - .25 * (1 - b))
        s.pon(esfera(12, 8), uv, s.H @ S(r0, r0 * .92, r0 * .98), sin_filo=True); s.cx, s.cy = x, y
        for q in (-1, 1) if orejas else (): s.pon(bm_cilindro(.012, .012, .010, 5), s.piel, s.H @ T(q * r0 * .98, .004, -.006) @ R('Y', 90))
    def pelo(s, tono, frente=.50, largo=-.30, gordo=1.075, lados=-.10):
        """casco de pelo: se abre por delante (cara) y termina en la nuca a la altura 'largo' (en radios)"""
        bm = esfera(12, 9); q = [f for f in bm.faces if (lambda c: (c.y < -.20 and c.z < frente - .25 * abs(c.x)) or c.z < (largo if c.y > .10 else lados + (largo - lados) * max(0, (c.y + .22) / .32)))(f.calc_center_median())]; bmesh.ops.delete(bm, geom=q, context='FACES')
        s.pon(bm, tono, s.H @ S(s.R * gordo, s.R * .92 * gordo, s.R * .98 * gordo), sin_filo=True)
    def en_cab(s, x, y, z):
        """punto de la cabeza ya inclinada -> cuerpo"""
        return tuple(s.H @ Vector((x, y, z)))
    def bola(s, uv, x, y, z, r, e=(1, 1, 1), n=6, m=4, brazo=False): s.pon(esfera(n, m), uv, T(x, y, z) @ S(r * e[0], r * e[1], r * e[2]), brazo=brazo, sin_filo=True)
    def piernas(s, tela, zapato, ab=.028, z1=.100, r=.022, media=None):
        for q in (-1, 1):
            s.pon(bm_torno([(r * .85, .016), (r, z1)], 6), tela if not media else media, T(q * ab, 0, 0)); s.bola(zapato, q * ab, -.010, .013, .021, (.95, 1.45, .66), 6, 3)
    def torso(s, tela, z0=.086, z1=.196, a=.048, h=.046, giros=1.0):
        s.pon(bm_torno([(a * .92, z0), (a * 1.04, z0 + .020), (a, z0 + (z1 - z0) * .55), (h * .94, z1 - .020), (h * .40, z1 + .002)], 10), alrededor(tela, z0, z1, giros) if tela in PAT else tela, S(1, .82, 1), sin_filo=True)
    def falda(s, tela, z0, z1, r0, r1, giros=1.0, n=12, pliegues=0):
        bm = bm_torno([(r0 * .90, z0 + .004), (r0, z0), (mezcla(r0, r1, .42) * 1.04, mezcla(z0, z1, .45)), (r1, z1)], n)
        if pliegues:
            for v in bm.verts:
                i = round(math.atan2(v.co.y, v.co.x) / (2 * math.pi / n)); t = 1 - (v.co.z - z0) / (z1 - z0); e = 1 + pliegues * t * (1 if i % 2 else -1); v.co.x *= e; v.co.y *= e
        s.pon(bm, alrededor(tela, z0, z1, giros) if tela in PAT else tela, S(1, .86, 1), sin_filo=not pliegues)
    def brazo_izq(s, manga, hasta, codo=None, r=.0165, mano=True):
        a = Vector((-s.h.x, s.h.y, s.h.z)); b = Vector(hasta); c = Vector(codo) if codo else a.lerp(b, .5) + Vector((.010, .006, 0)); a2 = a + Vector((-.012, 0, .004))
        if (c - a2).angle(b - c) > .9: s.pon(bm_tubo([a2, c], r, 5, escala=[1.05, 1]), manga); s.pon(bm_tubo([c + (c - b).normalized() * r * .5, b], r, 5, escala=[.95, .85]), manga)      # codo muy doblado: dos tramos, sin pico
        else: s.pon(bm_tubo([a2, c, b], r, 5, escala=[1.05, 1.05, .85]), manga)
        if mano: s.bola(s.piel, *b, .0165, n=6, m=4)
    def brazo_der(s, manga, r=.0165, largo=.076, corto=None, sale=.024):
        """colgado al lado del cuerpo; la manga corta deja ver la piel"""
        a = s.h; b = a + Vector((-sale, -.012, -largo)); c = a + Vector((-sale * .85, .002, -largo * .48)); P = [a + Vector((.012, 0, .006)), a.lerp(c, .5) + Vector((-.004, 0, .003)), c, b]
        if corto: s.pon(bm_tubo([P[0], P[1], c], r * 1.12, 5, escala=[1, 1.1, 1.08]), manga, brazo=True); s.pon(bm_tubo([c + Vector((0, 0, .008)), b], r * .80, 5), s.piel, brazo=True)
        else: s.pon(bm_tubo(P, r, 5, escala=[1.0, 1.12, 1.0, .82]), manga, brazo=True)
        s.bola(s.piel, *b, .0170, n=6, m=4, brazo=True)
    def sombrero(s, tela, r, z, copa=.040, alto=.040, banda='tinta'):
        """ala ancha, puesto hacia atras para que se vea la cara"""
        M = s.H @ T(0, .022, z) @ R('X', -14); n = 11; I = M.inverted(); u = lambda t: (lambda co, no: (lambda l: celda(tela, .5 + l.x / (2 * t), .5 + l.y / (2 * t)))(I @ co)) if tela in PAT else liso(tela)
        s.pon(bm_torno([(r * .60, -.006), (r, .002), (r * 1.005, .007), (copa * 1.02, .003)], n), u(r * 1.05), M, sin_filo=True)
        s.pon(bm_torno([(copa * 1.06, .002), (copa * 1.04, .015)], n), banda, M); s.pon(bm_torno([(copa * 1.03, .014), (copa * .92, alto * .86), (copa * .62, alto), (0, alto * .88)], n), u(copa * 1.6), M, sin_filo=True)
    def fin(s):
        ob = [s.c.objeto(50), s.b.objeto(50)]; hornear_ao([ob[0]], dist=.06, fuerza=.75, minimo=.52, suelo=0); hornear_ao([ob[1]], dist=.04, fuerza=.4, minimo=.75); return ob
PAT = {'paja', 'vueltiao', 'ruana', 'flores', 'delantal', 'rayas', 'escocesa', 'morral', 'chal', 'canasto', 'tiple', 'pan', 'cometa'}

def corazon(s, M, r=.0150):
    """corazon plano que mira al sur"""
    c = [(0, -.95), (.62, -.25), (.92, .30), (.70, .72), (.32, .74), (0, .42), (-.32, .74), (-.70, .72), (-.92, .30), (-.62, -.25)]; bm = bmesh.new(); o = bm.verts.new((0, -.003, 0)); v = [bm.verts.new((a * r, 0, b * r)) for a, b in c]
    for i in range(10): bm.faces.new((o, v[i], v[(i + 1) % 10]))
    s.pon(bm, 'rojo', M)

def campesino():
    s = Persona('campesino'); s.piernas('jean', 'cuero'); s.torso('blanco'); s.cabeza(); s.pelo('negro', .30, -.35)
    # ruana: cuadro de lana que cae en pico adelante y atras
    bm = bm_torno([(.072, .104), (.078, .100), (.070, .140), (.056, .176), (.026, .204)], 14)
    for v in bm.verts:
        a = math.atan2(v.co.y, v.co.x); t = ss(.206, .100, v.co.z); e = 1 + t * (.20 * abs(math.cos(a)) ** 2 - .06); v.co.x *= e; v.co.y *= e * .86; v.co.z -= t * .026 * abs(math.sin(a)) ** 3 - t * .012
    s.pon(bm, frente('ruana', -.095, .095, .070, .206), sin_filo=True); s.brazo_der('ruana', largo=.086, sale=.036); s.brazo_izq('ruana', (.086, -.016, .098)); s.sombrero('paja', .092, .038, .044, .042); return s.fin()

def senora():
    s = Persona('senora'); s.falda('flores', .018, .140, .076, .040, 1.6); s.torso('flores', .120, .196, .042, .044, 1.2); s.cabeza(); s.pelo('negro', .40, -.40); s.bola('negro', *s.en_cab(0, .030, .074), .032, n=8, m=5); s.bola('rojo', *s.en_cab(.052, -.020, .044), .0165, n=6, m=4); s.bola('amarillo', *s.en_cab(.034, -.034, .056), .0105, n=5, m=3)
    bm = bm_torno([(.0785, .030), (.062, .088), (.041, .165)], 14); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > -.030], context='FACES'); s.pon(bm, frente('delantal', -.062, .062, .030, .170), S(1.03, .92, 1), sin_filo=True)
    s.brazo_der('flores', corto=True); s.brazo_izq('flores', (.082, -.030, .118), (.084, .006, .140)); x, y, z = .094, -.044, .062                     # canasto con fruta
    s.pon(bm_torno([(0, 0), (.026, .002), (.038, .034), (.032, .030)], 9), alrededor('canasto', z, z + .036, 1.6, x, y), T(x, y, z)); s.pon(bm_tubo([(x - .036, y, z + .032), (x - .024, y, z + .064), (x + .024, y, z + .064), (x + .036, y, z + .032)], .0042, 3), 'cuero')
    for a, b, c, t in ((-.014, -.010, .012, 'rojo'), (.014, -.008, .012, 'amarillo'), (.0, .014, .012, 'verde'), (.004, -.002, .018, 'rojo')): s.bola(t, x + a, y + b, z + .030 + c * .4, .0130, n=5, m=3)
    return s.fin()

def nino():
    s = Persona('nino', .84); s.piernas('azul', 'rojo', r=.023); s.pon(bm_torno([(.048, .070), (.050, .100)], 10), 'azul', S(1, .84, 1)); s.torso('amarillo'); s.cabeza(); s.pelo('castano', .46, -.45)
    for x, z, t in ((-.022, .068, -24), (.004, .074, 6), (.028, .064, 30)): s.pon(bm_cilindro(.018, .002, .036, 5), 'castano', s.H @ T(x, -.016, z) @ R('Y', t) @ R('X', 24))
    s.pon(bm_tubo([(-.050, -.030, .132), (0, -.040, .136), (.050, -.030, .132)], .006, 4), 'rojo'); s.brazo_der('amarillo', corto=True); s.brazo_izq('amarillo', (.072, -.016, .120), (.074, .004, .146))
    # cometa al hombro: rombo de cuatro colores con cola de moños
    M = T(.112, .012, .235) @ rz(-8) @ R('Y', 16) @ R('X', -8); a, b1, b0 = .070, .078, .104; bm = bmesh.new(); c = bm.verts.new((0, -.010, 0)); P = [bm.verts.new(v) for v in ((0, 0, b1), (a, 0, .004), (0, 0, -b0), (-a, 0, .004))]; Q = bm.verts.new((0, .008, 0)); F = [(P[i], c, P[(i + 1) % 4]) for i in range(4)]
    col = ('amarillo', 'verde', 'azul', 'rojo')
    for i in range(4):
        bm = bmesh.new(); pp = ((0, 0, b1), (a, 0, .004), (0, 0, -b0), (-a, 0, .004)); u, v, w = (bm.verts.new(pp[i]), bm.verts.new((0, -.012, .004)), bm.verts.new(pp[(i + 1) % 4])); bm.faces.new((u, v, w)); u2, v2, w2 = (bm.verts.new(Vector(pp[i]) + Vector((0, .004, 0))), bm.verts.new((0, -.004, .004)), bm.verts.new(Vector(pp[(i + 1) % 4]) + Vector((0, .004, 0)))); bm.faces.new((w2, v2, u2)); s.pon(bm, col[i], M, liso=False)
    s.pon(bm_tubo([(0, -.002, b1), (0, -.013, .004), (0, -.002, -b0)], .0034, 3), 'blanco', M); s.pon(bm_tubo([(-a, -.002, .004), (0, -.013, .004), (a, -.002, .004)], .0034, 3), 'blanco', M)
    co = [(0, 0, -b0), (.014, .002, -b0 - .030), (-.004, .0, -b0 - .058), (.010, .0, -b0 - .084)]; s.pon(bm_tubo(co, .0026, 3), 'blanco', M)
    for (x, y, z), t in zip(co[1:], ('rojo', 'amarillo', 'azul')): s.pon(bm_cilindro(.010, .001, .016, 4), t, M @ T(x + .007, y, z) @ R('Y', 90)); s.pon(bm_cilindro(.001, .010, .016, 4), t, M @ T(x - .007, y, z) @ R('Y', 90))
    return s.fin()

def musico():
    s = Persona('musico'); s.piernas('marino', 'cuero'); s.torso('blanco'); s.cabeza(); s.pelo('negro', .30, -.35); s.pon(bm_tubo([(-.034, -.034, .192), (0, -.046, .178), (.034, -.034, .192)], .009, 5), 'rojo'); s.pon(bm_cilindro(.014, .002, .026, 4), 'rojo', T(0, -.046, .164) @ R('X', 180))
    s.pon(bm_tubo([(-.046, -.012, .188), (-.010, -.042, .140), (.042, -.030, .092)], .0055, 3), 'cuero')
    # tiple terciado: caja con cintura, boca, brazo y clavijero
    M = T(.012, -.058, .112) @ R('Y', -62) @ R('X', 4); n = 14; cont = []
    for i in range(n): a = 2 * math.pi * i / n; w = .031 + .0050 * math.cos(2 * a) - .006 * math.sin(a) * (1 if math.sin(a) > 0 else .6); cont.append((w * math.cos(a) * 1.0, .042 * math.sin(a)))
    bm = bm_anillo(cont, [(0, -.010), (0, .008), (.002, .010)]); f = bm.faces.new(bm.verts[-n:]); g = bm.faces.new(bm.verts[:n][::-1]); bmesh.ops.triangulate(bm, faces=[f, g]); K = M @ R('X', 90); iK = (s.M @ K).inverted()
    s.c.pon(bm, MAT, s.M @ K, uv=lambda co, no: (lambda l: celda('tiple', .5 + l.x / .068, .5 + l.y / .086))(iK @ co)); s.pon(bm_caja(.012, .086, .010), 'cuero', K @ T(0, .080, .003)); s.pon(bm_caja(.020, .026, .010), 'negro', K @ T(0, .132, .001))
    s.brazo_izq('blanco', (.050, -.060, .156), (.078, -.018, .134)); s.brazo_der('blanco'); s.sombrero('vueltiao', .090, .038, .044, .038); return s.fin()

def abuela():
    s = Persona('abuela', .95, z_cab=.238); s.falda('violeta', .012, .140, .070, .042); s.torso('violeta', .110, .186, .044, .046); s.cabeza(0, -.010); s.pelo('cano', .62, -.35); s.bola('cano', *s.en_cab(0, .020, .074), .029, n=8, m=5)
    for q in (-1, 1): s.bola('tinta', q * .024, -.022, .011, .018, (1, 1.4, .6), 6, 4)
    bm = bm_torno([(.068, .098), (.070, .096), (.062, .136), (.050, .168), (.026, .193)], 14)                       # pañolon en pico, con flecos
    for v in bm.verts: a = math.atan2(v.co.y, v.co.x); t = ss(.194, .096, v.co.z); v.co.y *= .90; v.co.z -= t * (.034 * max(0, math.sin(a)) ** 2 - .030 * max(0, -math.sin(a)) ** 3)
    s.pon(bm, alrededor('chal', .084, .194, 1.0), T(0, -.004, 0), sin_filo=True); s.pon(bm_cilindro(.011, .011, .008, 8), 'amarillo', T(0, -.052, .150) @ R('X', 70))
    s.brazo_der('chal', largo=.070, sale=.030); s.brazo_izq('chal', (.078, -.044, .118), (.080, -.006, .128)); s.pon(bm_tubo([(.082, -.048, .0), (.082, -.048, .128), (.082, -.034, .142), (.082, -.020, .134)], .0060, 4), 'cuero'); return s.fin()

def estudiante():
    s = Persona('estudiante', .95); s.piernas('jean', 'tinta', media='blanco', r=.019); s.falda('escocesa', .066, .128, .066, .044, 2.0, 16, .07); s.torso('blanco', .112, .196, .043, .044); s.cabeza(orejas=False); s.pelo('negro', .46, -.30)
    for q in (-1, 1): s.pon(bm_tubo([(q * .060, .010, s.zc + .006), (q * .080, .004, s.zc - .034), (q * .076, -.012, s.zc - .078)], .016, 5, escala=[1, 1.15, .6]), 'negro'); s.bola('rojo', q * .064, .008, s.zc + .008, .015, (1, 1, .8), 5, 3); s.bola('amarillo', q * .077, -.008, s.zc - .062, .0130, (1.1, 1.1, .7), 5, 3)
    s.pon(bm_cilindro(.012, .003, .034, 4), 'rojo', T(0, -.040, .168) @ R('X', 188)); x = .046                                       # morral que asoma a los lados
    bm = bm_caja(.104, .052, .112, .014, 1); s.pon(bm, lambda co, no: celda('morral', .5 + co.x / .108 * (1 if no.y > 0 else .2), .5 + (co.z - .142) / .116) if no.y > .3 else celda('rojo'), T(0, .058, .142))
    for q in (-1, 1): s.pon(bm_tubo([(q * .030, .030, .192), (q * .034, -.014, .196), (q * .037, -.036, .160), (q * .046, .020, .112)], .0065, 4), 'rojo')
    s.brazo_der('blanco', corto=True); s.brazo_izq('blanco', (.062, -.042, .154), (.074, -.010, .134)); return s.fin()

def panadero():
    s = Persona('panadero'); s.piernas('marino', 'tinta'); s.torso('rayas', .080, .196, .054, .048, 2.0); s.cabeza(); s.pelo('castano', .34, -.35)
    bm = bm_torno([(.060, .040), (.058, .090), (.050, .150), (.044, .176)], 14); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > -.022], context='FACES'); s.pon(bm, 'blanco', S(1.04, .92, 1), sin_filo=True); s.pon(bm_tubo([(-.052, -.020, .112), (0, -.052, .112), (.052, -.020, .112)], .0042, 3), 'rojo')
    M = s.H @ T(0, .018, .042) @ R('X', 6); s.pon(bm_torno([(.053, 0), (.053, .024), (.070, .040), (.072, .058), (.054, .074), (0, .076)], 11), 'blanco', M, sin_filo=True)                  # gorro alto
    s.brazo_der('rayas'); s.brazo_izq('rayas', (.046, -.064, .120), (.088, -.026, .122)); x, y, z = .070, -.066, .094; s.pon(bm_caja(.056, .038, .070, .004, 1), 'kraft', T(x, y, z + .030) @ rz(-8))
    for a, b, t in ((-.016, 12, .0), (.002, -4, .008), (.017, -16, -.004)): s.pon(esfera(6, 4), 'pan', T(x + a, y, z + .080 + t) @ R('Y', b) @ S(.0120, .0125, .040), sin_filo=True)
    return s.fin()

def enfermera():
    s = Persona('enfermera'); s.piernas('blanco', 'blanco', r=.018); s.falda('blanco', .052, .130, .066, .042); s.torso('blanco', .112, .196, .042, .045); s.cabeza(orejas=False); s.pelo('castano', .42, -.55, 1.10, -.45); s.pon(bm_tubo([(-.044, -.016, .124), (0, -.040, .124), (.044, -.016, .124)], .0055, 4), 'azul')
    M = s.H @ T(0, .004, .050); s.pon(bm_torno([(.044, .0), (.051, .028), (0, .034)], 11), 'blanco', M); s.pon(bm_torno([(.0456, .003), (.0478, .012)], 11), 'azul', M)
    corazon(s, M @ T(0, -.050, .020))
    bm = bm_torno([(.074, .098), (.076, .096), (.066, .140), (.054, .176), (.028, .201)], 14); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -.030], context='FACES'); s.pon(bm, 'marino', S(1, .92, 1), sin_filo=True); s.pon(bm_torno([(.073, .098), (.052, .176)], 14), 'rojo', S(.94, .86, 1), invertir=True, sin_filo=True)          # capa azul con forro rojo
    s.pon(bm_tubo([(-.026, -.036, .188), (0, -.044, .182), (.026, -.036, .188)], .0045, 4), 'amarillo'); s.brazo_der('blanco', largo=.080, sale=.034); s.brazo_izq('blanco', (.092, -.030, .098), (.084, -.006, .136)); x, y, z = .094, -.034, .030        # maletin con corazon
    s.pon(bm_caja(.070, .034, .050), 'menta', T(x, y, z + .025)); s.pon(bm_tubo([(x - .016, y, z + .048), (x - .014, y, z + .064), (x + .014, y, z + .064), (x + .016, y, z + .048)], .0040, 4), 'cuero')
    corazon(s, T(x, y - .0185, z + .025)); return s.fin()

PIEZAS = {'Gente_Campesino': campesino, 'Gente_Senora': senora, 'Gente_Nino': nino, 'Gente_Musico': musico, 'Gente_Abuela': abuela, 'Gente_Estudiante': estudiante, 'Gente_Panadero': panadero, 'Gente_Enfermera': enfermera}
if __name__ == '__main__': hacer(PIEZAS)
