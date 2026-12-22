# -*- coding: utf-8 -*-
"""Pinturas de los tres Elementos (1.1.0): Candela (fuego), Aguacero (agua) y Centella (rayo).
python3 r13_pintura_flota4.py [Nombre...]
Cada bus lleva un atlas de 2048x1024: arriba la piel que da la vuelta a la carroceria (de la nariz a la cola, igual por los dos lados) y abajo ventanas y
parabrisas. Aparte, texturas chicas que se repiten y CORREN en Unity (uvCorre): llama, agua y corriente."""
import os, sys, math, random; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from r13_pintura_flota3 import *
from r13_pintura_flota3 import NR
def lienzo(w, h, P): return vertical(w, h, P)
def capa(im, m, c): return Image.composite(c if isinstance(c, Image.Image) else Image.new('RGB', im.size, hx(c)), im, m)
def borroso(m, r): return m.filter(ImageFilter.GaussianBlur(r))
def adentro(m, r, u=.86): return borroso(m, r).point(lambda v: 255 if v > 255 * u else 0)
def afuera(m, r, u=.14): return borroso(m, r).point(lambda v: 255 if v > 255 * u else 0)
def horizontal(w, h, P): return vertical(h, w, P).transpose(Image.ROTATE_90).transpose(Image.FLIP_TOP_BOTTOM).resize((w, h)) if False else vertical(h, w, P).rotate(90, expand=True).transpose(Image.FLIP_LEFT_RIGHT)
def brillos(P, n, k=1):
    """dos reflejos inclinados sobre un vidrio"""
    w, h = P.size; L = Image.new('L', P.size); q = ImageDraw.Draw(L); q.polygon([(w * .60, 0), (w * .78, 0), (w * .34, h), (w * .16, h)], fill=int(52 * k)); q.polygon([(w * .85, 0), (w * .91, 0), (w * .47, h), (w * .41, h)], fill=int(52 * k)); return Image.composite(Image.new('RGB', P.size, (255, 255, 255)), P, L)
