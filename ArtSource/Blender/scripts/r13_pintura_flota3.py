# -*- coding: utf-8 -*-
"""Pinturas de la tercera entrega de la flota: Manigua, Trasnocho, Greca, Rugido, Batiscafo, Paletero y Tuerca.
python3 r13_pintura_flota3.py [Nombre...]"""
import os, sys, math, random; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
from r13_pintura_flota import hx, vertical, suave, TEX
PI2 = 2 * math.pi; S = 2
FUENTE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) + '/Assets/Ruta13/Fonts/Nunito-900.ttf'
def mezcla(a, b, t): a, b = hx(a) if isinstance(a, str) else a, hx(b) if isinstance(b, str) else b; return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
def linea(d, P, w, c):
    """trazo de ancho variable hecho de circulos: w numero o funcion(t)"""
    n = len(P); f = w if callable(w) else (lambda t: w); c = hx(c) if isinstance(c, str) else c
    for i, (x, y) in enumerate(P):
        r = f(i / max(1, n - 1)) / 2
        if r > .3: d.ellipse([x - r, y - r, x + r, y + r], fill=c)
def trazo(d, P, w, c, n=24): linea(d, suave(P, n), w, c)
def ov(d, x, y, a, b, c, w=0, bo='#1A2A22'):
    if w: d.ellipse([x - a - w, y - b - w, x + a + w, y + b + w], fill=hx(bo))
    d.ellipse([x - a, y - b, x + a, y + b], fill=hx(c) if isinstance(c, str) else c)
def bul(d, P, c, w=0, bo='#1A2A22', n=10):
    """mancha cerrada y suave por puntos, con contorno"""
    Q = suave(list(P) + [P[0]], n)[:-1]; d.polygon(Q, fill=hx(c) if isinstance(c, str) else c)
    if w: linea(d, suave(list(P) + [P[0]], n * 3), w, bo)
def giro(P, x, y, a, k=1): ca, sa = math.cos(a), math.sin(a); return [(x + (u * ca - v * sa) * k, y + (u * sa + v * ca) * k) for u, v in P]
def guarda(im, nombre, w, h): im.resize((w, h), Image.LANCZOS).save(TEX + nombre, optimize=True); print('R13 pintura', nombre, flush=True)

# ==================================================================== MANIGUA
NM = '#152A20'
def hoja_monstera(d, x, y, L, g, c, c2):
    """hoja de balazo: corazon con cortes"""
    P = []; n = 8
    for s in (1, -1):
        Q = []
        for i in range(n + 1):
            t = i / n; w = .50 * math.sin(math.pi * min(1, t * .92 + .10)) ** .75; Q += [(t, s * w), (t + .045, s * w * .46)] if i < n else [(1.04, 0)]
        P += Q if s == 1 else Q[::-1]
    P = [(-.04, 0)] + P; d.polygon(giro([(a * L, b * L) for a, b in P], x, y, g), fill=hx(c)); p = giro([(0, 0), (L * .92, 0)], x, y, g); d.line(p, fill=hx(c2), width=max(2, int(L * .03)))
    for i in range(1, 6):
        for s in (1, -1): d.line(giro([(L * .15 * i, 0), (L * (.15 * i + .10), s * L * .28)], x, y, g), fill=hx(c2), width=max(2, int(L * .018)))
def hoja_palma(d, x, y, L, g, c, n=11):
    d.line(giro([(0, 0), (L, 0)], x, y, g), fill=hx(c), width=max(2, int(L * .035)))
    for i in range(n):
        t = .12 + .86 * i / (n - 1); l = L * (.42 - .26 * abs(t - .45))
        for s in (1, -1): d.polygon(giro([(L * t, 0), (L * t + l * .5, s * l * .62), (L * t + l * .95, s * l * .86), (L * t + l * .42, s * l * .36)], x, y, g), fill=hx(c))
def hoja_larga(d, x, y, L, g, c, c2, a=.17):
    P = [(L * t, s * L * a * math.sin(math.pi * t) ** .8) for s in (1, -1) for t in ([i / 12 for i in range(13)][::s])]; d.polygon(giro(P, x, y, g), fill=hx(c)); d.line(giro([(0, 0), (L * .92, 0)], x, y, g), fill=hx(c2), width=max(2, int(L * .03)))
def huella(d, x, y, k, c, g=0):
    bul(d, giro([(-40, 34), (-30, 4), (0, -12), (30, 4), (40, 34), (22, 50), (0, 44), (-22, 50)], x, y, g, k), c)
    for a, b, r in ((-46, -12, 15), (-18, -42, 17), (18, -42, 17), (46, -12, 15)): px, py = giro([(a, b)], x, y, g, k)[0]; P = [(r * .82 * math.cos(q), r * 1.18 * math.sin(q)) for q in (PI2 * i / 20 for i in range(20))]; d.polygon(giro(P, px, py, g + a * .010, k), fill=hx(c))
def medalla(im, x, y, R, fondo, dib, aro='#FFF0CF', aro2='#FF6A3A'):
    """sello redondo con aro de dos colores y el animal recortado dentro"""
    d = ImageDraw.Draw(im); ov(d, x, y, R * 1.07, R * 1.07, NM); ov(d, x, y, R, R, aro); ov(d, x, y, R * .885, R * .885, aro2); ov(d, x, y, R * .83, R * .83, NM); m = Image.new('L', im.size); q = R * .80; ImageDraw.Draw(m).ellipse([x - q, y - q, x + q, y + q], fill=255)
    c = im.copy(); e = ImageDraw.Draw(c); b = (int(x - R), int(y - R), int(x + R), int(y + R)); c.paste(vertical(b[2] - b[0], b[3] - b[1], [(0, fondo[0]), (1, fondo[1])]), b[:2]); dib(e, x, y, R / 100); im.paste(c, (0, 0), m)
def m_jaguar(d, x, y, k):
    OR, OS = '#FFB02A', '#E07A14'
    for q in (-1, 1): ov(d, x + q * 46 * k, y - 46 * k, 21 * k, 21 * k, NM); ov(d, x + q * 46 * k, y - 44 * k, 13 * k, 13 * k, '#FF9A7A')
    bul(d, [(x + a * k, y + b * k) for a, b in ((0, -60), (44, -50), (66, -12), (60, 30), (36, 62), (0, 72), (-36, 62), (-60, 30), (-66, -12), (-44, -50))], OR, 6 * k, NM)
    for a, b, r in ((0, -42, 7), (-20, -34, 6), (20, -34, 6), (-50, -14, 8), (50, -14, 8), (-52, 12, 7), (52, 12, 7), (-44, 34, 6), (44, 34, 6)): ov(d, x + a * k, y + b * k, r * k, r * 1.1 * k, NM); ov(d, x + a * k, y + b * k, r * .46 * k, r * .5 * k, OS)
    for q in (-1, 1):
        bul(d, [(x + q * a * k, y + b * k) for a, b in ((8, -10), (22, -22), (42, -14), (34, 2), (16, 4))], '#FFFFFF', 5 * k, NM); ov(d, x + q * 25 * k, y - 8 * k, 9.5 * k, 10.5 * k, '#3FBF5A'); ov(d, x + q * 24 * k, y - 8 * k, 5 * k, 8 * k, NM); ov(d, x + q * 27 * k, y - 13 * k, 3 * k, 3 * k, '#FFFFFF'); ov(d, x + q * 15 * k, y + 36 * k, 21 * k, 17 * k, '#FFF3DC')
        for i in range(3): ov(d, x + q * (12 + 9 * i) * k, y + (32 + 4 * (i % 2)) * k, 1.8 * k, 1.8 * k, NM)
    bul(d, [(x - 13 * k, y + 14 * k), (x, y + 11 * k), (x + 13 * k, y + 14 * k), (x, y + 28 * k)], '#E8505A', 4 * k, NM); trazo(d, [(x - 22 * k, y + 46 * k), (x - 8 * k, y + 50 * k), (x, y + 40 * k), (x + 8 * k, y + 50 * k), (x + 22 * k, y + 46 * k)], 5 * k, NM)
    for q in (-1, 1): d.polygon([(x + q * 14 * k, y + 50 * k), (x + q * 21 * k, y + 48 * k), (x + q * 17 * k, y + 60 * k)], fill=hx('#FFFFFF'))
def m_tucan(d, x, y, k):
    trazo(d, [(x - 90 * k, y + 64 * k), (x - 20 * k, y + 54 * k), (x + 90 * k, y + 62 * k)], 15 * k, '#7A4522'); hoja_larga(d, x + 40 * k, y + 60 * k, 46 * k, -.5, '#3FBF5A', '#9CE06A')
    bul(d, [(x + a * k, y + b * k) for a, b in ((-14, -50), (14, -36), (22, 0), (10, 40), (-14, 60), (-34, 88), (-50, 84), (-42, 40), (-50, 0), (-40, -38))], '#20242E', 5 * k, '#0B0E14')
    bul(d, [(x + a * k, y + b * k) for a, b in ((-12, -34), (14, -26), (19, 0), (4, 16), (-18, 4), (-24, -18))], '#FFF6E0')
    bul(d, [(x + a * k, y + b * k) for a, b in ((6, -42), (40, -52), (76, -36), (88, -2), (76, 6), (64, -12), (36, -14), (12, -14))], '#FF7A1E', 5 * k, NM); bul(d, [(x + a * k, y + b * k) for a, b in ((12, -38), (40, -45), (66, -33), (40, -32), (14, -28))], '#FFD04A'); bul(d, [(x + a * k, y + b * k) for a, b in ((72, -32), (87, -4), (77, 3), (66, -14))], '#20242E')
    ov(d, x - 10 * k, y - 28 * k, 13 * k, 13 * k, '#2EA8FF'); ov(d, x - 10 * k, y - 28 * k, 7.5 * k, 7.5 * k, '#101010'); ov(d, x - 7 * k, y - 31 * k, 2.6 * k, 2.6 * k, '#FFFFFF')
    trazo(d, [(x - 36 * k, y - 4 * k), (x - 30 * k, y + 26 * k), (x - 16 * k, y + 42 * k)], 5 * k, '#4A5470')
def m_rana(d, x, y, k):
    hoja_larga(d, x - 96 * k, y + 74 * k, 200 * k, -.06, '#0E6B47', '#2A9A5A', .20); V = '#58D23C'
    for q in (-1, 1): bul(d, [(x + q * a * k, y + b * k) for a, b in ((38, 24), (74, 30), (80, 60), (54, 72), (34, 62))], V, 5 * k, NM); [ov(d, x + q * (40 + 13 * i) * k, y + (72 - 3 * i) * k, 7 * k, 7 * k, '#FF8A1E', 3 * k, NM) for i in range(3)]
    bul(d, [(x + a * k, y + b * k) for a, b in ((0, -26), (44, -24), (64, 10), (48, 44), (0, 56), (-48, 44), (-64, 10), (-44, -24))], V, 5 * k, NM); bul(d, [(x + a * k, y + b * k) for a, b in ((0, 14), (38, 18), (36, 40), (0, 50), (-36, 40), (-38, 18))], '#F4F7B8')
    for q in (-1, 1): ov(d, x + q * 35 * k, y - 34 * k, 25 * k, 25 * k, V, 5 * k, NM); ov(d, x + q * 35 * k, y - 35 * k, 19 * k, 19 * k, '#F0342A'); ov(d, x + q * 35 * k, y - 35 * k, 6 * k, 14 * k, '#180808'); ov(d, x + q * 40 * k, y - 43 * k, 4 * k, 4 * k, '#FFFFFF'); ov(d, x + q * 8 * k, y - 8 * k, 2.4 * k, 2.4 * k, NM)
    trazo(d, [(x - 44 * k, y + 2 * k), (x - 22 * k, y + 14 * k), (x, y + 17 * k), (x + 22 * k, y + 14 * k), (x + 44 * k, y + 2 * k)], 5 * k, NM)
