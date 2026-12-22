# -*- coding: utf-8 -*-
"""Pinturas de Carnaval (mascaras, flores y cintas a mano) y Espanto (flores de luna, polillas y volutas que alumbran). python3 r13_pintura_flota2.py"""
import sys, math, random; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from r13_pintura_flota import hx, vertical, suave, TEX
PI2 = 2 * math.pi; S = 2; NE = '#2A1030'
RO, NA, AM, VE, TU, MO, BL = '#F01E82', '#FF6A14', '#FFC81E', '#3CC83C', '#10BEBE', '#7A2ED8', '#FFF8EA'
def linea(d, P, w, c):
    """trazo de ancho variable hecho de circulos: w numero o funcion(t)"""
    n = len(P); f = w if callable(w) else (lambda t: w)
    for i, (x, y) in enumerate(P):
        r = f(i / max(1, n - 1)) / 2
        if r > .3: d.ellipse([x - r, y - r, x + r, y + r], fill=c)
def flor(d, x, y, r, c, cen, n=6, g=0, b=NE):
    for k, q in ((b, 1.0), (c, .90)):
        for i in range(n): a = g + PI2 * i / n; rr = r * .44 * (q if k != b else 1.10); px, py = x + r * .58 * math.cos(a), y + r * .58 * math.sin(a); d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=hx(k))
    for i in range(n): a = g + PI2 * i / n; d.line([(x, y), (x + r * .72 * math.cos(a), y + r * .72 * math.sin(a))], fill=tuple(int(v * .72) for v in hx(c)), width=max(2, int(r * .06)))
    d.ellipse([x - r * .30, y - r * .30, x + r * .30, y + r * .30], fill=hx(b)); d.ellipse([x - r * .24, y - r * .24, x + r * .24, y + r * .24], fill=hx(cen))
def hoja(d, x, y, L, g, c='#1E9A46'):
    P = [(x + L * t * math.cos(g) - s * L * .20 * math.sin(math.pi * t) * math.sin(g), y + L * t * math.sin(g) + s * L * .20 * math.sin(math.pi * t) * math.cos(g)) for s in (1, -1) for t in ([i / 10 for i in range(11)][::s])]; d.polygon(P, fill=hx(c), outline=hx(NE)); d.line([(x, y), (x + L * .85 * math.cos(g), y + L * .85 * math.sin(g))], fill=hx('#9CE06A'), width=max(2, int(L * .04)))
def ov(d, x, y, a, b, c, w=0, bo=NE):
    if w: d.ellipse([x - a - w, y - b - w, x + a + w, y + b + w], fill=hx(bo))
    d.ellipse([x - a, y - b, x + a, y + b], fill=hx(c))
def torito(d, x, y, k):
    """mascara de torito: cachos con aros, frente blanca, hocico rojo con argolla y corona de flores"""
    for q in (-1, 1):
        P = suave([(x + q * 50 * k, y - 46 * k), (x + q * 96 * k, y - 58 * k), (x + q * 126 * k, y - 94 * k), (x + q * 118 * k, y - 140 * k)], 26); linea(d, P, lambda t: (46 - 34 * t) * k + 10 * k, hx(NE)); linea(d, P, lambda t: (46 - 34 * t) * k, hx(BL)); n = len(P)
        for t, c in ((.30, RO), (.52, TU), (.74, AM)): i = int(t * n); linea(d, P[i:i + 7], (46 - 34 * t) * k, hx(c))
        d.polygon(suave([(x + q * 62 * k, y - 22 * k), (x + q * 112 * k, y - 36 * k), (x + q * 132 * k, y - 4 * k), (x + q * 96 * k, y + 12 * k), (x + q * 62 * k, y - 22 * k)], 8), fill=hx(MO), outline=hx(NE), width=int(6 * k))
    cara = lambda e: suave([(x + a * k * e, y + (b + (6 if e > 1 else 0) * (1 if b > 0 else -1)) * k) for a, b in ((0, -78), (58, -66), (74, -18), (58, 34), (50, 84), (0, 104), (-50, 84), (-58, 34), (-74, -18), (-58, -66), (0, -78))], 10); d.polygon(cara(1.09), fill=hx(NE)); d.polygon(cara(1.0), fill=hx('#E8202C'))
    d.polygon(suave([(x, y - 74 * k), (x + 30 * k, y - 50 * k), (x + 18 * k, y + 8 * k), (x, y + 34 * k), (x - 18 * k, y + 8 * k), (x - 30 * k, y - 50 * k), (x, y - 74 * k)], 10), fill=hx(AM))
    for q in (-1, 1): ov(d, x + q * 40 * k, y - 18 * k, 20 * k, 22 * k, BL, 5 * k); ov(d, x + q * 37 * k, y - 14 * k, 10 * k, 12 * k, NE); ov(d, x + q * 34 * k, y - 19 * k, 4 * k, 4 * k, BL); linea(d, suave([(x + q * 18 * k, y - 46 * k), (x + q * 40 * k, y - 52 * k), (x + q * 62 * k, y - 38 * k)], 14), 9 * k, hx(NE)); ov(d, x + q * 56 * k, y + 20 * k, 11 * k, 9 * k, '#FF8A9A')
    ov(d, x, y + 72 * k, 50 * k, 33 * k, BL, 6 * k); [ov(d, x + q * 20 * k, y + 64 * k, 8 * k, 10 * k, NE) for q in (-1, 1)]; linea(d, suave([(x - 26 * k, y + 86 * k), (x, y + 95 * k), (x + 26 * k, y + 86 * k)], 14), 6 * k, hx(NE))
    for i in range(7): a = math.radians(-158 + 22.6 * i); flor(d, x + 62 * k * math.cos(a), y - 58 * k + 34 * k * math.sin(a), 25 * k, (AM, TU, RO, BL, NA, VE, MO)[i], RO if i != 2 else AM, 6, i)
