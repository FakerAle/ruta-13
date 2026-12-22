# -*- coding: utf-8 -*-
"""Vista de prueba con la camara del juego. Blender -b -P r13_vista.py -- salida.png x0 x1 y0 y1 px "Pieza,x,y[,giro,z,escala];..." [suelo:Material] [luz:x,y,z,e[,#color]] [cielo:r,g,b,f] [sol:e,#color]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
import r13_muestra as Mu
def carga(nombres):
    falta = set(nombres)
    for b in ['R13_Carretera', 'R13_Deco', 'R13_Bus'] + sorted(f[:-6] for f in os.listdir(BLEND) if f.endswith('.blend') and f[:6] in ('R13_F2', 'R13_T2', 'R13_Bu') and not f.endswith(('Alta.blend', 'Fino.blend'))):
        r = f'{BLEND}/{b}.blend'
        if not falta or not os.path.exists(r): continue
        if b[:6] in ('R13_F2', 'R13_T2') and b[7:] not in falta: continue
        with bpy.data.libraries.load(r, link=False) as (de, a): a.collections = [c for c in de.collections if c in falta]
        for c in a.collections: Mu.COL[c.name] = c; falta.discard(c.name)
    if falta: print('R13 no estan:', falta)
def vista(sal, x0, x1, y0, y1, px, lista, suelo='M_Hierba', luces=(), cielo=None, sol=None, motor='BLENDER_EEVEE_NEXT', brazo=0, barra=0):
    limpiar(); Mu.COL.clear(); L = [q.split(',') for q in lista.split(';') if q.strip()]; carga({q[0].strip() for q in L})
    for c in Mu.COL.values():
        for o in c.objects:
            if o.name.startswith('Brazo') and brazo: o.rotation_euler = (0, math.radians(brazo), 0)
            if o.name.startswith('Barra') and barra: o.rotation_euler = (0, math.radians(barra), 0)
    for q in L:
        v = [float(t) for t in q[1:]]; x, y, g, z, e = v + [0, 0, 0, 0, 1][len(v):]; Mu.pon(q[0].strip(), x, y, g, z, e)
    if suelo: p = Pieza('piso'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1); huecos = [(float(q[1]), float(q[2])) for q in L if q[0].strip() in ('Hueco_Barro', 'Rio', 'Rio_B', 'Rio_T', 'Rio_T_B', 'Puente_Madera', 'Deco_Rio')]
    if suelo:
        bm.free()
        for i in range(math.floor(x0) - 1, math.ceil(x1) + 2):
            for j in range(math.floor(y0) - 1, math.ceil(y1) + 2):
                if any(abs(i - a) < .1 and abs(j - b) < .1 for a, b in huecos): continue
                bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5); p.pon(bm, suelo, T(i, j, 0), uv=lambda co, n: (co.x + .5, co.y + .5))
        o = p.objeto(); hornear_ao([o])
    if cielo: luces_noche(sol[0] if sol else 2.6, cielo[:3], cielo[3])
    else: luces_noche(*( [sol[0]] if sol else []))
    if sol and len(sol) > 1: bpy.data.objects['Luna'].data.color = lineal(hexa(sol[1]))
    for l in luces: farol(l[0], l[1], l[2], l[3], *( [tuple(lineal(hexa(l[4])))] if len(l) > 4 else []))
    camara_oblicua((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, px); render(sal, motor, 24)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; k = dict(luces=[])
    for q in a[7:]:
        n, v = q.split(':', 1)
        if n == 'suelo': k['suelo'] = v
        if n == 'luz': v = v.split(','); k['luces'].append([float(t) for t in v[:4]] + v[4:])
        if n == 'cielo': k['cielo'] = [float(t) for t in v.split(',')]
        if n == 'sol': v = v.split(','); k['sol'] = [float(v[0])] + v[1:]
        if n == 'motor': k['motor'] = v
        if n in ('brazo', 'barra'): k[n] = float(v)
    vista(a[0], *map(float, a[1:5]), int(a[5]), a[6], **k); print('R13 vista', a[0])
