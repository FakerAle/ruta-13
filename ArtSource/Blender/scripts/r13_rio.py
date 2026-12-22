# -*- coding: utf-8 -*-
"""Filas de rio que cruzan el tablero: Rio, Rio_B, (Rio_T), Puente_Rio (puente sin agua, va encima) y Rio_Boca (remate del extremo este; girado 180 sirve al oeste).
La orilla es periodica y el sombreado de las aristas es el mismo en todas, asi que cualquier celda casa con cualquiera.  Uso: Blender -b -P r13_rio.py -- [Pieza...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
import r13_carretera as C, r13_deco as D
from r13_carretera import orilla, Z_AGUA, aro, plana
from r13_tablero2 import hacer, ss
def cauce(nombre, hierba='M_Hierba', tierra='M_Tierra', agua='M_Agua'):
    """talud y agua sin una sola piedra: lo que se repite identico en todas las celdas"""
    p = Pieza(nombre); n = 20
    for s in (-1, 1):
        for mat, per, K in ((hierba, ((.5, 0, 0), (0, .085, 0), (0, .03, -.001), (0, .006, -.010)), (1, 1, .9, .7)), (tierra, ((0, .006, -.010), (0, -.012, -.035), (0, -.022, -.068), (0, -.045, -.11)), (.9, .85, .8, .75))):
            bm = bmesh.new(); la = bm.loops.layers.float.new('aoM'); fil = []
            for i in range(n + 1): x = -.5 + i / n; b = orilla(x, s); fil.append([bm.verts.new((x, s * (f if f else b + d), z)) for f, d, z in per])
            for a, b in zip(fil, fil[1:]):
                for i in range(3):
                    q = [(a[i], K[i]), (a[i + 1], K[i + 1]), (b[i + 1], K[i + 1]), (b[i], K[i])]; f = bm.faces.new([v for v, k in q]); f.normal_update()
                    if (f.normal.z < 0) if mat == hierba else (f.normal.y * s > 0): f.normal_flip()
                    d = {v: k for v, k in q}
                    for l in f.loops: l[la] = d[l.vert]
            p.pon(bm, mat, uv=plana if mat == hierba else 1.0)
    a = Pieza('Agua'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=16, y_segments=8, size=.5, matrix=S(1, .56, 1)); a.pon(bm, agua, T(0, 0, Z_AGUA), uv=lambda co, n: (co.x + .5, co.y + .5)); return p, a
def orla(p, sem, piedra='M_Piedra', menudas=.0):
    """piedras de orilla; la ultima de cada lado monta sobre la arista este y tapa la junta"""
    rnd = random.Random(sem)
    for s in (-1, 1):
        x = -.43 + rnd.uniform(0, .03)
        while x < .42:
            r = rnd.uniform(.026, .050); p.pon(bm_roca(r, rnd.randint(0, 9999), rnd.uniform(.6, .85), 1), piedra, T(x, s * (orilla(x, s) - rnd.uniform(.004, .022)), rnd.uniform(-.055, -.018)) @ R('Z', rnd.uniform(0, 360)), uv=2, desfase=(rnd.random(), rnd.random())); x += r * rnd.uniform(1.5, 2.5)
        r = rnd.uniform(.040, .050); p.pon(bm_roca(r, rnd.randint(0, 9999), .75, 1), piedra, T(.498, s * (orilla(.5, s) - .010), -.032) @ R('Z', rnd.uniform(0, 360)), uv=2, desfase=(rnd.random(), rnd.random()))
def espuma(e, x, y, r, mat='M_Espuma'): aro(e, x, y, Z_AGUA + .002, r * .80, r * 1.45, mat, estira=(1.5, 1), dx=r * .42)
def rizo(e, x, y, L, w, f, mat='M_Espuma'):
    """hilo de espuma que sigue la corriente: se afila en las puntas"""
    n = 12; bm = bmesh.new(); luv = bm.loops.layers.uv.new('UVMap'); A = []
    for i in range(n + 1): t = i / n; q = x + L * (t - .5); c = y + .016 * math.sin(t * 5 + f); a = w * math.sin(math.pi * t) ** .7 + .0008; A.append((bm.verts.new((q, c - a, Z_AGUA + .0025)), bm.verts.new((q, c + a, Z_AGUA + .0025)), t))
    for (a, b, t), (c, d, u) in zip(A, A[1:]):
        fa = bm.faces.new((a, c, d, b))
        for l, uv in zip(fa.loops, ((t, .05), (u, .05), (u, .75), (t, .75))): l[luv].uv = uv
    e.pon(bm, mat, uv=None)
CANON = {}
def iguala(obs, ag, kw):
    """las aristas este y oeste llevan el sombreado del cauce pelado con vecinos: ninguna celda nota a cual tiene al lado"""
    CANON.clear()
    if not CANON:
        p, a = cauce('tmp', **kw); B = [p.objeto(35), a.objeto(35)]; V = []
        for d in (-1, 1):
            for o in B: q = o.copy(); bpy.context.scene.collection.objects.link(q); q.location.x += d; V.append(q)
        bpy.context.view_layer.update(); hornear_ao([B[0]], dist=.18, extra=[B[1]] + V); hornear_ao([B[1]], dist=.14, fuerza=.7, extra=[B[0]] + V)
        for o in B:
            me = o.data; c = me.color_attributes['Col'].data
            for l in me.loops:
                v = me.vertices[l.vertex_index].co
                if abs(v.x) > .499: CANON.setdefault((round(v.y, 3), round(v.z, 3), me.materials[0].name if o is B[1] else 'p'), []).append(c[l.index].color[:3])
        for o in V + B: bpy.data.objects.remove(o)
        for k, v in CANON.items(): CANON[k] = [sum(q[i] for q in v) / len(v) for i in range(3)]
    n = 0
    for o in obs:
        me = o.data; c = me.color_attributes['Col'].data
        for l in me.loops:
            v = me.vertices[l.vertex_index].co; k = CANON.get((round(v.y, 3), round(v.z, 3), me.materials[0].name if o is ag else 'p'))
            if abs(v.x) > .499 and k: c[l.index].color = (*k, 1); n += 1
    print('R13   aristas igualadas', n)
def celda_rio(nombre, sem, rocas, rizos, matas=(), viejo=False, **kw):
    if viejo: kw = dict(hierba='M_HierbaSeca', tierra='M_Lodo', agua='M_AguaNegra')
    pi = 'M_PiedraMusgo' if viejo else 'M_Piedra'; p, a = cauce(nombre, **kw); orla(p, sem, pi); e = Pieza('Espuma')
    for x, y, r in rocas: p.pon(bm_roca(r, int(x * 1000) + 77, .75, 2), pi, T(x, y, Z_AGUA + r * .12), uv=2, desfase=(x * 3, y)); espuma(e, x, y, r)
    for q in rizos: rizo(e, *q)
    for q in matas: D.mata(p, *q)
    P, A, E = (q.objeto(35) for q in (p, a, e)); hornear_ao([P], dist=.18, extra=[A]); hornear_ao([A], dist=.14, fuerza=.7, extra=[P]); hornear_ao([E]); iguala([P, A], A, kw); return [P, A, E]
def rio_a(): return celda_rio('Rio', 8, [(-.33, .07, .046), (.31, -.06, .050), (.385, .075, .030)], [(-.05, -.07, .30, .0055, 0), (.16, .10, .26, .0050, 2), (-.22, -.135, .20, .0045, 1), (.02, .015, .18, .0040, 4)])
def rio_b(): return celda_rio('Rio_B', 21, [(-.12, .055, .066), (-.035, -.035, .046), (.055, .085, .036), (-.205, -.075, .034), (.30, .105, .030), (.22, -.125, .040)], [(.20, .035, .34, .0080, 1), (.17, -.045, .28, .0070, 3), (.33, .02, .24, .0060, 0), (-.36, .03, .22, .0050, 2), (.05, -.12, .22, .0055, 5)], [((-.355, .262, -.002), .060, 5, 3, .6), ((.13, -.268, -.002), .055, 5, 9, .6)])
def boca(): p = C.tapa_rio('Rio_Boca', 1, 11); o = p.objeto(35); hornear_ao([o], dist=.15); return [o]
PIEZAS = {'Rio': rio_a, 'Rio_B': rio_b, 'Puente_Rio': lambda: C.puente(False), 'Rio_Boca': boca}
if __name__ == '__main__': hacer(PIEZAS)
