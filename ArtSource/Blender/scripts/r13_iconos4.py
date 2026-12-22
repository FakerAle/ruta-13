# -*- coding: utf-8 -*-
"""Iconos de la 1.1.0: los tres Elementos, la energia, el video gratis, el regalo, el paquete de mejoras y los tres buses juntos.
Mismo encuadre, luz y acabado que r13_iconos.py. Uso: Blender -b -P r13_iconos4.py -- Candela Energia Elementos ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r13_iconos as I
from r13_iconos import *
from r13_base import *
HALO = {'Candela': '#FF8A2A', 'Aguacero': '#5AE0FF', 'Centella': '#B08AFF'}
def _bus(n):
    def f(): s = bpy.context.scene; I.trae('R13_BusFino', R('Z', 180)); ref = [o for o in s.objects if o.type == 'MESH']; I.trae(f'R13_Bus_{n}_Fino', R('Z', 180)); return dict(az=-38, el=13, halo=(HALO.get(n, '#FFC860'), 20, .30), llenado=.92, ref=ref)
    return f
RAYO = [(.30, 1.02), (-.66, -.16), (-.10, -.16), (-.34, -1.02), (.68, .24), (.12, .24)]
def azul_rayo(): return im('rayo azul', '#38C6FF', .0, .20, 1, '#18A8FF', .55, 0)
def rayo(M, k=1.0, g=.46, mat=None):
    P = [(x * k, y * k) for x, y in RAYO]; puf(redondea(P, .075 * k), g * k, mat or azul_rayo(), M, .018 * max(k, .45), round(26 * max(k, .5)))
def Energia():
    rayo(Vf); P = [(x * .56 + .01, y * .60) for x, y in RAYO]; puf(redondea(P, .05), .16, im('rayo claro', '#8CE6FF', 0, .25, .8, '#48CCFF', .55, 0), Vf @ T(0, 0, .43), .014, 22)      # corazon claro: se lee a 78 px
    return dict(az=-12, el=8, llenado=.97)
def visto(M, k=1.0):
    """sello verde con visto bueno"""
    pet = [((.74 + .05 * math.cos(a * 12)) * math.cos(a) * k, (.74 + .05 * math.cos(a * 12)) * math.sin(a) * k) for a in (2 * math.pi * i / 144 for i in range(144))]
    placa(pet, .20 * k, .06 * k, im('menta', MENTA, .0, .25, .9, '#0FA860', .30), M); puf(redondea([(-.44 * k, .04 * k), (-.28 * k, .20 * k), (-.10 * k, .01 * k), (.30 * k, .40 * k), (.46 * k, .24 * k), (-.10 * k, -.32 * k)], .04 * k), .20 * k, im('blanco', '#FFFFFF', 0, .25, .8, '#FFF3DA', .35), M @ T(-.01, -.03 * k, .14 * k), .016, 14)
def VideoLibre():
    f = I.Video(); visto(Vf @ T(.70, -.66, .34), .62); return f
def lazo(M, mat, k=1.0):
    """mono de regalo: dos orejas, nudo y dos puntas"""
    for s in (-1, 1):
        P = [(0, 0, 0), (s * .16, -.10, .16), (s * .42, -.12, .30), (s * .62, -.02, .20), (s * .56, .10, .06), (s * .30, .08, .02), (0, 0, 0)]; tubo([(x * k, y * k, z * k) for x, y, z in suave(P, 8)], .085 * k, mat, M, 14)
        P = [(0, -.04, .02), (s * .16, -.22, .06), (s * .30, -.42, .02), (s * .46, -.52, .06)]; tubo([(x * k, y * k, z * k) for x, y, z in suave(P, 8)], .070 * k, mat, M, 14)
    malla(esfera(.15 * k, 32, (1.1, .9, .9)), mat, M @ T(0, -.02 * k, .06 * k))
def Regalo():
    ro, ci = im('regalo', '#F0323C', 0, .32, .7, '#C00A1C', .16), im('cinta regalo', '#FFC42E', .35, .26, .6, '#FF9A10', .18); W, H = 1.62, 1.02
    caja(W, W * .92, H, .08, ro, T(0, 0, H / 2)); caja(.34, W * .92 + .05, H + .01, .03, ci, T(0, 0, H / 2)); caja(W + .05, .34, H + .01, .03, ci, T(0, 0, H / 2))
    M = T(0, 0, H + .15) @ R('Y', 0); caja(W + .16, W * .92 + .16, .30, .07, im('tapa regalo', '#FF4A50', 0, .30, .8, '#D01020', .18), M); caja(.36, W * .92 + .21, .31, .03, ci, M); caja(W + .21, .36, .31, .03, ci, M); lazo(M @ T(0, -.10, .22) @ R('X', 14), ci, 1.12)
    for x, y, g, s, r in ((-.98, -.98, 0, 0, .34), (-.55, -1.16, 8, 30, .34), (1.00, -1.02, 66, 16, .36), (.52, -1.22, 0, 10, .32)): moneda(T(x, y, r * .13 + (r * .92 if g > 40 else 0)) @ R('Z', s) @ R('X', g), r, r * .26)
    return dict(az=-24, el=17)
def farolito(M, k=1.0):
    """linterna de mano, encendida"""
    p = lambda P: [(x * k, z * k) for x, z in P]; malla(bm_torno(p([(0, -.52), (.13, -.52), (.15, -.48), (.15, .10), (.24, .26), (.27, .30), (.27, .46), (.23, .46)]), 40), im('linterna', '#23A89F', .1, .28, .8, '#0E7A78', .16), M, ang=45); malla(bm_torno(p([(.155, -.30), (.17, -.28), (.17, -.22), (.155, -.20)]), 40), oro(), M); malla(bm_torno(p([(.255, .40), (.29, .42), (.29, .49), (.25, .50)]), 40), oro(), M); malla(bm_torno(p([(0, .47), (.24, .44)]), 40), im('foco linterna', '#FFF2C0', 0, .2, .5, '#FFD873', 4.0, 0), M, ang=180)
def Mejoras():
    """morral de lona repleto: linterna, monedas, rayo y flecha de giro"""
    lo, cu, lo2 = im('lona', '#D8662A', 0, .55, .35, '#A03208', .14, .8), im('cuero', '#7A4522', 0, .45, .4, None, .08, .8), im('lona clara', '#EE8436', 0, .55, .35, '#B84410', .14, .8)
    W, D, H = 1.66, .95, 1.20; malla(bm_caja(W, D, H), lo, T(0, 0, H / 2), .26, 7); caja(W * .74, .22, .62, .10, lo2, T(0, -D / 2 - .06, .40), 6)              # cuerpo y bolsillo
    P = [(-.62, .26), (.62, .26), (.62, -.10), (.50, -.24), (-.50, -.24), (-.62, -.10)]; placa(redondea(P, .10)[::-1], .08, .03, cu, T(0, -D / 2 - .18, .62) @ R('X', 82) @ T(0, 0, 0))
    placa(redondea([(-.12, -.13), (.12, -.13), (.12, .13), (-.12, .13)], .04), .06, .02, oro(), T(0, -D / 2 - .235, .50) @ R('X', 90))
    for s in (-1, 1): tubo(suave([(s * .52, -D / 2 + .02, 1.14), (s * .55, -D / 2 - .06, .95), (s * .56, -D / 2 - .07, .70), (s * .56, -D / 2 - .03, .20)], 6), .065, cu, None, 12); placa([redondea([(-.12, -.10), (.12, -.10), (.12, .10), (-.12, .10)], .04), redondea([(-.065, -.045), (.065, -.045), (.065, .045), (-.065, .045)], .02)[::-1]], .06, .02, oro(), T(s * .56, -D / 2 - .10, .86) @ R('X', 90))
    malla(bm_tubo([(x * .74, y * .40, 0) for x, y in circulo(1.0, 64)], .085, 14, True), cu, T(0, 0, 1.17)); placa(redondea([(-.70, -.36), (.70, -.36), (.70, .36), (-.70, .36)], .3, 12), .04, .01, im('hueco', '#20100A', 0, .8, 0), T(0, 0, 1.10))
    farolito(T(-.50, .02, 1.42) @ R('Y', -20) @ R('X', 8), .98); rayo(T(-.02, .02, 1.88) @ R('Y', -4) @ Vf, .60, .46)
    m = im('amarillo', '#FFC22E', .0, .25, .9, '#FF9A10', .16); puf(flecha(.36, .105, 215, -8, .24, .33), .24, m, T(.64, -.04, 1.72) @ R('Y', 8) @ Vf, .014, 34)
    rnd = random.Random(4)
    for x, y, z in ((-.30, -.27, 1.20), (.02, -.30, 1.24), (.34, -.27, 1.21), (.60, -.16, 1.18), (-.60, -.18, 1.17), (.18, -.10, 1.30), (-.14, -.08, 1.30)): moneda(T(x, y, z) @ R('Z', rnd.uniform(0, 360)) @ R('X', rnd.uniform(20, 48)), .22, .06)
    for x, y, g, s, r in ((-.98, -.72, 0, 0, .30), (1.00, -.70, 64, 14, .32)): moneda(T(x, y, r * .13 + (r * .92 if g else 0)) @ R('Z', s) @ R('X', g), r, r * .26)
    return dict(az=-14, el=14, halo=('#FFD070', 22, .26), llenado=.94)
def Elementos():
    """los tres juntos: Candela delante, Aguacero y Centella a los lados. 1024 x 640"""
    for n, x, y, g in (('Aguacero', -.44, .46, 14), ('Centella', .66, -.05, -56), ('Candela', -.13, -.27, -14)): I.trae(f'R13_Bus_{n}_Fino', T(x, y, 0) @ R('Z', 180 + g))
    return dict(az=-26, el=14, halo=('#FFB070', 30, .30), llenado=.93)
for f in (Energia, VideoLibre, Regalo, Mejoras, Elementos): I.ICONOS[f.__name__] = f
I.GRANDES['Elementos'] = 1024
def recorta(n, w, h): a = leer_png(f'{I.ICO}/{n}.png'); k = (a.shape[0] - h) // 2; guardar_png(f'{I.ICO}/{n}.png', a[k:k + h, :w])
if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--') + 1:]:
        if n in HALO: n = 'Bus_' + n; I.ICONOS[n] = _bus(n[4:])
        I.hace(n)
        if n == 'Elementos': recorta(n, 1024, 640)