def tigre(d, x, y, k):
    """tigre del carnaval con turbante alto de flores y penacho de cintas"""
    for i, c in enumerate((RO, AM, VE, TU, MO, NA)): P = suave([(x - 40 * k, y - 60 * k), (x - 110 * k, y - 40 * k + 16 * i * k), (x - 160 * k - 8 * i * k, y + 30 * k + 12 * i * k), (x - 250 * k, y + 22 * k + 22 * i * k)], 24); linea(d, P, 20 * k, hx(NE)); linea(d, P, 13 * k, hx(c))
    for q in (-1, 1): ov(d, x + q * 62 * k, y - 4 * k, 24 * k, 26 * k, NA, 6 * k); ov(d, x + q * 62 * k, y - 2 * k, 12 * k, 14 * k, '#FFD9A0')
    ov(d, x, y + 34 * k, 74 * k, 64 * k, '#FFA21E', 6 * k)
    for q in (-1, 1):
        for a0, b0, a1, b1 in ((72, 18, 44, 24), (74, 38, 48, 38), (66, 60, 44, 52), (16, -22, 12, 2)): d.polygon([(x + q * a0 * k, y + (b0 - 6) * k), (x + q * a1 * k, y + b1 * k), (x + q * a0 * k, y + (b0 + 7) * k)] if a0 > 20 else [(x + q * 8 * k, y - 26 * k), (x + q * 22 * k, y - 26 * k), (x + q * 13 * k, y + 4 * k)], fill=hx(NE))
        ov(d, x + q * 30 * k, y + 22 * k, 16 * k, 17 * k, BL, 4 * k); ov(d, x + q * 28 * k, y + 25 * k, 7 * k, 10 * k, NE); ov(d, x + q * 25 * k, y + 20 * k, 3 * k, 3 * k, BL); ov(d, x + q * 17 * k, y + 66 * k, 22 * k, 17 * k, BL, 3 * k)
    d.polygon([(x - 13 * k, y + 46 * k), (x + 13 * k, y + 46 * k), (x, y + 62 * k)], fill=hx(RO), outline=hx(NE), width=int(3 * k)); linea(d, suave([(x - 22 * k, y + 78 * k), (x, y + 88 * k), (x + 22 * k, y + 78 * k)], 14), 6 * k, hx(NE))
    d.polygon([(x - 66 * k, y + 2 * k), (x - 78 * k, y - 60 * k), (x - 48 * k, y - 128 * k), (x, y - 146 * k), (x + 48 * k, y - 128 * k), (x + 78 * k, y - 60 * k), (x + 66 * k, y + 2 * k)], fill=hx(MO), outline=hx(NE), width=int(6 * k)); r = random.Random(4)
    for j, (yy, n, w) in enumerate(((-8, 5, 56), (-44, 5, 62), (-80, 4, 52), (-114, 3, 32))):
        for i in range(n): flor(d, x + (-w + 2 * w * i / (n - 1)) * k, y + yy * k, 21 * k, (RO, AM, TU, NA, VE)[(i + j * 2) % 5], BL if (i + j) % 2 else AM, 6, r.random())
