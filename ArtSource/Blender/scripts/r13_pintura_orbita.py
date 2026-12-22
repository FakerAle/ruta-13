# -*- coding: utf-8 -*-
"""Pintura de Orbita 13: Orbita_C.png (2048x1024; mitad de arriba = costado derecho, mitad de abajo = izquierdo, para que el 13 se lea en los dos),
OrbitaCabina_C.png (1024x512, cupula con cielo y tablero) y Chorro_C.png (128x256, chorro de luz con alfa). python3 r13_pintura_orbita.py"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
TEX = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/Assets/Ruta13/Art/Texturas/'; PI2 = 2 * math.pi
def hx(c): c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def grad(w, h, paradas, ang=0):
    """degradado lineal en 1D estirado y girado"""
    n = 512; g = Image.new('RGB', (n, 1)); P = [(t, hx(c)) for t, c in paradas]
    for i in range(n):
        t = i / (n - 1); a = [p for p in P if p[0] <= t][-1]; b = ([p for p in P if p[0] > t] or [a])[0]; k = 0 if b is a else (t - a[0]) / (b[0] - a[0]); g.putpixel((i, 0), tuple(round(a[1][j] + (b[1][j] - a[1][j]) * k) for j in range(3)))
    if ang == 90: return g.resize((h, w), Image.BICUBIC).transpose(Image.ROTATE_270)
    return g.resize((w, h), Image.BICUBIC)
def suma(im, capa): return ImageChops.screen(im, capa)
def nube(im, sem, cols, n, r0, r1, desen, aplasta=.6):
    rnd = random.Random(sem); c = Image.new('RGB', im.size); d = ImageDraw.Draw(c)
    for i in range(n): x, y, r = rnd.uniform(0, im.width), rnd.gauss(im.height * .5, im.height * .26), rnd.uniform(r0, r1); k = rnd.uniform(.15, .55); d.ellipse([x - r, y - r * aplasta, x + r, y + r * aplasta], fill=tuple(round(v * k) for v in hx(rnd.choice(cols))))
    return suma(im, c.filter(ImageFilter.GaussianBlur(desen)))
def estrellas(im, sem, n, gordas, k=1):
    rnd = random.Random(sem); c = Image.new('RGB', im.size); d = ImageDraw.Draw(c); b = Image.new('RGB', im.size); e = ImageDraw.Draw(b)
    for i in range(n): x, y, r = rnd.uniform(0, im.width), rnd.uniform(0, im.height), rnd.choice((1, 1, 1.4, 1.9, 2.6)) * k; v = rnd.randint(120, 255); d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, min(255, v + 30)))
    for x, y, r in gordas:
        for dd, kk in ((d, 1), (e, 1.2)): dd.polygon([(x + (r if i % 2 == 0 else r * .13) * kk * math.cos(i * math.pi / 4), y + (r if i % 2 == 0 else r * .13) * kk * math.sin(i * math.pi / 4)) for i in range(8)], fill=(255, 255, 255) if dd is d else (120, 150, 255)); dd.ellipse([x - r * .2, y - r * .2, x + r * .2, y + r * .2], fill=(255, 255, 255))
    return suma(suma(im, b.filter(ImageFilter.GaussianBlur(10 * k))), c)
def trece(im, x, y, h, inc=.22):
    """13 geometrico propio, inclinado"""
    S = 3; W, H = im.size; m = Image.new('L', (W * S, H * S)); d = ImageDraw.Draw(m); g = h * .215; P = lambda u, v: ((x + (u - v * inc * 0 + (-v) * inc) * 1) * S, (y + v) * S); h2 = h / 2
    def trazo(p):
        for q, w in zip(p, p[1:]):
            n = max(1, int(math.dist(P(*q), P(*w)) / 2))
            for i in range(n + 1): u, v = P(q[0] + (w[0] - q[0]) * i / n, q[1] + (w[1] - q[1]) * i / n); d.ellipse([u - g * S / 2, v - g * S / 2, u + g * S / 2, v + g * S / 2], fill=255)
    a = h2 - g / 2; trazo([(-h * .50, -a * .55), (-h * .30, -a), (-h * .30, a)]); r = a / 2 + .5
    arc = lambda cy, a0, a1: [(h * .16 + r * 1.22 * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))) for t in range(a0, a1 + 1, 6)]
    trazo([(-h * .06, -a * .72)] + arc(-a / 2, -140, 90)); trazo(arc(a / 2, -90, 140) + [(-h * .06, a * .72)]); m = m.resize((W, H), Image.LANCZOS); halo = m.filter(ImageFilter.GaussianBlur(h * .10))
    im = suma(im, Image.composite(Image.new('RGB', (W, H), hx('#6A4CFF')), Image.new('RGB', (W, H)), halo)); return Image.composite(grad(W, H, [(0, '#FFFFFF'), (.5, '#FFFFFF'), (1, '#E6DAFF')]), im, m)
def costado(der):
    W, H = 2048, 512; im = grad(W, H, [(0, '#3A1AA8'), (.30, '#4A1FB4'), (.55, '#34148C'), (.80, '#2A1276'), (1, '#5A28D0')]); im = nube(im, 5, ['#C23CFF', '#FF4FC8', '#4A5CFF', '#22C8FF'], 46, 60, 230, 46); im = nube(im, 9, ['#FF7AE0', '#38E0FF'], 18, 20, 80, 22, .35)
    im = estrellas(im, 3, 420, [(700, 250, 34), (860, 380, 22), (1010, 150, 24), (1520, 250, 40), (1650, 180, 22), (1790, 250, 26), (420, 130, 20), (250, 70, 26), (1440, 400, 22), (560, 160, 16)])
    if not der: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return trece(im, 1190 if der else W - 1190, 318, 178)       # y = .058 · z = .20
a = Image.new('RGB', (2048, 1024)); a.paste(costado(True), (0, 0)); a.paste(costado(False), (0, 512)); a.save(TEX + 'Orbita_C.png', optimize=True)
# ---- cupula
S = 2; W, H = 1024 * S, 512 * S; im = grad(W, H, [(0, '#1B1650'), (.35, '#16285E'), (.62, '#152046'), (.80, '#3A2340'), (1, '#7A3F2A')], 90); im = nube(im, 2, ['#3A5CFF', '#8A3CFF', '#1FA0E0'], 26, 120, 420, 110, .5)
c = Image.new('RGB', (W, H)); d = ImageDraw.Draw(c)
for p, col, g in (([(-100, 700), (500, 480), (1000, 160), (1500, 40), (2150, -60)], '#28D8F0', 74), ([(-100, 560), (420, 350), (900, 70), (1300, -60)], '#8C3CFF', 90), ([(900, 620), (1400, 380), (1800, 230), (2150, 170)], '#5A50FF', 60)):
    q = []; P = [p[0]] + p + [p[-1]]
    for i in range(1, len(P) - 2): q += [tuple(.5 * ((2 * P[i][j]) + (P[i + 1][j] - P[i - 1][j]) * t + (2 * P[i - 1][j] - 5 * P[i][j] + 4 * P[i + 1][j] - P[i + 2][j]) * t * t + (3 * P[i][j] - P[i - 1][j] - 3 * P[i + 1][j] + P[i + 2][j]) * t ** 3) for j in (0, 1)) for t in (k / 24 for k in range(24))]
    d.line(q, fill=hx(col), width=g, joint='curve')
im = suma(im, c.filter(ImageFilter.GaussianBlur(70))); c2 = c.filter(ImageFilter.GaussianBlur(16)).point(lambda v: v * .42); im = suma(im, c2); im = estrellas(im, 7, 300, [(420, 190, 46), (760, 420, 26), (1320, 260, 54), (1660, 120, 30), (1780, 470, 24), (210, 420, 24)], 1.6)
o = Image.new('RGB', (W, H)); d = ImageDraw.Draw(o); m = Image.new('L', (W, H)); e = ImageDraw.Draw(m)                                  # sillas y tablero a contraluz
for x in (640, 1408):
    for dd, col, q in ((d, '#FFB45A', 0), (e, 235, 0), (d, '#2A1830', 11)): f = hx(col) if isinstance(col, str) else col; dd.rounded_rectangle([x - 150 + q, 590 + q, x + 150 - q, 1100], 70, fill=f); dd.rounded_rectangle([x - 80 + q, 500 + q, x + 80 - q, 640], 44, fill=f)
for dd, f in ((d, hx('#151030')), (e, 255)): dd.polygon([(0, 930), (500, 880), (1548, 880), (2048, 930), (2048, 1024), (0, 1024)], fill=f)
d.line([(0, 930), (500, 880), (1548, 880), (2048, 930)], fill=hx('#38E6F5'), width=9); [d.ellipse([x - 9, 915, x + 9, 933], fill=hx(q)) for x, q in zip(range(620, 1500, 80), ('#FF4FC8', '#38E6F5', '#FFC24A') * 4)]; d.arc([1290, 760, 1526, 996], 190, 350, fill=hx('#38E6F5'), width=14)
im = Image.composite(o, im, m); im = suma(im, o.filter(ImageFilter.GaussianBlur(26)).point(lambda v: v * .35)); im.resize((1024, 512), Image.LANCZOS).save(TEX + 'OrbitaCabina_C.png', optimize=True)
# ---- chorro: v = 1 boca, v = 0 punta
w, h = 128, 256; ch = Image.new('RGBA', (w, h))
for y in range(h):
    for x in range(w): t = y / (h - 1); u = abs(x / (w - 1) * 2 - 1); al = (1 - t) ** 1.5 * max(0, 1 - u ** 2.2) ** 1.2; k = max(0, 1 - u * 1.6) * (1 - t) ** .8; ch.putpixel((x, y), (round(60 + 195 * k), round(225 + 30 * k), 255, round(255 * min(1, al * 1.1))))
ch.save(TEX + 'Chorro_C.png', optimize=True); print('R13 pintura de Orbita')
