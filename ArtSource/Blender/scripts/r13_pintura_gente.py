# -*- coding: utf-8 -*-
"""Pinturas de la segunda entrega: atlas de la gente (ropa y caras), hoja de cuaderno y grietas. python3 r13_pintura_gente.py [gente hoja grietas]"""
import os, sys, math, random; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from r13_atlas_gente import CAS, CARA
from r13_pintura_flota import hx, suave, vertical, TEX, PI2
FUENTE = 'Nunito-900.ttf'
# atlas 1024: 8 x 8 casillas de 128; las filas 4 a 7 son 8 caras de 256
LISO = dict(piel1='#F6CBA6', piel2='#E2A678', piel3='#BF7F52', piel4='#94603E', negro='#2A1E22', castano='#6A3E26', cano='#F0ECE8', blanco='#FFFDF6', jean='#3E5E94', cuero='#8A5430', amarillo='#FFC52E', azul='#2F78DC',
            rojo='#E23A2E', violeta='#5A3A82', menta='#8AE6D2', marino='#24407E', kraft='#DDAE70', verde='#44A452', tinta='#1C1618')

def casilla(n, S=512):
    r = random.Random(n); d = None
    if n in LISO: return Image.new('RGB', (S, S), hx(LISO[n]))
    def base(c): im = Image.new('RGB', (S, S), hx(c)); return im, ImageDraw.Draw(im)
    if n == 'paja':
        im, d = base('#F4DDA4')
        for j in range(16):
            for i in range(17): x = (i - (j % 2) * .5) * 32; y = j * 32; d.polygon([(x + 2, y + 28), (x + 18, y + 4), (x + 30, y + 4), (x + 14, y + 28)], fill=hx(r.choice(('#FFEEC2', '#E9CB88', '#F8E3AE'))))
    elif n == 'vueltiao':
        im, d = base('#FFF3D6')
        for j, c in enumerate(('#2A1E1E', None, '#2A1E1E', None, '#2A1E1E', None, '#2A1E1E', None)):
            if c: d.rectangle([0, j * 64 + 6, S, j * 64 + 44], fill=hx(c))
            if c:
                for i in range(8): x = i * 64; y = j * 64 + 25; d.polygon([(x + 10, y), (x + 32, y - 14), (x + 54, y), (x + 32, y + 14)], fill=hx('#FFF3D6'))
    elif n == 'ruana':
        im, d = base('#B2332C')
        for y, g, c in ((30, 26, '#F6D9A0'), (70, 12, '#2E3F6E'), (96, 12, '#F0A63A'), (250, 14, '#F6D9A0'), (276, 34, '#7E1F22'), (322, 14, '#F6D9A0'), (430, 20, '#F0A63A'), (466, 12, '#2E3F6E'), (488, 12, '#F6D9A0')): d.rectangle([0, y, S, y + g], fill=hx(c))
    elif n == 'flores':
        im, d = base('#17A8A4')
        for k in range(34):
            x, y, q = r.uniform(0, S), r.uniform(0, S), r.uniform(20, 30); c = hx(r.choice(('#FFE25A', '#FF7FA8', '#FFFFFF')))
            for i in range(5): a = PI2 * i / 5; d.ellipse([x + q * .7 * math.cos(a) - q * .5, y + q * .7 * math.sin(a) - q * .5, x + q * .7 * math.cos(a) + q * .5, y + q * .7 * math.sin(a) + q * .5], fill=c)
            d.ellipse([x - q * .4, y - q * .4, x + q * .4, y + q * .4], fill=hx('#E2742A'))
    elif n == 'delantal':
        im, d = base('#FFFDF6')
        for i in range(17): d.ellipse([i * 32 - 16, S - 46, i * 32 + 16, S - 12], fill=hx('#F6C6C0'))
        d.rectangle([0, S - 74, S, S - 62], fill=hx('#E8584E')); d.rounded_rectangle([160, 150, 352, 320], 24, outline=hx('#E8B6A8'), width=10)
    elif n == 'cometa':
        im, d = base('#E23A2E'); d.polygon([(S / 2, 0), (S, S / 2), (S / 2, S / 2)], fill=hx('#FFC52E')); d.rectangle([0, 0, S / 2, S / 2], fill=hx('#E23A2E')); d.rectangle([S / 2, 0, S, S / 2], fill=hx('#FFC52E')); d.rectangle([0, S / 2, S / 2, S], fill=hx('#2F78DC')); d.rectangle([S / 2, S / 2, S, S], fill=hx('#3FC07A'))
    elif n == 'rayas':
        im, d = base('#FFFDF6')
        for i in range(8): d.rectangle([i * 64, 0, i * 64 + 30, S], fill=hx('#3B7ED0'))
    elif n == 'escocesa':
        im, d = base('#2A3F86')
        for i in range(5): d.rectangle([i * 110 + 20, 0, i * 110 + 56, S], fill=hx('#1B2A60')); d.rectangle([i * 110 + 80, 0, i * 110 + 90, S], fill=hx('#F2D36A'))
        for i in range(5): d.rectangle([0, i * 110 + 40, S, i * 110 + 60], fill=hx('#D2443A'))
    elif n == 'morral':
        im, d = base('#F0563E'); d.rounded_rectangle([70, 220, 442, 452], 50, fill=hx('#D13A2A')); d.rectangle([70, 268, 442, 284], fill=hx('#FFC52E')); d.rounded_rectangle([60, 40, 452, 150], 50, fill=hx('#FF7A5C')); d.rounded_rectangle([232, 120, 280, 190], 14, fill=hx('#FFC52E'))
    elif n == 'chal':
        im, d = base('#7A3F9E')
        for k in range(16):
            x, y, q = r.uniform(30, S - 30), r.uniform(30, S - 150), r.uniform(24, 34)
            for i in range(5): a = PI2 * i / 5 + k; d.ellipse([x + q * .7 * math.cos(a) - q * .5, y + q * .7 * math.sin(a) - q * .5, x + q * .7 * math.cos(a) + q * .5, y + q * .7 * math.sin(a) + q * .5], fill=hx(r.choice(('#FF9AC2', '#FFD56A', '#F2E4FF'))))
            d.ellipse([x - q * .35, y - q * .35, x + q * .35, y + q * .35], fill=hx('#FFF6D0'))
        d.rectangle([0, S - 96, S, S - 80], fill=hx('#FFD56A'))
        for i in range(22): d.rectangle([i * 24, S - 70, i * 24 + 12, S], fill=hx('#E9D2F6'))
    elif n == 'pan':
        im, d = base('#E9A452')
        for i in range(5): d.line([(60, 70 + i * 100), (450, 20 + i * 100)], fill=hx('#FFE0A4'), width=34)
    elif n == 'tiple':
        im, d = base('#E8903E'); d.ellipse([170, 150, 342, 322], fill=hx('#F8C878')); d.ellipse([192, 172, 320, 300], fill=hx('#3A1C10')); d.rectangle([150, 400, 362, 430], fill=hx('#5A2E16'))
        for i in range(4): d.line([(226 + i * 20, 0), (226 + i * 20, 415)], fill=hx('#FFF6DC'), width=4)
    elif n == 'canasto':
        im, d = base('#B5783C')
        for j in range(8):
            for i in range(9): x = i * 64 - (j % 2) * 32; d.rounded_rectangle([x + 4, j * 64 + 8, x + 60, j * 64 + 56], 20, fill=hx(r.choice(('#E2AA62', '#D09450', '#F0BE78'))))
    return im

