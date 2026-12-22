# -*- coding: utf-8 -*-
"""Comprueba cada FBX entregado: coordenadas crudas del archivo (lo que lee Unity) y reimportacion en Blender."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from io_scene_fbx import parse_fbx
mats = json.load(open(ARTE + '/materiales.json')); mal = []
def nodo(e, n): return next((x for x in e.elems if x.id == n), None)
def crudo(ruta):
    """{objeto: (puntos en ejes de Unity, loc, rot, esc)}: Unity lee x = -fbx.x, y, z"""
    r, _ = parse_fbx.parse(ruta); gs = {x.id.decode(): x for x in r.elems}; O = gs['Objects']; geo = {}; mod = {}; co = []
    for e in O.elems:
        if e.id == b'Geometry': v = np.array(nodo(e, b'Vertices').props[0]).reshape(-1, 3); geo[e.props[0]] = v
        if e.id == b'Model':
            P = {p.props[0].decode(): p.props[4:] for p in nodo(e, b'Properties70').elems}; mod[e.props[0]] = (e.props[1].split(b'\x00')[0].decode(), P.get('Lcl Translation', (0, 0, 0)), P.get('Lcl Rotation', (0, 0, 0)), P.get('Lcl Scaling', (1, 1, 1)))
    for c in gs['Connections'].elems: co.append(c.props[1:3])
    S = {p.props[0].decode(): p.props[4] for p in nodo(gs['GlobalSettings'], b'Properties70').elems if len(p.props) > 4}; u = S['UnitScaleFactor'] / 100; out = {}
    for a, b in co:
        if a in geo and b in mod: n, t, ro, es = mod[b]; v = geo[a] * np.array(es) * u + np.array(t) * u; v = v * (-1, 1, 1); out[n] = (v, np.array(t) * u * (-1, 1, 1), ro, np.array(es) * u)
    return out, S
tot = {}
for f in sorted(os.listdir(MOD)):
    if not f.endswith('.fbx'): continue
    n = f[:-4]; C, S = crudo(f'{MOD}/{f}'); V = np.vstack([v for k, (v, *_) in C.items()]); lo, hi = V.min(0), V.max(0)
    for k, (v, t, ro, es) in C.items():
        if max(abs(x) for x in ro) > 1e-3: mal.append(f'{n}/{k}: rotacion {ro}')
        if np.abs(es - 1).max() > 1e-4: mal.append(f'{n}/{k}: escala {es}')
    limpiar(); bpy.ops.import_scene.fbx(filepath=f'{MOD}/{f}'); t = 0
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        t += triangulos(o)
        if not o.data.color_attributes: mal.append(f'{n}/{o.name}: sin color de vertice')
        else:
            c = o.data.color_attributes[0]; a = np.empty(len(c.data) * 4, np.float32); c.data.foreach_get('color_srgb', a); a = a.reshape(-1, 4)[:, 0]
            if 'Contacto' not in o.name and (a.min() < .10 or a.max() < .8): mal.append(f'{n}/{o.name}: AO rara {a.min():.2f}..{a.max():.2f}')
        bm = bmesh.new(); bm.from_mesh(o.data); vis = set(); bm.verts.ensure_lookup_table()      # piezas cerradas con volumen negativo = normales al reves
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); inv = 0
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
                if vol < -1e-9: inv += 1
        bm.free()
        if inv: mal.append(f'{n}/{o.name}: {inv} piezas cerradas del reves')
        if not o.data.uv_layers: mal.append(f'{n}/{o.name}: sin UV')
        for m in o.data.materials:
            if m is None or m.name.split('.')[0] not in mats: mal.append(f'{n}/{o.name}: material {m}')
    tot[n] = t; print(f'R13 {n:16s} {t:5d} tri  x[{lo[0]:+.3f} {hi[0]:+.3f}] y[{lo[1]:+.3f} {hi[1]:+.3f}] z[{lo[2]:+.3f} {hi[2]:+.3f}]  {", ".join(C)}')
    if n.startswith('Via_') or n == 'Puente_Madera':          # bocas: perfil en cada arista usada, en ejes de Unity
        P = np.vstack([v for k, (v, *_) in C.items() if k not in ('Contacto', 'Rio', 'Agua', 'Espuma', 'Tapa_E', 'Tapa_O')]); masc = {'Via_Recta': 5, 'Via_Codo': 3, 'Via_Tope': 1, 'Via_Cruce': 15, 'Puente_Madera': 5}[n]
        for b, eje, sg, nom in ((1, 2, 1, 'N'), (2, 0, 1, 'E'), (4, 2, -1, 'S'), (8, 0, -1, 'O')):
            q = P[np.abs(P[:, eje] - .5 * sg) < 1e-4]; hay = len(q) > 2
            if hay != bool(masc & b): mal.append(f'{n}: boca {nom} {"sobra" if hay else "falta"}')
            if hay:
                l = q[:, 2 - eje]; per = sorted({(round(abs(a), 4), round(h, 4)) for a, h in zip(l, q[:, 1])}); ref = globals().setdefault('REF', per)
                if abs(l.min() + l.max()) > 1e-4 or abs(l.max() - .2) > 2e-3: mal.append(f'{n}: boca {nom} {l.min():.4f}..{l.max():.4f}')
                d = max(min(math.hypot(a - c, h - e) for c, e in ref) for a, h in per)
                if d > 2e-3: mal.append(f'{n}: perfil de la boca {nom} difiere {d:.4f}')
    if n == 'Bus_Ruta13':
        for k in ('Rueda_DI', 'Rueda_DD', 'Rueda_TI', 'Rueda_TD'): v, t0, *_ = C[k]; print('R13   pivote', k, t0.round(4), 'centro malla', ((v.min(0) + v.max(0)) / 2).round(4))
        print('R13   faros z medio', C['Faros'][0][C['Faros'][0][:, 2] > 0].mean(0).round(3), 'equipaje', C['Equipaje'][0].mean(0).round(3)); t < 6001 or mal.append(f'bus {t} triangulos')
    if n.startswith('Deco') and hi[1] > .8: mal.append(f'{n}: altura {hi[1]:.3f}')
    if n == 'Casita' or n == 'Deco_Casita': pass
P, _ = crudo(f'{MOD}/Parada.fbx'); print('R13 ejes del archivo', {k: S[k] for k in ('UpAxis', 'UpAxisSign', 'FrontAxis', 'FrontAxisSign', 'CoordAxis', 'CoordAxisSign', 'UnitScaleFactor')})
sin = [k for k in mats if k != '_nota' and any(mats[k].get(q) and not os.path.exists(f'{TEX}/{mats[k][q]}') for q in ('textura', 'normal', 'texturaEmision'))]
print('R13 materiales con textura ausente:', sin); print('R13 PROBLEMAS:', len(mal)); [print('R13  -', x) for x in mal]