def cinta_v(P0, ancho, n=40):
    """lengua: contorno de una cinta de ancho variable sobre la curva P0 (ancho = funcion(t))"""
    C = suave(P0, n); m = len(C); A, B = [], []
    for i, (x, y) in enumerate(C):
        a, b = C[max(0, i - 1)], C[min(m - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; w = ancho(i / (m - 1)) / 2; A.append((x - dy / l * w, y + dx / l * w)); B.append((x + dy / l * w, y - dx / l * w))
    return A + B[::-1]

# ==================================================================== CANDELA
def lengua(e, x, y, L, w, sube, onda, f=0): e.polygon(cinta_v([(x + L * t, y - sube * t ** 1.3 + onda * math.sin(f + 5.2 * t) * (.35 + .65 * t)) for t in (0, .2, .4, .6, .8, 1)], lambda t: max(.5, w * (1 - t) ** .78 * (1 + .18 * math.sin(t * 7 + f)))), fill=255)
def llamas(W, H, base, caminos, frente, colores, borde='#FFF0B4', b=5):
    """llamas de carro de carreras: nacen en la nariz y se van hacia la cola en lenguas largas; tres capas de color y filete claro"""
    im = base; m = Image.new('L', (W, H)); e = ImageDraw.Draw(m); e.rectangle([0, 0, frente * .55, H], fill=255); r = random.Random(7)
    for x, y, L, w, s, o, f in caminos: lengua(e, x * W, y * H, L * W, w * H, s * H, o * H, f)
    # nariz redonda entre lengua y lengua
    m = borroso(m, 10 * S).point(lambda v: 255 if v > 118 else 0); im = capa(im, borroso(afuera(m, 22 * S, .10), 26 * S).point(lambda v: int(v * .55)), '#FF3A10'); im = capa(im, afuera(m, b * S, .20), borde); im = capa(im, m, horizontal(W, H, colores[0])); m2 = adentro(m, 10 * S, .80); im = capa(im, borroso(m2, 3 * S), horizontal(W, H, colores[1])); m3 = adentro(m2, 13 * S, .84); return capa(im, borroso(m3, 5 * S), horizontal(W, H, colores[2]))
def brasero(w, h, sem=3):
    """fogon de carbones al rojo con llamas detras"""
    P = lienzo(w, h, [(0, '#FFE27A'), (.35, '#FF9A1E'), (.7, '#F0420E'), (1, '#8E1408')]); d = ImageDraw.Draw(P); r = random.Random(sem)
    for c, k, n in (('#FF7A14', 1.0, 7), ('#FFB82E', .78, 8), ('#FFE98A', .50, 7)):
        for i in range(n): x = w * (i + .5) / n + r.uniform(-8, 8) * S; a = h * k * r.uniform(.70, .98); q = w / n * .62; d.polygon(suave([(x - q, h), (x - q * .9, h - a * .42), (x - q * .1, h - a * .66), (x + q * r.uniform(-.3, .5), h - a), (x + q * .42, h - a * .60), (x + q * .95, h - a * .34), (x + q, h), (x - q, h)], 8), fill=hx(c))
    for f in range(3):
        for i in range(9 - f): x = w * (i + .5 + .25 * (f % 2)) / (9 - f); y = h * (.98 - .115 * f); a, b = w * .066 * r.uniform(.9, 1.15), h * .098 * r.uniform(.85, 1.1); ov(d, x, y, a, b, '#FF5A12', 5 * S, '#FFC23A'); ov(d, x, y - b * .12, a * .82, b * .72, '#5A1A12'); ov(d, x - a * .25, y - b * .42, a * .34, b * .18, '#A8432A')
    return P
def candela():
    im = Image.new('RGB', (2048 * S, 1024 * S), hx('#3A0A0C')); W, H = 2048 * S, 600 * S
    # piel: brasa adelante, vino en el medio y carbon con grietas en la cola
    B = Image.composite(horizontal(W, H, [(0, '#D42A10'), (.30, '#B81A12'), (.62, '#7E1016'), (1, '#4A0A14')]), Image.new('RGB', (W, H), hx('#2A0A10')), lienzo(W, H, [(0, '#FFFFFF'), (.55, '#F0F0F0'), (.86, '#9A9A9A'), (1, '#5A5A5A')]).convert('L'))
    e = ImageDraw.Draw(B); r = random.Random(11)
    for i in range(70): x, y, q = W * r.uniform(.25, 1), H * r.uniform(.02, .92), r.uniform(1.6, 5.5) * S; ov(e, x, y, q, q, r.choice(('#FF9A2E', '#FF6A1E', '#FFD05A')))
    #            x     y    largo  ancho  sube  onda  fase
    cam = [(.02, .935, .50, .170, .02, .018, .3), (.03, .790, .68, .190, .05, .030, 1.4), (.02, .640, .46, .170, .04, .026, 2.5), (.03, .500, .62, .180, .05, .030, .2), (.03, .385, .36, .140, .02, .022, 1.2), (.03, .255, .50, .130, .01, .022, 2.8), (.02, .130, .38, .120, .02, .016, .9), (.02, .030, .26, .100, .0, .012, .4),
           (.30, .745, .30, .070, .07, .020, 2.0), (.34, .455, .26, .070, .06, .018, .6), (.44, .860, .34, .080, .02, .022, 1.0), (.58, .700, .24, .060, .05, .016, 2.2), (.28, .200, .30, .060, .03, .014, 1.7)]
    B = llamas(W, H, B, cam, W * .10, ([(0, '#FF8A1E'), (.25, '#FF6A14'), (.55, '#F03E12'), (1, '#C81E14')], [(0, '#FFC02E'), (.28, '#FFA01E'), (.60, '#FF6A16'), (1, '#E8380E')], [(0, '#FFF3A0'), (.25, '#FFE05A'), (.55, '#FFB42A'), (1, '#FF7A1A')]))
    im.paste(B, (0, 0))
    # ventanas: 6 de 230 x 200 en y = 612
    for i, (t, a, b) in enumerate(((0, '#FFE7A0', '#FF8A2A'), (1, '#FFD27A', '#FF6A1E'), (5, '#FFEBA8', '#FF9A3A'), (4, '#FFD98A', '#FF7A26'), (2, '#FFE7A0', '#FF8A2A'), (3, '#FFD27A', '#F0581E'))):
        w, h = 230 * S, 230 * S; P = lienzo(w, h, [(0, a), (1, b)]); e = ImageDraw.Draw(P); pasajero(e, w / 2, h * .60, .98 * S, t); im.paste(brillos(P, 0), (i * w, 612 * S))
    # parabrisas 640 x 300 en (1400, 612): chofer de gorra y perro, con reflejo de llamas abajo
    w, h = 640 * S, 300 * S; P = lienzo(w, h, [(0, '#FFE9A8'), (.6, '#FFB04A'), (1, '#FF7A26')]); e = ImageDraw.Draw(P); pasajero(e, w * .27, h * .56, 1.28 * S, 6); pasajero(e, w * .74, h * .58, 1.28 * S, 2); e.rounded_rectangle([0, h * .86, w, h * 1.2], 20 * S, fill=hx('#5A1014')); e.rectangle([0, h * .86, w, h * .89], fill=hx('#E8883A')); im.paste(brillos(P, 0, .9), (1400 * S, 612 * S))
    # boca de fogon 420 x 150 en (0, 860) y luneta con llama 300 x 150 en (440, 860)
    im.paste(brasero(420 * S, 156 * S), (0, 860 * S)); im.paste(brasero(300 * S, 156 * S, 8), (440 * S, 860 * S))
    # rampas (llama esculpida 760,860; brasa 900,860; cobre 1040,860), todas de 120 x 156 y de arriba (punta) hacia abajo (raiz)
    for x, P in ((760, [(0, '#F0300A'), (.30, '#FF5A10'), (.58, '#FF9A1E'), (.82, '#FFD23E'), (1, '#FFF2A8')]), (900, [(0, '#FFB42A'), (.35, '#FFD84E'), (.7, '#FFF0A0'), (1, '#FFFBE0')])): im.paste(lienzo(120 * S, 156 * S, P), (x * S, 860 * S))
    guarda(im, 'Candela_C.png', 2048, 1024)
    # techo: costra de lava (losa que se repite)
    n = 320; r = random.Random(21); Pt = []
    while len(Pt) < 34:
        p = (r.random(), r.random())
        if all(min(abs(p[0] - q[0]), 1 - abs(p[0] - q[0])) ** 2 + min(abs(p[1] - q[1]), 1 - abs(p[1] - q[1])) ** 2 > .115 ** 2 for q in Pt): Pt.append(p)
    G = Image.new('RGB', (n, n)); px = G.load(); T_ = [r.uniform(.0, 1) for _ in Pt]
    for j in range(n):
        for i in range(n):
            u = i / n + .012 * math.sin(PI2 * 3 * j / n) + .008 * math.sin(PI2 * 7 * j / n + 1); v = j / n + .012 * math.sin(PI2 * 4 * i / n + 2) + .008 * math.sin(PI2 * 9 * i / n); a = b = 9; ka = 0
            for k, (x, y) in enumerate(Pt):
                dx = abs(u - x) % 1; dy = abs(v - y) % 1; dx = min(dx, 1 - dx); dy = min(dy, 1 - dy); q = math.sqrt(dx * dx + dy * dy)
                if q < a: b = a; a = q; ka = k
                elif q < b: b = q
            g = b - a; t = max(0, 1 - g / .030); t2 = max(0, 1 - g / .085); lo = (70 + 26 * T_[ka], 26 + 10 * T_[ka], 26 + 8 * T_[ka]); c = [lo[z] * (1 - t2 * .5) + (190, 40, 14)[z] * t2 * .5 for z in range(3)]; hi = (255, 150, 34) if g > .010 else (255, 226, 120); px[i, j] = tuple(int(min(255, c[z] * (1 - t) + hi[z] * t)) for z in range(3))
    G.resize((512, 512), Image.BICUBIC).save(TEX + 'CandelaBrasa_C.png', optimize=True); print('R13 pintura CandelaBrasa_C.png')
    corriente('CandelaLlama_C.png', [(0, '#E8300A'), (.35, '#FF6A12'), (.65, '#FFA41E'), (1, '#FFEE90')], 5, 26, (12, 46), .5)

def corriente(nombre, colores, sem, n, anchos, onda, w=512, h=256, cresta=None):
    """rayas onduladas que se repiten a lo largo (para uvCorre): cada una cierra en los bordes"""
    P = Image.new('RGB', (w * S, h * S), hx(colores[0][1])); r = random.Random(sem); L = Image.new('L', P.size, 60); d = ImageDraw.Draw(L)
    for i in range(n):
        y = h * S * (i + r.random()) / n; a = r.uniform(*anchos) * S * .5; f1, f2 = r.uniform(0, 6.28), r.uniform(0, 6.28); k1, k2 = r.choice((1, 2)), r.choice((2, 3)); v = r.randint(30, 255); am = h * S * .06 * onda
        for dy in (-h * S, 0, h * S):
            C = [(x, y + dy + am * (math.sin(PI2 * k1 * x / (w * S) + f1) + .5 * math.sin(PI2 * k2 * x / (w * S) + f2))) for x in range(0, w * S + 8, 8)]; g = [a * (.55 + .45 * math.sin(PI2 * k1 * x / (w * S) + f2)) for x, _ in C]; d.polygon([(x, q - z / 2) for (x, q), z in zip(C, g)] + [(x, q + z / 2) for (x, q), z in list(zip(C, g))[::-1]], fill=v)
    L3 = Image.new('L', (w * S * 3, h * S * 3)); [L3.paste(L, (w * S * i, h * S * j)) for i in range(3) for j in range(3)]; L = borroso(L3, 2.2 * S).crop((w * S, h * S, 2 * w * S, 2 * h * S)); tab = vertical(1, 256, colores); lut = [tab.getpixel((0, i)) for i in range(256)]; ch = [L.point([c[z] for c in lut]) for z in range(3)]; guarda(Image.merge('RGB', ch), nombre, w, h)

# ==================================================================== AGUACERO
AZH, AZM, AZC, ESP = '#0B4FA0', '#1287C8', '#38C6E6', '#F2FDFF'
def ola_fila(d, W, y, L, A, f, c, esp, w):
    """fila de olas con cresta enroscada; repite cada L"""
    x = -L * (1 + f); q = []
    while x < W + 2 * L: q += [(x, y), (x + L * .30, y - A * .12), (x + L * .58, y - A * .62), (x + L * .74, y - A), (x + L * .92, y - A * .92), (x + L * 1.0, y - A * .58), (x + L * .90, y - A * .46), (x + L * .82, y - A * .56), (x + L * .84, y - A * .28), (x + L * .92, y - A * .06)]; x += L
    P = suave(q, 6); d.polygon(P + [(W + L, 9999), (-L, 9999)], fill=hx(c)); linea(d, suave(q, 14), w, esp); return
def burbujas(d, W, H, n, sem, y0=0, y1=1, c='#DFFBFF', r0=3, r1=10):
    r = random.Random(sem)
    for _ in range(n): x, y, q = r.uniform(0, W), H * r.uniform(y0, y1), r.uniform(r0, r1) * S; d.ellipse([x - q, y - q, x + q, y + q], outline=hx(c), width=max(2, int(q * .28))); ov(d, x - q * .35, y - q * .35, q * .22, q * .22, '#FFFFFF')
def pez_p(d, x, y, k, s, c, c2, c3=None, bo='#0A3A6A'):
    bul(d, [(x - s * 30 * k, y), (x - s * 66 * k, y - 30 * k), (x - s * 56 * k, y), (x - s * 66 * k, y + 30 * k)], c2, 4 * k, bo); bul(d, [(x - s * 12 * k, y - 24 * k), (x + s * 2 * k, y - 50 * k), (x + s * 20 * k, y - 22 * k)], c2, 4 * k, bo); ov(d, x, y, 44 * k, 29 * k, c, 5 * k, bo)
    if c3: [bul(d, [(x + s * (a - 6) * k, y - 27 * k * q), (x + s * (a + 6) * k, y - 27 * k * q), (x + s * (a + 8) * k, y), (x + s * (a + 6) * k, y + 27 * k * q), (x + s * (a - 6) * k, y + 27 * k * q), (x + s * (a - 4) * k, y)], c3) for a, q in ((-14, .92), (12, .92))]
    bul(d, [(x - s * 4 * k, y + 2 * k), (x - s * 18 * k, y + 16 * k), (x - s * 2 * k, y + 18 * k)], c2, 3 * k, bo); ov(d, x + s * 26 * k, y - 7 * k, 10 * k, 10 * k, '#FFFFFF', 3 * k, bo); ov(d, x + s * 28 * k, y - 7 * k, 5 * k, 6 * k, '#0A1A2A'); trazo(d, [(x + s * 34 * k, y + 10 * k), (x + s * 40 * k, y + 7 * k)], 4 * k, bo)
def coral(d, x, y, k, c, sem):
    r = random.Random(sem)
    def rama(x, y, a, L, w, n):
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a); linea(d, suave([(x, y), ((x + x2) / 2 + r.uniform(-4, 4) * k, (y + y2) / 2), (x2, y2)], 8), w, c)
        if n: [rama(x2, y2, a + q + r.uniform(-.15, .15), L * .74, w * .80, n - 1) for q in (-.55, .50)]
    rama(x, y, -math.pi / 2, 34 * k, 15 * k, 3)
def alga(d, x, y, h, c, f): linea(d, [(x + h * .10 * math.sin(f + 5 * t), y - h * t) for t in (i / 26 for i in range(27))], lambda t: h * .13 * (1 - t) ** .6 + 3, c)
def aguacero():
    im = Image.new('RGB', (2048 * S, 1024 * S), hx(AZM)); W = 2048 * S
    # pecera que da la vuelta: 2048 x 250
    H = 250 * S; P = lienzo(W, H, [(0, '#D8FCFF'), (.10, '#A8F2FA'), (.45, '#48CDE8'), (1, '#1477B8')]); L = Image.new('L', (W, H)); e = ImageDraw.Draw(L); r = random.Random(5)
    for i in range(22): x = W * (i + r.random() * .8) / 22; a = r.uniform(26, 90) * S; e.polygon([(x, 0), (x + a, 0), (x + a * 1.9 - 120 * S, H), (x - 120 * S - a * .4, H)], fill=r.randint(26, 80))
    P = capa(P, borroso(L, 7 * S), '#F4FFFF'); d = ImageDraw.Draw(P)
    linea(d, [(x, H * .085 + 7 * S * math.sin(x / W * PI2 * 16) + 3 * S * math.sin(x / W * PI2 * 41)) for x in range(0, W + 8, 8)], 8 * S, '#FFFFFF')
    d.polygon([(0, H)] + [(x, H * (.90 + .035 * math.sin(x / W * PI2 * 6 + 1))) for x in range(0, W + 16, 16)] + [(W, H)], fill=hx('#F6D28A'))
    for x, k, c, s in ((.30, .95, '#FF6A7E', 1), (.555, .80, '#FFB03A', 4), (.735, .95, '#C86AF0', 9), (.90, .75, '#FF6A7E', 6), (.15, .70, '#FFB03A', 12)): coral(d, x * W, H * .96, k * S, c, s)
    for x, h, c, f in ((.245, .56, '#1FA874', 0), (.262, .42, '#3CCB7A', 1), (.44, .62, '#1FA874', 2), (.457, .44, '#3CCB7A', .4), (.645, .52, '#1FA874', 1.6), (.66, .66, '#3CCB7A', 2.8), (.83, .58, '#1FA874', .8), (.96, .50, '#3CCB7A', 0)): alga(d, x * W, H * .97, h * H, c, f)
    for x, y, k, s, c, c2, c3 in ((.345, .42, 1.18, -1, '#FF7A1E', '#FF9A3A', '#FFF6E4'), (.405, .66, .74, -1, '#FFD23A', '#FF9A1E', None), (.500, .40, 1.10, 1, '#FF5A8C', '#FFC23A', None), (.600, .52, 1.20, -1, '#2A5AE0', '#FFD23A', '#0E2A80'), (.690, .34, .78, -1, '#FFD23A', '#FF7A1E', None), (.790, .46, 1.14, 1, '#FF7A1E', '#FF9A3A', '#FFF6E4'), (.870, .30, .74, 1, '#FF5A8C', '#FFC23A', None), (.205, .40, .90, -1, '#8E5AF0', '#FFD23A', None), (.09, .46, .9, 1, '#FF7A1E', '#FF9A3A', '#FFF6E4')): pez_p(d, x * W, y * H, k * S, s, c, c2, c3)
    burbujas(d, W, H, 74, 8, .16, .82, r0=2.5, r1=8); im.paste(P, (0, 0))
    # piel de abajo: 2048 x 350 en y = 256: mar por capas con espuma
    H = 350 * S; P = lienzo(W, H, [(0, '#5FE0EE'), (.30, '#25B4DC'), (.65, '#1282CC'), (1, '#0A4C9C')]); d = ImageDraw.Draw(P)
    for i, (y, L, A, f, c, w) in enumerate(((.34, .1010, .26, .2, '#22A8DA', 8), (.56, .1240, .30, .62, '#1590D2', 9), (.80, .1430, .34, .10, '#0E6CBC', 10))):
        ola_fila(d, W, y * H, L * W, A * H, f, c, ESP, w * S)
        rr = random.Random(i)
        for _ in range(46): x, dy, q = rr.uniform(0, W), rr.uniform(.03, .15) * H, rr.uniform(2, 5.5) * S; ov(d, x, y * H + dy, q, q, '#BFF3FB')
    linea(d, [(x, H * .985) for x in range(0, W + 8, 8)], 12 * S, '#083C80'); im.paste(P, (0, 256 * S))
    # parabrisas 700 x 330 en (0, 620): bajo el agua, chofer con careta y gato
    w, h = 700 * S, 330 * S; P = lienzo(w, h, [(0, '#E4FEFF'), (.5, '#7ADCF0'), (1, '#2A9AD0')]); e = ImageDraw.Draw(P); burbujas(e, w, h, 20, 3, .05, .8, r1=11); pasajero(e, w * .27, h * .54, 1.36 * S, 6); pasajero(e, w * .73, h * .56, 1.36 * S, 5)
    for x, y in ((.27, .555),): ov(e, w * x, h * y, 62 * S, 34 * S, '#9AF0FF', 9 * S, '#FFC23A'); [ov(e, w * x + s * 33 * S, h * y + 2 * S, 12 * S, 13 * S, NR) for s in (-1, 1)]; [ov(e, w * x + s * 33 * S + 4 * S, h * y - 3 * S, 4 * S, 4 * S, '#FFFFFF') for s in (-1, 1)]; linea(e, suave([(w * x + 92 * S, h * .86), (w * x + 100 * S, h * .5), (w * x + 96 * S, h * .12)], 20), 13 * S, '#FF7A3A')
    e.rounded_rectangle([0, h * .87, w, h * 1.2], 20 * S, fill=hx('#0E5AA6')); e.rectangle([0, h * .87, w, h * .895], fill=hx('#EAFBFF')); im.paste(brillos(P, 0, .9), (0, 620 * S))
    # luneta: tortuga (420 x 230) y escudo de la gota (230 x 230)
    w, h = 420 * S, 230 * S; P = lienzo(w, h, [(0, '#D8FCFF'), (.5, '#5CD2EA'), (1, '#1E86C4')]); e = ImageDraw.Draw(P); burbujas(e, w, h, 14, 9, .05, .9)
    x, y, k = w * .5, h * .54, 1.25 * S; [bul(e, [(x + a * k, y + b * k) for a, b in q], '#7AD05A', 5 * k, '#0E4A3A') for q in (((-40, -10), (-92, -46), (-84, -8), (-40, 14)), ((40, -10), (92, -46), (84, -8), (40, 14)), ((-30, 24), (-58, 52), (-26, 44)), ((30, 24), (58, 52), (26, 44)))]; ov(e, x, y - 44 * k, 26 * k, 24 * k, '#8EE06A', 5 * k, '#0E4A3A'); ojitos(e, x, y - 48 * k, k, 11, 5); risa(e, x, y - 36 * k, k, 9, 7); ov(e, x, y + 4 * k, 56 * k, 46 * k, '#E8A03A', 6 * k, '#0E4A3A'); [ov(e, x + a * k, y + b * k, 13 * k, 12 * k, '#B86A1E') for a, b in ((0, 4), (-28, -8), (28, -8), (-24, 22), (24, 22), (0, -24))]; im.paste(brillos(P, 0, .8), (720 * S, 620 * S))
    # rampa de ola esculpida 100 x 330 en (1200, 620)
    im.paste(lienzo(100 * S, 330 * S, [(0, '#FFFFFF'), (.13, '#E6FBFF'), (.20, '#8AEAF6'), (.45, '#2CBCE0'), (.75, '#1286D0'), (1, '#0B56A8')]), (1200 * S, 620 * S))
    guarda(im, 'Aguacero_C.png', 2048, 1024)
    corriente('AguaceroOla_C.png', [(0, '#0E6CC0'), (.40, '#1EA0DC'), (.72, '#56D6EE'), (1, '#EFFEFF')], 9, 22, (10, 40), .8)

# ==================================================================== CENTELLA
NOC, AZN, VIO, AMR = '#141B4A', '#232E78', '#6A46D8', '#FFE23A'
def nube_f(d, W, y, A, sem, c, paso, luz=None, w=0):
    """banco de nubes de tormenta: barriga de bolas; luz = filete claro arriba"""
    r = random.Random(sem); x = -paso; B = []
    while x < W + paso: B.append((x, y - A * r.uniform(.15, .9), paso * r.uniform(.62, 1.05))); x += paso * r.uniform(.62, .95)
    if luz: [d.ellipse([a - q - w, b - q * .86 - w, a + q + w, b + q * .86 + w], fill=hx(luz)) for a, b, q in B]
    [d.ellipse([a - q, b - q * .86, a + q, b + q * .86], fill=hx(c)) for a, b, q in B]; d.rectangle([0, y, W, 9999], fill=hx(c))
def quebrado(x0, y0, x1, y1, n, a, sem):
    r = random.Random(sem); P = [(x0, y0)]
    for i in range(1, n): t = i / n; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); q = a * (1 if i % 2 else -1) * r.uniform(.5, 1.1); P.append((x0 + dx * t - dy / L * q, y0 + dy * t + dx / L * q))
    return P + [(x1, y1)]