def cara(piel, quien, S=1024):
    """cara vista de frente; el centro de la casilla es el centro de la cabeza"""
    im = Image.new('RGB', (S, S), hx(LISO[piel])); d = ImageDraw.Draw(im); c = S / 2
    osc = tuple(int(v * .62) for v in hx(LISO[piel])); cal = tuple(int(a * .55 + b * .45) for a, b in zip(hx(LISO[piel]), hx('#F2604E')))
    for s in (-1, 1): e = Image.new('L', (S, S)); ImageDraw.Draw(e).ellipse([c + s * 235 - 92, 560, c + s * 235 + 92, 700], fill=150); im.paste(Image.new('RGB', (S, S), cal), (0, 0), e.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im); ojo = '#231820'; y = 500; ex = 168
    if quien == 'abuela':                                     # ojos sonrientes y anteojos
        for s in (-1, 1): d.arc([c + s * ex - 58, y - 30, c + s * ex + 58, y + 80], 195, 345, fill=hx(ojo), width=30)
        for s in (-1, 1): d.ellipse([c + s * ex - 112, y - 92, c + s * ex + 112, y + 118], outline=hx('#F4C24A'), width=24)
        d.line([(c - 58, y), (c + 58, y)], fill=hx('#F4C24A'), width=22)
    else:
        for s in (-1, 1):
            d.ellipse([c + s * ex - 50, y - 72, c + s * ex + 50, y + 72], fill=hx(ojo)); d.ellipse([c + s * ex - 26, y - 52, c + s * ex + 14, y - 10], fill=(255, 255, 255))
            if quien in ('senora', 'estudiante', 'enfermera'): d.line([(c + s * (ex + 34), y - 52), (c + s * (ex + 86), y - 96)], fill=hx(ojo), width=20)
    ce = {'campesino': '#3A2418', 'musico': '#1E1418', 'abuela': '#CFC6C0', 'panadero': '#8A5430', 'nino': '#5A3420'}.get(quien, '#3A2226')
    for s in (-1, 1): d.arc([c + s * ex - 88, y - 168, c + s * ex + 88, y - 50], 205, 335, fill=hx(ce), width=34 if quien in ('campesino', 'musico', 'panadero') else 24)
    d.arc([c - 34, y + 60, c + 34, y + 124], 20, 160, fill=osc, width=20)
    if quien in ('campesino', 'musico'):
        b = suave([(c - 190, y + 214), (c - 110, y + 146), (c, y + 172), (c + 110, y + 146), (c + 190, y + 214), (c + 100, y + 226), (c, y + 204), (c - 100, y + 226), (c - 190, y + 214)]); d.polygon(b, fill=hx(ce)); d.arc([c - 70, y + 170, c + 70, y + 272], 25, 155, fill=hx('#7A2A22'), width=20)
    elif quien in ('nino', 'estudiante', 'panadero'):           # sonrisa abierta
        d.pieslice([c - 112, y + 96, c + 112, y + 276], 0, 180, fill=hx('#8A2A26')); d.rectangle([c - 92, y + 186, c + 92, y + 212], fill=(255, 255, 255)); d.pieslice([c - 60, y + 218, c + 60, y + 290], 180, 360, fill=hx('#F0705E'))
    else: d.arc([c - 96, y + 90, c + 96, y + 226], 22, 158, fill=hx('#C2362E' if quien in ('senora', 'enfermera') else '#8A3A2E'), width=32)
    if quien == 'nino':
        for s in (-1, 1):
            for q, w in ((200, 92), (240, 118), (270, 84)): d.ellipse([c + s * q - 11, y + w - 11, c + s * q + 11, y + w + 11], fill=osc)
    return im

