# -*- coding: utf-8 -*-
"""Pinturas de Mirador (atardecer en los cristales) y Niebla (bosque de pinos en el costado). python3 r13_pintura_flota.py"""
import os, sys, math, random; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from PIL import Image, ImageDraw, ImageFilter, ImageChops
TEX = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/Assets/Ruta13/Art/Texturas/'; PI2 = 2 * math.pi
def hx(c): c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def vertical(w, h, P):
    P = [(t, hx(c)) for t, c in P]; g = Image.new('RGB', (1, 512))
    for i in range(512): t = i / 511; a = [p for p in P if p[0] <= t][-1]; b = ([p for p in P if p[0] > t] or [a])[0]; k = 0 if b is a else (t - a[0]) / (b[0] - a[0]); g.putpixel((0, i), tuple(round(a[1][j] + (b[1][j] - a[1][j]) * k) for j in range(3)))
    return g.resize((w, h), Image.BICUBIC)
def suave(p, n=12):
    P = [p[0]] + list(p) + [p[-1]]; o = []
    for i in range(1, len(P) - 2): o += [tuple(.5 * ((2 * P[i][j]) + (P[i + 1][j] - P[i - 1][j]) * t + (2 * P[i - 1][j] - 5 * P[i][j] + 4 * P[i + 1][j] - P[i + 2][j]) * t * t + (3 * P[i][j] - P[i - 1][j] - 3 * P[i + 1][j] + P[i + 2][j]) * t ** 3) for j in (0, 1)) for t in (k / n for k in range(n))]
    return o + [P[-2]]
def monte(d, W, H, y, alt, sem, c, n=7): r = random.Random(sem); d.polygon([(0, H)] + suave([(W * i / n, (y - alt * r.uniform(.35, 1)) * H) for i in range(n + 1)]) + [(W, H)], fill=hx(c))
def mirador():
    S = 2; W, H = 1024 * S, 512 * S; im = vertical(W, H, [(0, '#3B2A86'), (.22, '#8A3A9C'), (.42, '#E0527A'), (.60, '#FF8A3C'), (.74, '#FFC255'), (1, '#FFE08A')]); rnd = random.Random(4)
    l = Image.new('RGB', (W, H)); d = ImageDraw.Draw(l); cx, cy = W * .60, H * .66
    for r, c in ((560, '#5A2A10'), (340, '#7A4018'), (210, '#8A5A20')): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hx(c))
    im = ImageChops.screen(im, l.filter(ImageFilter.GaussianBlur(80))); d = ImageDraw.Draw(im); d.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], fill=hx('#FFF3B8'))
    m = Image.new('L', (W, H)); e = ImageDraw.Draw(m)
    for i in range(26): x, y, w, g = rnd.uniform(-.1, 1) * W, rnd.uniform(.10, .62) * H, rnd.uniform(.12, .42) * W, rnd.uniform(7, 24); e.polygon(suave([(x, y), (x + w * .3, y - g), (x + w * .7, y - g * .7), (x + w, y), (x + w * .6, y + g * .5), (x + w * .2, y + g * .4), (x, y)]), fill=rnd.randint(90, 200))
    im = Image.composite(vertical(W, H, [(0, '#C46AC8'), (.35, '#FF9AA0'), (.7, '#FFE2A0'), (1, '#FFF0C0')]), im, m.filter(ImageFilter.GaussianBlur(3))); d = ImageDraw.Draw(im)
    for y, a, s, c in ((.80, .16, 3, '#A8406E'), (.87, .14, 8, '#7A2C62'), (.94, .12, 5, '#4A1E50'), (1.0, .10, 11, '#2C1440')): monte(d, W, H, y, a, s, c)
    for x, h in ((.10, .30), (.15, .22), (.86, .34), (.92, .25)):
        px, py = x * W, .95 * H; d.line([(px, py), (px + 8, py - h * H)], fill=hx('#2C1440'), width=11)
        for a in (.35, 1.0, -.3, -1.0, -1.57, -2.1, -2.8, 2.1, 2.75): L = 74; d.polygon(suave([(px + 8, py - h * H), (px + 8 + L * .5 * math.cos(a) - 8 * math.sin(a), py - h * H + L * .5 * math.sin(a) + 8 * math.cos(a) - 8), (px + 8 + L * math.cos(a), py - h * H + L * math.sin(a) + 14), (px + 8 + L * .5 * math.cos(a) + 8 * math.sin(a), py - h * H + L * .5 * math.sin(a) - 8 * math.cos(a) - 2)]), fill=hx('#2C1440'))
    im.resize((1024, 512), Image.LANCZOS).save(TEX + 'Mirador_C.png', optimize=True)