def rayo_p(im, P, w, halo='#7A5CFF', color='#CFF4FF', nucleo='#FFFFFF'):
    g = Image.new('L', im.size); ImageDraw.Draw(g).line(P, fill=230, width=int(w * 5), joint='curve'); im = capa(im, borroso(g, w * 2.6).point(lambda v: min(255, int(v * .85))), halo); d = ImageDraw.Draw(im); d.line(P, fill=hx(color), width=int(w * 1.7), joint='curve'); d.line(P, fill=hx(nucleo), width=max(2, int(w * .7)), joint='curve'); return im
def centella():
    im = Image.new('RGB', (2048 * S, 1024 * S), hx(NOC)); W, H = 2048 * S, 600 * S
    P = lienzo(W, H, [(0, '#2434A0'), (.40, '#2E44BC'), (.70, '#4648C0'), (1, '#5A48C4')]); d = ImageDraw.Draw(P); r = random.Random(2)
    # laminas de metal con remaches
    for x in (.155, .36, .52, .68, .84): d.line([(W * x, 0), (W * (x + .012), H)], fill=hx('#121A52'), width=5 * S); d.line([(W * x + 5 * S, 0), (W * (x + .012) + 5 * S, H)], fill=hx('#4A5AC0'), width=3 * S); [ov(d, W * (x + .012 * t) + q * S, H * t, 4.4 * S, 4.4 * S, '#8A9AF0') for t in (.04, .14, .24, .34, .44, .54) for q in (-14, 19)]
    for x, y, q in ((.23, .10, 3), (.29, .30, 4), (.44, .16, 3), (.60, .26, 4), (.76, .12, 3), (.93, .24, 4), (.10, .22, 3)): ov(d, W * x, H * y, q * S, q * S, '#C8D8FF')
    # nubes de tormenta por capas, cada una con su filete de luz
    nube_f(d, W, H * .74, H * .17, 3, '#7468DC', 74 * S, '#CFC6FF', 7 * S)
    P = rayo_p(P, quebrado(W * .235, H * .56, W * .205, H * .97, 6, 26 * S, 4), 6 * S); P = rayo_p(P, quebrado(W * .60, H * .58, W * .635, H * .97, 6, 26 * S, 7), 6 * S); P = rayo_p(P, quebrado(W * .865, H * .56, W * .84, H * .97, 6, 26 * S, 9), 6 * S); d = ImageDraw.Draw(P)
    nube_f(d, W, H * .86, H * .13, 8, '#5048B4', 62 * S, '#A094F0', 6 * S); P = rayo_p(P, quebrado(W * .43, H * .80, W * .455, H * 1.0, 4, 20 * S, 5), 5 * S); d = ImageDraw.Draw(P); nube_f(d, W, H * .985, H * .09, 13, '#30348C', 52 * S, '#7A74DC', 5 * S); im.paste(P, (0, 0))
    # ventanas en paralelogramo: 6 de 230
    for i, (t, a, b) in enumerate(((5, '#D8F8FF', '#5AC4F8'), (0, '#EFE4FF', '#A07AF8'), (3, '#D8F8FF', '#5AC4F8'), (1, '#EFE4FF', '#A07AF8'), (4, '#D8F8FF', '#5AC4F8'), (2, '#EFE4FF', '#A07AF8'))):
        w = 230 * S; P = lienzo(w, w, [(0, a), (1, b)]); e = ImageDraw.Draw(P); pasajero(e, w / 2, w * .60, .98 * S, t); im.paste(brillos(P, 0), (i * w, 612 * S))
    w, h = 640 * S, 300 * S; P = lienzo(w, h, [(0, '#E4FAFF'), (.55, '#8AD8FF'), (1, '#5A8AF0')]); e = ImageDraw.Draw(P); pasajero(e, w * .27, h * .56, 1.28 * S, 6); pasajero(e, w * .74, h * .58, 1.28 * S, 2); e.rounded_rectangle([0, h * .86, w, h * 1.2], 20 * S, fill=hx('#1A2260')); e.rectangle([0, h * .86, w, h * .89], fill=hx(AMR)); [ov(e, w * a, h * .94, 9 * S, 9 * S, c) for a, c in ((.1, '#FF5A7A'), (.16, AMR), (.22, '#5AF0B0'), (.80, '#5AC4F8'), (.86, AMR))]; im.paste(brillos(P, 0, .9), (1400 * S, 612 * S))
    # turbina del frente (160 px de radio) y tapa de pila
    cx, cy, R_ = 160 * S, 930 * S, 0
    n = 160 * S; P = Image.new('RGB', (n, n), hx('#0E1238')); e = ImageDraw.Draw(P); ov(e, n / 2, n / 2, n * .49, n * .49, '#5AE8FF'); ov(e, n / 2, n / 2, n * .42, n * .42, '#1A2A8A')
    for i in range(12): a = PI2 * i / 12; e.polygon([(n / 2 + n * q * math.cos(a + b), n / 2 + n * q * math.sin(a + b)) for q, b in ((.12, 0), (.41, .06), (.41, .34), (.12, .20))], fill=hx('#7AF0FF' if i % 2 else '#B49CFF'))
    ov(e, n / 2, n / 2, n * .15, n * .15, AMR, 4 * S, '#0E1238'); e.polygon([(n * (.5 + a), n * (.5 + b)) for a, b in ((.02, -.12), (-.07, .02), (-.005, .02), (-.03, .12), (.07, -.02), (.005, -.02))], fill=hx('#1A1E50')); im.paste(P, (0, 856 * S))
    # rampa de nube 100 x 160 en (200, 856)
    im.paste(lienzo(100 * S, 160 * S, [(0, '#F0EAFF'), (.28, '#C4B8FA'), (.62, '#8272DC'), (1, '#473A9C')]), (200 * S, 856 * S))
    guarda(im, 'Centella_C.png', 2048, 1024)
    corriente('CentellaRayo_C.png', [(0, '#FFB400'), (.45, '#FFD81E'), (.75, '#FFF27A'), (1, '#FFFFFF')], 4, 18, (8, 40), .5)

PINTA4 = dict(Candela=candela, Aguacero=aguacero, Centella=centella)
if __name__ == '__main__': [PINTA4[n]() for n in (sys.argv[1:] or PINTA4)]
