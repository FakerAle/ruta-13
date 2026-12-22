# -*- coding: utf-8 -*-
"""Pintura popular de la Chiva Cafetera (Art/Texturas/Chiva_C.png, 2048x1024). Dibujo propio hecho con codigo.
Se corre con el python del sistema: python3 r13_pintura_chiva.py
Zonas (px): costado 0,0-2048,448 · frontal 0,448-1152,704 · trasera 1408,448-2048,1024 · cenefas de 64 px desde y=704 (0-1408)"""
import os, math, random, sys
from PIL import Image, ImageDraw, ImageFilter
Q = 3; W, H = 2048, 1024; im = Image.new('RGB', (W * Q, H * Q), '#C81E1E'); d = ImageDraw.Draw(im); PI2 = 2 * math.pi
AM, AMC, NA, RO, MG, MGC, AZ, AZC, CE, VE, VEC, CR, NE, MO, TU = '#FFC21F', '#FFE36B', '#FF8A1E', '#D6231F', '#E0207C', '#FF7DB4', '#123E8C', '#2F7BE0', '#7CC8FF', '#157A3C', '#4DBB48', '#FFF3D2', '#1B1420', '#5B2A9A', '#12A8A0'
def pq(p): return [(x * Q, y * Q) for x, y in p]
def pol(p, c): d.polygon(pq(p), fill=c)
def lin(p, c, g): d.line(pq(p), fill=c, width=round(g * Q), joint='curve'); [d.ellipse([x * Q - g * Q / 2, y * Q - g * Q / 2, x * Q + g * Q / 2, y * Q + g * Q / 2], fill=c) for x, y in (p[0], p[-1])]
def cir(x, y, r, c, ry=None): ry = ry or r; d.ellipse([(x - r) * Q, (y - ry) * Q, (x + r) * Q, (y + ry) * Q], fill=c)
def rec(a, b, c, e, col): d.rectangle([a * Q, b * Q, c * Q - 1, e * Q - 1], fill=col)
def curva(p, n=10, cerrada=False):
    P = [p[-1]] + list(p) + [p[0], p[1]] if cerrada else [p[0]] + list(p) + [p[-1]]; o = []
    for i in range(1, len(P) - 2):
        a, b, c, e = P[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * ((2 * b[j]) + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t ** 3) for j in (0, 1)))
    return o if cerrada else o + [P[-2]]
def gira(p, x, y, a, k=1, kx=1): s, c = math.sin(a), math.cos(a); return [(x + (u * kx * c - v * s) * k, y + (u * kx * s + v * c) * k) for u, v in p]
def petalo(x, y, a, l, w, c, o=None, g=3):
    b = curva([(0, 0), (l * .38, -w * .5), (l * .80, -w * .46), (l, 0), (l * .80, w * .46), (l * .38, w * .5)], 8, True); p = gira(b, x, y, a)
    if o: d.polygon(pq(gira(curva([(-g, 0), (l * .38, -w * .5 - g), (l * .82, -w * .46 - g), (l + g, 0), (l * .82, w * .46 + g), (l * .38, w * .5 + g)], 8, True), x, y, a)), fill=o)
    pol(p, c)
def flor(x, y, r, c=MG, cl=MGC, cen=AM, n=8, o=NE, a0=0, hojas=0):
    for i in range(hojas): hoja(x, y, a0 + .4 + PI2 * i / hojas, r * 1.42, r * .52)
    for i in range(n): petalo(x, y, a0 + PI2 * i / n, r, r * PI2 / n * .92, c, o, r * .045)
    for i in range(n): petalo(x, y, a0 + PI2 * i / n, r * .80, r * PI2 / n * .42, cl)
    cir(x, y, r * .30, o); cir(x, y, r * .26, cen); [cir(x + r * .15 * math.cos(PI2 * i / 7), y + r * .15 * math.sin(PI2 * i / 7), r * .035, RO) for i in range(7)]