def tambor(d, x, y, k, g=0):
    a, b = 58 * k, 22 * k; h = 96 * k; d.polygon([(x - a, y - h / 2), (x + a, y - h / 2), (x + a * .86, y + h / 2), (x - a * .86, y + h / 2)], fill=hx(RO), outline=hx(NE), width=int(5 * k)); ov(d, x, y + h / 2, a * .86, b * .86, RO, 4 * k); d.polygon([(x - a + 3 * k, y - h / 2), (x + a - 3 * k, y - h / 2), (x + a * .86 - 3 * k, y + h / 2), (x - a * .86 + 3 * k, y + h / 2)], fill=hx(RO)); n = 6
    for i in range(n): x0, x1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; d.line([(x + a * x0 * .97, y - h * .40), (x + a * .86 * (x0 + x1) / 2, y + h * .50), (x + a * x1 * .97, y - h * .40)], fill=hx(AM), width=int(6 * k))
    ov(d, x, y - h / 2, a, b, BL, 6 * k); ov(d, x, y - h / 2, a * .8, b * .74, '#F3DDB0')
def maraca(d, x, y, k, g, c):
    ca, sa = math.cos(g), math.sin(g); linea(d, [(x + t * 130 * k * ca, y + t * 130 * k * sa) for t in (i / 40 for i in range(41))], 18 * k, hx(NE)); linea(d, [(x + t * 128 * k * ca, y + t * 128 * k * sa) for t in (i / 40 for i in range(41))], 11 * k, hx('#A8622A')); ov(d, x, y, 44 * k, 44 * k, c, 6 * k)
    for i in range(6): a = i; ov(d, x + 25 * k * math.cos(a), y + 25 * k * math.sin(a), 6 * k, 6 * k, (BL, AM)[i % 2])
