# -*- coding: utf-8 -*-
"""Renders de muestra con la camara oblicua del juego. Uso: Blender -b -P r13_muestra.py -- escena [escena...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
COL = {}
def cargar():
    for b in ('R13_Carretera', 'R13_Deco', 'R13_Bus') + tuple(sorted(f[:-6] for f in os.listdir(BLEND) if f.startswith('R13_F2_') and f.endswith('.blend'))):
        r = f'{BLEND}/{b}.blend'
        if not os.path.exists(r): continue
        with bpy.data.libraries.load(r, link=False) as (de, a): a.collections = [c for c in de.collections]
        for c in a.collections: COL[c.name] = c
def pon(n, x, y, rot=0, z=0, e=1):
    if n not in COL: print('falta', n); return
    o = bpy.data.objects.new(n, None); o.instance_type = 'COLLECTION'; o.instance_collection = COL[n]; o.matrix_world = T(x, y, z) @ R('Z', -rot) @ S(e); bpy.context.scene.collection.objects.link(o); return o

# mascara N=1 E=2 S=4 O=8 -> (pieza, giro horario)
def pieza(m):
    t = {5: ('Via_Recta', 0), 10: ('Via_Recta', 90), 3: ('Via_Codo', 0), 6: ('Via_Codo', 90), 12: ('Via_Codo', 180), 9: ('Via_Codo', 270), 1: ('Via_Tope', 0), 2: ('Via_Tope', 90), 4: ('Via_Tope', 180), 8: ('Via_Tope', 270), 15: ('Via_Cruce', 0)}
    return t.get(m)

def tablero(idn, fondo=True):
    L = {n['id']: n for n in json.load(open(RAIZ + '/Data/datos/niveles.json'))}; n = L[idn]; w, h = n['ancho'], n['alto']; rnd = random.Random(7); decos = ['Deco_Cafetal_A', 'Deco_Roca_A', 'Deco_Flores', 'Deco_Arbol', 'Deco_Casita', 'Deco_Roca_B', 'Deco_Cafetal_B', 'Deco_Derrumbe']; k = 0
    luces_noche()
    for i, m in enumerate(n['mascaras']):
        x = i % w; y = h - 1 - i // w; mv = i in n['moviles']; pu = i in n['puentes']
        if not pu: pon('Suelo_Fijo', x, y)
        if mv: pon('Losa_Movil', x, y)
        z = .09 if mv else 0
        if m == 0: d = decos[k % len(decos)]; k += 1; pon(d, x, y); 
        elif pu: pon('Puente_Madera', x, y, 0 if m == 5 else 90)
        else: q = pieza(m); pon(q[0], x, y, q[1], z)
        if m == 0 and d == 'Deco_Casita': farol(x + .05, y - .45, .35, 1.0)
        if i in n['paradas']: pon('Parada', x - .33, y + .22, 0, z); farol(x - .2, y + .1, .35, 1.0)
        if i == n['salida']: pon('Bus_Ruta13', x, y, {1: 0, 2: 90, 4: 180, 8: 270}[m], .014, .82); farol(x + .6, y, .2, .5)
        if i == n['meta']: pon('Pin_Meta', x, y + .05, 0, z + .03); 
    for x in range(-1, w + 1):
        for y in (-1, h): pon('Suelo_Fijo', x, y)
    for y in range(h): pon('Suelo_Fijo', -1, y); pon('Suelo_Fijo', w, y)
    return w, h

def suelo(x0, x1, y0, y1):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1): pon('Suelo_Fijo', x, y)

def alrededores(w, h, mw):
    """misma colocacion que Ambiente.cs, con el tablero centrado en ((w-1)/2, (h-1)/2)"""
    rnd = random.Random(5); cx, cy = (w - 1) / 2, (h - 1) / 2; W, H = w / 2, h / 2; R_ = rnd.uniform; P = lambda n, x, z, r=0, e=1, y=0: pon(n, cx + x, cy + z, r, y, e)
    casa = W - .85; P('Terminal', casa, H + .62, 0, 1.0); 
    for s in (-1, 1): farol(cx + casa + s * .55, cy + H + .62 - .45, .55, 1.6)
    for i in range(5): P('Loma', -mw * 1.1 + i * mw * .55, H + 2.1 + (i % 2) * .55, R_(-25, 25), R_(1.0, 1.5), -.15)
    for i in range(6):
        x = R_(-mw, mw); x = casa - 1.3 - R_(0, .5) if abs(x - casa) < 1 else x; P('Palma_Cera_' + 'ABC'[i % 3], x, H + R_(.5, 1.5), R_(0, 360), R_(.75, 1))
    m = mw - W; P('Risco_Cascada', -W - min(m * .75, 1), H * .35, 0, max(.7, min(1.15, m))); B = ['Deco_Cafetal_A', 'Deco_Cafetal_B', 'Deco_Roca_A', 'Deco_Flores', 'Roca_Grande', 'Deco_Arbol']
    for s in (-1, 1):
        z = -H - .5
        while z < H:
            x = s * (W + R_(.34, max(.4, m)))
            if not (s < 0 and z > -H * .25): P(rnd.choice(B), x, z, R_(-40, 40), R_(.75, 1.05))
            z += R_(.5, .9)
    x = -mw
    while x < mw: P(rnd.choice(B), x, -H - R_(.45, .9), R_(-40, 40), R_(.8, 1.1)); x += R_(.45, .8)
    P('Cafeto_Grande', mw * .93, -H - 1.15, 20, 1.1); P('Cafeto_Grande', -mw * .98, -H - 1.3, 200, .95)

def escena(nom):
    limpiar(); COL.clear(); cargar(); bpy.context.scene['x'] = 1; px = 1000
    if nom.startswith('N') or nom.startswith('X'):
        w, h = tablero(nom); camara_oblicua((w - 1) / 2, (h - 1) / 2 + .12, w + .5, h + .9, 1290 if w > 4 else 1000)
    elif nom == 'kit':
        luces_noche(); G = [('Via_Recta', 0, 0), ('Via_Codo', 0, 1), ('Via_Tope', 0, 0), ('Via_Cruce', 0, 1), ('Via_Cruce', 90, 0), ('Puente_Madera', 0, 0), ('Puente_Madera', 90, 0), ('Deco_Rio', 0, 0)]
        for i, (a, r, mv) in enumerate(G):
            x = i % 4; y = 1 - i // 4
            if 'Pue' not in a and 'Rio' not in a: pon('Suelo_Fijo', x, y)
            if mv: pon('Losa_Movil', x, y)
            pon(a, x, y, r, .09 if mv else 0)
        camara_oblicua(1.5, .56, 4.05, 2.15, 1500)
    elif nom == 'fase2':
        luces_noche(2.0, (.26, .34, .58), .8); suelo(-4, 9, -3, 7)
        for n, x, y, r, e in (('Terminal', 0, 3.0, 0, 1), ('Loma', 3.6, 4.0, 0, 1.0), ('Risco_Cascada', 6.1, 2.2, 0, 1), ('Palma_Cera_A', -1.9, 2.6, 0, 1), ('Palma_Cera_B', 1.65, 2.4, 0, 1), ('Palma_Cera_C', 7.6, 1.9, 0, 1), ('Cafeto_Grande', -1.1, .55, 0, 1), ('Roca_Grande', .7, .55, 0, 1), ('Farol', 1.7, .4, 0, 1), ('Cerca', 2.6, .5, 0, 1), ('Cerca', 3.6, .5, 0, 1), ('Puente_Roto', 3.0, 1.35, 0, .85)): pon(n, x, y, r, 0, e)
        for s_ in (-1, 1): farol(.52 * s_, 2.55, .60, 1.6)
        farol(1.7, .34, .86, 1.2); camara_oblicua(2.75, 2.35, 10.9, 5.6, 2180)
    elif nom == 'esc5' or nom == 'esc7':
        w, h = (5, 7) if nom == 'esc5' else (7, 9); idn = next(n['id'] for n in json.load(open(RAIZ + '/Data/datos/niveles.json')) if n['ancho'] == w and n['alto'] == h); mw = w / 2 + (.95 if w == 5 else .55); suelo(-3, w + 2, -4, h + 4); tablero(idn); alrededores(w, h, mw); bpy.data.objects['Luna'].data.energy = 1.7; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .7
        camara_oblicua((w - 1) / 2, (h - 1) / 2 + .45, mw * 2, mw * 2 * 2.0, 1200)
    elif nom == 'deco':
        luces_noche(); G = ['Deco_Cafetal_A', 'Deco_Cafetal_B', 'Deco_Roca_A', 'Deco_Roca_B', 'Deco_Flores', 'Deco_Arbol', 'Deco_Casita', 'Deco_Derrumbe', 'Pin_Meta', 'Parada']
        for i, a in enumerate(G): x = i % 5; y = 1 - i // 5; pon('Suelo_Fijo', x, y); pon(a, x, y - (.2 if i > 7 else 0)); 
        farol(1.05, -.45, .35, 1.0); camara_oblicua(2, .62, 5.05, 2.3, 1600)
    elif nom == 'bus':
        luces_noche()
        for i, r in enumerate((90, 270, 0, 180)):
            x = (i % 2) * 1.35; y = 1.1 - (i // 2) * 1.25
            for a in (0, 1): pon('Suelo_Fijo', x - .5 + a, y); pon('Suelo_Fijo', x - .5 + a, y + 1 if i < 2 else y - 1)
            pon('Bus_Ruta13', x, y, r, .014)
        camara_oblicua(.67, .62, 2.6, 2.75, 1300)
    render(f'{RENDERS}/muestra_{nom}.png', muestras=32)

if __name__ == '__main__':
    for e in sys.argv[sys.argv.index('--') + 1:]: escena(e); print('R13 render', e, flush=True)