def hoja(x, y, a, l, w, c=VE, cl=VEC, o=NE):
    f = lambda l, w: curva([(0, 0), (l * .35, -w * .5), (l * .75, -w * .34), (l, 0), (l * .75, w * .34), (l * .35, w * .5)], 8, True); pol(gira(f(l * 1.05, w * 1.18), x, y, a), o); pol(gira(f(l, w), x, y, a), c); pol(gira(curva([(0, 0), (l * .35, -w * .42), (l * .75, -w * .27), (l, 0)], 8) + [(0, 0)], x, y, a), cl); lin(gira([(l * .08, 0), (l * .9, 0)], x, y, a), CR, max(1, w * .05))
def arcos(x, y, r, cols, a0=180, a1=360):
    for i, c in enumerate(cols): q = r * (1 - i / len(cols)); d.pieslice([(x - q) * Q, (y - q) * Q, (x + q) * Q, (y + q) * Q], a0, a1, fill=c)
def rayos(x, y, r, n, c, a0=math.pi, a1=PI2, f=.5):
    for i in range(n): a = a0 + (a1 - a0) * i / n; b = a + (a1 - a0) / n * f; pol([(x, y), (x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(b), y + r * math.sin(b))], c)
class Panel:
    """recorta lo que se pinte a un rectangulo"""
    def __init__(s, x0, y0, x1, y1, fondo): s.r = (x0, y0, x1, y1); s.f = fondo
    def __enter__(s):
        global d, im; s.im = im; im = s.im.copy(); d = ImageDraw.Draw(im); rec(*s.r, s.f); return s
    def __exit__(s, *a):
        global d, im; b = tuple(v * Q for v in s.r); s.im.paste(im.crop(b), b[:2]); im = s.im; d = ImageDraw.Draw(im)
def marco(x0, y0, x1, y1, g=12, c=AM, o=RO, pun=CR):
    for i, (k, col) in enumerate(((0, NE), (2, c), (g - 3, o))): d.rectangle([(x0 + k) * Q, (y0 + k) * Q, (x1 - k) * Q, (y1 - k) * Q], outline=col, width=(g - k) * Q if i < 2 else 3 * Q)
    n = round((x1 - x0) / 26); [cir(x0 + (i + .5) * (x1 - x0) / n, y, 2.6, pun) for i in range(n) for y in (y0 + g * .48, y1 - g * .48)]; n = round((y1 - y0) / 26); [cir(x, y0 + (i + .5) * (y1 - y0) / n, 2.6, pun) for i in range(n) for x in (x0 + g * .48, x1 - g * .48)]
def montes(x0, x1, y, alt, sem, c, n=5):
    r = random.Random(sem); p = [(x0 + (x1 - x0) * i / n, y - alt * r.uniform(.45, 1)) for i in range(n + 1)]; pol([(x0, y + 400)] + curva(p, 10) + [(x1, y + 400)], c); return p
def cafeto(x, y, a, l, n=5, r=9):
    e = gira([(0, 0), (l * .5, -l * .07), (l, 0)], x, y, a); lin(curva(e, 8), '#5A3214', 5)
    for i in range(n):
        t = (i + .7) / n; px, py = x + math.cos(a) * l * t, y + math.sin(a) * l * t
        for s in (-1, 1): hoja(px, py, a + s * 1.05, l * .33 * (1.15 - .4 * t), l * .135)
    for i in range(n): t = (i + .7) / n; px, py = x + math.cos(a) * l * t, y + math.sin(a) * l * t; [(cir(px + u * r, py + v * r, r * .98, NE), cir(px + u * r, py + v * r, r * .84, RO), cir(px + u * r - r * .25, py + v * r - r * .3, r * .22, '#FF9C86')) for u, v in ((-.8, .5), (.8, .4), (0, -.7), (.1, 1.2))]
