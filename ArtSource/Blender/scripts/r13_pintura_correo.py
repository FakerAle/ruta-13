# -*- coding: utf-8 -*-
"""Papeles de la postal de la saca: sobres, cartas, fotos, el dibujo del bus, la planilla de veinte entregas y la lona con CORREO.
python3 r13_pintura_correo.py  ->  ArtSource/Blender/papeles/{Papeles,Planilla,Lona}.png (solo para laminas, el juego no los usa)"""
import os, sys, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
AQ = os.path.dirname(os.path.abspath(__file__)); SAL = AQ + '/../papeles'; ART = AQ + '/../../../Assets/Ruta13/Art'; FU = AQ + '/../../../Assets/Ruta13/Fonts/Nunito-900.ttf'
W, H, S = 512, 384, 2; hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def papel(c, sem, w=W, h=H, mancha=.10):
    """hoja con fibra, filo tostado y alguna mancha de viaje"""
    w, h = w * S, h * S; rnd = random.Random(sem); g = Image.effect_noise((w // 4, h // 4), 38).resize((w, h), Image.BICUBIC); g2 = Image.effect_noise((w // 40, h // 40), 60).resize((w, h), Image.BICUBIC); b = Image.new('RGB', (w, h), hx(c)); o = Image.new('RGB', (w, h), tuple(int(v * .80) for v in hx(c))); b = Image.composite(o, b, ImageChops.add(g, g2, 2).point(lambda v: max(0, min(110, int((v - 120) * 1.5)))))
    m = Image.new('L', (w, h), 255); ImageDraw.Draw(m).rectangle([16, 16, w - 16, h - 16], fill=0); m = m.filter(ImageFilter.GaussianBlur(22)); b = Image.composite(Image.new('RGB', (w, h), tuple(int(v * q) for v, q in zip(hx(c), (.74, .62, .46)))), b, m.point(lambda v: int(v * .55)))
    if rnd.random() < mancha * 5:
        m = Image.new('L', (w, h), 0); x, y, r = rnd.uniform(.2, .8) * w, rnd.uniform(.2, .8) * h, rnd.uniform(.12, .2) * h; ImageDraw.Draw(m).ellipse([x - r, y - r, x + r, y + r], outline=80, width=9); b = Image.composite(Image.new('RGB', (w, h), hx('#8A5A2A')), b, m.filter(ImageFilter.GaussianBlur(2.5)))
    return b
def letra(d, x, y, largo, alto, c, rnd, g=3.2):
    """renglon escrito a mano: palabras de bucles, sin que se lea nada"""
    x1 = x + largo
    while x < x1 - alto:
        n = rnd.randint(3, 8); P = []; f = rnd.uniform(0, 6)
        for i in range(n * 9):
            t = i / 9; k = .42 + .58 * (rnd.random() < .12); up = math.sin(t * 2 * math.pi + f); P.append((x + t * alto * .62 + .17 * alto * math.cos(t * 2 * math.pi), y - up * alto * .30 * (1.6 if int(t + f) % 4 == 0 and up > 0 else .8) + rnd.uniform(-.5, .5)))
        d.line([p for p in P if p[0] < x1], fill=c, width=int(g), joint='curve'); x = P[-1][0] + alto * rnd.uniform(.55, .95)
def estampilla(b, x, y, w, h, cual):
    d = ImageDraw.Draw(b); F = {'monte': ('#2E5FA8', '#F6C65A', '#1E7A52'), 'palma': ('#F08A5A', '#FFE7B0', '#1C5A4A'), 'bus': ('#1FA39A', '#FFF2CC', '#F2B01E'), 'flor': ('#B8305A', '#FFE0C0', '#FFC93C'), 'mar': ('#FF9E7A', '#FFE9B8', '#1E7FA8')}[cual]
    for i in range(int(w / 9) + 1): [d.ellipse([x - 4 + i * 9 - 3, yy - 4, x - 4 + i * 9 + 3, yy + 4], fill=hx('#FFF9EC')) for yy in (y - 6, y + h + 6)]
    for i in range(int(h / 9) + 1): [d.ellipse([xx - 4, y - 4 + i * 9 - 3, xx + 4, y - 4 + i * 9 + 3], fill=hx('#FFF9EC')) for xx in (x - 6, x + w + 6)]
    d.rectangle([x - 6, y - 6, x + w + 6, y + h + 6], fill=hx('#FFF9EC')); d.rectangle([x + 4, y + 4, x + w - 4, y + h - 4], fill=hx(F[0])); cx, cy = x + w / 2, y + h / 2
    if cual in ('monte', 'mar', 'palma'): d.ellipse([cx - w * .18, y + h * .16, cx + w * .18, y + h * .16 + w * .36], fill=hx(F[1])); d.polygon([(x + 4, y + h - 4), (x + 4, y + h * .70), (x + w * .32, y + h * (.44 if cual == 'monte' else .68)), (x + w * .58, y + h * .68), (x + w * .78, y + h * (.52 if cual == 'monte' else .68)), (x + w - 4, y + h * .72), (x + w - 4, y + h - 4)], fill=hx(F[2]))
    if cual == 'palma':
        d.line([(cx + 8, y + h * .8), (cx - 2, y + h * .34)], fill=hx('#123A30'), width=7); [d.line([(cx - 2, y + h * .34), (cx - 2 + math.cos(a) * w * .34, y + h * .34 + math.sin(a) * w * .24)], fill=hx('#123A30'), width=6) for a in (0, .7, 2.4, 3.14, 3.8, 4.7, 5.5)]
    if cual == 'bus': d.rounded_rectangle([x + w * .14, y + h * .34, x + w * .86, y + h * .70], 12, fill=hx(F[2])); [d.rectangle([x + w * (.22 + .16 * i), y + h * .41, x + w * (.33 + .16 * i), y + h * .53], fill=hx(F[1])) for i in range(4)]; [d.ellipse([q - 11, y + h * .64, q + 11, y + h * .64 + 22], fill=hx('#2A2030')) for q in (x + w * .30, x + w * .70)]
    if cual == 'flor': [d.ellipse([cx + math.cos(a) * w * .18 - 16, cy + math.sin(a) * w * .18 - 16, cx + math.cos(a) * w * .18 + 16, cy + math.sin(a) * w * .18 + 16], fill=hx(F[1])) for a in (i * 1.2566 for i in range(5))]; d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=hx(F[2]))
def matasellos(b, x, y, r, c='#2A2A4A', ondas=True, g=0):
    t = Image.new('L', b.size, 0); d = ImageDraw.Draw(t); [d.ellipse([x - q, y - q, x + q, y + q], outline=205, width=5) for q in (r, r * .68)]; f = ImageFont.truetype(FU, int(r * .62)); d.text((x, y - 2), '13', font=f, fill=225, anchor='mm')
    for i in range(18): a = i * math.pi / 9; d.line([(x + math.cos(a) * r * .77, y + math.sin(a) * r * .77), (x + math.cos(a) * r * .91, y + math.sin(a) * r * .91)], fill=200, width=5)
    if ondas: [d.line([(x - r * 1.1 - i * 4, y + k * r * .30 + math.sin(i * .16) * 7) for i in range(44)], fill=190, width=5) for k in (-2, -1, 0, 1, 2)]
    n = Image.effect_noise((b.width // 3, b.height // 3), 90).resize(b.size).point(lambda v: 255 if v > 92 else 90); b.paste(Image.new('RGB', b.size, hx(c)), (0, 0), ImageChops.multiply(t.rotate(g, center=(x, y)), n))
def sobre(c, sem, est, aereo=False, tinta='#1E2A5A'):
    b = papel(c, sem); d = ImageDraw.Draw(b); rnd = random.Random(sem); w, h = b.size
    if aereo:
        for i in range(-2, 60):
            k = hx(('#C8283A', '#FFF6E8', '#2A4FA0', '#FFF6E8')[i % 4]); x = i * 36
            for y0, y1 in ((0, 26), (h - 26, h)): d.polygon([(x, y1), (x + 18, y0), (x + 54, y0), (x + 36, y1)], fill=k)
            for x0, x1 in ((0, 26), (w - 26, w)): d.polygon([(x0, x + 36), (x1, x + 18), (x1, x + 54), (x0, x + 72)], fill=k)
    for i in range(4): letra(d, w * (.30 + .03 * i), h * (.50 + .115 * i), w * (.48 - .07 * i + .05 * rnd.random()), 44, hx(tinta), rnd, 5)
    [letra(d, w * .08, h * (.14 + .075 * i), w * (.26 - .05 * i), 25, hx(tinta), rnd, 3.4) for i in range(2)]; estampilla(b, int(w * .80), int(h * .09), 130, 160, est); matasellos(b, w * .755, h * .25, 74, g=rnd.uniform(-16, 16)); return b
def solapa(c, sem, lacre='#B3202A'):
    b = papel(c, sem); d = ImageDraw.Draw(b); w, h = b.size; k = tuple(int(v * .66) for v in hx(c)); k2 = tuple(min(255, int(v * 1.05)) for v in hx(c)); d.line([(0, h), (w * .42, h * .50)], fill=k, width=5); d.line([(w, h), (w * .58, h * .50)], fill=k, width=5); d.polygon([(0, 0), (w, 0), (w * .54, h * .60), (w * .5, h * .625), (w * .46, h * .60)], fill=k2); d.line([(0, 4), (w * .46, h * .60), (w * .5, h * .625), (w * .54, h * .60), (w, 4)], fill=k, width=6, joint='curve'); x, y = w * .5, h * .56
    for q, cc in ((62, '#6E0E18'), (56, lacre), (40, '#8E1620'), (35, '#C83A40')): d.ellipse([x - q - 3, y - q + 2, x + q, y + q], fill=hx(cc))
    d.text((x, y), '13', font=ImageFont.truetype(FU, 44), fill=hx('#7A1018'), anchor='mm'); return b
def carta(c, sem, tinta='#22305E', rayas='#9DB4D8', margen=True):
    """vertical dentro de la celda: se gira al guardar"""
    b = papel(c, sem, H, W); d = ImageDraw.Draw(b); rnd = random.Random(sem); w, h = b.size
    if rayas: [d.line([(20, y), (w - 20, y)], fill=hx(rayas), width=3) for y in range(120, h - 30, 56)]; margen and d.line([(88, 16), (88, h - 16)], fill=hx('#E08A8A'), width=3)
    letra(d, w * .56, 78, w * .34, 28, hx(tinta), rnd, 3.6); letra(d, 110, 150, w * .42, 36, hx(tinta), rnd, 4.4)
    for i, y in enumerate(range(224, h - 190, 56)): letra(d, 110 + (50 if i == 0 else 0), y, w - 170 - rnd.uniform(0, 120) - (260 if i % 5 == 4 else 0), 34, hx(tinta), rnd, 4.2)
    P = [(w * .52 + i * 5.2, h - 106 + 26 * math.sin(i * .42) * (1 - i / 70) - 8 * math.sin(i * .13)) for i in range(54)]; d.line(P, fill=hx(tinta), width=6, joint='curve'); d.line([(w * .50, h - 62), (w * .92, h - 74)], fill=hx(tinta), width=5); return b.rotate(90, expand=True)
def foto(archivo, caja=None, sepia=0):
    w, h = W * S, H * S; b = papel('#FFF8EA', 7); f = Image.open(archivo).convert('RGB'); r = (w - 84) / (h - 84); fw, fh = f.size; cw = min(fw, fh * r); ch = cw / r; f = f.crop((int((fw - cw) / 2), int((fh - ch) / 2), int((fw + cw) / 2), int((fh + ch) / 2))).resize((w - 84, h - 84), Image.LANCZOS)
    if sepia: g = f.convert('L').point(lambda v: min(255, int(v * 1.35 + 14))); f = Image.merge('RGB', [g.point(lambda v, k=k, q=q: int(255 * (v / 255) ** q * k)) for k, q in ((1.0, .80), (.86, .95), (.66, 1.15))])
    b.paste(f, (42, 42)); return b
def dibujo():
    """el bus amarillo, con crayola"""
    b = papel('#FBF6E6', 12); d = ImageDraw.Draw(b); rnd = random.Random(4); w, h = b.size
    def cr(P, c, g=15, n=3):
        for k in range(n): d.line([(x + rnd.uniform(-5, 5), y + rnd.uniform(-5, 5)) for x, y in P], fill=hx(c), width=g, joint='curve')
    def raya(x0, y0, x1, y1, c, paso=17, g=14): [cr([(x, y0 + rnd.uniform(0, 12)), (x + 34, y1 - rnd.uniform(0, 12))], c, g, 1) for x in range(int(x0), int(x1) - 30, paso)]
    raya(0, h * .82, w + 40, h * .97, '#4FA84A'); raya(w * .24, h * .34, w * .80, h * .70, '#FFC21A'); raya(w * .24, h * .56, w * .80, h * .63, '#1FA39A', 13); cr([(w * .22, h * .32), (w * .80, h * .32), (w * .84, h * .52), (w * .84, h * .72), (w * .22, h * .72), (w * .22, h * .32)], '#7A4A14', 11)
    for i in range(4): x = w * (.27 + .115 * i); d.rectangle([x, h * .38, x + w * .085, h * .52], fill=hx('#CFEBFF')); cr([(x, h * .38), (x + w * .085, h * .38), (x + w * .085, h * .52), (x, h * .52), (x, h * .38)], '#7A4A14', 8, 2); cx = x + w * .042; d.ellipse([cx - 21, h * .425, cx + 21, h * .425 + 42], fill=hx('#E8A878')); d.arc([cx - 11, h * .435, cx + 11, h * .435 + 24], 20, 160, fill=hx('#7A2A1A'), width=5)
    for x in (.36, .70): d.ellipse([w * x - 52, h * .66, w * x + 52, h * .66 + 104], fill=hx('#3A3440')); d.ellipse([w * x - 20, h * .66 + 32, w * x + 20, h * .66 + 72], fill=hx('#D8D4CC'))
    d.ellipse([w * .06, h * .06, w * .06 + 150, h * .06 + 150], fill=hx('#FFB01E')); [cr([(w * .06 + 75 + 92 * math.cos(a), h * .06 + 75 + 92 * math.sin(a)), (w * .06 + 75 + 132 * math.cos(a), h * .06 + 75 + 132 * math.sin(a))], '#FF8A1E', 12, 1) for a in (i * .7854 for i in range(8))]; cr([(w * .88, h * .10), (w * .865, h * .07), (w * .84, h * .09), (w * .86, h * .15), (w * .885, h * .19), (w * .91, h * .15), (w * .93, h * .09), (w * .905, h * .07), (w * .88, h * .10)], '#E0304A', 13); d.text((w * .155, h * .52), '13', font=ImageFont.truetype(FU, 110), fill=hx('#D8303A'), anchor='mm'); return b
def telegrama():
    b = papel('#F3E3B4', 21); d = ImageDraw.Draw(b); w, h = b.size; rnd = random.Random(9); d.rectangle([30, 30, w - 30, 128], fill=hx('#B3342A')); [d.rectangle([60 + i * 58, 62, 60 + i * 58 + 40, 96], fill=hx('#F3E3B4')) for i in range(9)]
    for i in range(5): y = 186 + i * 84; x1 = w - rnd.uniform(90, 340); d.rectangle([56, y, x1, y + 54], fill=hx('#FFFAEA')); x = 74; 
    for i in range(5):
        y = 186 + i * 84; x = 76
        while x < w * .62: q = rnd.randint(2, 7); [d.rectangle([x + k * 19, y + 16, x + k * 19 + 13, y + 38], outline=hx('#33302C'), width=4) for k in range(q)]; x += q * 19 + 24
    matasellos(b, w * .82, h * .72, 84, '#5A2A7A', False, 12); return b
def planilla():
    """veinte renglones con su chulo rojo y la firma de la terminal"""
    b = papel('#F6EED6', 31, 520, 720); d = ImageDraw.Draw(b); w, h = b.size; rnd = random.Random(8); d.rectangle([60, 56, w - 60, 130], fill=hx('#1C4F8A')); d.text((w / 2, 92), 'RUTA 13', font=ImageFont.truetype(FU, 60), fill=hx('#FFF2CC'), anchor='mm'); y0, p = 172, 53; [d.line([(60, y0 + p * i), (w - 60, y0 + p * i)], fill=hx('#86A4C8'), width=3) for i in range(21)]; [d.line([(x, y0), (x, y0 + p * 20)], fill=hx('#86A4C8'), width=3) for x in (60, 132, w - 190, w - 60)]; f = ImageFont.truetype(FU, 34)
    for i in range(20):
        y = y0 + p * i; d.text((96, y + p / 2), str(i + 1), font=f, fill=hx('#4A5A7A'), anchor='mm'); letra(d, 152, y + 32, rnd.uniform(.40, .56) * w, 26, hx('#22305E'), rnd, 3.6); x = w - 130 + rnd.uniform(-8, 8); d.line([(x - 20, y + 24), (x - 3, y + 44), (x + 34, y + 2)], fill=hx('#D22A34'), width=9, joint='curve')
    P = [(w * .46 + i * 7, h - 100 + 32 * math.sin(i * .40) * (1 - i / 80)) for i in range(58)]; d.line(P, fill=hx('#22305E'), width=7, joint='curve'); d.line([(w * .44, h - 52), (w * .92, h - 62)], fill=hx('#22305E'), width=5); matasellos(b, w * .24, h - 108, 78, '#B3202A', False, -14); return b
def lona():
    """tela de la saca: lona cruda tejida, dos franjas azules y CORREO estarcido"""
    w, h = 1536, 2048; b = Image.new('RGB', (w, h), hx('#D9C7A0')); t = Image.new('L', (8, 8), 128); q = t.load()
    for y in range(8):
        for x in range(8): q[x, y] = (165 if (x // 2 + y // 2) % 2 else 96) + (8 if x % 2 else -8)
    tela = Image.new('L', (w, h)); [tela.paste(t, (x, y)) for y in range(0, h, 8) for x in range(0, w, 8)]; n = ImageChops.add(Image.effect_noise((w // 2, h), 46).resize((w, h)), Image.effect_noise((w, h // 2), 46).resize((w, h)), 2); gr = Image.effect_noise((w // 60, h // 60), 80).resize((w, h), Image.BICUBIC)
    tinta = Image.new('L', (w, h), 0); d = ImageDraw.Draw(tinta); [d.rectangle([0, y, w, y + a], fill=255) for y, a in ((1500, 74), (1612, 26), (560, 26))]; f = ImageFont.truetype(FU, 280); d.text((w / 2, 900), 'CORREO', font=f, fill=255, anchor='mm', stroke_width=5); d.text((w / 2, 1230), '13', font=ImageFont.truetype(FU, 400), fill=255, anchor='mm', stroke_width=7); [d.rectangle([x, 700, x + 15, 1100], fill=0) for x in (w * .185, w * .335, w * .487, w * .637, w * .785)]; d.rectangle([w * .5 - 190, 1222, w * .5 + 190, 1238], fill=0)
    gast = ImageChops.multiply(ImageChops.add(n, gr, 2).point(lambda v: max(120, min(255, int((v - 88) * 4 + 170)))), tinta.filter(ImageFilter.GaussianBlur(1.6))); b = Image.composite(Image.new('RGB', (w, h), hx('#23407C')), b, gast.point(lambda v: int(v * .90)))
    b = Image.composite(Image.new('RGB', (w, h), hx('#7A5A30')), b, gr.point(lambda v: max(0, min(64, int((v - 120) * .9))))); b = ImageChops.multiply(b, Image.merge('RGB', [tela.point(lambda v: 190 + int(v * .38))] * 3)); return ImageChops.multiply(b, Image.merge('RGB', [n.point(lambda v: min(255, 178 + int(v * .58)))] * 3))
if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True); P = lambda k: f'{ART}/Laminas/Postal_{k}.png'
    C = [sobre('#F4E6C4', 1, 'monte'), sobre('#FBF3E0', 2, 'bus', True), sobre('#D9B27C', 3, 'flor', tinta='#3A2416'), sobre('#BFD3E6', 4, 'palma'), carta('#FBF4DE', 5), carta('#F3DFC0', 6, '#4A2A1A', None), carta('#F7E3E6', 8, '#5A2A5A', '#E0B4C0', False), solapa('#EBD3A4', 9), foto(P('X10')), foto(P('X08')), foto(P('X02'), sepia=1), foto(P('X03'), sepia=1), dibujo(), telegrama(), sobre('#F7EBD0', 14, 'mar', tinta='#7A2A2A'), solapa('#C9DCE4', 15, '#23407C')]
    A = Image.new('RGB', (W * 4, H * 4))
    for i, c in enumerate(C): A.paste(c.resize((W, H), Image.LANCZOS), (i % 4 * W, i // 4 * H))
    A.save(SAL + '/Papeles.png'); planilla().resize((520, 720), Image.LANCZOS).save(SAL + '/Planilla.png'); lona().resize((768, 1024), Image.LANCZOS).save(SAL + '/Lona.png'); print('R13 papeles', A.size)