def m_mariposa(d, x, y, k):
    for q in (-1, 1):
        bul(d, [(x + q * a * k, y + b * k) for a, b in ((4, -4), (26, -50), (66, -58), (70, -22), (40, 4))], '#2E9BFF', 6 * k, NM); bul(d, [(x + q * a * k, y + b * k) for a, b in ((4, 2), (40, 8), (54, 34), (34, 54), (12, 34))], '#1E6AE8', 6 * k, NM); ov(d, x + q * 48 * k, y - 36 * k, 10 * k, 10 * k, '#9AE4FF'); ov(d, x + q * 34 * k, y + 30 * k, 7 * k, 7 * k, '#FFD04A'); trazo(d, [(x + q * 2 * k, y - 22 * k), (x + q * 12 * k, y - 48 * k), (x + q * 22 * k, y - 58 * k)], 4 * k, NM)
    ov(d, x, y, 6 * k, 30 * k, NM)
def m_perezoso(d, x, y, k):
    """perezoso colgado de una rama, muerto de la risa"""
    trazo(d, [(x - 98 * k, y - 66 * k), (x, y - 72 * k), (x + 98 * k, y - 62 * k)], 16 * k, '#7A4522'); CA, CL = '#A9825A', '#F3DDB8'
    for q in (-1, 1): trazo(d, [(x + q * 34 * k, y + 60 * k), (x + q * 62 * k, y + 8 * k), (x + q * 52 * k, y - 60 * k)], 30 * k, NM); trazo(d, [(x + q * 34 * k, y + 60 * k), (x + q * 62 * k, y + 8 * k), (x + q * 52 * k, y - 60 * k)], 21 * k, CA); [trazo(d, [(x + q * (44 + 9 * i) * k, y - 66 * k), (x + q * (44 + 9 * i) * k, y - 84 * k)], 6 * k, CL) for i in range(3)]
    bul(d, [(x + a * k, y + b * k) for a, b in ((0, 30), (50, 44), (58, 90), (0, 110), (-58, 90), (-50, 44))], CA, 6 * k, NM); ov(d, x, y + 4 * k, 50 * k, 44 * k, CA, 6 * k, NM); ov(d, x, y + 8 * k, 40 * k, 34 * k, CL)
    for q in (-1, 1): bul(d, [(x + q * a * k, y + b * k) for a, b in ((8, 0), (22, -10), (40, 8), (34, 18), (16, 12))], '#6A4426'); ov(d, x + q * 19 * k, y + 2 * k, 7 * k, 8 * k, '#140C08'); ov(d, x + q * 21 * k, y - 2 * k, 2.6 * k, 2.6 * k, '#FFFFFF')
    ov(d, x, y + 16 * k, 9 * k, 6 * k, '#2A1810'); trazo(d, [(x - 18 * k, y + 24 * k), (x, y + 34 * k), (x + 18 * k, y + 24 * k)], 5 * k, '#2A1810')
def selva(W, H, sem, oscuro=('#0B4A34', '#0E6A45')):
    """fondo de hojas por capas, oscuro atras y claro adelante"""
    r = random.Random(sem); im = vertical(W, H, [(0, oscuro[1]), (1, oscuro[0])]); d = ImageDraw.Draw(im)
    for capa, (c, n, L) in enumerate(((('#12704A', '#1A8456'), 120, (120, 210)), (('#1C8E50', '#2AA85A'), 96, (110, 180)), (('#34B254', '#7ED04A'), 60, (70, 130)))):
        for i in range(int(n * W / 4096)):
            x, y = r.uniform(0, W), r.uniform(0, H) if capa < 2 else r.choice((r.uniform(-.02, .20), r.uniform(.84, 1.04))) * H; l = r.uniform(*L) * S / 2 * 1.5; g = r.uniform(0, PI2); q = r.choice(c); k = r.randrange(4); v = '#%02x%02x%02x' % mezcla(q, '#B8F07A', .35)
            (hoja_monstera if k == 0 else hoja_larga)(d, x, y, l, g, q, v) if k < 3 else hoja_palma(d, x, y, l * 1.3, g, q)
    return im
def manigua():
    W, H = 2048 * S, 1024 * S; im = Image.new('RGB', (W, H), hx('#0E6B47')); h = 400 * S; P = selva(W, h, 11); d = ImageDraw.Draw(P); ux = lambda y: (y + .440) / .855 * W; vz = lambda z: h * (1 - (z - .1290) / .1755); u = W / .855
    r = random.Random(3)
    for i in range(15): y = -.425 + .058 * i; huella(d, ux(y), vz(.1480 if i % 2 else .1400), 1.02, '#FFD04A', math.pi / 2 + r.uniform(-.2, .2))
    for x, z, c in ((-.200, .286, '#FF5A36'), (-.335, .290, '#FFD04A'), (.205, .288, '#FF8AB0'), (.335, .292, '#FF5A36'), (-.428, .215, '#FF8AB0'), (.405, .210, '#FFD04A')):
        for i in range(6): a = PI2 * i / 6; px, py = ux(x) + 22 * S * .7 * math.cos(a), vz(z) + 22 * S * .7 * math.sin(a); ov(d, px, py, 15 * S * .7, 15 * S * .7, c)
        ov(d, ux(x), vz(z), 11 * S * .7, 11 * S * .7, '#FFF0CF')
    for y, z, R, f, g in ((-.108, .2160, .0600, ('#FFE9A8', '#FF9A4A'), m_jaguar), (.0130, .2160, .0600, ('#BFF0FF', '#58C8E8'), m_tucan), (.1340, .2160, .0600, ('#FFF2B0', '#FFC23A'), m_rana), (-.272, .2560, .0380, ('#FFE0EC', '#FF9AC0'), m_mariposa), (.298, .2560, .0380, ('#D8FFC0', '#7AD85A'), lambda d, x, y, k: huella(d, x, y + 4 * k, k * 1.12, '#0E4A34')), (-.378, .2480, .0330, ('#FFD98A', '#FFA23A'), lambda d, x, y, k: huella(d, x, y + 4 * k, k * 1.12, '#7A2E12')), (.386, .2480, .0300, ('#BFF0FF', '#58C8E8'), m_mariposa)): medalla(P, ux(y), vz(z), R * u, f, g, aro2='#FF6A3A' if R > .05 else '#1FA862')
    im.paste(P, (0, 0))
    # greca tejida para el zocalo
    d = ImageDraw.Draw(im); y0, y1 = 408 * S, 508 * S; d.rectangle([0, y0, W, y1], fill=hx('#FFF0CF')); n = 34; w = W / n
    for i in range(n): x = w * i; d.polygon([(x, y1 - 10 * S), (x + w / 2, y0 + 10 * S), (x + w, y1 - 10 * S)], fill=hx(('#FF5A36', '#1FA862', '#FFB02A')[i % 3])); d.polygon([(x + w * .27, y1 - 10 * S), (x + w / 2, y0 + 46 * S), (x + w * .73, y1 - 10 * S)], fill=hx('#152A20')); d.polygon([(x + w * .40, y1 - 10 * S), (x + w / 2, y0 + 70 * S), (x + w * .60, y1 - 10 * S)], fill=hx('#FFF0CF'))
    d.rectangle([0, y0, W, y0 + 9 * S], fill=hx('#152A20')); d.rectangle([0, y1 - 9 * S, W, y1], fill=hx('#152A20'))
    # trasera: perezoso
    P = selva(900 * S, 490 * S, 23); medalla(P, 450 * S, 248 * S, 226 * S, ('#FFF2B0', '#FFC23A'), m_perezoso); im.paste(P, (0, 520 * S)); guarda(im, 'Manigua_C.png', 2048, 1024)
    # piel de jaguar que se repite
    q = 512 * 3; im = Image.new('RGB', (q, q), hx('#FFB226')); d = ImageDraw.Draw(im); r = random.Random(8); n = 6; B = []
    def wr(f):
        for dx in (-q, 0, q):
            for dy in (-q, 0, q): f(dx, dy)
    toro = lambda x, y, b: math.hypot(min(abs(x - b[0]), q - abs(x - b[0])), min(abs(y - b[1]), q - abs(y - b[1])))
    while len(B) < 52:                                          # reparto parejo pero sin filas: el candidato mas lejano de los demas
        c = [(r.uniform(0, q), r.uniform(0, q)) for _ in range(60)]; x, y = max(c, key=lambda p: min([toro(*p, b) - b[2] for b in B] or [1])); B.append((x, y, q / n * r.choice((.30, .34, .38, .24)), r.uniform(0, 6), r.random()))
    for x, y, R, a, t in B: wr(lambda dx, dy: ov(d, x + dx, y + dy, R * 1.25, R * 1.1, '#FFA21C'))
    im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im)
    for x, y, R, a, t in B:
        def ros(dx, dy):
            ov(d, x + dx, y + dy, R * .70, R * .62, '#E27A12'); m = 3 + int(t * 2.9) if R > q / n * .25 else 3
            for k in range(m): g = a + PI2 * k / m + .25 * math.sin(k * 2.3 + a); L_ = PI2 / m * (.62 + .16 * math.sin(k * 3.1 + a * 2)); linea(d, [(x + dx + R * .92 * math.cos(g + s), y + dy + R * .84 * math.sin(g + s)) for s in (L_ * j / 20 for j in range(21))], lambda t: R * (.24 + .26 * math.sin(math.pi * t)), '#3A1C10')
            if t > .45: ov(d, x + dx + R * .1, y + dy, R * .17, R * .17, '#3A1C10')
        wr(ros)
    for i in range(46):
        x, y, k = r.uniform(0, q), r.uniform(0, q), r.uniform(9, 17)
        if all(toro(x, y, b) > b[2] * 1.45 for b in B): wr(lambda dx, dy: ov(d, x + dx, y + dy, k, k * .8, '#3A1C10'))
    guarda(im, 'ManiguaPiel_C.png', 512, 512)