def colibri(x, y, k):
    """mira a la derecha"""
    g = lambda p, a=0: gira(p, x, y, a, k)
    for i, (a, l, c) in enumerate(((2.72, 118, MO), (2.86, 128, AZ), (3.02, 122, AZC), (3.18, 104, TU))): petalo(*g([(-46, 34)])[0], a - .30, l * k, 26 * k, c, NE, 3)                # cola
    for i in range(7): a = -2.62 + i * .17; petalo(*g([(-6, -10)])[0], a, (150 - abs(i - 2.2) * 12) * k, 34 * k, (AZ, AZC, TU, VEC, AM, NA, RO)[i], NE, 3)                                  # ala de atras
    b = curva([(70, -42), (52, -14), (30, 26), (-10, 52), (-58, 50), (-40, 12), (-16, -22), (16, -52), (44, -66)], 10, True); pol(g([(u * 1.05, v * 1.05) for u, v in b]), NE); pol(g(b), VE); pol(g(curva([(62, -36), (48, -6), (24, 28), (-14, 48), (-50, 48), (-10, 22), (18, -14), (40, -40)], 10, True)), NA); pol(g(curva([(60, -34), (50, -14), (34, 4), (24, -12), (44, -36)], 8, True)), RO)
    cir(*g([(52, -58)])[0], 27 * k, NE); cir(*g([(52, -58)])[0], 24 * k, TU); pol(g([(72, -70), (172, -92), (74, -54)]), NE); cir(*g([(60, -63)])[0], 6.5 * k, CR); cir(*g([(61, -63)])[0], 4 * k, NE)
    for i in range(6): a = -1.95 + i * .20; petalo(*g([(6, -14)])[0], a, (132 - abs(i - 2.5) * 13) * k, 32 * k, (AZC, CE, TU, AMC, AM, NA)[i], NE, 3)                                        # ala de adelante
def rueda_(x, y, r, n=16):
    cir(x, y, r, NE); cir(x, y, r * .96, AM); [pol([(x, y), (x + r * .92 * math.cos(a), y + r * .92 * math.sin(a)), (x + r * .92 * math.cos(a + PI2 / n / 2), y + r * .92 * math.sin(a + PI2 / n / 2))], RO) for a in (PI2 * i / n for i in range(n))]; cir(x, y, r * .62, AZ); [petalo(x, y, PI2 * i / 8, r * .58, r * .30, CR) for i in range(8)]; cir(x, y, r * .20, NA)
# ------------------------------------------------------------------ costado (mira a la derecha = hacia el frente)
h = 448
with Panel(0, 0, 512, h, TU):            # 1: cafe
    rayos(256, h + 20, 620, 26, '#16B8AE'); montes(0, 512, 330, 120, 3, VE); montes(0, 512, 390, 110, 8, '#0F5E30'); cafeto(120, 415, -1.02, 330, 6, 13); cafeto(430, 420, -2.05, 270, 5, 12); cir(404, 92, 52, NE); cir(404, 92, 48, AM); cir(404, 92, 36, AMC)
with Panel(512, 0, 1024, h, NA):         # 2: amanecer en la cordillera
    cir(768, 250, 420, '#FFA030'); cir(768, 250, 320, '#FFB838'); cir(768, 250, 225, AM); rayos(768, 250, 560, 22, AMC, 0, PI2, .42); cir(768, 250, 100, NE); cir(768, 250, 95, RO); cir(768, 250, 74, NA); cir(768, 250, 50, AMC)
    p = montes(512, 1024, 330, 120, 21, NE, 6); montes(512, 1024, 337, 120, 21, MO, 6); montes(512, 1024, 372, 110, 14, NE, 5); montes(512, 1024, 378, 110, 14, AZC, 5); montes(512, 1024, 428, 100, 5, NE, 4); montes(512, 1024, 434, 100, 5, VE, 4)
    lin(curva([(760, 448), (730, 410), (800, 380), (770, 350)], 10), CE, 22); lin(curva([(760, 448), (730, 410), (800, 380), (770, 350)], 10), CR, 8)
    [(petalo(x, y, a, 46, 16, CR, NE, 2.5), petalo(x, y, a + 1.9, 46, 16, CR, NE, 2.5)) for x, y, a in ((620, 110, -2.5), (700, 70, -2.5), (900, 96, -2.5))]
