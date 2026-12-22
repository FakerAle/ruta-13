# -*- coding: utf-8 -*-
"""Comprueba los FBX _F tal como los lee Unity: bocas de la via iguales a las de siempre, triangulos frente al original, oclusion, normales, uv y materiales."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
mats = json.load(open(ARTE + '/materiales.json')); mal = []
PAR = {'Isla_Casita_F': 'Isla_Casita_A', 'Isla_Casita_B_F': 'Isla_Casita_B', 'Isla_Casita_C_F': 'Isla_Casita_C', 'Isla_Holo_F': 'Isla_Fuente', 'Pieza_F': 'Hoja', 'Agujero_F': 'Via_Cruce', 'Deco_Cupula_F': 'Deco_Arbol', 'Deco_Cristal_F': 'Deco_Roca_A', 'Deco_Antena_F': 'Deco_Roca_A', 'Deco_Cafeto_F': 'Deco_Cafetal_A', 'Deco_Dron_F': 'Frailejon_A', 'Palma_Luz_A_F': 'Palma_Cera_A', 'Palma_Luz_B_F': 'Palma_Cera_B', 'Torre_F': 'Casa_Correo', 'Cascada_F': 'Risco_Cascada'}
def lee(n):
    limpiar(); bpy.ops.import_scene.fbx(filepath=f'{MOD}/{n}.fbx'); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Contacto')]
def bocas(obs):
    d = {}
    for o in obs:
        if o.name in ('Agua', 'Espuma', 'Remolino'): continue
        vm = {p.material_index for p in o.data.polygons}; 
        for p in o.data.polygons:
            m = o.data.materials[p.material_index].name.split('.')[0]
            if m not in ('M_Asfalto', 'M_Bordillo', 'M_ViaFuturo', 'M_PerlaFuturo', 'M_LuzVia'): continue
            for i in p.vertices:
                v = o.matrix_world @ o.data.vertices[i].co
                for nom, a, l, s in (('S', v.y, v.x, 1), ('N', v.y, v.x, -1), ('O', v.x, v.y, 1), ('E', v.x, v.y, -1)):
                    if abs(a - .5 * s) < 1e-4 and abs(l) < .21: d.setdefault(nom, set()).add((round(abs(l), 3), round(v.z, 3)))
    return d
for f in sorted(os.listdir(MOD)):
    if not f.endswith('_F.fbx'): continue
    n = f[:-4]; o0 = PAR.get(n, n[:-2]); t0 = None; b0 = {}
    if os.path.exists(f'{MOD}/{o0}.fbx'): q = lee(o0); t0 = sum(map(triangulos, q)); b0 = bocas(q)
    q = lee(n); t = sum(map(triangulos, q)); b = bocas(q); print(f'R13 {n:20s} {t:6d} tri | {o0:16s} {t0}  hijos {[o.name for o in q]}')
    if n.startswith(('Via_', 'Glorieta_F', 'Puente_')) or n == 'Agujero_F':
        r = b0 if n != 'Agujero_F' else None
        if r is None: lee('Via_Tope'); r = bocas([o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'Contacto'])
        if set(b) != set(r): mal.append(f'{n}: bocas {sorted(b)} y el original {sorted(r)}')
        for k in set(b) & set(r):
            d = max(min(math.hypot(a - c, h - e) for c, e in r[k]) for a, h in b[k])
            if d > .0021: mal.append(f'{n}: la boca {k} difiere {d:.4f}')
        q = lee(n)
    for o in q:
        me = o.data
        if not me.uv_layers: mal.append(f'{n}/{o.name}: sin uv')
        if not me.color_attributes: mal.append(f'{n}/{o.name}: sin color de vertice')
        else: a = np.empty(len(me.color_attributes[0].data) * 4, np.float32); me.color_attributes[0].data.foreach_get('color_srgb', a); a = a[::4]; (a.max() < .8) and mal.append(f'{n}/{o.name}: oclusion {a.min():.2f}..{a.max():.2f}')
        for m in me.materials:
            if m is None or m.name.split('.')[0] not in mats: mal.append(f'{n}/{o.name}: material {m}')
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); vis = set(); inv = []
        for f0 in bm.faces:
            if f0 in vis: continue
            pila = [f0]; isla = []; vis.add(f0)
            while pila:
                g = pila.pop(); isla.append(g)
                for e in g.edges:
                    for h in e.link_faces:
                        if h not in vis: vis.add(h); pila.append(h)
            if len(isla) > 11 and all(len(e.link_faces) == 2 for g in isla for e in g.edges):
                c0 = isla[0].verts[0].co.copy(); vol = sum((g.verts[0].co - c0).dot((g.verts[i].co - c0).cross(g.verts[i + 1].co - c0)) for g in isla for i in range(1, len(g.verts) - 1))
                if vol < -1e-9: inv.append(me.materials[isla[0].material_index].name)
        bm.free()
        if inv: mal.append(f'{n}/{o.name}: {len(inv)} piezas cerradas del reves {sorted(set(inv))}')
for k, v in mats.items():
    if k != '_nota':
        for q in ('textura', 'normal', 'texturaEmision'):
            if v.get(q) and not os.path.exists(f'{TEX}/{v[q]}'): mal.append(f'{k}: falta {v[q]}')
print('R13 PROBLEMAS:', len(mal)); [print('R13  -', x) for x in mal]