def pino(d, x, y, h, c, r):
    """pino de ramas caidas: pisos dentados, un poco distintos entre si"""
    n = 6; P = [(x, y - h)]; L = []
    for i in range(1, n + 1):
        t = i / n; w = h * .235 * t ** .85 * r.uniform(.86, 1.12); z = y - h + h * .93 * t; L.append((w, z)); P += [(x + w, z + h * .020), (x + w * .46, z - h * .022)]
    for w, z in reversed(L): P += [(x - w * .46, z - h * .022), (x - w * r.uniform(.9, 1.08), z + h * .020)]
    d.polygon(P, fill=hx(c)); d.rectangle([x - h * .022, y - h * .08, x + h * .022, y + h * .10], fill=hx(c))
def niebla():
    """bosque en la niebla: abajo termina en el mismo verde de la carroceria"""
    S = 3; W, H = 2048 * S, 256 * S; V = '#0F5A41'; im = vertical(W, H, [(0, '#7FC2B4'), (.25, '#BFE6DC'), (.60, '#8ED0BF'), (1, '#3C8F78')]); r = random.Random(13); d = ImageDraw.Draw(im); mx, my = int(W * .845), int(H * .36)
    g = Image.new('RGB', (W, H)); e = ImageDraw.Draw(g); e.ellipse([mx - 190, my - 190, mx + 190, my + 190], fill=hx('#4A5A50')); im = ImageChops.screen(im, g.filter(ImageFilter.GaussianBlur(60))); d = ImageDraw.Draw(im); d.ellipse([mx - 92, my - 92, mx + 92, my + 92], fill=hx('#FBFFF2'))
    for c, y, h0, h1, paso, velo in (('#79BBAA', .74, .34, .56, .020, 70), ('#4C9A85', .88, .46, .74, .024, 60), ('#237559', 1.0, .50, .92, .031, 34), (V, 1.10, .40, .78, .040, 0)):
        x = -.02
        while x < 1.03:
            px = x * W
            if not (c != '#79BBAA' and abs(px - mx) < 250 and r.random() < .75): pino(d, px, y * H, r.uniform(h0, h1) * H, c, r)
            x += paso * r.uniform(.45, 1.35)
        y < 1.04 and d.rectangle([0, (y - .04) * H, W, H], fill=hx(c))
        if velo:                                                # banco de niebla entre un plano y el siguiente
            m = Image.new('L', (W, H)); e = ImageDraw.Draw(m)
            for i in range(26): cx, w = r.uniform(0, 1) * W, r.uniform(.05, .13) * W; e.ellipse([cx - w, (y - .10) * H - 46, cx + w, (y - .02) * H + 34], fill=velo + 70)
            im = Image.composite(Image.new('RGB', (W, H), hx('#CFEFE6')), im, m.filter(ImageFilter.GaussianBlur(42))); d = ImageDraw.Draw(im)
    b = Image.new('L', (1, H)); [b.putpixel((0, i), int(255 * max(0, min(1, (i / H - .86) / .12)))) for i in range(H)]; im = Image.composite(Image.new('RGB', (W, H), hx(V)), im, b.resize((W, H)))
    im.resize((2048, 256), Image.LANCZOS).save(TEX + 'Niebla_C.png', optimize=True)
if __name__ == '__main__': [f() for f in (mirador, niebla)]; print('R13 pintura de la flota')
