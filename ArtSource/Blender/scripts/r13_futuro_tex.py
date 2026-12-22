# -*- coding: utf-8 -*-
"""Ruta 3013: texturas del Eje Cafetero en el ano 3013. Uso: Blender -b -P r13_futuro_tex.py -- [nombres]
Suelo = pasto violeta con curvas de nivel de luz (repite cada 3 celdas, uv del mundo); losa = baldosa hidraulica de la casa de la abuela, hecha de ceramica fria;
via = vidrio indigo; vacio = rio de noche estrellada que corre hacia el este (u)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_base import *
from r13_texturas import ruido, desenfoque, worley, sm, mez, rampa, normal_de, saca
from r13_suelos import pasto
CEL = 3                                                   # celdas que cubre la textura del suelo

def plano(h, c): return np.broadcast_to(hexa(h), c.shape)
def gris(c): return c @ np.array([.299, .587, .114])
def SueloFuturo(n=1024):
    """pasto de 3013: indigo y violeta, con puntas turquesa; encima, curvas de nivel finas como las de un mapa y florecitas de cafe que alumbran"""
    C, N = pasto('SueloFuturo', ('#343F88', '#42408E', '#2E4A8E', '#4A4694', '#2C5E8C', '#5C4C98'), [.28, .22, .22, .14, .10, .04], '#201F50', '#38407F', 71, 4300, (.015, .032), (.0030, .0050), (.45, .95), 1.1, (7, 13), .68, n)
    x = np.mgrid[0:n, 0:n][1]
    h = ruido(n, 3.4, 77, 1, 5); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; pas = .46; d = np.abs(h / pas - np.round(h / pas)) * pas / np.maximum(np.hypot(gx, gy), 1e-4)
    vive = sm(-.9, .6, ruido(n, 2.8, 78, 1, 4)); li = sm(1.9, .6, d) * (.30 + .70 * vive)                       # la linea se apaga y vuelve
    C = mez(C, plano('#6FB7E6', C), li * .42); E = plano('#49D6E8', C) * (li * .34)[..., None]
    g = np.random.default_rng(5); yy, xx = np.mgrid[0:n, 0:n]
    for k in range(64):                                   # florecitas de cinco petalos
        cx, cy = g.random(2) * n; r = g.uniform(3.2, 5.6); dx = (xx - cx + n / 2) % n - n / 2; dy = (yy - cy + n / 2) % n - n / 2; q = np.hypot(dx, dy); a = np.arctan2(dy, dx) + k
        p = sm(1.05, .78, q / (r * (.72 + .28 * np.cos(a * 5)))); col = ('#E9F4FF', '#FFD3F6', '#BFF8FF')[k % 3]; C = mez(C, plano(col, C), p * .85); E = np.maximum(E, plano(col, C) * (p * .42)[..., None])
    saca('SueloFuturo', np.clip(C, 0, 1), N); guardar_png(f'{TEX}/SueloFuturo_E.png', np.clip(E, 0, 1)); print('R13 gris suelo', gris(C).mean())
def BaldosaFuturo(n=1024, k=4):
    """baldosa hidraulica: cuatro por lado, rombo con flor de ocho petalos y cuartos de circulo en las esquinas; poco contraste para que mande la via"""
    y, x = np.mgrid[0:n, 0:n] / n; u = (x * k) % 1 * 2 - 1; v = (y * k) % 1 * 2 - 1; iu = (x * k).astype(int); iv = (y * k).astype(int); e = 2 * k / n * 1.2
    a = ruido(n, 2.3, 81); f = ruido(n, .9, 82, 30, 400); r = np.hypot(u, v); an = np.arctan2(v, u); w = lambda q, t=0: sm(t + e, t - e, q)
    c = rampa(.5 + .07 * a + .03 * f, [(0, '#7A7FC4'), (1, '#9CA4E2')])
    rom = np.abs(u) + np.abs(v); c = mez(c, plano('#B4BCF2', c), w(np.abs(rom - .93) - .045) * .75)                     # rombo
    c = mez(c, plano('#6C6FBA', c), w(rom - .84) * .34)                                                                # fondo del rombo
    pet = r - (.30 + .30 * np.abs(np.cos(an * 4)) ** .7); c = mez(c, plano('#C2C9F8', c), w(pet) * .72); c = mez(c, plano('#8C7ACB', c), w(r - .20) * .9); c = mez(c, plano('#DCE4FF', c), w(r - .10) * .8)
    rc = np.hypot(1 - np.abs(u), 1 - np.abs(v)); c = mez(c, plano('#8A78CC', c), w(rc - .62) * .42); c = mez(c, plano('#B9C2F5', c), w(np.abs(rc - .62) - .035) * .65); c = mez(c, plano('#A9D9EE', c), w(rc - .24) * .55)
    tono = np.random.default_rng(9).uniform(-1, 1, (k, k))[iv, iu]; c = c * (1 + .030 * tono)[..., None]
    ju = np.minimum(1 - np.abs(u), 1 - np.abs(v)); junta = sm(.030, .012, ju); c = mez(c, plano('#555AA6', c), junta * .75); H = -junta * 5 + w(pet) * .8 + w(np.abs(rom - .93) - .045) * .6 + a * .4
    me = c.mean((0, 1)); c = (me + (c - me) * .72) * np.array([.80, .80, .87])
    saca('BaldosaFuturo', np.clip(c, 0, 1), normal_de(H, .5)); print('R13 gris baldosa', gris(c).mean())
def ViaFuturo(n=512, k=10):
    """calzada: vidrio indigo con panal apenas visible; el alfa es el brillo"""
    y, x = np.mgrid[0:n, 0:n] / n; a = ruido(n, 2.2, 91); f = ruido(n, .8, 92, 30, 256); kx, ky = k, round(k / math.sqrt(3)); X, Y = x * kx, y * ky            # panal periodico
    def cel(ox, oy): dx = (X + ox) % 1 - .5; dy = ((Y + oy) % 1 - .5) * math.sqrt(3); return dx, dy
    d1 = cel(0, 0); d2 = cel(.5, .5); q = np.where(d1[0] ** 2 + d1[1] ** 2 < d2[0] ** 2 + d2[1] ** 2, 0, 1); dx = np.where(q == 0, d1[0], d2[0]); dy = np.where(q == 0, d1[1], d2[1]); h = np.maximum(np.abs(dx), np.abs(dx) * .5 + np.abs(dy) * math.sqrt(3) / 2); li = sm(.440, .475, h)
    t = .5 + .10 * a + .06 * f; c = rampa(t, [(0, '#120F30'), (.5, '#1B1742'), (1, '#272254')]); c = mez(c, plano('#3A3A78', c), li * .42); g = np.clip(.92 + .05 * a - .35 * li, 0, 1); saca('ViaFuturo', np.clip(c, 0, 1), normal_de(-li * 3 + f * .3, .5), g); print('R13 gris via', gris(c).mean())
def Vacio(n=1024):
    """rio de noche: nebulosas peinadas a lo largo de u, polvo y estrellas"""
    a = ruido(n, 2.7, 101, 1, 200, estira=(2.6, 1)); b = ruido(n, 2.6, 102, 1, 200, estira=(3.2, 1)); c_ = ruido(n, 2.4, 103, 2, 300, estira=(2.2, 1)); w = (ruido(n, 3.0, 104, 1, 5) * .020 * n).astype(int); yy, xx = np.mgrid[0:n, 0:n]
    a = a[(yy + w) % n, xx]; b = b[(yy - w) % n, xx]; c = rampa(.42 + .16 * c_, [(0, '#05031A'), (.5, '#0C0830'), (1, '#1A1450')]); c = mez(c, rampa(.5 + .2 * c_, [(0, '#1B3C9A'), (1, '#2CA7C8')]), sm(.25, 1.9, a) * .80); c = mez(c, rampa(.5 + .2 * c_, [(0, '#5A1E9C'), (1, '#D856C8')]), sm(.45, 2.1, b) * .70)
    ce = sm(1.2, 2.6, a) * sm(-.4, 1.4, b); c = mez(c, plano('#E4F6FF', c), ce * .55)
    g = np.random.default_rng(6); po = g.random((n, n)); po = (po > .9978) * g.random((n, n)); c = np.roll(c, n // 2, 0); c = np.clip(c + desenfoque(po, .9)[..., None] * 4.2 * np.array([.9, .95, 1.0]), 0, 1); saca('Vacio', c); print('R13 gris vacio', gris(c).mean())
def Estrellas(n=512):
    """capa suelta de estrellas que corre mas rapido que el fondo: puntos con su estela corta"""
    g = np.random.default_rng(12); al = np.zeros((n, n)); C = np.ones((n, n, 3)); yy, xx = np.mgrid[0:n, 0:n]
    for k in range(46):
        cx, cy = g.random(2) * n; r = g.choice([1.2, 1.7, 2.6], p=[.5, .36, .14]); L = r * g.uniform(5, 11); dx = (xx - cx + n / 2) % n - n / 2; dy = (yy - cy + n / 2) % n - n / 2
        q = np.exp(-(dx ** 2 + dy ** 2) / (r * r)); es = np.exp(-(dy / (r * .55)) ** 2) * np.where(dx < 0, np.exp(dx / L), 0) * .55; v = np.maximum(q, es) * g.uniform(.7, 1); col = hexa(('#FFFFFF', '#BFF6FF', '#FFD0F4')[g.integers(3)]); C = np.where((v > al)[..., None], col, C); al = np.maximum(al, v)
    saca('Estrellas', C, None, np.clip(al, 0, 1))
def Remolino(n=1024):
    """lo que gira alrededor del hoyo negro: seis brazos de luz en espiral que se aprietan hacia el centro; blanco y lavanda para que el codigo lo pueda tenir. uv plana: centro en (.5,.5), radio .5"""
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; y = -y; r = np.hypot(x, y); th = np.arctan2(y, x); esp = th + 3.1 * np.log(np.maximum(r, .02)); g = ruido(n, 3.4, 111, 2, 40)
    br = .5 + .5 * np.cos(esp * 3 + .20 * g); fi = .5 + .5 * np.cos(esp * 9 + 1.3 + .4 * g); hi = .5 + .5 * np.cos(esp * 21 + .7 * g); v = br ** 2.2 * .80 + fi ** 3 * .34 + hi ** 4 * .16 * (.4 + .6 * br)
    en = sm(.30, .52, r) * sm(1.0, .86, r); nuc = sm(.34, .27, r); al = np.clip(v * en, 0, 1); t = np.clip(v * .9 - .25 * (r - .5), 0, 1); c = rampa(t, [(0, '#5A48C8'), (.45, '#A59BF6'), (1, '#FFFFFF')])
    base = sm(.99, .90, r); c = mez(rampa(sm(.34, 1.0, r), [(0, '#030110'), (.45, '#150B3C'), (1, '#3A2484')]), c, al); c = c * (1 - nuc[..., None]); saca('Remolino', np.clip(c, 0, 1), None, base)
def FollajeFuturo():
    """el follaje de las lomas, pasado a noche de 3013: indigo abajo, turquesa en la punta de las hojas"""
    c = leer_png(TEX + '/Follaje_C.png')[..., :3]; l = gris(c); n = len(l); l = (l - np.percentile(l, 1)) / (np.percentile(l, 99) - np.percentile(l, 1)); g = ruido(n, 2.2, 121, 1, 8)
    c = rampa(l, [(0, '#16204E'), (.35, '#2C5E9C'), (.70, '#4FAFC8'), (1, '#B4F6EC')]); c = mez(c, rampa(l, [(0, '#2A1858'), (.45, '#7A52BE'), (1, '#E0B4FA')]), sm(.5, 1.6, g) * .65); saca('FollajeFuturo', c); print('R13 gris follaje', gris(c).mean())
def HojaFuturo():
    c = leer_png(TEX + '/Hoja_C.png')[..., :3]; l = gris(c); l = (l - np.percentile(l, 1)) / (np.percentile(l, 99) - np.percentile(l, 1)); saca('HojaFuturo', rampa(l, [(0, '#1C3A6E'), (.40, '#3C86B4'), (.75, '#66C8CE'), (1, '#C8FBEA')]))

def TejaFuturo():
    c = leer_png(TEX + '/Teja_C.png')[..., :3]; l = gris(c); l = np.clip((l - np.percentile(l, 1)) / (np.percentile(l, 99) - np.percentile(l, 1)), 0, 1); saca('TejaFuturo', rampa(l, [(0, '#7C3070'), (.35, '#AC4E82'), (.70, '#D87490'), (1, '#F4A49A')]))

def HojaCafeFuturo():
    c = leer_png(TEX + '/HojaCafe_C.png')[..., :3]; l = gris(c); l = np.clip((l - np.percentile(l, 1)) / (np.percentile(l, 99) - np.percentile(l, 1)), 0, 1); saca('HojaCafeFuturo', rampa(l, [(0, '#14305E'), (.40, '#2A7098'), (.72, '#4FB4BE'), (1, '#C2F8E6')]))

TODAS = {f.__name__: f for f in (SueloFuturo, BaldosaFuturo, ViaFuturo, Vacio, Estrellas, Remolino, FollajeFuturo, HojaFuturo, TejaFuturo, HojaCafeFuturo)}
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for k, f in TODAS.items():
        if not arg or k in arg: f()
