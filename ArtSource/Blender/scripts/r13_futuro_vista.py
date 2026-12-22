# -*- coding: utf-8 -*-
"""Vistas de prueba de Ruta 3013 con la camara del juego (cenital con cizalla), el suelo con uv del mundo y un resplandor como el del juego.
Blender -b -P r13_futuro_vista.py -- salida.png x0 x1 y0 y1 px "Pieza,x,y[,giro,z,escala];..." [suelo:M_X|no] [luz:x,y,z,e[,#color]] [aro:#hex] [marco:#hex]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
import r13_muestra as Mu, r13_vista as V
CELDAS = ('Rio', 'Rio_B', 'Rio_F', 'Rio_B_F', 'Agujero_F')      # piezas que traen su propio suelo
def mundo():
    """M_SueloFuturo con uv del mundo (xz), como uv_mundo en el juego"""
    for m in bpy.data.materials:
        f = MATERIALES.get(m.name.split('.')[0])
        if not f or not f.get('uv_mundo') or not m.use_nodes: continue
        nt = m.node_tree; mp = next((n for n in nt.nodes if n.type == 'MAPPING'), None)
        if mp: ge = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(ge.outputs['Position'], mp.inputs[0])
def brillo(umbral=.92, fuerza=.75):
    """resplandor parecido al bloom del juego"""
    s = bpy.context.scene; s.use_nodes = True; nt = s.node_tree; nt.nodes.clear(); r = nt.nodes.new('CompositorNodeRLayers'); g = nt.nodes.new('CompositorNodeGlare'); c = nt.nodes.new('CompositorNodeComposite'); g.glare_type = 'BLOOM'; g.quality = 'HIGH'
    for k, v in (('Threshold', umbral), ('Strength', fuerza * .55), ('Size', .35), ('Smoothness', .3)):
        if k in g.inputs: g.inputs[k].default_value = v
    nt.links.new(r.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], c.inputs[0])
def luz(sol=2.3, ambiente=(.36, .36, .70), fuerza=.95, color='#E6E0FF'):
    luces_noche(sol, ambiente, fuerza); bpy.data.objects['Luna'].data.color = lineal(hexa(color))
def piso(x0, x1, y0, y1, mat, huecos=()):
    p = Pieza('piso'); H = {(round(a), round(b)) for a, b in huecos}
    for i in range(math.floor(x0) - 1, math.ceil(x1) + 2):
        for j in range(math.floor(y0) - 1, math.ceil(y1) + 2):
            if (i, j) in H: continue
            bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5); p.pon(bm, mat, T(i, j, 0), uv=lambda co, n: (co.x + .5, co.y + .5))
    o = p.objeto(); hornear_ao([o]); return o
def tinta(mat, color, e=None):
    """tine un material como lo hace el codigo (color y emision)"""
    m = bpy.data.materials.get(mat)
    if not m: return
    c = (*lineal(hexa(color)), 1)
    for n in m.node_tree.nodes:
        if n.type == 'RGB': n.outputs[0].default_value = c
        if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Color'].default_value = c
def copia_tinta(ob, mats, color):
    """para dos parejas de hoyos de distinto color: hace locales los objetos de la instancia y cambia el material"""
    col = ob.instance_collection; nueva = bpy.data.collections.new(col.name + color)
    for o in col.objects:
        q = o.copy(); q.data = o.data.copy(); nueva.objects.link(q)
        for i, m in enumerate(q.data.materials):
            if m and m.name.split('.')[0] in mats:
                k = m.name.split('.')[0] + color; n = bpy.data.materials.get(k)
                if not n: n = m.copy(); n.name = k; tinta(k, color)
                q.data.materials[i] = n
    ob.instance_collection = nueva
def vista(sal, x0, x1, y0, y1, px, lista, suelo='M_SueloFuturo', luces=(), aro='#57F0E0', marco=None, motor='BLENDER_EEVEE_NEXT', bloom=True, **lz):
    limpiar(); Mu.COL.clear(); L = [q.split(',') for q in lista.split(';') if q.strip()]; V.carga({q[0].strip() for q in L})
    for q in L:
        v = [float(t) for t in q[1:]]; x, y, g, z, e = v + [0, 0, 0, 0, 1][len(v):]; Mu.pon(q[0].strip(), x, y, g, z, e)
    if suelo and suelo != 'no': piso(x0, x1, y0, y1, suelo, [(float(q[1]), float(q[2])) for q in L if q[0].strip() in CELDAS])
    luz(**lz); mundo()
    if aro: tinta('M_AroAgujero', aro)
    if marco: tinta('M_MarcoDorado', marco)
    for l in luces: farol(l[0], l[1], l[2], l[3], *([tuple(lineal(hexa(l[4])))] if len(l) > 4 else []))
    camara_oblicua((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, px)
    if bloom: brillo()
    render(sal, motor, 24)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; k = dict(luces=[])
    for q in a[7:]:
        n, v = q.split(':', 1)
        if n == 'luz': v = v.split(','); k['luces'].append([float(t) for t in v[:4]] + v[4:])
        elif n == 'ambiente': k[n] = [float(t) for t in v.split(',')]
        elif n in ('sol', 'fuerza'): k[n] = float(v)
        else: k[n] = v
    vista(a[0], *map(float, a[1:5]), int(a[5]), a[6], **k); print('R13 vista', a[0])