with Panel(1024, 0, 1536, h, AM):        # 3: colibri
    rayos(1280, h, 620, 24, AMC, f=.5); montes(1024, 1536, 420, 90, 30, NE, 4); montes(1024, 1536, 427, 90, 30, VEC, 4); montes(1024, 1536, 452, 60, 33, VE, 5); colibri(1245, 238, 1.18); flor(1476, 150, 50, RO, NA, AM, 6, a0=.3, hojas=4); flor(1096, 380, 46, MG, MGC, AM, 8, hojas=4); flor(1440, 396, 40, MG, MGC, AM, 8, hojas=4)
with Panel(1536, 0, 2048, h, AZ):        # 4: flor grande sobre ruedas pintadas
    [cir(1536 + (i * 67 + 31) % 512, (i * 101 + 17) % 300, 3 + i % 3, CE) for i in range(26)]; arcos(1792, h + 10, 262, (NE, AM, RO, CR, AZC, NA, VE)); rayos(1792, h + 10, 72, 9, AM); flor(1792, 148, 104, hojas=7); flor(1602, 330, 44, AM, AMC, RO, 8, hojas=4); flor(1984, 330, 44, AM, AMC, RO, 8, hojas=4)
for i in range(4): marco(512 * i, 0, 512 * (i + 1), h, 16, (AM, RO, AZC, AM)[i], (RO, AM, CR, MG)[i])
# ------------------------------------------------------------------ frontal (corona curva, simetrica)
with Panel(0, 448, 1152, 704, AZ):
    rayos(576, 720, 760, 40, '#1A4FA8')
    for s in (-1, 1):
        lin(curva([(576 + s * 110, 600), (576 + s * 210, 545), (576 + s * 330, 610), (576 + s * 450, 560), (576 + s * 560, 620)], 14), VEC, 8)
        for q, y, a in ((165, 560, -1.2), (270, 590, 1.2), (390, 600, -1.2), (505, 600, 1.1), (330, 640, .7), (450, 535, -.7), (215, 620, 1.7)): hoja(576 + s * q, y, (a if s > 0 else math.pi - a), 62, 26)
        flor(576 + s * 222, 565, 52, MG, MGC, AM, 8); flor(576 + s * 352, 592, 44, AM, '#FFF0A8', RO, 8); flor(576 + s * 478, 585, 48, RO, NA, AM, 8); [cir(576 + s * q, y, 6, CR) for q, y in ((140, 510), (290, 520), (410, 520), (540, 540), (130, 660), (300, 672), (430, 668))]
    flor(576, 575, 96, NA, AMC, RO, 10, hojas=8)
