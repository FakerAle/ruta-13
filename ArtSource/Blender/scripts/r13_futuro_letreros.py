# -*- coding: utf-8 -*-
"""Letreros de luz de Ruta 3013 (PIL, python del sistema): python3 r13_futuro_letreros.py"""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
AQ = os.path.dirname(os.path.abspath(__file__)); TEX = AQ + '/../../../Assets/Ruta13/Art/Texturas/'; FU = AQ + '/../../../Assets/Ruta13/Fonts/Nunito-900.ttf'
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def luz(masc, color, r, k=.9, centro=.55):
    """tubo de luz: nucleo casi blanco y halo del color"""
    w, h = masc.size; hal = masc.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * k))); a = ImageChops.lighter(hal, masc); c = hx(color); nuc = tuple(int(q + (255 - q) * centro) for q in c); o = Image.composite(Image.new('RGB', (w, h), nuc), Image.new('RGB', (w, h), c), masc); o.putalpha(a); return o
def letrero():
    W, H = 1024, 512; L = Image.new('RGBA', (W, H), (70, 220, 230, 0)); m = lambda: Image.new('L', (W, H), 0)
    f = m(); d = ImageDraw.Draw(f); d.rounded_rectangle([26, 26, W - 27, H - 27], 70, outline=255, width=11)
    for x0, x1 in ((330, 694),): d.rectangle([x0, H - 60, x1, H], fill=0)
    fondo = m(); ImageDraw.Draw(fondo).rounded_rectangle([30, 30, W - 31, H - 31], 66, fill=96); vel = Image.new('RGBA', (W, H), hx('#1B2F86') + (0,)); vel.putalpha(fondo); L.alpha_composite(vel); L.alpha_composite(luz(f, '#36D6E0', 13))
    a = m(); d = ImageDraw.Draw(a); fo = ImageFont.truetype(FU, 96); t = 'TERMINAL'; an = sum(d.textlength(c, font=fo) + 12 for c in t) - 12; x = (W - an) / 2
    for c in t: d.text((x, 62), c, font=fo, fill=255); x += d.textlength(c, font=fo) + 12
    L.alpha_composite(luz(a, '#49DDE6', 10)); b = m(); d = ImageDraw.Draw(b); d.text((W / 2, 322), '13', font=ImageFont.truetype(FU, 300), fill=255, anchor='mm'); L.alpha_composite(luz(b, '#FFA63A', 18, 1.0, .42))
    for s in (-1, 1):                                   # dos estrellitas de cafe a los lados
        q = m(); d = ImageDraw.Draw(q); cx, cy = W / 2 + s * 330, 320
        for i in range(5): g = math.radians(72 * i - 90); d.ellipse([cx + 44 * math.cos(g) - 24, cy + 44 * math.sin(g) - 24, cx + 44 * math.cos(g) + 24, cy + 44 * math.sin(g) + 24], fill=255)
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=0); L.alpha_composite(luz(q, '#F06AD2', 12))
    al = L.getchannel('A'); r = Image.new('L', (W, H), 255); d = ImageDraw.Draw(r); [d.line([0, y, W, y], fill=205, width=2) for y in range(0, H, 8)]; L.putalpha(ImageChops.multiply(al, r)); L.save(TEX + 'LetreroHolo_C.png', optimize=True)
def mapa():
    W = 512; L = Image.new('RGBA', (W, W), hx('#3CC8DC') + (0,)); f = Image.new('L', (W, W), 0); ImageDraw.Draw(f).rounded_rectangle([14, 14, W - 15, W - 15], 46, fill=110); v = Image.new('RGBA', (W, W), hx('#1B2F86') + (0,)); v.putalpha(f); L.alpha_composite(v)
    b = Image.new('L', (W, W), 0); d = ImageDraw.Draw(b); d.rounded_rectangle([14, 14, W - 15, W - 15], 46, outline=255, width=9)
    L.alpha_composite(luz(b, '#36D6E0', 9)); q = Image.new('L', (W, W), 0); d = ImageDraw.Draw(q); P = [(92, 400), (170, 330), (150, 240), (250, 200), (330, 270), (420, 130)]; d.line(P, fill=255, width=20, joint='curve'); L.alpha_composite(luz(q, '#FFA63A', 9)); e = Image.new('L', (W, W), 0); d = ImageDraw.Draw(e); [d.ellipse([x - 23, y - 23, x + 23, y + 23], fill=255) for x, y in P]; L.alpha_composite(luz(e, '#F06AD2', 8)); L.save(TEX + 'MapaHolo_C.png', optimize=True)
def ruana():
    """tela de ruana: franjas tejidas"""
    W = 256; o = Image.new('RGB', (W, W)); d = ImageDraw.Draw(o); B = [('#8E2B3A', 30), ('#F1DFC0', 8), ('#B4452F', 26), ('#F2B53C', 10), ('#B4452F', 10), ('#1F7D80', 18), ('#F1DFC0', 6), ('#8E2B3A', 20)]; y = 0
    while y < W:
        for c, h in B: d.rectangle([0, y, W, y + h], fill=hx(c)); y += h
    p = o.load(); rnd = random.Random(3)
    for y in range(W):
        for x in range(W): k = (.92 if (x // 3 + y // 3) % 2 else 1.06) * rnd.uniform(.95, 1.05); p[x, y] = tuple(min(255, int(c * k)) for c in p[x, y])
    o.save(TEX + 'Ruana_C.png', optimize=True)
letrero(); mapa(); ruana(); print('R13 letreros de luz')