def gente():
    A = Image.new('RGB', (1024, 1024))
    for i, n in enumerate(CAS): A.paste(casilla(n).resize((128, 128), Image.LANCZOS), ((i % 8) * 128, (i // 8) * 128))
    for i, (p, q) in enumerate(CARA): A.paste(cara(p, q).resize((256, 256), Image.LANCZOS), ((i % 4) * 256, 512 + (i // 4) * 256))
    A.save(TEX + 'Gente_C.png', optimize=True); print('R13 pintura Gente')

def renglon(d, x0, x1, y, alto, r, tinta, g):
    """letra corrida que no dice nada: palabras hechas de lazos"""
    x = x0
    while x < x1 - alto:
        fin = min(x1, x + r.uniform(2.2, 6.0) * alto); P = [(x, y)]
        while x < fin:
            k = r.random(); w = alto * r.uniform(.28, .46)
            if k < .16: P += [(x + w * .5, y - alto * 1.25), (x + w * .15, y - alto * 1.1), (x + w, y)]
            elif k < .28: P += [(x + w * .3, y - alto * .5), (x + w * .55, y + alto * .7), (x + w * .1, y + alto * .55), (x + w, y - alto * .1)]
            else: P += [(x + w * .45, y - alto * r.uniform(.42, .62)), (x + w, y + r.uniform(-.06, .06) * alto)]
            x += w
        d.line(suave(P, 6), fill=tinta, width=g, joint='curve'); x += alto * r.uniform(.35, .6)

def hoja():
    S = 2; W, H = 512 * S, 660 * S; r = random.Random(32); im = vertical(W, H, [(0, '#F2E2B8'), (.5, '#EAD6A2'), (1, '#D6B87C')])
    m = Image.effect_noise((W // 8, H // 8), 60).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(26)); im = Image.composite(Image.new('RGB', (W, H), hx('#B98F52')), im, m.point(lambda v: max(0, min(150, (v - 128) * 9)))); d = ImageDraw.Draw(im)
    for i in range(22): y = (92 + i * 25) * S; d.line([(0, y), (W, y + 3)], fill=hx('#8FA8B4'), width=2 * S)
    d.line([(74 * S, 0), (74 * S, H)], fill=hx('#C8604E'), width=3 * S); tinta = hx('#22304E')
    for i in range(22):
        if i in (3, 10, 11, 12, 13, 14): continue
        renglon(d, 88 * S, (476 if i % 5 != 4 else r.randint(250, 400)) * S, (90 + i * 25) * S, 15 * S, r, tinta, 3 * S)
    # dibujo a lapiz rojo: la carretera y sus curvas, la ultima encerrada en un circulo
    c = suave([(110, 430), (160, 352), (236, 420), (292, 340), (352, 414), (404, 356), (440, 352)], 14); d.line([(x * S, y * S) for x, y in c], fill=hx('#A8362A'), width=6 * S, joint='curve')
    for k in range(2): d.ellipse([(400 - k * 3) * S, (322 - k * 4) * S, (474 + k * 2) * S, (386 + k * 3) * S], outline=hx('#A8362A'), width=3 * S)
    for k, (x, y) in enumerate(((132, 374), (200, 400), (266, 366), (326, 392))): d.line([((x - 7) * S, y * S), ((x + 7) * S, (y - 10) * S)], fill=tinta, width=3 * S)
    q = Image.new('RGB', (W, H), (255, 255, 255)); e = ImageDraw.Draw(q)      # cerco de taza y manchas de humedad
    e.ellipse([300 * S, 520 * S, 450 * S, 664 * S], outline=hx('#B48A54'), width=10 * S); e.ellipse([306 * S, 528 * S, 444 * S, 656 * S], outline=hx('#D2B284'), width=5 * S)
    im = ImageChops.multiply(im, q.filter(ImageFilter.GaussianBlur(3))); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).rectangle([16 * S, 16 * S, W - 16 * S, H - 16 * S], fill=255); im = Image.composite(im, ImageChops.multiply(im, Image.new('RGB', (W, H), hx('#B08A58'))), b.filter(ImageFilter.GaussianBlur(18 * S)))
    for a, o, w in (((0, 330, 512, 322), 60, 4), ((256, 0, 262, 660), 60, 4)):      # dobleces
        l = Image.new('L', (W, H)); ImageDraw.Draw(l).line([v * S for v in a], fill=90, width=w * S); im = Image.composite(Image.new('RGB', (W, H), hx('#8A6A3C')), im, l.filter(ImageFilter.GaussianBlur(2 * S)))
    im.resize((512, 512), Image.LANCZOS).save(TEX + 'HojaCuaderno_C.png', optimize=True); print('R13 pintura HojaCuaderno')

def grietas():
    """capa transparente: grietas que nacen de un golpe y se ramifican hasta los bordes"""
    S = 2; N = 1024 * S; r = random.Random(77); seg = []; cx, cy = .46, .45
    # pedazos grandes hacia los bordes y menudos junto al golpe: celdas de Voronoi con las juntas quebradas
    sit = [(cx + .02, cy + .03)] + [(cx + .17 * math.cos(PI2 * i / 5 + .3) * r.uniform(.8, 1.2), cy + .17 * math.sin(PI2 * i / 5 + .3) * r.uniform(.8, 1.2)) for i in range(5)] + [(cx + .47 * math.cos(PI2 * i / 7 + .1) * r.uniform(.85, 1.1), cy + .47 * math.sin(PI2 * i / 7 + .1) * r.uniform(.85, 1.1)) for i in range(7)]
    hechas = {}
    for i, p in enumerate(sit):
        pol = [(-.02, -.02), (1.02, -.02), (1.02, 1.02), (-.02, 1.02)]
        for j, q in enumerate(sit):
            if i == j: continue
            mx, my, nx, ny = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, q[0] - p[0], q[1] - p[1]; g = lambda v: (v[0] - mx) * nx + (v[1] - my) * ny; o = []
            for a, b in zip(pol, pol[1:] + pol[:1]):
                ga, gb = g(a), g(b)
                if ga <= 0: o.append(a)
                if (ga < 0) != (gb < 0): t = ga / (ga - gb); o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            pol = o
        for a, b in zip(pol, pol[1:] + pol[:1]):
            if min(a[0], b[0]) < -.01 and max(a[0], b[0]) < 0 or min(a[0], b[0]) > 1 or max(a[1], b[1]) < 0 or min(a[1], b[1]) > 1: continue
            k = tuple(sorted(((round(a[0], 4), round(a[1], 4)), (round(b[0], 4), round(b[1], 4))))); hechas[k] = 1
    dist = lambda v: math.hypot(v[0] - cx, v[1] - cy); gro = lambda v: S * max(5, 24 - 34 * dist(v))
    for a, b in hechas:
        L = math.dist(a, b); m = max(2, int(L / .045)); nx, ny = -(b[1] - a[1]) / max(L, 1e-6), (b[0] - a[0]) / max(L, 1e-6); P = [a] + [(a[0] + (b[0] - a[0]) * k / m + nx * z, a[1] + (b[1] - a[1]) * k / m + ny * z) for k, z in ((k, r.uniform(-.013, .013)) for k in range(1, m))] + [b]
        seg.append([(x * N, y * N, gro((x, y)) * r.uniform(.7, 1.25)) for x, y in P])
        if r.random() < .55 and L > .08:                      # astilla que nace de la junta
            x, y = P[m // 2]; u = math.atan2(ny, nx) + r.choice((0, math.pi)) + r.uniform(-.5, .5); g0 = gro((x, y)) * .55; seg.append([(x * N, y * N, g0), ((x + .035 * math.cos(u)) * N, (y + .035 * math.sin(u)) * N, g0 * .7), ((x + .075 * math.cos(u + .35)) * N, (y + .075 * math.sin(u + .35)) * N, 2)])
    def pinta(dx, dy, mas):
        l = Image.new('L', (N, N)); d = ImageDraw.Draw(l)
        for P in seg:
            for a, b in zip(P, P[1:]):
                w = max(3, (a[2] + b[2]) / 2 + mas); u = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2; ux, uy = math.cos(u), math.sin(u); wa, wb = max(2, (a[2] + mas) / 2), max(1.5, (b[2] + mas) / 2)
                d.polygon([(a[0] + ux * wa + dx, a[1] + uy * wa + dy), (b[0] + ux * wb + dx, b[1] + uy * wb + dy), (b[0] - ux * wb + dx, b[1] - uy * wb + dy), (a[0] - ux * wa + dx, a[1] - uy * wa + dy)], fill=255); d.ellipse([a[0] - wa + dx, a[1] - wa + dy, a[0] + wa + dx, a[1] + wa + dy], fill=255)
        return l
    nucleo = pinta(0, 0, 0); filo = pinta(5 * S, 6 * S, 2 * S); halo = pinta(0, 0, 14 * S).filter(ImageFilter.GaussianBlur(7 * S)).point(lambda v: v // 3)
    im = Image.new('RGBA', (N, N), (*hx('#0C0D12'), 0)); im.paste(Image.new('RGBA', (N, N), (*hx('#10131A'), 255)), (0, 0)); im.putalpha(halo)
    f = Image.new('RGBA', (N, N), (*hx('#B9C4C0'), 0)); f.putalpha(filo.point(lambda v: int(v * .72))); im = Image.alpha_composite(im, f); n = Image.new('RGBA', (N, N), (*hx('#07080C'), 0)); n.putalpha(nucleo); im = Image.alpha_composite(im, n)
    im.resize((1024, 1024), Image.LANCZOS).save(TEX + 'Grietas_C.png', optimize=True); print('R13 pintura Grietas')

def letrero_peaje():
    from PIL import ImageFont
    S = 2; W, H = 1024 * S, 256 * S; im = vertical(W, H, [(0, '#1B5E8C'), (1, '#123C66')]); d = ImageDraw.Draw(im); d.rounded_rectangle([10 * S, 10 * S, W - 10 * S, H - 10 * S], 34 * S, outline=hx('#FFE2A0'), width=9 * S)
    f = ImageFont.truetype(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/Assets/Ruta13/Fonts/' + FUENTE, 176 * S); d.text((W / 2, H / 2 - 6 * S), 'PEAJE', font=f, fill=hx('#FFF3CC'), anchor='mm')
    for s in (-1, 1): x = W / 2 + s * 400 * S; d.ellipse([x - 44 * S, H / 2 - 44 * S, x + 44 * S, H / 2 + 44 * S], fill=hx('#FFC24A')); d.ellipse([x - 28 * S, H / 2 - 28 * S, x + 28 * S, H / 2 + 28 * S], outline=hx('#B8741A'), width=6 * S)
    im.resize((1024, 256), Image.LANCZOS).save(TEX + 'LetreroPeaje_C.png', optimize=True); print('R13 pintura LetreroPeaje')

if __name__ == '__main__':
    arg = sys.argv[1:]
    for f in (gente, hoja, grietas, letrero_peaje):
        if not arg or f.__name__ in arg: f()