# ------------------------------------------------------------------ trasera
with Panel(1408, 448, 2048, 1024, '#2F7BE0'):
    x0, cx = 1408, 1728; cir(cx, 700, 420, '#5AA5F2'); cir(cx, 700, 300, '#9AD0FA'); cir(cx, 690, 190, AMC); rayos(cx, 690, 620, 24, '#BFE3FF', 0, PI2, .35); cir(cx, 690, 100, NE); cir(cx, 690, 95, AM); cir(cx, 690, 70, AMC)
    for y, al, s, c in ((800, 190, 4, AZ), (850, 160, 9, MO), (910, 130, 12, VE), (965, 90, 17, VEC)): montes(1408, 2048, y, al, s, NE, 6); montes(1408, 2048, y + 6, al, s, c, 6)
    pol([(1600, 905), (1600, 838), (1740, 838), (1740, 905)], NE); pol([(1605, 900), (1605, 842), (1735, 842), (1735, 900)], CR); pol([(1582, 846), (1620, 796), (1722, 796), (1758, 846)], NE); pol([(1590, 841), (1624, 801), (1718, 801), (1750, 841)], RO); rec(1655, 862, 1680, 900, VE); rec(1618, 858, 1642, 880, AZC); rec(1695, 858, 1720, 880, AZC)
    for x, hh in ((1830, 250), (1900, 190), (1500, 220)): lin([(x, 920), (x + 6, 920 - hh)], NE, 13); lin([(x, 920), (x + 6, 920 - hh)], '#C9B08A', 8); [hoja(x + 6, 920 - hh, a, 74, 22) for a in (.35, 1.0, -.3, -1.0, -1.57, -2.1, -2.8, 2.1, 2.75)]
    cafeto(1425, 1010, -.55, 190, 4, 11); cafeto(2030, 1010, -2.6, 190, 4, 11); flor(1728, 968, 44, MG, MGC, AM, 8, hojas=6)
marco(1408, 448, 2048, 1024, 18, AM, RO)
# ------------------------------------------------------------------ cenefas (64 px de alto, mosaico horizontal cada 128 px)
def fila(y, c): rec(0, y, 1408, y + 64, c)
y = 704; fila(y, AZ)                     # A: rombos sobre azul
for i in range(11): x = 64 + 128 * i; pol([(x - 52, y + 32), (x, y + 6), (x + 52, y + 32), (x, y + 58)], AM); pol([(x - 36, y + 32), (x, y + 14), (x + 36, y + 32), (x, y + 50)], RO); cir(x, y + 32, 8, CR); cir(x + 64, y + 32, 7, CE)
y = 768; fila(y, RO)                     # B: florecitas sobre rojo
for i in range(11): x = 64 + 128 * i; hoja(x + 20, y + 34, .25, 40, 20); hoja(x - 20, y + 34, math.pi - .25, 40, 20); flor(x, y + 32, 25, (AM, MGC, NA)[i % 3], CR, RO, 6)
y = 832; fila(y, MG)                     # C: triangulos y puntos
for i in range(22): x = 64 * i; pol([(x + 4, y + 60), (x + 32, y + 12), (x + 60, y + 60)], AM); pol([(x + 17, y + 56), (x + 32, y + 30), (x + 47, y + 56)], AZ); cir(x, y + 18, 6, CR)
rec(0, y, 1408, y + 4, NE); rec(0, y + 60, 1408, y + 64, NE)
y = 896; fila(y, AM)                     # D: onda verde con cerezas
pol([(0, y + 64)] + [(x, y + 34 + 14 * math.sin(PI2 * x / 128)) for x in range(0, 1409, 4)] + [(1408, y + 64)], VE); [(cir(x * 64 + 32, y + 20 + 26 * (x % 2), 9, NE), cir(x * 64 + 32, y + 20 + 26 * (x % 2), 7.5, RO)) for x in range(22)]
y = 960; fila(y, '#C81E1E')              # E: guirnalda sobre el rojo del capo (fondo = M_ChivaRojo)
lin([(x, y + 31 + 7 * math.sin(PI2 * x / 256)) for x in range(0, 1409, 8)], VEC, 5)
for i in range(11): x = 64 + 128 * i; yy = y + 31 + 7 * math.sin(PI2 * x / 256); [hoja(x + s * 24, yy, a, 36, 17, o='#5A0C0C') for s, a in ((1, -.7), (1, .7), (-1, math.pi - .7), (-1, math.pi + .7))]; flor(x, yy, 22, (AM, MGC)[i % 2], CR, NA, 6, '#5A0C0C')
im = im.filter(ImageFilter.GaussianBlur(Q * .35)).resize((W, H), Image.LANCZOS); sal = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/Assets/Ruta13/Art/Texturas/Chiva_C.png'; im.save(sal, optimize=True); print(sal, im.size)
