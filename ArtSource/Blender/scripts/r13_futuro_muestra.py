# -*- coding: utf-8 -*-
"""Tablero de 7x10 de Ruta 3013 con sus alrededores, para comparar con muestra_N126.png. Blender -b -P r13_futuro_muestra.py -- [salida.png] [tablero|entorno]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_futuro_vista import *
from r13_futuro_vista import Mu, V
# cada celda: (losa movil?, pieza, giro[, encima])
L, _ = 1, 0; R0, R9 = ('Via_Recta_F', 0), ('Via_Recta_F', 90); C_ = lambda g: ('Via_Codo_F', g); A_ = lambda g: ('Agujero_F', g); D_ = lambda n: ('Deco_%s_F' % n, 0); G = ('Glorieta_F', 0); V0 = (None, 0)
F = [  # de abajo (sur) hacia arriba (norte)
 [(_, D_('Cristal')), (_, ('Via_Tope_F', 0)), (L, C_(90)), (L, R9), (_, D_('Dron')), (L, C_(270)), (_, D_('Cafeto'))],
 [(_, D_('Cafeto')), (_, R0), (L, V0), (_, D_('Cupula')), (L, R0), (_, A_(90)), (L, C_(270))],
 [(L, C_(90)), (_, C_(90)) if False else (_, C_(0)), (L, R9), (_, C_(270)), (_, D_('Antena')), (L, C_(180)), (L, R0)],
 [(_, ('Rio_F', 0)), (_, ('Rio_B_F', 0)), (_, ('Rio_F', 0)), (_, ('Rio_B_F', 0)), (_, ('Rio_F', 0)), (_, ('Rio_B_F', 0)), (_, ('Rio_F', 0))],
 [(L, R0), (_, C_(0)), (L, R9), (L, C_(180)), (_, D_('Cristal')), (_, G), (_, C_(180))],
 [(_, D_('Cafeto')), (_, A_(180)), (L, C_(0)), (L, V0), (_, D_('Cupula')), (_, R0), (L, R9)],
 [(L, C_(270)), (L, R0), (_, D_('Dron')), (_, R9), (L, C_(90)), (_, A_(180)), (_, D_('Cristal'))],
 [(_, D_('Antena')), (_, A_(90)), (L, R9), (_, G), (L, V0), (L, R0), (L, C_(0))],
 [(L, R0), (L, C_(180)), (_, D_('Cafeto')), (L, R0), (_, D_('Cupula')), (_, ('Via_Cruce_F', 0)), (L, C_(90))],
 [(_, D_('Cristal')), (L, V0), (L, R9), (_, C_(90)), (L, R9), (_, ('Via_Tope_F', 270)), (_, D_('Cafeto'))]]
W, H = 7, 10; AROS = {(5, 1): '#57F0E0', (1, 5): '#57F0E0', (5, 6): '#FF6FD8', (1, 7): '#FF6FD8'}
def tablero():
    obs = []
    for y, fila in enumerate(F):
        for x, (mv, (n, g)) in enumerate(fila):
            if n not in ('Agujero_F', 'Rio_F', 'Rio_B_F'): obs.append(('Suelo', x, y))
            if mv: Mu.pon('Losa_Movil_F', x, y)
            if n: o = Mu.pon(n, x, y, g, .09 if mv else 0, .94 if n.startswith('Deco') else 1)
            if (x, y) in AROS: copia_tinta(o, ('M_AroAgujero',), AROS[x, y])
    for x in (3, 6): Mu.pon('Puente_Rio_F', x, 3)
    Mu.pon('Rio_Boca_F', 6, 3, 0); Mu.pon('Rio_Boca_F', 0, 3, 180)
    for x, y, casa, cierra in ((5, 4, 'Isla_Casita_F', (180, 270)), (3, 7, 'Isla_Casita_B_F', (90, 180))):
        Mu.pon(casa, x, y, 0, .001); [Mu.pon('Glorieta_Cierre_F', x, y, g) for g in cierra]; farol(x, y - .36, .30, .45)
    for x, y, g, e in ((1, 1, 0, 1), (6, 2, 0, 1)): Mu.pon('Paradero_F', x + (.36 if x < 6 else -.36), y + .14, 0, .09 if F[y][x][0] else 0, e); farol(x + .42, y - .02, .30, .35)
    for x, y in ((2, 4), (2, 7)): Mu.pon('Pieza_F', x, y, 0, .34)
    Mu.pon('Bus_Orbita' if 'Bus_Orbita' in Mu.COL else 'Bus_Ruta13', 1, 0, 0, .014, .82); Mu.pon('Pin_Meta', 5, 9.05, 0, .03)
def entorno(mw):
    rnd = random.Random(11); cx, cy = (W - 1) / 2, (H - 1) / 2; w, h = W / 2, H / 2; R_ = rnd.uniform; P = lambda n, x, z, r=0, e=1, y=0: Mu.pon(n, cx + x, cy + z, r, y, e); tope = min(w - .5, mw - 1.1 * .96); casa = max(-tope, min(tope, 5 - cx))
    P('Terminal_F', casa, h + .62, 0, .96); [farol(cx + casa + s * .55, cy + h + .62 - .45, .55, 1.5) for s in (-1, 1)]
    for i in range(5): P('Loma_F', -mw * 1.1 + i * mw * .55 + R_(-.3, .3), h + 2.1 + R_(0, .5) + (i % 2) * .55, R_(-25, 25), R_(1, 1.5), -.15)
    for i in range(5):
        x = R_(-mw, mw); x = casa + math.copysign(R_(1.05, 1.6), x - casa) if abs(x - casa) < 1 else x; P(('Palma_Luz_A_F', 'Torre_F', 'Palma_Luz_B_F')[i % 3], x, h + R_(.5, 1.5), 0 if i % 3 == 1 else R_(0, 360), R_(.75, 1))
    m = mw - w; B = ['Deco_Cupula_F', 'Deco_Cristal_F', 'Deco_Antena_F', 'Deco_Cafeto_F', 'Deco_Dron_F']
    if m > .45: P('Cascada_F', -w - min(m * .75, 1), h * .35, 0, max(.7, min(1.15, m)))
    for s in (-1, 1):
        z = -h - .5
        while z < h:
            if not (s < 0 and m > .45 and z > -h * .25): P(rnd.choice(B), s * (w + R_(.34, max(.4, m))), z, R_(-40, 40), R_(.75, 1.05))
            z += R_(.5, .9)
    x = -mw
    while x < mw: P(rnd.choice(B), x, -h - R_(.45, .9), R_(-40, 40), R_(.8, 1.1)); x += R_(.45, .8)
    P('Cafeto_Grande_F', mw * .93, -h - 1.15, 20, 1.1); P('Cafeto_Grande_F', -mw * .98, -h - 1.3, 200, .95)
def bruma(y0, y1, color):
    """neblina hacia el norte, como la del juego: se suma segun la y del mundo"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; sal = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not sal or not sal.inputs[0].links: continue
        de = sal.inputs[0].links[0].from_socket; ge = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); em = nt.nodes.new('ShaderNodeEmission'); mi = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(ge.outputs['Position'], sp.inputs[0]); nt.links.new(sp.outputs['Y'], mr.inputs[0]); mr.inputs[1].default_value = y0; mr.inputs[2].default_value = y1; mr.inputs[4].default_value = .94; em.inputs[0].default_value = (*lineal(hexa(color)), 1); nt.links.new(mr.outputs[0], mi.inputs[0]); nt.links.new(de, mi.inputs[1]); nt.links.new(em.outputs[0], mi.inputs[2]); nt.links.new(mi.outputs[0], sal.inputs[0])
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; sal = a[0] if a else RENDERS + '/muestra_futuro.png'; modo = a[1] if len(a) > 1 else 'tablero'; limpiar(); Mu.COL.clear()
    V.carga({n for f in F for _, (n, g) in f if n} | {'Losa_Movil_F', 'Puente_Rio_F', 'Rio_Boca_F', 'Glorieta_Cierre_F', 'Isla_Casita_F', 'Isla_Casita_B_F', 'Paradero_F', 'Pieza_F', 'Pin_Meta', 'Bus_Orbita', 'Bus_Ruta13'} | ({'Terminal_F', 'Loma_F', 'Palma_Luz_A_F', 'Palma_Luz_B_F', 'Torre_F', 'Cascada_F', 'Cafeto_Grande_F', 'Deco_Cupula_F', 'Deco_Cristal_F', 'Deco_Antena_F', 'Deco_Cafeto_F', 'Deco_Dron_F'} if modo != 'tablero' else set()))
    tablero(); hu = [(x, y) for y, f in enumerate(F) for x, (_, (n, g)) in enumerate(f) if n in CELDAS]; mw = W / 2 + (.25 if modo == 'tablero' else .80)
    if modo == 'tablero': piso(-1, W, -1, H, 'M_SueloFuturo', hu)
    else: piso(-3, W + 2, -4, H + 5, 'M_SueloFuturo', hu); entorno(mw)
    luz(); mundo(); 
    if modo == 'tablero': camara_oblicua((W - 1) / 2, (H - 1) / 2 + .12, W + .5, H + .9, 1290)
    else: bruma(H + .2, H + 3.1, '#2A1F6E'); camara_oblicua((W - 1) / 2, (H - 1) / 2 + .45, mw * 2, mw * 2 * 2.0, 1200)
    brillo(); render(sal, 'BLENDER_EEVEE_NEXT', 32); print('R13 muestra', sal)