# ==================================================================== TRASNOCHO
PZ, PZ2, NT, MT_, CT = '#9CC24A', '#6E9A38', '#33203F', '#7A48B8', '#FFF4D6'
def tela(w, h, k, cols):
    """retazo: 0 cuadros, 1 lunares, 2 rayas, 3 estrellas"""
    im = Image.new('RGB', (int(w), int(h)), hx(cols[0])); d = ImageDraw.Draw(im); p = max(16, int(min(w, h) / 4.2))
    if k == 0:
        for x in range(0, int(w), p * 2): l = Image.new('RGB', im.size, hx(cols[1])); m = Image.new('L', im.size); ImageDraw.Draw(m).rectangle([x, 0, x + p, h], fill=130); im.paste(l, (0, 0), m)
        for y in range(0, int(h), p * 2): l = Image.new('RGB', im.size, hx(cols[1])); m = Image.new('L', im.size); ImageDraw.Draw(m).rectangle([0, y, w, y + p], fill=130); im.paste(l, (0, 0), m)
        d = ImageDraw.Draw(im); [d.line([(x + p * 1.5, 0), (x + p * 1.5, h)], fill=hx(cols[2]), width=max(2, p // 9)) for x in range(0, int(w), p * 2)]; [d.line([(0, y + p * 1.5), (w, y + p * 1.5)], fill=hx(cols[2]), width=max(2, p // 9)) for y in range(0, int(h), p * 2)]
    elif k == 1:
        for j in range(int(h / p) + 2):
            for i in range(int(w / p) + 2): ov(d, (i + .5 * (j % 2)) * p * 1.15, j * p, p * .27, p * .27, cols[1])
    elif k == 2: [d.polygon([(x, 0), (x + p * .7, 0), (x + p * .7 - h * .35, h), (x - h * .35, h)], fill=hx(cols[1])) for x in range(0, int(w + h), int(p * 1.4))]
    else:
        for j in range(int(h / p / 1.3) + 2):
            for i in range(int(w / p / 1.3) + 2): x, y = (i + .5 * (j % 2)) * p * 1.5, j * p * 1.3; d.polygon([(x + p * (.40 if q % 2 == 0 else .17) * math.cos(-math.pi / 2 + math.pi * q / 5), y + p * (.40 if q % 2 == 0 else .17) * math.sin(-math.pi / 2 + math.pi * q / 5)) for q in range(10)], fill=hx(cols[1]))
    return im
TELAS = ((0, ('#7A48B8', '#A878E0', '#FFD04A')), (1, ('#FF8A2A', '#FFF4D6')), (2, ('#2FA8A0', '#8AE0D0')), (3, ('#3A4AA8', '#FFD86A')), (1, ('#E8508A', '#FFE0EC')), (0, ('#C8402C', '#E87A5A', '#FFF4D6')))
def parche_t(im, x, y, w, h, g, t, hilo=NT, gr=None):
    """remiendo cosido: retazo girado con esquinas torcidas y puntadas que cruzan el borde"""
    r = random.Random(int(x * 7 + y)); q = [(-w / 2 * r.uniform(.88, 1.1), -h / 2 * r.uniform(.88, 1.1)), (w / 2 * r.uniform(.9, 1.1), -h / 2 * r.uniform(.88, 1.1)), (w / 2 * r.uniform(.88, 1.1), h / 2 * r.uniform(.9, 1.1)), (-w / 2 * r.uniform(.9, 1.1), h / 2 * r.uniform(.88, 1.1))]
    P = giro(q, x, y, g); k = int(max(w, h) * 1.7); c = tela(k, k, *TELAS[t % len(TELAS)]).rotate(-math.degrees(g), Image.BICUBIC, expand=False); m = Image.new('L', im.size); e = ImageDraw.Draw(m); e.polygon(P, fill=255); l = Image.new('RGB', im.size); l.paste(c, (int(x - k / 2), int(y - k / 2))); d = ImageDraw.Draw(im); gr = gr or min(w, h) * .05; d.line(P + P[:2], fill=hx(NT), width=int(gr * 2.2), joint='curve'); im.paste(l, (0, 0), m); d = ImageDraw.Draw(im)
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.dist(a, b); n = max(3, int(L / (gr * 5.2))); nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        for i in range(n): t_ = (i + .5) / n; cx, cy = a[0] + (b[0] - a[0]) * t_, a[1] + (b[1] - a[1]) * t_; z = gr * 1.9; linea(d, [(cx + nx * z * u + (b[0] - a[0]) / L * z * .35 * u, cy + ny * z * u + (b[1] - a[1]) / L * z * .35 * u) for u in (-1 + 2 * j / 14 for j in range(15))], gr * .95, hilo)
def cicatriz(d, P, w, c=NT, n=9):
    Q = suave(P, 20); linea(d, Q, w, c)
    for i in range(n): k = int((i + .5) / n * (len(Q) - 2)); (x0, y0), (x1, y1) = Q[k], Q[k + 1]; L = math.dist((x0, y0), (x1, y1)) or 1; nx, ny = (y1 - y0) / L, -(x1 - x0) / L; linea(d, [(x0 + nx * w * 3.4 * u, y0 + ny * w * 3.4 * u) for u in (-1 + j / 8 for j in range(17))], w * .85, c)
def curita(im, x, y, L, g):
    l = Image.new('RGBA', (int(L * 1.2), int(L * .5))); d = ImageDraw.Draw(l); w, h = l.size; d.rounded_rectangle([L * .06, L * .06, w - L * .06, h - L * .06], h * .4, fill=(*hx(NT), 255)); d.rounded_rectangle([L * .085, L * .085, w - L * .085, h - L * .085], h * .36, fill=(*hx('#FFC59A'), 255)); d.rectangle([w * .34, L * .085, w * .66, h - L * .085], fill=(*hx('#FFE4CC'), 255)); [ov(d, w * a, h * b, L * .014, L * .014, '#D98A5E') for a in (.17, .25, .75, .83) for b in (.36, .64)]; l = l.rotate(math.degrees(g), Image.BICUBIC, expand=True); im.paste(l, (int(x - l.width / 2), int(y - l.height / 2)), l)
def oveja(d, x, y, k, g=0):
    """ovejita que salta la cerca"""
    q = lambda P: giro(P, x, y, g, k)
    for a, b in ((-26, 58), (-8, 62), (20, 60), (36, 52)): p = q([(a, 26), (a + (6 if a > 0 else -6), b)]); linea(d, [(p[0][0] + (p[1][0] - p[0][0]) * t, p[0][1] + (p[1][1] - p[0][1]) * t) for t in (i / 10 for i in range(11))], 11 * k, NT)
    B = [(-40, 6, 24), (-26, -20, 26), (2, -30, 28), (28, -18, 25), (36, 8, 23), (18, 24, 26), (-12, 28, 27), (-32, 20, 22), (0, 0, 40)]
    for e, c in ((5, NT), (0, '#FFFFFF')): [ov(d, *q([(a, b)])[0], (r + e) * k, (r + e) * k, c) for a, b, r in B]
    h = q([(54, -18)])[0]; ov(d, *h, 23 * k, 21 * k, NT); ov(d, *q([(40, -36)])[0], 14 * k, 11 * k, '#FFFFFF'); [ov(d, *q([(50 + i * 12, -22)])[0], 5 * k, 6 * k, '#FFFFFF') for i in (0, 1)]; [ov(d, *q([(51.5 + i * 12, -21)])[0], 2.4 * k, 3 * k, '#000000') for i in (0, 1)]
def zeta(d, x, y, k, g, c, b=NT):
    P = [(-30, -32), (30, -32), (30, -16), (-6, 18), (30, 18), (30, 34), (-30, 34), (-30, 18), (6, -16), (-30, -16)]; q = giro(P, x, y, g, k); d.polygon(q, fill=hx(b)); d.line(q + q[:2], fill=hx(b), width=int(15 * k), joint='curve'); d.polygon(q, fill=hx(c))
def trasnocho():
    W, H = 2048 * S, 1024 * S; im = Image.new('RGB', (W, H), hx(PZ)); h = 540 * S; P = Image.new('RGB', (W, h), hx(PZ)); u = W / .855; ux = lambda y: (y + .440) * u; vz = lambda z: h - (z - .085) * u; r = random.Random(5)
    m = Image.new('L', (W, h)); e = ImageDraw.Draw(m)
    for i in range(60): x, y, a = r.uniform(0, W), r.uniform(0, h), r.uniform(50, 170); e.ellipse([x - a, y - a * .7, x + a, y + a * .7], fill=r.randint(40, 110))
    m = m.filter(ImageFilter.GaussianBlur(40)); P = Image.composite(Image.new('RGB', P.size, hx('#B9DA62')), P, m); d = ImageDraw.Draw(P)
    for i in range(70): x, y, a = r.uniform(0, W), r.uniform(0, h), r.uniform(6, 22); ov(d, x, y, a, a * .8, PZ2); ov(d, x - a * .15, y - a * .15, a * .62, a * .5, '#86AC42')
    for i in range(34):                                         # barro que escurre hacia arriba desde el borde
        x = W * (i + .5) / 34 + r.uniform(-30, 30); a = r.uniform(34, 64); t = r.uniform(.02, .10) * h; d.rounded_rectangle([x - a, h - t, x + a, h + 60], a * .9, fill=hx(PZ2))
    parche_t(P, ux(-.085), vz(.232), .130 * u, .104 * u, -.12, 0); parche_t(P, ux(.128), vz(.188), .098 * u, .086 * u, .20, 1); parche_t(P, ux(-.378), vz(.252), .088 * u, .080 * u, .16, 2); parche_t(P, ux(.352), vz(.262), .078 * u, .062 * u, -.22, 4); parche_t(P, ux(-.130), vz(.148), .070 * u, .060 * u, .24, 5)
    d = ImageDraw.Draw(P); cicatriz(d, [(ux(-.300), vz(.232)), (ux(-.245), vz(.262)), (ux(-.190), vz(.236))], 14 * S / 2, n=8); cicatriz(d, [(ux(.205), vz(.275)), (ux(.255), vz(.240)), (ux(.305), vz(.252))], 14 * S / 2, n=7); curita(P, ux(.212), vz(.232), .060 * u, .5); curita(P, ux(-.305), vz(.290), .052 * u, -.3); d = ImageDraw.Draw(P)
    for k, (y, z, g) in enumerate(((-.030, .152, -.22), (.045, .232, -.10), (.030, .140, .05))[:2]): pass
    ov(d, ux(.030), vz(.212), .054 * u, .054 * u, NT); ov(d, ux(.030), vz(.212), .050 * u, .050 * u, CT); ov(d, ux(.030), vz(.212), .0445 * u, .0445 * u, '#2E3A8A'); m = Image.new('L', P.size); ov(ImageDraw.Draw(m), ux(.030), vz(.212), .0440 * u, .0440 * u, (255,)) if False else ImageDraw.Draw(m).ellipse([ux(.030) - .044 * u, vz(.212) - .044 * u, ux(.030) + .044 * u, vz(.212) + .044 * u], fill=255)
    L = P.copy(); d = ImageDraw.Draw(L); ov(d, ux(.050), vz(.232), .0125 * u, .0125 * u, '#FFE38A'); ov(d, ux(.055), vz(.236), .0110 * u, .0110 * u, '#2E3A8A'); d.rectangle([ux(-.02), vz(.1905), ux(.08), vz(.150)], fill=hx('#4E8A4A')); [d.line([(ux(a), vz(.205)), (ux(a), vz(.178))], fill=hx(CT), width=int(.0055 * u)) for a in (.018, .030, .042)]; [d.line([(ux(.006), vz(z)), (ux(.054), vz(z))], fill=hx(CT), width=int(.0045 * u)) for z in (.199, .188)]; oveja(d, ux(.028), vz(.218), .98, -.14); [ov(d, ux(a), vz(b), 5, 5, '#FFFFFF') for a, b in ((.004, .236), (.018, .246), (.062, .214))]; P.paste(L, (0, 0), m); d = ImageDraw.Draw(P)
    for x, z, k, g in ((-.185, .272, .62, -.2), (-.168, .292, .40, .12), (.070, .280, .60, .15), (.092, .298, .38, -.15), (.404, .210, .5, .1)): zeta(d, ux(x), vz(z), k * S / 2 * 2.1, g, CT)
    im.paste(P, (0, 0))
    # trasera: luna dormida con gorro
    w, hh = 900 * S, 470 * S; P = vertical(w, hh, [(0, '#232C70'), (1, '#5A3A9A')]); d = ImageDraw.Draw(P); [ov(d, r.uniform(0, w), r.uniform(0, hh), a, a, '#FFF4D6') for a in (3, 4, 5, 7) for _ in range(14)]; cx, cy, R = w * .46, hh * .54, hh * .36
    l = Image.new('RGB', P.size); ov(ImageDraw.Draw(l), cx, cy, R * 1.35, R * 1.35, '#5A5030'); P = ImageChops.screen(P, l.filter(ImageFilter.GaussianBlur(60))); d = ImageDraw.Draw(P); ov(d, cx, cy, R, R, '#FFE58A', 14, NT); [ov(d, cx + R * a, cy + R * b, R * q, R * q * .9, '#F2C95A') for a, b, q in ((-.5, .5, .16), (.55, .35, .12), (.1, .72, .10), (-.62, -.05, .09))]
    for q in (-1, 1): trazo(d, [(cx + R * (q * .34 - .17), cy + R * .02), (cx + R * q * .34, cy + R * .12), (cx + R * (q * .34 + .17), cy + R * .02)], 15, NT); ov(d, cx + R * q * .52, cy + R * .30, R * .13, R * .09, '#FF9A7A'); trazo(d, [(cx + R * (q * .34 - .15), cy + R * .22), (cx + R * q * .34, cy + R * .27), (cx + R * (q * .34 + .15), cy + R * .22)], 8, '#B08ACB')
    ov(d, cx, cy + R * .42, R * .13, R * .16, NT); bul(d, [(cx - R * .98, cy - R * .42), (cx - R * .5, cy - R * 1.18), (cx + R * .4, cy - R * 1.32), (cx + R * 1.2, cy - R * .80), (cx + R * 1.48, cy - R * .18), (cx + R * 1.06, cy - R * .52), (cx + R * .86, cy - R * .52), (cx, cy - R * .74)], MT_, 14, NT); bul(d, [(cx - R * 1.08, cy - R * .34), (cx - R * .5, cy - R * .76), (cx, cy - R * .88), (cx + R * .5, cy - R * .76), (cx + R * 1.02, cy - R * .40), (cx + R * .96, cy - R * .22), (cx, cy - R * .62), (cx - R * .96, cy - R * .14)], CT, 12, NT); ov(d, cx + R * 1.50, cy - R * .08, R * .20, R * .20, CT, 12, NT)
    zeta(d, w * .80, hh * .60, 1.5, .15, CT); zeta(d, w * .88, hh * .36, 1.1, -.1, CT); zeta(d, w * .94, hh * .18, .75, .1, CT); im.paste(P, (0, 546 * S))
    for i in range(4): im.paste(tela(256 * S, 256 * S, *TELAS[(0, 1, 2, 3)[i]]), ((910 + 264 * i) * S, 552 * S))
    guarda(im, 'Trasnocho_C.png', 2048, 1024)

# ==================================================================== GRECA
VI, VI2, CG, LA, CAF, HV, HV2, CER = '#8E1F2E', '#6A1422', '#FFF1D2', '#F2B545', '#4A2413', '#2F8A4E', '#7CC46A', '#E8352E'
def rama_cafe(d, x, y, L, g, sg=1, n=5, k=1):
    """rama de cafe: tallo curvo, hojas anchas y cerezas maduras"""
    P = [(L * t, -sg * L * .16 * math.sin(math.pi * t * .9)) for t in (i / 20 for i in range(21))]; linea(d, giro(P, x, y, g), 7 * k, '#6E4A22')
    for i in range(n):
        t = .16 + .80 * i / (n - 1); px, py = P[int(t * 20)]
        for s in (1, -1): q = giro([(px, py)], x, y, g)[0]; hoja_larga(d, q[0], q[1], L * (.30 - .10 * t), g + s * (.95 - .35 * t), HV, HV2, .26)
    q = giro([P[20]], x, y, g)[0]; hoja_larga(d, q[0], q[1], L * .20, g, HV, HV2, .26)
    for i in range(n - 1):
        t = .24 + .72 * i / (n - 1); px, py = P[int(t * 20)]
        for a, b in ((-9, 8), (8, 9), (0, -8)): q = giro([(px + a * k, py + b * k)], x, y, g)[0]; ov(d, *q, 9.5 * k, 9.5 * k, CER, 3 * k, '#5A0E12'); ov(d, q[0] - 3 * k, q[1] - 3 * k, 2.6 * k, 2.6 * k, '#FFC0A8')
def grano(d, x, y, r, g, c=CAF, w=0, bo=VI2):
    P = [(r * 1.28 * math.cos(q), r * math.sin(q)) for q in (PI2 * i / 40 for i in range(40))]
    if w: d.polygon(giro([(a * (1 + w / r), b * (1 + w / r)) for a, b in P], x, y, g), fill=hx(bo))
    d.polygon(giro(P, x, y, g), fill=hx(c)); linea(d, giro([(r * 1.2 * t, r * .22 * math.sin(math.pi * t)) for t in (-1 + i / 14 for i in range(29))], x, y, g), r * .16, mezcla(c, '#FFE0B0', .45))
def tacita(d, x, y, k, c=CG, bo=VI2):
    """pocillo con humito"""
    bul(d, [(x - 62 * k, y + 52 * k), (x, y + 44 * k), (x + 62 * k, y + 52 * k), (x, y + 66 * k)], c, 5 * k, bo); linea(d, [(x + (40 + 24 * math.sin(q)) * k, y + (8 - 20 * math.cos(q)) * k) for q in (math.pi * i / 24 for i in range(25))], 20 * k, bo); linea(d, [(x + (40 + 24 * math.sin(q)) * k, y + (8 - 20 * math.cos(q)) * k) for q in (math.pi * i / 24 for i in range(25))], 10 * k, c)
    P = [(x - 46 * k, y - 26 * k), (x + 46 * k, y - 26 * k), (x + 40 * k, y + 18 * k), (x + 22 * k, y + 46 * k), (x - 22 * k, y + 46 * k), (x - 40 * k, y + 18 * k)]; d.polygon(P, fill=hx(c)); d.line(P + P[:2], fill=hx(bo), width=int(6 * k), joint='curve'); ov(d, x, y - 26 * k, 44 * k, 11 * k, CAF, 5 * k, bo); grano(d, x, y + 12 * k, 13 * k, -.7, CER)
    for i in (-1, 0, 1): linea(d, [(x + i * 22 * k + 9 * k * math.sin(t * 6.5 + i), y - (46 + 48 * t) * k) for t in (j / 30 for j in range(31))], lambda t: 9 * k * math.sin(math.pi * (.1 + .85 * t)), c)
def filete(d, x0, y0, x1, y1, c, w, r): d.rounded_rectangle([x0, y0, x1, y1], r, outline=hx(c), width=int(w))
def rizo(d, x, y, k, g, c, s=1): linea(d, giro([((1 - t) ** 1.1 * 46 * math.cos(t * 7.2) + 26 * t, s * (1 - t) ** 1.1 * 46 * math.sin(t * 7.2)) for t in (i / 70 for i in range(71))], x, y, g, k), lambda t: (11 - 5 * t) * k, c)
def greca():
    W, H = 2048 * S, 1024 * S; im = Image.new('RGB', (W, H), hx(VI)); d = ImageDraw.Draw(im); h = 230 * S
    d.rectangle([0, 0, W, h], fill=hx(CG)); d.rectangle([0, 13 * S, W, h - 13 * S], fill=hx(VI)); [d.rectangle([0, y, W, y + 4 * S], fill=hx(LA)) for y in (21 * S, h - 25 * S)]
    for q in range(4):                                         # cuatro medallones: dos a los costados, dos tapados por la caldera y la cabina
        cx = W * (.25 * q) if q else 0
        for X in ((0, W) if q == 0 else (cx,)): ov(d, X, h / 2, 92 * S, 92 * S, CG, 7 * S, VI2); ov(d, X, h / 2, 80 * S, 80 * S, '#F6C76A'); tacita(d, X, h / 2 + 10 * S, 1.02 * S); rama_cafe(d, X + 108 * S, h / 2 + 6 * S, 128 * S, -.10, 1, 4, S * .92); rama_cafe(d, X - 108 * S, h / 2 + 6 * S, 128 * S, math.pi + .10, -1, 4, S * .92)
        X = W * (.125 + .25 * q); grano(d, X, h / 2, 17 * S, -.6, '#7A3E1E', 4 * S); [ov(d, X + a * S, h / 2 + b * S, 4 * S, 4 * S, LA) for a, b in ((-2, -46), (2, 46))]
    # pocillo de loza pintado a mano: flores azules
    x1, y0, y1 = 1400 * S, 240 * S, 480 * S; d.rectangle([0, y0, x1, y1], fill=hx('#FFF8E8')); d.rectangle([0, y0, x1, y0 + 22 * S], fill=hx('#2A5AB8')); d.rectangle([0, y1 - 14 * S, x1, y1], fill=hx('#2A5AB8')); n = 10
    for i in range(n):
        cx, cy = x1 * (i + .5) / n, y0 + 132 * S; d.line([(cx - 70 * S, cy + 12 * S), (cx + 70 * S, cy + 12 * S)], fill=hx('#3E8A4E'), width=4 * S); [hoja_larga(d, cx + s * 30 * S, cy + 14 * S, 46 * S, (.35 if s > 0 else math.pi - .35) - (.7 if j else 0) * s, '#3FA35A', '#A8DE9A', .26) for s in (-1, 1) for j in (0, 1)]; c = ('#2A5AB8', '#D9362E')[i % 2]
        for j in range(6): a = PI2 * j / 6 + .3; ov(d, cx + 26 * S * math.cos(a), cy + 26 * S * math.sin(a), 18 * S, 18 * S, c)
        ov(d, cx, cy, 14 * S, 14 * S, '#FFD04A'); ov(d, cx + 70 * S, cy - 34 * S, 8 * S, 8 * S, '#FFB03A'); ov(d, cx + 70 * S, cy + 40 * S, 6 * S, 6 * S, '#2A5AB8')
    # costado de la cabina
    x0, y0, w, hh = 0, 500 * S, 1000 * S, 480 * S; P = vertical(w, hh, [(0, '#A52838'), (1, VI2)]); e = ImageDraw.Draw(P); filete(e, 16 * S, 16 * S, w - 16 * S, hh - 16 * S, CG, 9 * S, 34 * S); filete(e, 34 * S, 34 * S, w - 34 * S, hh - 34 * S, LA, 4 * S, 24 * S); cx, cy = w / 2, hh / 2
    for s in (-1, 1): rama_cafe(e, cx + s * 168 * S, cy + 40 * S, 235 * S, -.22 if s > 0 else math.pi + .22, s, 5, 1.5 * S); [rizo(e, cx + s * 415 * S, cy + t * 150 * S, .95 * S, (math.pi if s > 0 else 0) + t * s * -.5, LA, s * t) for t in (-1, 1)]
    ov(e, cx, cy, 176 * S, 176 * S, CG, 10 * S, VI2); ov(e, cx, cy, 158 * S, 158 * S, CER); ov(e, cx, cy, 146 * S, 146 * S, '#F6C76A'); [e.polygon([(cx, cy), (cx + 146 * S * math.cos(a - .10), cy + 146 * S * math.sin(a - .10)), (cx + 146 * S * math.cos(a + .10), cy + 146 * S * math.sin(a + .10))], fill=hx('#FFDC92')) for a in (PI2 * i / 14 for i in range(14))]; tacita(e, cx - 4 * S, cy + 26 * S, 1.95 * S); im.paste(P, (x0, y0))
    # espalda
    x0, w, hh = 1010 * S, 690 * S, 264 * S; P = vertical(w, hh, [(0, '#A52838'), (1, VI2)]); e = ImageDraw.Draw(P); filete(e, 12 * S, 12 * S, w - 12 * S, hh - 12 * S, CG, 7 * S, 26 * S); filete(e, 26 * S, 26 * S, w - 26 * S, hh - 26 * S, LA, 3 * S, 18 * S); cx, cy = w / 2, hh / 2; [rama_cafe(e, cx + s * 80 * S, cy + 22 * S, 190 * S, -.14 if s > 0 else math.pi + .14, s, 5, 1.15 * S) for s in (-1, 1)]; [grano(e, cx + a * S, cy + b * S, 40 * S, g, '#7A3E1E', 7 * S, CG) for a, b, g in ((-34, 14, -.9), (36, 10, .8), (0, -30, -.1))]; im.paste(P, (x0, y0)); d = ImageDraw.Draw(im)
    # manometro y tinto
    cx, cy, r = 1860 * S, 640 * S, 130 * S; ov(d, cx, cy, r, r, '#FFF8E8')
    for i in range(60): a = math.radians(135 + 270 * i / 59); c = '#3FA35A' if i < 34 else '#FFB03A' if i < 47 else CER; linea(d, [(cx + r * .80 * math.cos(a), cy + r * .80 * math.sin(a))], r * .17, c)
    for i in range(10): a = math.radians(135 + 30 * i); d.line([(cx + r * .62 * math.cos(a), cy + r * .62 * math.sin(a)), (cx + r * .74 * math.cos(a), cy + r * .74 * math.sin(a))], fill=hx(CAF), width=7 * S)
    grano(d, cx, cy + r * .46, r * .13, -.5); a = math.radians(292); d.polygon([(cx + r * .68 * math.cos(a), cy + r * .68 * math.sin(a)), (cx + r * .09 * math.cos(a + 1.57), cy + r * .09 * math.sin(a + 1.57)), (cx - r * .2 * math.cos(a), cy - r * .2 * math.sin(a)), (cx + r * .09 * math.cos(a - 1.57), cy + r * .09 * math.sin(a - 1.57))], fill=hx(CER)); ov(d, cx, cy, r * .11, r * .11, CAF)
    cy = 900 * S; r = 115 * S; ov(d, cx, cy, r, r, '#C98A4A'); ov(d, cx, cy, r * .93, r * .93, '#5E2E14'); linea(d, [(cx + r * (.78 - .66 * t) * math.cos(t * 11), cy + r * (.78 - .66 * t) * math.sin(t * 11)) for t in (i / 200 for i in range(201))], lambda t: r * (.16 - .06 * t), '#B87840'); linea(d, [(cx + r * (.78 - .66 * t) * math.cos(t * 11 - .16), cy + r * (.78 - .66 * t) * math.sin(t * 11 - .16)) for t in (i / 200 for i in range(201))], lambda t: r * (.06 - .03 * t), '#E8B87A'); [ov(d, cx + r * a, cy + r * b, r * q, r * q, '#E8C08A') for a, b, q in ((.5, -.62, .05), (-.7, .45, .06), (-.56, .60, .035), (.72, .42, .04))]
    guarda(im, 'Greca_C.png', 2048, 1024)

# ==================================================================== RUGIDO
NR = '#2A1A2E'
def cara_p(d, x, y, k, piel, w=62, h=70): ov(d, x, y, w * k, h * k, piel, 6 * k, NR); [ov(d, x + s * w * k, y + 6 * k, 12 * k, 15 * k, piel, 6 * k, NR) for s in (-1, 1)]; ov(d, x, y, w * k, h * k, piel)
def ojitos(d, x, y, k, sep=24, r=9, c=NR):
    for s in (-1, 1): ov(d, x + s * sep * k, y, r * k, r * 1.25 * k, c); ov(d, x + s * sep * k + r * .3 * k, y - r * .45 * k, r * .36 * k, r * .4 * k, '#FFFFFF')
def risa(d, x, y, k, w=26, h=22, lengua=True):
    P = [(x - w * k, y), (x + w * k, y), (x + w * .62 * k, y + h * .82 * k), (x, y + h * k), (x - w * .62 * k, y + h * .82 * k)]; bul(d, P, '#7A1830', 4 * k, NR); lengua and ov(d, x, y + h * .72 * k, w * .42 * k, h * .24 * k, '#FF7A8A')
def hombros(d, x, y, k, c, w=92): bul(d, [(x - w * k, y + 230 * k), (x - w * k, y + 112 * k), (x - w * .55 * k, y + 72 * k), (x, y + 62 * k), (x + w * .55 * k, y + 72 * k), (x + w * k, y + 112 * k), (x + w * k, y + 230 * k)], c, 6 * k, NR)
def pasajero(d, x, y, k, t):
    """bustos de caricatura para ventanillas: 0 nina, 1 abuelo del sombrero, 2 perro, 3 dinosaurio bebe, 4 senora, 5 gato, 6 nino de gorra"""
    if t == 0:
        [ov(d, x + s * 74 * k, y - 26 * k, 34 * k, 40 * k, '#4A2413', 6 * k, NR) for s in (-1, 1)]; hombros(d, x, y, k, '#FFC83A'); cara_p(d, x, y, k, '#E0A070'); bul(d, [(x - 64 * k, y - 6 * k), (x - 52 * k, y - 66 * k), (x, y - 86 * k), (x + 52 * k, y - 66 * k), (x + 64 * k, y - 6 * k), (x + 34 * k, y - 34 * k), (x - 30 * k, y - 34 * k)], '#4A2413', 5 * k, NR); ojitos(d, x, y + 4 * k, k); risa(d, x, y + 26 * k, k); [ov(d, x + s * 42 * k, y + 28 * k, 11 * k, 8 * k, '#F07A6A') for s in (-1, 1)]; [ov(d, x + s * 58 * k, y - 56 * k, 11 * k, 11 * k, '#FF5A7A', 4 * k, NR) for s in (-1, 1)]
    elif t == 1:
        hombros(d, x, y, k, '#F4F0E4', 98); cara_p(d, x, y, k, '#C98A5A'); ojitos(d, x, y + 2 * k, k, 24, 7.5); ov(d, x, y + 18 * k, 13 * k, 10 * k, '#B8744A'); bul(d, [(x, y + 26 * k), (x + 28 * k, y + 24 * k), (x + 50 * k, y + 38 * k), (x + 24 * k, y + 46 * k), (x, y + 38 * k), (x - 24 * k, y + 46 * k), (x - 50 * k, y + 38 * k), (x - 28 * k, y + 24 * k)], '#FFFFFF', 4 * k, NR); bul(d, [(x - 60 * k, y - 34 * k), (x - 50 * k, y - 96 * k), (x, y - 108 * k), (x + 50 * k, y - 96 * k), (x + 60 * k, y - 34 * k)], '#F2DCA8', 6 * k, NR); d.rectangle([x - 56 * k, y - 58 * k, x + 56 * k, y - 42 * k], fill=hx(NR)); ov(d, x, y - 34 * k, 118 * k, 18 * k, '#F2DCA8', 6 * k, NR); [d.polygon([(x + (i * 22 - 9) * k, y - 70 * k), (x + i * 22 * k, y - 88 * k), (x + (i * 22 + 9) * k, y - 70 * k)], fill=hx(NR)) for i in (-1, 0, 1)]
    elif t == 2:
        hombros(d, x, y, k, '#E8A050', 72); ov(d, x, y, 66 * k, 62 * k, '#E8A050', 6 * k, NR); ov(d, x, y + 26 * k, 44 * k, 34 * k, '#FFF0D8', 4 * k, NR); [bul(d, [(x + s * 40 * k, y - 50 * k), (x + s * 88 * k, y - 46 * k), (x + s * 96 * k, y + 30 * k), (x + s * 66 * k, y + 18 * k)], '#A8602A', 6 * k, NR) for s in (-1, 1)]; ojitos(d, x, y - 14 * k, k, 27, 9.5); bul(d, [(x - 16 * k, y + 2 * k), (x, y - 4 * k), (x + 16 * k, y + 2 * k), (x, y + 18 * k)], NR); bul(d, [(x - 15 * k, y + 38 * k), (x + 15 * k, y + 38 * k), (x + 15 * k, y + 74 * k), (x, y + 84 * k), (x - 15 * k, y + 74 * k)], '#FF7A8A', 4 * k, NR); trazo(d, [(x - 30 * k, y + 28 * k), (x - 14 * k, y + 40 * k), (x, y + 26 * k), (x + 14 * k, y + 40 * k), (x + 30 * k, y + 28 * k)], 6 * k, NR)
    elif t == 3:
        [d.polygon([(x + (i * 30 - 20) * k, y - 62 * k + abs(i) * 14 * k), (x + i * 36 * k, y - 112 * k + abs(i) * 22 * k), (x + (i * 30 + 20) * k, y - 62 * k + abs(i) * 14 * k)], fill=hx('#FF6B3D'), outline=hx(NR), width=int(5 * k)) for i in (-1, 1, 0)]; hombros(d, x, y, k, '#8ED04A', 66); ov(d, x, y - 6 * k, 68 * k, 64 * k, '#8ED04A', 6 * k, NR); ov(d, x, y + 26 * k, 58 * k, 36 * k, '#B8E87A', 5 * k, NR); [ov(d, x + s * 14 * k, y + 8 * k, 4 * k, 5 * k, NR) for s in (-1, 1)]; [ov(d, x + s * 30 * k, y - 26 * k, 18 * k, 20 * k, '#FFFFFF', 4 * k, NR) for s in (-1, 1)]; ojitos(d, x, y - 23 * k, k, 27, 9.5); trazo(d, [(x - 38 * k, y + 28 * k), (x, y + 48 * k), (x + 38 * k, y + 28 * k)], 7 * k, NR); [d.polygon([(x + (a - 7) * k, y + 40 * k), (x + (a + 7) * k, y + 40 * k), (x + a * k, y + 53 * k)], fill=hx('#FFFFFF')) for a in (-15, 15)]
    elif t == 4:
        ov(d, x, y - 78 * k, 34 * k, 30 * k, '#C8C4D0', 6 * k, NR); ov(d, x, y - 14 * k, 78 * k, 76 * k, '#C8C4D0', 6 * k, NR); hombros(d, x, y, k, '#E8508A'); ov(d, x, y + 6 * k, 58 * k, 62 * k, '#F0B890', 5 * k, NR); bul(d, [(x - 56 * k, y - 10 * k), (x - 30 * k, y - 52 * k), (x + 30 * k, y - 52 * k), (x + 56 * k, y - 10 * k), (x, y - 28 * k)], '#C8C4D0'); [ov(d, x + s * 24 * k, y + 6 * k, 19 * k, 19 * k, '#E8F6FF', 5 * k, NR) for s in (-1, 1)]; ojitos(d, x, y + 8 * k, k, 24, 6.5); risa(d, x, y + 36 * k, k, 17, 13, False); [ov(d, x + a * k, y + (76 + 8 * math.cos(a / 22)) * k, 8 * k, 8 * k, '#FFFFFF', 3 * k, NR) for a in (-36, -18, 0, 18, 36)]
    elif t == 5:
        [d.polygon([(x + s * 18 * k, y - 46 * k), (x + s * 56 * k, y - 104 * k), (x + s * 66 * k, y - 20 * k)], fill=hx('#5A5F78'), outline=hx(NR), width=int(6 * k)) for s in (-1, 1)]; hombros(d, x, y, k, '#5A5F78', 66); ov(d, x, y, 68 * k, 58 * k, '#5A5F78', 6 * k, NR); ov(d, x, y + 22 * k, 34 * k, 22 * k, '#F4F0E4'); [ov(d, x + s * 28 * k, y - 8 * k, 17 * k, 18 * k, '#D8F06A', 4 * k, NR) for s in (-1, 1)]; [ov(d, x + s * 28 * k, y - 8 * k, 5 * k, 14 * k, NR) for s in (-1, 1)]; bul(d, [(x - 9 * k, y + 12 * k), (x + 9 * k, y + 12 * k), (x, y + 21 * k)], '#FF7A8A'); trazo(d, [(x - 18 * k, y + 26 * k), (x - 8 * k, y + 34 * k), (x, y + 24 * k), (x + 8 * k, y + 34 * k), (x + 18 * k, y + 26 * k)], 5 * k, NR)
    else:
        hombros(d, x, y, k, '#3A6AE0'); cara_p(d, x, y, k, '#8A5230'); ojitos(d, x, y + 4 * k, k); risa(d, x, y + 28 * k, k, 24, 18); bul(d, [(x - 66 * k, y - 22 * k), (x - 54 * k, y - 78 * k), (x, y - 94 * k), (x + 54 * k, y - 78 * k), (x + 66 * k, y - 22 * k)], '#FF5A3A', 6 * k, NR); bul(d, [(x - 60 * k, y - 30 * k), (x, y - 42 * k), (x + 92 * k, y - 30 * k), (x + 96 * k, y - 14 * k), (x, y - 18 * k)], '#FFC83A', 5 * k, NR); ov(d, x, y - 62 * k, 13 * k, 13 * k, '#FFFFFF')
def ventanillas(nombre, tipos, fondo, luz, W=2048, h=448):
    """cuatro ventanillas de 512 x 448 con pasajeros a contraluz calido"""
    w = W // 4; im = Image.new('RGB', (W * S, h * S), hx(fondo[0]))
    for i, t in enumerate(tipos):
        P = vertical(w * S, h * S, [(0, fondo[1]), (1, fondo[0])]); l = Image.new('RGB', P.size); ov(ImageDraw.Draw(l), w * S * .5, h * S * .30, 210 * S, 150 * S, luz); P = ImageChops.screen(P, l.filter(ImageFilter.GaussianBlur(70 * S))); d = ImageDraw.Draw(P); d.rounded_rectangle([w * S * .10, h * S * .56, w * S * .90, h * S * 1.2], 60 * S, fill=mezcla(fondo[0], NR, .35)); d.rounded_rectangle([w * S * .13, h * S * .59, w * S * .87, h * S * 1.2], 50 * S, fill=mezcla(fondo[0], '#C8402C', .55)); linea(d, [(w * S * j / 60, h * S * .115) for j in range(61)], 9 * S, '#FFE9B0'); pasajero(d, w * S * .5, h * S * .56, 1.62 * S, t); im.paste(P, (w * S * i, 0))
    return im
def rugido():
    ima = ventanillas('Rugido', (0, 1, 2, 3), ('#E8843A', '#FFD88A'), '#6A5020'); im = Image.new('RGB', (2048 * S, 1024 * S), hx('#FFC83A')); im.paste(ima, (0, 0)); im.paste(ventanillas('Rugido', (4, 6, 5, 0), ('#E8843A', '#FFD88A'), '#6A5020'), (0, 460 * S)); guarda(im, 'Rugido_C.png', 2048, 1024)
    n = 512 * S; r = random.Random(9); im = Image.new('RGB', (n, n), hx('#1FB0A4')); m = Image.new('L', (n, n)); e = ImageDraw.Draw(m)          # piel: motas y escamas suaves, repetible
    def rep(f): [f(a, b) for a in (-n, 0, n) for b in (-n, 0, n)]
    for i in range(26): x, y, a, b = r.uniform(0, n), r.uniform(0, n), r.uniform(24, 70) * S, r.uniform(20, 54) * S; rep(lambda u, v: e.ellipse([x + u - a, y + v - b, x + u + a, y + v + b], fill=150))
    mm = Image.new('L', (n * 3, n * 3)); [mm.paste(m, (a * n, b * n)) for a in range(3) for b in range(3)]; m = mm.filter(ImageFilter.GaussianBlur(22 * S)).crop((n, n, 2 * n, 2 * n)); im = Image.composite(Image.new('RGB', (n, n), hx('#4CCBB4')), im, m); d = ImageDraw.Draw(im); q = 16; p = n / q
    for j in range(q + 1):
        for i in range(-1, q + 1):
            x, y = (i + .5 * (j % 2)) * p, j * p; c = im.getpixel((int(x) % n, int(y) % n)); t = .10 + .10 * r.random(); rep(lambda u, v: d.arc([x + u - p * .44, y + v - p * .50, x + u + p * .44, y + v + p * .36], 20, 160, fill=mezcla(c, '#0A6A74', .42), width=int(2.6 * S)))
    for i in range(22): x, y, a = r.uniform(0, n), r.uniform(0, n), r.uniform(6, 15) * S; rep(lambda u, v: d.ellipse([x + u - a, y + v - a * .9, x + u + a, y + v + a * .9], fill=hx('#128E92')))
    for x, y, a in ((90, 120, 30), (330, 60, 22), (420, 300, 34), (190, 380, 26)): rep(lambda u, v: d.ellipse([x * S + u - a * S, y * S + v - a * .84 * S, x * S + u + a * S, y * S + v + a * .84 * S], fill=hx('#128E92')))
    guarda(im, 'RugidoPiel_C.png', 512, 512)

# ==================================================================== BATISCAFO
RB, MB, CB_ = '#F2502E', '#1E3F78', '#FFF1D6'
def estrella_mar(d, x, y, r, g, c, bo=MB, w=5):
    P = [(r * (1 if i % 2 == 0 else .50) * math.cos(g + math.pi * i / 5), r * (1 if i % 2 == 0 else .50) * math.sin(g + math.pi * i / 5)) for i in range(10)]; bul(d, [(x + a, y + b) for a, b in P], c, w * S, bo, 8); [ov(d, x + r * q * math.cos(g + PI2 * i / 5), y + r * q * math.sin(g + PI2 * i / 5), r * .07, r * .07, CB_) for i in range(5) for q in (.25, .5, .72)]
def ancla(d, x, y, k, c):
    linea(d, [(x, y + (-40 + 90 * t) * k) for t in (i / 30 for i in range(31))], 13 * k, c); d.ellipse([x - 17 * k, y - 70 * k, x + 17 * k, y - 36 * k], outline=hx(c), width=int(10 * k)); linea(d, [(x + (-26 + 52 * t) * k, y - 22 * k) for t in (i / 20 for i in range(21))], 12 * k, c); linea(d, [(x + 50 * k * math.sin(q), y + (4 + 48 * math.cos(q)) * k) for q in (-1.5 + 3.0 * i / 50 for i in range(51))], 12 * k, c); [d.polygon([(x + s * 66 * k, y + 14 * k), (x + s * 34 * k, y + 8 * k), (x + s * 54 * k, y - 20 * k)], fill=hx(c)) for s in (-1, 1)]
def pececito(d, x, y, k, s, c, c2, bo=MB): bul(d, [(x - s * 34 * k, y), (x - s * 66 * k, y - 26 * k), (x - s * 58 * k, y), (x - s * 66 * k, y + 26 * k)], c2, 4 * k, bo); ov(d, x, y, 42 * k, 25 * k, c, 5 * k, bo); bul(d, [(x - s * 4 * k, y - 20 * k), (x - s * 16 * k, y), (x - s * 4 * k, y + 20 * k), (x + s * 6 * k, y)], c2); ov(d, x + s * 22 * k, y - 5 * k, 8 * k, 8 * k, '#FFFFFF'); ov(d, x + s * 24 * k, y - 5 * k, 4 * k, 4 * k, NR)
def agua(w, h): P = vertical(w, h, [(0, '#C8FBFF'), (.5, '#5CD0E8'), (1, '#1E7FB8')]); return P
def batiscafo():
    im = Image.new('RGB', (2048 * S, 1024 * S), hx(RB)); w, h = 1400 * S, 672 * S; P = vertical(w, h, [(0, '#FF6A3E'), (1, '#E04426')]); d = ImageDraw.Draw(P); r = random.Random(3)
    Y = lambda x, b, a, f, q: b + a * math.sin(PI2 * f * x / w + q)
    for dy, c in ((20 * S, MB), (0, CB_)): d.polygon([(x, Y(x, h * .165 - dy, 15 * S, 7, .4)) for x in range(0, w + 1, 8)] + [(x, Y(x, h * .790 + dy, 17 * S, 7, 2.2)) for x in range(w, -1, -8)], fill=hx(c))
    for k, c, b in ((0, '#FFB03A', .735), (1, '#7AD8E8', .69)): linea(d, [(x, Y(x, h * b, 15 * S, 7, 2.2)) for x in range(0, w + 1, 6)], 9 * S, c)
    linea(d, [(x, Y(x, h * .225, 13 * S, 7, .4)) for x in range(0, w + 1, 6)], 9 * S, '#FFB03A')
    # entre ojos de buey (a un cuarto de panel cada uno): estrella, peces, ancla
    for i, u in enumerate((.02, .25, .50, .75, .98)):
        x, y = w * u, h * .47; (estrella_mar(d, x, y, 46 * S, -.3 + i, '#FF7A4A') if i in (0, 4) else ancla(d, x, y, 1.05 * S, MB) if i == 2 else pececito(d, x, y, 1.05 * S, 1, '#FFC83A', '#19A8C8')); [ov(d, x + a * S, y + b * S, q * S, q * S, '#7AD8E8') for a, b, q in ((-18, -84, 7), (14, -100, 5), (16, 88, 6))]
    im.paste(P, (0, 0))
    # cupula: proyeccion equidistante (centro = frente)
    cx, cy, R = 1724 * S, 336 * S, 320 * S; q = int(R * 1.02); P = Image.new('RGB', (2 * q, 2 * q)); P.paste(agua(2 * q, 2 * q)); d = ImageDraw.Draw(P); m = Image.new('L', P.size); e = ImageDraw.Draw(m); e.ellipse([q * .25, q * .1, q * 1.75, q * 1.5], fill=190); P = Image.composite(Image.new('RGB', P.size, hx('#E8FFFF')), P, m.filter(ImageFilter.GaussianBlur(90 * S))); d = ImageDraw.Draw(P)
    d.rounded_rectangle([q * .34, q * 1.26, q * 1.66, q * 2.2], 60 * S, fill=hx('#16588C')); d.rounded_rectangle([q * .40, q * 1.32, q * 1.60, q * 2.2], 48 * S, fill=hx('#1E77A8')); pasajero(d, q * .70, q * .88, 1.06 * S, 6); pasajero(d, q * 1.30, q * .90, 1.06 * S, 2)
    d.rounded_rectangle([q * .30, q * 1.36, q * 1.70, q * 2.2], 40 * S, fill=hx(MB)); d.rounded_rectangle([q * .34, q * 1.40, q * 1.66, q * 2.2], 34 * S, fill=hx(RB)); [ov(d, q * a, q * 1.52, 19 * S, 19 * S, c, 5 * S, MB) for a, c in ((.52, '#FFC83A'), (.72, '#7AE88A'), (1.28, '#7AD8FF'), (1.48, '#FFC83A'))]; d.ellipse([q - 62 * S, q * 1.42 - 62 * S, q + 62 * S, q * 1.42 + 62 * S], outline=hx(MB), width=int(24 * S)); d.ellipse([q - 57 * S, q * 1.42 - 57 * S, q + 57 * S, q * 1.42 + 57 * S], outline=hx('#F2BC4E'), width=int(13 * S)); [d.line([(q, q * 1.42), (q + 56 * S * math.cos(a), q * 1.42 + 56 * S * math.sin(a))], fill=hx('#F2BC4E'), width=11 * S) for a in (math.pi / 2, -.5, math.pi + .5)]; ov(d, q, q * 1.42, 13 * S, 13 * S, '#F2BC4E')
    v = Image.new('L', P.size); e = ImageDraw.Draw(v); e.ellipse([0, 0, 2 * q, 2 * q], fill=150); e.ellipse([q * .20, q * .20, q * 1.80, q * 1.80], fill=0); P = Image.composite(Image.new('RGB', P.size, hx('#1A8CC0')), P, v.filter(ImageFilter.GaussianBlur(26 * S)))
    g = Image.new('L', P.size); e = ImageDraw.Draw(g); e.polygon([(q + q * .80 * math.cos(t), q + q * .80 * math.sin(t)) for t in (math.radians(198 + 52 * i / 20) for i in range(21))] + [(q + q * .62 * math.cos(t), q + q * .66 * math.sin(t)) for t in (math.radians(246 - 42 * i / 20) for i in range(21))], fill=225); e.ellipse([q * 1.08, q * .24, q * 1.20, q * .33], fill=225); e.polygon([(q + q * .84 * math.cos(t), q + q * .84 * math.sin(t)) for t in (math.radians(20 + 36 * i / 20) for i in range(21))] + [(q + q * .76 * math.cos(t), q + q * .76 * math.sin(t)) for t in (math.radians(54 - 32 * i / 20) for i in range(21))], fill=120); P = Image.composite(Image.new('RGB', P.size, hx('#FFFFFF')), P, g.filter(ImageFilter.GaussianBlur(2 * S))); im.paste(P, (cx - q, cy - q))
    # ojos de buey
    for i, t in enumerate((0, 1, 4, 5, None)):
        n = 344 * S; P = agua(n, n); d = ImageDraw.Draw(P); t is not None and pasajero(d, n / 2, n * .50, 1.30 * S, t); [ov(d, n * a, n * b, q * S, q * S, '#EFFFFF') for a, b, q in ((.16, .30, 11), (.22, .18, 7), (.84, .34, 9), (.80, .20, 6))]; linea(d, [(n * (.5 + .425 * math.cos(a)), n * (.5 + .425 * math.sin(a))) for a in (math.radians(196 + 44 * j / 40) for j in range(41))], 12 * S, '#FFFFFF'); im.paste(P, (n * i, 680 * S))
    guarda(im, 'Batiscafo_C.png', 2048, 1024)

# ==================================================================== PALETERO
TP = '#5A2A3E'
def barquillo(im, x0, y0, w, h, n, m):
    """tejido de barquillo: rombos en relieve (n a lo ancho, m a lo alto), continuo por los lados"""
    P = vertical(w, h, [(0, '#F7BE62'), (1, '#EFA646')]); d = ImageDraw.Draw(P); a, b = w / n, h / m
    for i in range(-m - 2, n + m + 3):
        for s in (1, -1):
            for dx, c, g in ((3 * S, '#FFE09A', 5 * S), (0, '#B96E22', 8 * S)): d.line([((i if s > 0 else n - i) * a + dx, -b * 0), ((i + s * 0) * a + dx if False else ((i if s > 0 else n - i) + s * m) * a + dx, h)], fill=hx(c), width=g)
    im.paste(P, (x0, y0))
def palito(d, x, y, k, g, c, c2, muerde=True, lum='#FFFFFF'):
    """paleta de palo; el centro en (x, y)"""
    G = lambda Q: giro(Q, x, y, g, k); r = [(-30, 52)] + [(30 * math.cos(a), -30 + 34 * math.sin(a)) for a in (math.pi + math.pi * i / 16 for i in range(17))] + [(30, 52)]
    q = G([(-8, 50), (8, 50), (8, 96), (0, 102), (-8, 96)]); d.polygon(q, fill=hx('#E8B878')); linea(d, suave(q + q[:1], 12), 5 * k, TP); q = G(r); d.polygon(q, fill=hx(c)); e = G([(-30, 8), (-18, 14), (-6, 6), (6, 14), (18, 6), (30, 12), (30, 52), (-30, 52)]); d.polygon(e, fill=hx(c2)); [linea(d, [(a[0] + (b[0] - a[0]) * t / 20, a[1] + (b[1] - a[1]) * t / 20) for t in range(21)], 6 * k, TP) for a, b in zip(q, q[1:] + q[:1])]; [linea(d, G([(v, -34 + 64 * t / 16) for t in range(17)]), 6 * k, lum) for v in (-11,)]
def conito(d, x, y, k, g, c, c2, cr='#E8203A'):
    G = lambda Q: giro(Q, x, y, g, k); q = G([(-34, 4), (34, 4), (0, 98)]); d.polygon(q, fill=hx('#F2AE50')); [d.line(G(l), fill=hx('#B96E22'), width=max(2, int(4 * k))) for l in ([(-22, 6), (10, 70)], [(0, 6), (18, 46)], [(22, 6), (-10, 70)], [(0, 6), (-18, 46)])]; [linea(d, [(a[0] + (b[0] - a[0]) * t / 24, a[1] + (b[1] - a[1]) * t / 24) for t in range(25)], 6 * k, TP) for a, b in zip(q, q[1:] + q[:1])]
    for (a, b, r), cc in (((0, -56, 30), c2), ((0, -14, 40), c)): px, py = G([(a, b)])[0]; ov(d, px, py, r * k, r * k, cc, 6 * k, TP); ov(d, px - 12 * k, py - 14 * k, 7 * k, 5 * k, '#FFFFFF')
    bul(d, G([(-42, -6), (42, -6), (38, 12), (24, 4), (12, 18), (-4, 6), (-18, 16), (-32, 6)]), c, 5 * k, TP); d.polygon(G([(-38, -10), (38, -10), (34, 4), (-34, 4)]), fill=hx(c)); px, py = G([(0, -92)])[0]; ov(d, px, py, 11 * k, 11 * k, cr, 5 * k, TP)
def chispas(d, caja, n, sem, L=15, w=7):
    r = random.Random(sem); C = ('#FF5E94', '#FFC83A', '#4AC8E8', '#8A5CE8', '#3CC88A')
    for i in range(n): x, y, a = r.uniform(caja[0], caja[2]), r.uniform(caja[1], caja[3]), r.uniform(0, math.pi); linea(d, [(x + t * math.cos(a) * L * S / 8, y + t * math.sin(a) * L * S / 8) for t in range(-4, 5)], w * S, C[i % 5])
def paletero():
    im = Image.new('RGB', (2048 * S, 1024 * S), hx('#FFF3DC')); r = random.Random(5)
    # costado bajo: 1500 x 300
    w, h = 1500 * S, 300 * S; P = vertical(w, h, [(0, '#8FEBCF'), (1, '#5FD0B0')]); d = ImageDraw.Draw(P)
    for i in range(0, 60): d.polygon([(i * 50 * S, 0), (i * 50 * S + 25 * S, 0), (i * 50 * S + 25 * S - 60 * S, h), (i * 50 * S - 60 * S, h)], fill=hx('#A4F0D8'))
    for i in range(31): x = (i * 50 + 0) * S; ov(d, x, 6 * S, 29 * S, 33 * S, '#FF7FB0'); ov(d, x, 0, 28 * S, 28 * S, '#FFF3DC')
    chispas(d, (30 * S, 60 * S, w - 30 * S, 120 * S), 34, 4); chispas(d, (545 * S, 110 * S, 1075 * S, 285 * S), 26, 8)
    X = [w * (y + .440) / .84 for y in (-.110, -.020, .072, .146)]
    palito(d, X[0], 150 * S, 1.12 * S, -.22, '#FF5E94', '#FFC83A'); conito(d, X[1], 160 * S, 1.06 * S, .10, '#FF9CC4', '#FFF3DC'); palito(d, X[2], 150 * S, 1.12 * S, .20, '#4AC8E8', '#FF7A5A'); conito(d, X[3] + 8 * S, 168 * S, .92 * S, -.12, '#8A4E30', '#FFD98A'); im.paste(P, (0, 0))
    # ventana de despacho: 1000 x 250 en (0, 310)
    w, h = 1000 * S, 250 * S; P = vertical(w, h, [(0, '#FFE7B0'), (.55, '#FFC98A'), (1, '#F08A7A')]); d = ImageDraw.Draw(P); d.rectangle([0, h * .50, w, h * .56], fill=hx('#B4603A')); d.rectangle([0, h * .50, w, h * .52], fill=hx('#E89A5A'))
    for i in range(5): x = (70 + 215 * i) * S; d.line([(x, 0), (x, h * .10)], fill=hx(TP), width=5 * S); ov(d, x, h * .16, 18 * S, 18 * S, '#FFF8D8', 4 * S, '#F2BC4E')
    for i, (x, c) in enumerate(((60, '#FF7FB0'), (150, '#7FE3C4'), (240, '#FFC83A'), (760, '#4AC8E8'), (850, '#FF7FB0'), (940, '#8A5CE8'))): x *= S; d.rounded_rectangle([x - 32 * S, h * .24, x + 32 * S, h * .50], 12 * S, fill=hx('#FFFFFF')); d.rounded_rectangle([x - 27 * S, h * .33, x + 27 * S, h * .485], 9 * S, fill=hx(c)); d.rounded_rectangle([x - 26 * S, h * .20, x + 26 * S, h * .26], 6 * S, fill=hx('#C23A5A')); [ov(d, x + r.uniform(-20, 20) * S, h * r.uniform(.36, .46), 4 * S, 4 * S, '#FFFFFF') for _ in range(5)]
    for i, (x, c, c2) in enumerate(((330, '#FF9CC4', '#FFF3DC'), (670, '#8A4E30', '#FFD98A'))): conito(d, x * S, h * .30, .62 * S, 0, c, c2)
    for x in (90, 190, 810, 910): [d.polygon([((x - 24) * S, (h * .62) + j * 15 * S), ((x + 24) * S, (h * .62) + j * 15 * S), ((x + 17) * S, h * .99), ((x - 17) * S, h * .99)], fill=hx(('#F2AE50', '#D98A34')[j % 2])) for j in range(5)]
    im.paste(P, (0, 310 * S))
    # puerta de atras: 480 x 340 en (1010, 310)
    w, h = 480 * S, 340 * S; P = vertical(w, h, [(0, '#FFB4D2'), (1, '#FF7FB0')]); d = ImageDraw.Draw(P); cx, cy = w / 2, h * .62
    for i in range(16): a = PI2 * i / 16; d.polygon([(cx, cy), (cx + w * math.cos(a), cy + w * math.sin(a)), (cx + w * math.cos(a + PI2 / 32), cy + w * math.sin(a + PI2 / 32))], fill=hx('#FFC6DE'))
    for x, y, k in ((60, 70, 1), (420, 70, 1), (60, 270, .8), (420, 270, .8)): [d.line([((x - 30 * k * math.cos(a)) * S, (y - 30 * k * math.sin(a)) * S), ((x + 30 * k * math.cos(a)) * S, (y + 30 * k * math.sin(a)) * S)], fill=hx('#FFFFFF'), width=int(8 * k * S)) for a in (0, math.pi / 3, 2 * math.pi / 3)]; ov(d, x * S, y * S, 9 * k * S, 9 * k * S, '#FFFFFF')
    palito(d, cx - 92 * S, 168 * S, 1.25 * S, -.34, '#7FE3C4', '#FFF3DC'); palito(d, cx + 92 * S, 168 * S, 1.25 * S, .34, '#FFC83A', '#FF5E94'); conito(d, cx, 176 * S, 1.45 * S, 0, '#FF9CC4', '#8A4E30'); im.paste(P, (1010 * S, 310 * S))
    barquillo(im, 1510 * S, 0, 538 * S, 538 * S, 9, 8)
    # colombina (tapa de rueda)
    d = ImageDraw.Draw(im); cx, cy, R = 190 * S, 775 * S, 180 * S; ov(d, cx, cy, R * 1.04, R * 1.04, '#FF5E94'); n = 8
    for i in range(n):
        for j, c in enumerate(('#FF5E94', '#FFFFFF')): a0 = PI2 * (i + j * .5) / n; f = lambda a, t: (cx + R * t * math.cos(a + 1.9 * t), cy + R * t * math.sin(a + 1.9 * t)); d.polygon([f(a0, t / 30) for t in range(31)] + [f(a0 + PI2 / n * .5 * q / 6, 1) for q in range(1, 6)] + [f(a0 + PI2 / n * .5, t / 30) for t in range(30, -1, -1)], fill=hx(c))
    # medallon del frente
    cx, cy = 570 * S, 775 * S; ov(d, cx, cy, 180 * S, 180 * S, '#FFF3DC'); ov(d, cx, cy, 160 * S, 160 * S, '#FF7FB0'); ov(d, cx, cy, 148 * S, 148 * S, '#7FE3C4'); conito(d, cx, cy - 4 * S, 1.36 * S, 0, '#FF9CC4', '#FFF3DC')
    guarda(im, 'Paletero_C.png', 2048, 1024)

# ==================================================================== TUERCA
CT, NT, BT, AT, LC = '#2E3650', '#FF8A1E', '#F6F2E8', '#AEBBCF', '#6AF2FF'
def engranaje(d, x, y, r, c, n=8, hueco=None, a0=0):
    P = []
    for i in range(n):
        for a, q in ((-.30, .80), (-.20, 1), (.20, 1), (.30, .80)): t = a0 + PI2 * (i + a) / n; P.append((x + r * q * math.cos(t), y + r * q * math.sin(t)))
    d.polygon(P, fill=hx(c)); hueco and ov(d, x, y, r * .36, r * .36, hueco)
def hexagono(x, y, r, a0=0): return [(x + r * math.cos(a0 + PI2 * i / 6), y + r * math.sin(a0 + PI2 * i / 6)) for i in range(6)]
def tuerca():
    im = Image.new('RGB', (2048 * S, 1024 * S), hx(BT))
    # pantalla: 760 x 590
    w, h = 760 * S, 590 * S; P = vertical(w, h, [(0, '#16224A'), (1, '#0A1230')]); d = ImageDraw.Draw(P)
    for i in range(0, 39): d.line([(i * 20 * S, 0), (i * 20 * S, h)], fill=hx('#1C2C5A'), width=2 * S)
    for j in range(0, 31): d.line([(0, j * 20 * S), (w, j * 20 * S)], fill=hx('#1C2C5A'), width=2 * S)
    def cara(d, c, c2, c3, e=0):
        for q in (-1, 1):
            x, y = w / 2 + q * 158 * S, 220 * S; ov(d, x, y, (78 + e) * S, (104 + e) * S, c)
            if not e: ov(d, x + 24 * S, y - 42 * S, 26 * S, 32 * S, '#FFFFFF'); ov(d, x - 26 * S, y + 44 * S, 14 * S, 17 * S, '#D8FDFF')
            d.rounded_rectangle([x + q * 64 * S - (46 + e) * S, 366 * S - e * S, x + q * 64 * S + (46 + e) * S, 396 * S + e * S], (15 + e) * S, fill=hx(c2))
        x, y = w / 2, 372 * S; b = [(x - (96 + e) * S, y - e * S), (x + (96 + e) * S, y - e * S)] + [(x + (96 + e) * S * math.cos(a), y + (100 + e) * S * math.sin(a)) for a in (math.pi * i / 40 for i in range(1, 40))]; d.polygon(b, fill=hx(c)); linea(d, [(x - (90 - 180 * t / 20) * S, y) for t in range(21)], (22 + 2 * e) * S, c)
        if not e: ov(d, x, y + 74 * S, 46 * S, 24 * S, c3)
    G = Image.new('RGB', (w, h), (0, 0, 0)); cara(ImageDraw.Draw(G), '#1E9CC0', '#B02858', '#000000', 10); P = ImageChops.add(P, G.filter(ImageFilter.GaussianBlur(26 * S))); d = ImageDraw.Draw(P); cara(d, LC, '#FF6A9A', '#FF8AB0')
    for j in range(4): d.rounded_rectangle([(48 + j * 20) * S, (62 - j * 9) * S, (61 + j * 20) * S, 72 * S], 4 * S, fill=hx('#7AF09A'))     # senal y pila
    d.rounded_rectangle([630 * S, 40 * S, 700 * S, 72 * S], 8 * S, outline=hx('#FFD04A'), width=5 * S); d.rectangle([702 * S, 49 * S, 709 * S, 63 * S], fill=hx('#FFD04A')); [d.rectangle([(639 + j * 18) * S, 48 * S, (652 + j * 18) * S, 64 * S], fill=hx('#FFD04A')) for j in range(3)]
    im.paste(P, (0, 0))
    # costado del torso: 1278 x 400 en (770, 0)
    w, h = 1278 * S, 400 * S; P = vertical(w, h, [(0, '#FFFDF6'), (1, '#E9E4D6')]); d = ImageDraw.Draw(P); d.rectangle([0, h * .80, w, h], fill=hx(NT)); d.rectangle([0, h * .775, w, h * .80], fill=hx(CT))
    for x in (.262, .498, .735): d.line([(w * x, 0), (w * x, h * .775)], fill=hx('#C9C4B6'), width=5 * S)
    for x in (.262, .498, .735):
        for y in (.06, .70): [ov(d, w * x + q * 18 * S, h * y, 7 * S, 7 * S, '#AEA999') for q in (-1, 1)]
    for i in range(9): x = (24 + i * 34) * S; d.polygon([(x, h * .84), (x + 17 * S, h * .84), (x + 2 * S, h * .96), (x - 15 * S, h * .96)], fill=hx(CT))
    for i, c in enumerate(('#7AF09A', '#7AF09A', '#FFD04A', '#FF6A5A')): d.rounded_rectangle([w * .80 + i * 46 * S, h * .865, w * .80 + (i * 46 + 34) * S, h * .935], 8 * S, fill=hx(c))
    [engranaje(d, w * x, h * .90, 28 * S, BT, 8, NT, .2) for x in (.46, .52, .58)]; im.paste(P, (770 * S, 0))
    # pila de atras: 480 x 180 en (770, 410)
    d = ImageDraw.Draw(im); d.rounded_rectangle([770 * S, 410 * S, 1250 * S, 590 * S], 30 * S, fill=hx('#101A3C')); d.rounded_rectangle([800 * S, 440 * S, 1190 * S, 560 * S], 22 * S, outline=hx(LC), width=10 * S); d.rounded_rectangle([1194 * S, 476 * S, 1216 * S, 524 * S], 8 * S, fill=hx(LC)); [d.rounded_rectangle([(822 + j * 72) * S, 460 * S, (822 + j * 72 + 56) * S, 540 * S], 12 * S, fill=hx(c)) for j, c in enumerate(('#7AF09A', '#7AF09A', '#7AF09A', '#FFD04A', '#24345E'))]
    # ventanas hexagonales con pasajeros: 6 de 320
    for i, (t, a, b) in enumerate(((0, '#FFE9A8', '#FFB05A'), (4, '#C8F4FF', '#6AC8F0'), (2, '#FFD0DE', '#FF8AA8'), (1, '#D8FFD8', '#7ADC9A'), (5, '#FFE9A8', '#FFB05A'), (3, '#E0D0FF', '#A88AF0'))):
        n = 320 * S; P = vertical(n, n, [(0, a), (1, b)]); e = ImageDraw.Draw(P); pasajero(e, n / 2, n * .50, 1.14 * S, t); L = Image.new('L', (n, n)); q = ImageDraw.Draw(L); q.polygon([(n * .62, 0), (n * .80, 0), (n * .34, n), (n * .16, n)], fill=46); q.polygon([(n * .86, 0), (n * .92, 0), (n * .46, n), (n * .40, n)], fill=46); P = Image.composite(Image.new('RGB', (n, n), (255, 255, 255)), P, L); im.paste(P, (n * i, 610 * S))
    guarda(im, 'Tuerca_C.png', 2048, 1024)

PINTA = dict(Manigua=manigua, Trasnocho=trasnocho, Greca=greca, Rugido=rugido, Batiscafo=batiscafo, Paletero=paletero, Tuerca=tuerca)
if __name__ == '__main__': [PINTA[n]() for n in (sys.argv[1:] or PINTA)]
