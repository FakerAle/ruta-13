# -*- coding: utf-8 -*-
"""Ruta 3013: el mundo futuro (sufijo _F). Uso: Blender -b -P r13_futuro.py -- [pieza...]
Las bocas, alturas y curvas de la via son las de r13_carretera (mismo perfil BORD / ASF): casan con las de siempre. Nada lleva Contacto: este mundo no tiene sombras pintadas."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_deco import bolita, mata, bugambilia, maceta, pon_hoja, flor
from r13_fase2 import rz, ruidof, mezcla, fin, moldura_arco, arco_pts
import r13_base as B_, r13_carretera as C, r13_tablero2 as T2, r13_rio as Ri, r13_deco as D, r13_fase2 as F2
from r13_carretera import BORD, ASF, Z_BORD, Z_EJE, recto, arco, plana, barrer, RAYAS_RECTA, ALTO_LOSA, ALTO_MARCO
from r13_tablero2 import hacer, ss, PM, q_, base_isla
F3 = {'M_Asfalto': 'M_ViaFuturo', 'M_LineaVia': 'M_LineaFuturo', 'M_Hierba': 'M_SueloFuturo', 'M_HierbaClara': 'M_SueloFuturo', 'M_Piedra': 'M_RocaFuturo', 'M_Tierra': 'M_RocaFuturo', 'M_Concreto': 'M_PerlaFuturo', 'M_Hierro': 'M_LosaFuturoBase',
      'M_Hoja': 'M_HojaFuturo', 'M_HojaClara': 'M_HojaFuturoClara', 'M_Agua': 'M_Vacio', 'M_Espuma': 'M_Estrellas', 'M_MaderaOscura': 'M_LosaFuturoBase', 'M_Madera': 'M_LuzPuente', 'M_Flor': 'M_FlorFuturo', 'M_FlorCentro': 'M_AmbarFuturo', 'M_Cereza': 'M_CerezaLuz', 'M_Rama': 'M_LosaFuturoBase', 'M_Adoquin': 'M_LosaFuturo'}
class Fut(Pieza):
    """todo lo que se le ponga pasa al ano 3013; con '=M_X' el material pasa tal cual. El lomo del bordillo (oclusion 1 en el perfil BORD) sale como tira de luz."""
    def pon(s, bm, mat, *a, **k):
        if isinstance(mat, str) and mat == 'M_Bordillo':
            la = bm.loops.layers.float.get('aoM'); return super().pon(bm, (lambda f: 'M_LuzVia' if all(l[la] > .999 for l in f.loops) else 'M_PerlaFuturo') if la else 'M_PerlaFuturo', *a, **k)
        f = lambda q: q[1:] if q[0] == '=' else F3.get(q, 'M_PerlaFuturo' if q == 'M_Bordillo' else q); return super().pon(bm, f(mat) if isinstance(mat, str) else (lambda c: f(mat(c))), *a, **k)
def de(func, nombre, *a):
    """una pieza de siempre hecha con los materiales del futuro y sin mancha de contacto"""
    for m in (C, T2, Ri, D, F2): m.Pieza = Fut
    ob = [o for o in func(*a)]
    for m in (C, T2, Ri, D, F2): m.Pieza = Pieza
    for o in [o for o in ob if o.name.startswith('Contacto')]: bpy.data.objects.remove(o); 
    ob = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in ob:
        if o.name + '_F' == nombre: o.name = nombre; o.data.name = nombre
    return ob
def disco(r, z=0, n=32):
    """circulo plano que mira hacia arriba"""
    bm = bmesh.new(); bm.faces.new([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]); return bm

# ------------------------------------------------------------------ suelo, losa y vias
def suelo(): return de(C.suelo_fijo, 'Suelo_Fijo_F')
def losa():
    """losa que flota: canto de metal indigo con una linea de luz, marco (M_MarcoDorado, lo tine el juego) y baldosa hidraulica"""
    p = Fut('Losa_Movil_F'); W = .97; R0 = .085; ext = contorno_redondo(W, W, R0, 6); u = lambda co, n: ((co.x if abs(n.y) > abs(n.x) else co.y) * 1.5, co.z * 1.5)
    p.pon(bm_anillo(ext, [(.022, 0), (.010, .006), (.004, .014), (.002, .026), (.006, .034)]), '=M_LosaFuturoBase', uv=u, ao=lambda c: .60 + 10 * min(c.z, .03))
    p.pon(bm_anillo(ext, [(.006, .034), (.009, .038), (.009, .050), (.006, .054)]), '=M_LosaFuturoLuz', uv=u)
    p.pon(bm_anillo(ext, [(.006, .054), (.001, .058), (-.001, .072), (.002, .078)]), '=M_LosaFuturoBase', uv=u, ao=.95)
    p.pon(bm_anillo(ext, [(.002, .078), (-.003, .081), (-.005, .089), (-.002, .0955), (.004, ALTO_MARCO), (.017, ALTO_MARCO), (.0230, .0958), (.0255, .0915), (.0260, .0885)]), 'M_MarcoDorado', uv=1)
    bm = bmesh.new(); la = bm.loops.layers.float.new('aoM'); aros = [([bm.verts.new((x, y, ALTO_LOSA)) for x, y in contorno_redondo(W - 2 * d, W - 2 * d, max(.012, R0 - d), 6)], a) for d, a in ((.023, .62), (.036, .86), (.060, 1))]
    for (a, ka), (b, kb) in zip(aros, aros[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a); f = bm.faces.new((a[i], a[j], b[j], b[i]))
            for l, k in zip(f.loops, (ka, ka, kb, kb)): l[la] = k
    f = bm.faces.new(aros[-1][0])
    for l in f.loops: l[la] = 1
    bmesh.ops.triangulate(bm, faces=[f]); p.pon(bm, '=M_LosaFuturo', uv=plana)
    b = bmesh.new(); b.faces.new([b.verts.new((x, y, 0)) for x, y in contorno_redondo(W - .044, W - .044, R0 - .020, 6)][::-1]); p.pon(b, '=M_LosaFuturoBase', uv=1, ao=.5)
    o = p.objeto(); hornear_ao([o], dist=.05, fuerza=.5, suelo=None, minimo=.45); return [o]

# ------------------------------------------------------------------ rio de noche y puente de luz
def islote(p, x, y, z, r, sem, pasto=True, gema=None):
    """pedazo de montana que flota en el vacio: cono de roca con su gorro de pasto"""
    p.pon(bm_torno([(0, -r * 1.5), (r * .42, -r * .95), (r * .86, -r * .30), (r, 0), (r * .80, r * .10)], 9), '=M_RocaFuturo', T(x, y, z) @ rz(sem * 47) @ S(1.1, .9, 1), uv=2, desfase=(sem * .3, 0), liso=False)
    if gema: racimo_cristal(p, x - r * .15, y + r * .2, z + r * .12, r * 7.5, sem, gema, 3)
    p.pon(bm_torno([(r * .72, r * .10), (r * .5, r * .22), (0, r * .26)], 9), '=M_SueloFuturo' if pasto else '=M_RocaFuturo', T(x, y, z) @ rz(sem * 47) @ S(1.1, .9, 1), uv=plana)
def cristal(p, x, y, z, h, r, sem, mat='M_CristalTurquesa', incl=14, lados=6):
    """aguja de cristal de seis caras con punta"""
    g = random.Random(sem); p.pon(bm_torno([(r * .80, 0), (r, h * .25), (r * .92, h * .70), (0, h)], lados), '=' + mat, T(x, y, z) @ rz(g.uniform(0, 360)) @ R('X', g.uniform(-incl, incl)) @ R('Y', g.uniform(-incl, incl)), uv=2, liso=False)
def racimo_cristal(p, x, y, z, k, sem, mat='M_CristalTurquesa', n=4):
    g = random.Random(sem); cristal(p, x, y, z, .16 * k, .030 * k, sem, mat, 8)
    for i in range(n - 1): a = 6.283 * i / (n - 1) + g.uniform(-.4, .4); cristal(p, x + .040 * k * math.cos(a), y + .040 * k * math.sin(a), z, k * g.uniform(.06, .11), .020 * k, sem * 10 + i, mat, 24)
def orilla_luz(p):
    """filo del vacio: cinta de luz magenta muy fina que sigue la orilla, mas baja que la via para que no se confunda"""
    for s in (-1, 1):
        n = 20; cam = [(Vector((-.5 + i / n, s * (Ri.orilla(-.5 + i / n, s) + .004), -.006)), Vector((0, s, 0)), i / n) for i in range(n + 1)]
        bm = bmesh.new(); ant = None
        for P, Dd, q in cam:
            v = [bm.verts.new(P + Dd * d + Vector((0, 0, z))) for d, z in ((-.007, -.006), (-.004, .002), (.003, .004), (.007, .002))]
            if ant:
                for i in range(3):
                    f = bm.faces.new((ant[i], v[i], v[i + 1], ant[i + 1])); f.normal_update()
                    if f.normal.z < 0: f.normal_flip()
            ant = v
        p.pon(bm, '=M_LuzOrilla', uv=2)
def celda_vacio(nombre, sem, islotes, cristales, estrellas=1.0):
    p, a = None, None
    Ri.Pieza = Fut; p, a = Ri.cauce(nombre); Ri.Pieza = Pieza
    orilla_luz(p); g = random.Random(sem)
    for s in (-1, 1):                                     # cantos de roca rota colgando de la orilla
        x = -.44
        while x < .44:
            r = g.uniform(.022, .040); p.pon(bm_roca(r, g.randint(0, 9999), 1.0, 1), '=M_RocaFuturo', T(x, s * (Ri.orilla(x, s) - g.uniform(.010, .030)), g.uniform(-.075, -.045)) @ rz(g.uniform(0, 360)), uv=2, desfase=(g.random(), g.random())); x += r * g.uniform(2.4, 4.6)
    for q in islotes: islote(p, *q)
    for q in cristales: racimo_cristal(p, *q)
    e = Fut('Espuma'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=4, y_segments=2, size=.5, matrix=S(1, .42, 1)); e.pon(bm, '=M_Estrellas', T(0, 0, Ri.Z_AGUA + .022), uv=lambda co, n: (co.x + .5, co.y + .5))
    P_, A, E = (q.objeto(35) for q in (p, a, e)); hornear_ao([P_], dist=.16, fuerza=.8, extra=[]); 
    for o in (A, E): hornear_ao([o])
    iguala_f([P_]); return [P_, A, E]
def iguala_f(obs):
    """las dos aristas (este y oeste) con la misma oclusion: cualquier celda casa con cualquiera"""
    d = {}
    for o in obs:
        me = o.data; c = me.color_attributes['Col'].data
        for l in me.loops:
            v = me.vertices[l.vertex_index].co
            if abs(abs(v.x) - .5) < 1e-4: d.setdefault((round(v.y, 3), round(v.z, 3)), []).append((c, l.index))
    for k, q in d.items():
        for c, i in q: c[i].color = (.80, .80, .80, 1) if k[1] < -.002 else (.97, .97, .97, 1)
def rio_a(): return celda_vacio('Rio_F', 8, [(-.26, .04, -.010, .066, 1, True, 'M_CristalTurquesa'), (.28, -.06, -.030, .042, 2), (.06, .10, -.040, .024, 3, False)], [(.40, .262, -.004, .55, 4, 'M_CristalTurquesa', 3)])
def rio_b(): return celda_vacio('Rio_B_F', 21, [(-.02, -.03, -.010, .072, 5, True, 'M_CristalMagenta'), (.27, .08, -.035, .036, 6), (-.34, .09, -.040, .024, 7, False), (.37, -.09, -.045, .020, 8, False)], [(-.40, -.268, -.004, .50, 9, 'M_CristalMagenta', 3), (.12, .270, -.004, .42, 11, 'M_CristalTurquesa', 3)])
def boca():
    """remate este del vacio: el rio de noche se cierra en una pared de roca con cristales; girado 180 sirve al oeste"""
    p = Fut('Rio_Boca_F'); bm = bmesh.new(); q = [bm.verts.new((.4995, y, z)) for y, z in ((-.262, 0), (.262, 0), (.262, -.14), (-.262, -.14))]; f = bm.faces.new(q); f.normal_update()
    if f.normal.x > 0: f.normal_flip()
    p.pon(bm, '=M_RocaFuturo', uv=1, ao=.7)
    for y, r, x, z, s in ((-.190, .060, .452, -.034, 1), (-.095, .056, .456, -.050, 2), (.000, .064, .450, -.046, 3), (.100, .056, .458, -.046, 4), (.192, .062, .450, -.034, 5)): p.pon(bm_roca(r, 900 + s, 1.0, 2), '=M_RocaFuturo', T(min(x, .497 - r * .95), y, z) @ rz(s * 71), uv=1.6, desfase=(s * .3, 0))
    for x, y, z, k, s, m_ in ((.440, -.050, -.010, .80, 1, 'M_CristalTurquesa'), (.445, .150, -.004, .62, 2, 'M_CristalMagenta'), (.450, -.232, -.004, .60, 3, 'M_CristalTurquesa')): racimo_cristal(p, x, y, z, k, s, m_, 4)
    o = p.objeto(35); hornear_ao([o], dist=.12, fuerza=.8); return [o]
def puente():
    """puente de luz (norte-sur): accesos de la via de siempre, pilones de perla con farolito colonial y nueve tablones de luz"""
    p = Fut('Puente_Rio_F'); comba = lambda y: .020 * max(0, 1 - (abs(y) / .33) ** 2)
    for s in (-1, 1):
        c = recto((0, -.5, 0), (0, -.325, 0), 3) if s < 0 else recto((0, .325, 0), (0, .5, 0), 3); C.via(p, c, [(.05, .15)] if s < 0 else [(.025, .125)], tapas=((0, (0, -1, 0)), (-1, (0, 1, 0))))
        p.pon(bm_caja(.46, .070, .110, .014, 2), '=M_LosaFuturoBase', T(0, s * .303, -.056), uv=2)
        for x in (-1, 1):
            p.pon(bm_torno([(.038, -.02), (.038, .020), (.030, .030), (.027, .075), (.034, .084), (.034, .094), (.020, .100), (0, .102)], 10), 'M_PerlaFuturo', T(x * .212, s * .335, 0), uv=2); p.pon(bm_torno([(.0285, .046), (.0305, .050), (.0305, .058), (.0285, .062)], 10), 'M_LuzVia', T(x * .212, s * .335, 0))
    n = 9; paso = .650 / n                                # tablones de luz, con su hueco
    for i in range(n): y = -.325 + paso * (i + .5); p.pon(bm_caja(.372, paso - .015, .014, .005, 1), '=M_LuzPuente', T(0, y, .008 + comba(y)), ao=.92 if i % 2 else 1)
    for x in (-.135, .135): p.pon(bm_tubo([(x, y, -.010 + comba(y)) for y in (-.32, -.16, 0, .16, .32)], .012, 4), '=M_LosaFuturoBase', ao=.8)
    for s in (-1, 1):                                     # cordon de luz que sigue el bordillo, y arco fino por fuera
        x = s * .188; p.pon(bm_tubo([(x, y, .022 + comba(y)) for y in (-.33, -.22, -.11, 0, .11, .22, .33)], .0105, 5), '=M_LuzVia'); p.pon(bm_tubo([(s * .212, .325 * math.cos(math.pi * t / 12) * -1, .085 + .075 * math.sin(math.pi * t / 12)) for t in range(13)], .0075, 5), 'M_PerlaFuturo')
        for t in (3, 6, 9): yy = -.325 * math.cos(math.pi * t / 12); p.pon(bm_tubo([(s * .212, yy, .085 + .075 * math.sin(math.pi * t / 12)), (s * .196, yy, .018 + comba(yy))], .0030, 3), '=M_LuzVia')
    for x, y in ((-.212, -.335), (.212, .335)): Cf(p, x, y, .100, .95)
    o = p.objeto(35); hornear_ao([o], dist=.18, fuerza=.9, minimo=.40); return [o]
def Cf(p, x, y, z, k=1): C.farolito(p, x, y, z, k)

# ------------------------------------------------------------------ el hoyo negro
R_H = .335                                                # radio de la boca del embudo
EMB = [(.335, .000), (.318, -.006), (.295, -.018), (.265, -.038), (.232, -.066), (.198, -.104), (.168, -.150), (.142, -.205), (.122, -.270)]
def z_emb(r):
    for a, b in zip(EMB, EMB[1:]):
        if r >= b[0]: t = (r - b[0]) / (a[0] - b[0]); return mezcla(b[1], a[1], max(0, min(1, t))) if r < a[0] else 0
    return EMB[-1][1]
def anillo_t(p, r, z, g, mat, n=56, a0=0, a1=360, lados=8, plano_=1.0):
    """aro de seccion redonda; a0..a1 en grados desde el este"""
    cerr = abs(a1 - a0) > 359.9; m = n if cerr else n + 1; P = [(r * math.cos(math.radians(mezcla(a0, a1, i / n))), r * math.sin(math.radians(mezcla(a0, a1, i / n))), z) for i in range(m)]; bm = bm_tubo(P, g, lados, cerrado=cerr)
    if plano_ != 1:
        for v in bm.verts: v.co.z = z + (v.co.z - z) * plano_
    p.pon(bm, mat)
def agujero():
    p = Fut('Agujero_F'); n = 48
    # suelo de la celda con el boquete redondo
    bm = bmesh.new(); cir = [bm.verts.new((R_H * math.cos(2 * math.pi * i / n), R_H * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]; cua = []
    for i in range(n):
        a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); k = .5 / max(abs(c), abs(s)); cua.append(bm.verts.new((c * k, s * k, 0)))
    la = bm.loops.layers.float.new('aoM')
    for i in range(n):
        j = (i + 1) % n; f = bm.faces.new((cir[i], cua[i], cua[j], cir[j]))
        for l, k in zip(f.loops, (.62, 1, 1, .62)): l[la] = k
    p.pon(bm, '=M_SueloFuturo', uv=plana)
    # embudo: pared indigo que se apaga hacia el fondo
    p.pon(bm_torno(EMB[::-1], n), '=M_ViaFuturo', uv=plana, ao=lambda c: max(.10, 1 + c.z * 4.2), invertir=True); p.pon(disco(.124, -.268, 24), '=M_NegroHoyo', ao=.4)
    # via que entra por el norte, se dobla con el remolino y se afina hasta perderse
    cam = recto((0, .5, 0), (0, .150, 0), 26); apaga = lambda c: 1 if c.y > .30 else max(.15, 1 + min(0, c.z - .02) * 4.4)
    def tuerce(v):                                        # fuera del hoyo es la via recta de siempre; dentro, coordenadas polares que giran con el remolino (asi los bordes nunca se pliegan)
        o, y, z = v.co; k = 1 if y > .40 else mezcla(1, .22, ss(.40, .140, y) ** .9); o *= k; gi = 0 if y > .40 else math.radians(84) * ((.40 - y) / .25) ** 1.7; th = math.pi / 2 + gi - o / y; w = ss(.42, .30, y); x1, y1 = mezcla(o, y * math.cos(th), w), mezcla(y, y * math.sin(th), w); r = math.hypot(x1, y1)
        v.co = Vector((x1, y1, z * mezcla(1, .75, w) + z_emb(r) + .012 * ss(.345, .315, r)))
    class Hunde:
        def pon(s_, bm, mat, M=None, **kk):
            for v in bm.verts: tuerce(v)
            p.pon(bm, mat, M, ao=apaga, **kk)
    izq = [(-r, z, a) for r, z, a in BORD[::-1]]; h = Hunde(); h.pon(barrer(ASF, cam, 'plana'), 'M_Asfalto', uv=None); h.pon(barrer(izq, cam), 'M_Bordillo', uv=None); h.pon(barrer(BORD, cam), 'M_Bordillo', uv=None); C.linea(h, cam, [(.05, .15), (.21, .28)]); C.tapa(p, cam[0], (0, 1, 0))
    # aro de luz: C abierta donde entra la via, con dos pilones, y un aro fino entero que baja por el embudo
    ab = math.degrees(math.asin(.232 / .362)); anillo_t(p, .362, .012, .0225, '=M_AroAgujero', 44, 90 + ab, 450 - ab, 7, .85); anillo_t(p, .300, -.004, .0062, '=M_AroAgujero', 40, 90 + 47, 450 - 47, 4); anillo_t(p, .200, -.084, .0052, '=M_AroAgujero', 32, lados=4)
    for s in (-1, 1):
        x, y = s * .232, .362 * math.cos(math.radians(ab)); p.pon(bm_torno([(.042, 0), (.042, .014), (.033, .024), (.029, .060), (.036, .068), (.036, .078), (.026, .086)], 12), 'M_PerlaFuturo', T(x, y, 0)); p.pon(bm_torno([(.026, .084), (.024, .100), (.013, .112), (0, .115)], 12), '=M_AroAgujero', T(x, y, 0))
    for i, (a, r, h, m_) in enumerate(((225, .455, .62, 'M_CristalTurquesa'), (318, .46, .50, 'M_CristalMagenta'))): racimo_cristal(p, r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0, h, 30 + i, m_, 3)
    # remolino: hijo aparte con su pivote en el centro; el juego lo hace girar
    w = Fut('Remolino'); bm = bm_torno([(r * .985, z + .012 + .004 * (r < .25)) for r, z in EMB[::-1]], n); w.pon(bm, '=M_Remolino', uv=lambda co, nn: (co.x / (2 * R_H * .985) + .5, co.y / (2 * R_H * .985) + .5), invertir=True)
    g = random.Random(4)
    for i in range(7):                                    # piedritas, granos de cafe y pedazos de baldosa que dan vueltas
        a = i * 2.4; r = .20 + .10 * g.random(); z = z_emb(r) + .040 + .02 * g.random(); M = T(r * math.cos(a), r * math.sin(a), z) @ rz(g.uniform(0, 360)) @ R('X', g.uniform(-50, 50))
        if i % 3 == 0: w.pon(bm_caja(.030, .030, .007, .002, 1), '=M_LosaFuturo', M, uv=3)
        elif i % 3 == 1: w.pon(bm_roca(.015, 50 + i, .8, 1), '=M_RocaFuturo', M, uv=2)
        else: w.pon(bm_torno([(0, -.015), (.008, -.009), (.0105, 0), (.008, .009), (0, .015)], 7), '=M_AmbarFuturo', M)
    O, W_ = p.objeto(45), w.objeto(45); vs = np.array([1.0]); hornear_ao([O], dist=.06, fuerza=.5, minimo=.10); hornear_ao([W_], dist=.02, fuerza=.1); return [O, W_]

# ------------------------------------------------------------------ la pieza que se recoge
def engrane_bm(r, e, dientes=8, hueco=0):
    P = []
    for i in range(dientes):
        for d, q in ((-.46, .74), (-.30, 1), (.30, 1), (.46, .74)): a = 2 * math.pi * (i + d * .5) / dientes; P.append((q * r * math.cos(a), q * r * math.sin(a)))
    bm = bmesh.new(); ar = [bm.verts.new((x, y, e)) for x, y in P]; ab = [bm.verts.new((x, y, -e)) for x, y in P]; bm.faces.new(ar); bm.faces.new(ab[::-1])
    for i in range(len(P)): j = (i + 1) % len(P); bm.faces.new((ab[i], ab[j], ar[j], ar[i]))
    return bm
def pieza():
    """capsula acostada que flota: tapas de perla con aro dorado, vidrio y adentro un engrane de luz calida. Pivote en el centro; el engrane mira a la camara"""
    p = Fut('Pieza_F'); v = Fut('Vidrio'); n = 20; h = .082; r = .080; E = R('Y', -22) @ R('Y', 90)          # eje de la capsula: este-oeste, la punta este mas alta
    for s in (-1, 1):
        M = E if s > 0 else E @ R('X', 180); p.pon(bm_torno([(r - .004, h - .026), (r + .010, h - .022), (r + .010, h + .004), (r + .002, h + .010), (r - .008, h + .030), (r * .60, h + .050), (r * .30, h + .058), (0, h + .060)], n), 'M_PerlaFuturo', M); p.pon(bm_torno([(r + .0100, h - .018), (r + .0150, h - .015), (r + .0150, h - .003), (r + .0100, h)], n), '=M_MarcoDorado', M)
        p.pon(bm_torno([(r * .30, h + .055), (r * .25, h + .068), (0, h + .071)], 10), '=M_LuzVia', M); t = disco(r - .003, -(h - .026), n); p.pon(t, '=M_LosaFuturoBase', E if s > 0 else E @ R('X', 180))
    for a in (200, 340): a = math.radians(a); p.pon(bm_tubo([E @ Vector((r * math.cos(a) , r * math.sin(a), z)) for z in (-h + .02, h - .02)], .0050, 5), 'M_PerlaFuturo')
    M = R('X', 30.96) @ R('Y', -22); p.pon(engrane_bm(.060, .010), '=M_AmbarFuturo', M, liso=False)           # perpendicular a la mirada de la camara
    p.pon(bm_torno([(.030, .010), (.030, .015), (.018, .017), (.018, .008)], 14), '=M_MarcoDorado', M); p.pon(disco(.019, .0125, 12), '=M_FaroAmbar', M)
    v.pon(bm_torno([(r - .004, -h + .024), (r, 0), (r - .004, h - .024)], n), '=M_VidrioFuturo', E)
    O, W_ = p.objeto(35), v.objeto(60); hornear_ao([O], dist=.06, fuerza=.5, minimo=.55); hornear_ao([W_]); return [O, W_]

PIEZAS = {'Suelo_Fijo_F': suelo, 'Losa_Movil_F': losa, 'Via_Recta_F': lambda: de(C.recta, 'Via_Recta_F'), 'Via_Codo_F': lambda: de(C.codo, 'Via_Codo_F'), 'Via_Tope_F': lambda: de(C.tope, 'Via_Tope_F'), 'Via_Cruce_F': lambda: de(C.cruce, 'Via_Cruce_F'),
          'Glorieta_F': lambda: de(T2.glorieta, 'Glorieta_F'), 'Glorieta_Cierre_F': lambda: de(T2.cierre, 'Glorieta_Cierre_F'), 'Rio_F': rio_a, 'Rio_B_F': rio_b, 'Rio_Boca_F': boca, 'Puente_Rio_F': puente, 'Agujero_F': agujero, 'Pieza_F': pieza}
if __name__ == '__main__': hacer(PIEZAS)