def pluma(W, H, c, o):
    """pluma con raquis, barbas y ojo"""
    im = vertical(W, H, [(0, c[1]), (.45, c[0]), (1, c[2])]); d = ImageDraw.Draw(im); r = random.Random(o); base = im.copy()
    for i in range(150):
        y = H * i / 150
        for s in (-1, 1): d.line([(W / 2, y + 60), (W / 2 + s * W * .55, y - 50)], fill=tuple(int(v * q_) for q_ in (r.uniform(.70, .98),) for v in base.getpixel((W // 2, min(H - 1, int(y))))), width=5)
    for a, q in ((c[3], 1.0), (NE, .74), (c[4], .50), (BL, .22)): ov(d, W / 2, H * .20, W * .34 * q, H * .105 * q, a)
    d.line([(W / 2, H * .26), (W / 2, H)], fill=hx(BL), width=9); return im
def carnaval():
    W, H = 2048 * S, 1024 * S; im = Image.new('RGB', (W, H), hx(RO)); P = Image.new('RGB', (W, 380 * S)); P.paste(vertical(W, 380 * S, [(0, '#FF8A1E'), (.40, '#F8327A'), (1, '#B0128C')])); d = ImageDraw.Draw(P); h = 380 * S; r = random.Random(6)
    for i, (c, y, a, w) in enumerate(((MO, .95, .10, 120), (TU, .80, .13, 84), (AM, .64, .16, 60), (BL, .55, .16, 18), (NA, .40, .13, 74), (AM, .16, .07, 44), (TU, .05, .05, 34))): linea(d, [(x, h * (y + a * math.sin(x / W * 15.7 + i * .9) + a * .4 * math.sin(x / W * 34 + i))) for x in range(0, W + 1, 5)], w * S / 2, hx(c))
    for i in range(520):
        x, y, q = r.uniform(0, W), r.uniform(0, h), r.uniform(3, 8) * S / 2 * 1.5; c = hx(r.choice((AM, BL, TU, VE, '#FF9AC8'))); a = r.uniform(0, 3.14)
        if i % 3: d.polygon([(x + q * math.cos(a + b) * e, y + q * math.sin(a + b) * e) for b, e in ((0, 1.6), (1.57, .7), (3.14, 1.6), (4.71, .7))], fill=c)
        else: d.ellipse([x - q, y - q, x + q, y + q], fill=c)
    # el capo queda a la derecha (u = 1, adelante)
    for x, y, L, g in ((760, 200, 92, 2.6), (770, 250, 92, 2.2), (1030, 190, 92, .5), (1040, 250, 92, 1.0), (1700, 220, 80, 2.7), (1960, 230, 80, .6), (90, 260, 80, 2.4), (380, 130, 80, -.6)): hoja(d, x * S, y * S, L * S, g); hoja(d, x * S, y * S, L * .8 * S, g + .5, '#34B85A')
    torito(d, 1260 * S, 222 * S, 1.36 * S); tigre(d, 620 * S, 228 * S, 1.26 * S); tambor(d, 930 * S, 218 * S, 1.30 * S); maraca(d, 1556 * S, 120 * S, 1.22 * S, 1.15, VE); maraca(d, 1690 * S, 130 * S, 1.22 * S, 1.95, TU)
    for x, y, q, c, e in ((175, 170, 86, AM, RO), (300, 285, 58, TU, AM), (70, 92, 50, BL, NA), (1032, 88, 48, RO, AM), (800, 92, 50, AM, RO), (1080, 320, 52, MO, AM), (1465, 290, 56, AM, MO), (1880, 160, 92, AM, MO), (1985, 290, 60, RO, AM), (1775, 300, 62, TU, BL), (1620, 320, 44, BL, RO), (2010, 78, 44, TU, AM)): flor(d, x * S, y * S, q * S, c, e, 8 if q > 80 else 6, x)
    im.paste(P, (0, 0)); d = ImageDraw.Draw(im)
    y0, y1 = 396 * S, 496 * S; d.rectangle([0, y0, W, y1], fill=hx(MO)); n = 48; w = W / n                         # triangulos
    for i in range(n): x = i * w; c = (AM, TU, NA, RO)[i % 4]; d.polygon([(x, y1), (x + w / 2, y0 + 8 * S), (x + w, y1)], fill=hx(c)); d.polygon([(x + w * .28, y1), (x + w / 2, y0 + 50 * S), (x + w * .72, y1)], fill=hx(BL)); ov(d, x, y0 + 22 * S, 9 * S, 9 * S, BL)
    y0, y1 = 512 * S, 640 * S; n = 32; w = W / n; d.rectangle([0, y0, W, y1 + 16 * S], fill=hx(BL))                           # rombos de monocuco
    for i in range(n + 1):
        for j, (a, b) in enumerate(((0, .5), (.5, 1))):
            for q in (0, .5): x = (i + q) * w; yc = y0 + (y1 - y0) * ((a + b) / 2 if q == 0 else (a + b) / 2 + .25); d.polygon([(x, yc - 32 * S), (x + w / 2, yc), (x, yc + 32 * S), (x - w / 2, yc)], fill=hx((RO, TU, AM, MO, VE, NA)[(i * 2 + j * 3 + int(q * 2)) % 6]), outline=hx(BL), width=3 * S)
    # trasera (0..640 x 656..1016): sol de flores
    Q = vertical(640 * S, 360 * S, [(0, '#7A2ED8'), (1, '#F01E82')]); d = ImageDraw.Draw(Q)
    for i in range(16): a = PI2 * i / 16; d.polygon([(320 * S, 180 * S), (320 * S + 420 * S * math.cos(a), 180 * S + 420 * S * math.sin(a)), (320 * S + 420 * S * math.cos(a + PI2 / 32), 180 * S + 420 * S * math.sin(a + PI2 / 32))], fill=hx((NA, AM)[i % 2]))
    for i in range(10): a = PI2 * i / 10; flor(d, 320 * S + 205 * S * math.cos(a), 180 * S + 118 * S * math.sin(a), 46 * S, (TU, RO, VE, MO, BL)[i % 5], AM if i % 5 != 4 else RO, 6, a)
    torito(d, 320 * S, 196 * S, .95 * S); im.paste(Q, (0, 656 * S)); d = ImageDraw.Draw(im)
    for i, c in enumerate(((RO, '#FFB0D8', '#8A0A50', AM, TU), (NA, '#FFD08A', '#A83200', RO, AM), (AM, '#FFF2A8', '#D88A00', MO, RO), (VE, '#C8FF8A', '#0E7A2A', AM, RO), (TU, '#B0FFF4', '#00707A', NA, AM), (MO, '#D8B0FF', '#3A0E86', AM, TU))): im.paste(pluma(120 * S, 360 * S, c, i), ((664 + 128 * i) * S, 656 * S))
    im.resize((2048, 1024), Image.LANCZOS).save(TEX + 'Carnaval_C.png', optimize=True)
def voluta(x, y, L, g, s, v=1.35, n=90):
    """rizo que se enrosca: la curvatura crece hacia la punta"""
    P = []; a = g
    for i in range(n): t = i / n; P.append((x, y)); a += s * (.010 + v * .165 * t ** 2.6); x += L / n * math.cos(a); y += L / n * math.sin(a)
    return P
def polilla(d, x, y, k, g, c, e):
    """polilla de luna: cuatro alas y colas largas"""
    def t(P): ca, sa = math.cos(g), math.sin(g); return [(x + (a * ca - b * sa) * k, y + (a * sa + b * ca) * k) for a, b in P]
    for s in (-1, 1):
        d.polygon(t(suave([(s * 4, -6), (s * 34, -40), (s * 66, -44), (s * 58, -14), (s * 26, 6), (s * 4, 4)], 8)), fill=c); d.polygon(t(suave([(s * 4, 2), (s * 30, 8), (s * 40, 30), (s * 26, 46), (s * 34, 88), (s * 18, 60), (s * 6, 26)], 8)), fill=c)
        for a, b, r in ((s * 44, -27, 8), (s * 24, 24, 6)): q = t([(a, b)])[0]; d.ellipse([q[0] - r * k, q[1] - r * k, q[0] + r * k, q[1] + r * k], fill=e)
    d.polygon(t(suave([(0, -20), (5, -4), (4, 26), (0, 36), (-4, 26), (-5, -4), (0, -20)], 6)), fill=e)
def flor_luna(d, x, y, r, c, e, g=0):
    n = 5; P = []
    for i in range(n * 8): a = g + PI2 * i / (n * 8); P.append((x + r * (.78 + .22 * abs(math.cos(n * (a - g) / 2)) ** .7) * math.cos(a), y + r * (.78 + .22 * abs(math.cos(n * (a - g) / 2)) ** .7) * math.sin(a)))
    d.polygon(P, fill=c)
    for i in range(n): a = g + PI2 * i / n; d.line([(x, y), (x + r * .86 * math.cos(a), y + r * .86 * math.sin(a))], fill=e, width=max(2, int(r * .10)))
    d.ellipse([x - r * .20, y - r * .20, x + r * .20, y + r * .20], fill=e)
def espanto():
    """dos mapas: color (noche azul) y emision (solo lo que alumbra)"""
    W, H = 2048 * S, 512 * S; im = vertical(W, H, [(0, '#1B2C52'), (.55, '#14203E'), (1, '#0E1830')]); em = Image.new('RGB', (W, H)); r = random.Random(12)
    M = Image.new('L', (W, H)); d = ImageDraw.Draw(M)                          # bancos de neblina abajo
    for i in range(60): x, w = r.uniform(0, W), r.uniform(.04, .12) * W; y = H * r.uniform(.80, 1.02); d.ellipse([x - w, y - 34 * S, x + w, y + 34 * S], fill=r.randint(60, 150))
    M = M.filter(ImageFilter.GaussianBlur(26 * S)); im = Image.composite(Image.new('RGB', (W, H), hx('#4FB894')), im, M); em = Image.composite(Image.new('RGB', (W, H), hx('#1E7A58')), em, M)
    T = Image.new('L', (W, H)); t = ImageDraw.Draw(T); F = Image.new('L', (W, H)); f = ImageDraw.Draw(F); base = H * .86
    tallo = [(x, base - 70 * S + 40 * S * math.sin(x / W * 12.6) + 16 * S * math.sin(x / W * 31)) for x in range(0, W + 1, 6)]; linea(t, tallo, 9 * S, 255)
    for i in range(30):                                                         # volutas a los dos lados del bejuco
        x, y = tallo[int((i + .5) / 30 * len(tallo))]; s = 1 if i % 2 else -1; L = r.uniform(300, 470) * S * (.9 if s < 0 else .46); g = (-1.15 if s < 0 else 1.0) + r.uniform(-.3, .3); P = voluta(x, y, L, g, 1 if i % 4 < 2 else -1, r.uniform(1.0, 1.5)); linea(t, P, lambda q: (9 - 6 * q) * S, 255); q = P[-1]; t.ellipse([q[0] - 7 * S, q[1] - 7 * S, q[0] + 7 * S, q[1] + 7 * S], fill=255)
    for i in range(46): x, y = tallo[int(r.random() * (len(tallo) - 1))]; g = r.uniform(0, PI2); L = r.uniform(34, 62) * S; t.polygon([(x + L * q * math.cos(g) - s * L * .24 * math.sin(math.pi * q) * math.sin(g), y + L * q * math.sin(g) + s * L * .24 * math.sin(math.pi * q) * math.cos(g)) for s in (1, -1) for q in ([j / 10 for j in range(11)][::s])], fill=150)
    hA = T.filter(ImageFilter.GaussianBlur(9 * S)); im = Image.composite(Image.new('RGB', (W, H), hx('#2E8A70')), im, hA.point(lambda v: int(v * .7))); em = ImageChops.screen(em, Image.merge('RGB', [hA.point(lambda v, k=k: int(v * k)) for k in (.05, .55, .34)])); im = Image.composite(Image.new('RGB', (W, H), hx('#7CF5C0')), im, T); em = Image.composite(Image.new('RGB', (W, H), hx('#38E896')), em, T)
    FL = [(150, 250, 74), (420, 330, 52), (640, 190, 80), (905, 320, 56), (1110, 215, 84), (1390, 320, 54), (1590, 190, 78), (1840, 300, 66), (1990, 170, 48)]
    for x, y, q in FL: f.ellipse([(x - q * 1.5) * S, (y - q * 1.5) * S, (x + q * 1.5) * S, (y + q * 1.5) * S], fill=110)
    F = F.filter(ImageFilter.GaussianBlur(22 * S)); em = ImageChops.screen(em, Image.merge('RGB', [F.point(lambda v, k=k: int(v * k)) for k in (.16, .62, .46)])); im = ImageChops.screen(im, Image.merge('RGB', [F.point(lambda v, k=k: int(v * k)) for k in (.12, .50, .40)])); d, e = ImageDraw.Draw(im), ImageDraw.Draw(em)
    for x, y, q in FL: flor_luna(d, x * S, y * S, q * S, hx('#ECFFF2'), hx('#5FD8A0'), x); flor_luna(e, x * S, y * S, q * S, hx('#8FE0B8'), hx('#22B070'), x)
    for x, y, k, g in ((290, 130, .95, .35), (790, 110, .80, -.4), (1270, 110, .95, .5), (1730, 120, .85, -.3), (520, 90, .5, .9), (1480, 90, .5, -.9), (1010, 80, .5, .3)): polilla(d, x * S, y * S, k * S, g, hx('#A6FFD6'), hx('#1C4A4E')); polilla(e, x * S, y * S, k * S, g, hx('#4CF0A4'), hx('#062A20'))
    for i in range(150): x, y, q = r.uniform(0, W), r.uniform(0, H * .8), r.choice((1.5, 2, 3)) * S; d.ellipse([x - q, y - q, x + q, y + q], fill=hx('#B8FFE0')); e.ellipse([x - q, y - q, x + q, y + q], fill=hx('#7CFFC4'))
    im.resize((2048, 512), Image.LANCZOS).save(TEX + 'Espanto_C.png', optimize=True); em.resize((1024, 256), Image.LANCZOS).save(TEX + 'Espanto_E.png', optimize=True)
def interior_espanto():
    """el interior del Espanto a dos tintas: noche y verde que alumbra (parte del que pinta r13_bus_alta; se puede repetir)"""
    R = [(0, '#06101F'), (.16, '#0F3346'), (.34, '#1C7A72'), (.50, '#46D69A'), (.72, '#A2FFD2'), (1, '#F2FFF8')]; L = []
    for v in range(256):
        t = v / 255; i = max(k for k in range(len(R) - 1) if t >= R[k][0]); q = (t - R[i][0]) / (R[i + 1][0] - R[i][0]); L.append([int(a + (b - a) * q) for a, b in zip(hx(R[i][1]), hx(R[i + 1][1]))])
    for n in ('BusInterior', 'BusFrente'):
        im = Image.open(f'{TEX}{n}Espanto_C.png').convert('RGB')
        p = im.resize((1, 1), Image.BOX).getpixel((0, 0))
        if p[0] < p[1]: continue                                                # ya esta en verde
        g = im.convert('L'); Image.merge('RGB', [g.point([l[k] for l in L]) for k in range(3)]).save(f'{TEX}{n}Espanto_C.png', optimize=True)
if __name__ == '__main__': [f() for f in (carnaval, espanto, interior_espanto)]; print('R13 pintura Carnaval y Espanto')
