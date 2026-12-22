#!/usr/bin/env python3
"""Arma las capturas de las tiendas: fondo de noche, título dorado y la captura del juego con marco.
Uso: python3 capturas_tienda.py <carpeta de crudos> <carpeta de salida>
Crudos: s_<nombre>.png a 1320x2868 (vista Game del editor). Salida: AppStore/<idioma>/ (1320x2868) y GooglePlay/<idioma>/ (1080x1920)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FUENTE = os.path.join(os.path.dirname(__file__), '../../Assets/Ruta13/Fonts/Nunito-900.ttf')
ORDEN = [
    ('inicio', 'Esta noche es el último viaje', 'Tonight is the last ride', 'Esta noite é a última viagem'),
    ('N140', 'Gira el camino y llévalos a casa', 'Turn the road and bring them home', 'Gire a estrada e leve todos para casa'),
    ('garaje', '16 vehículos para tu viaje', '16 vehicles for your trip', '16 veículos para a sua viagem'),
    ('radio', 'La radio cuenta lo que pasa en el bus', 'The radio tells what happens on the bus', 'O rádio conta o que acontece no ônibus'),
    ('curva', 'La curva 32: el modo de miedo', 'Bend 32: the spooky mode', 'A curva 32: o modo de terror'),
    ('T020', 'Encuentra las hojas y los trece nombres', 'Find the pages and the thirteen names', 'Encontre as folhas e os treze nomes'),
    ('futuro', 'Ruta 3013: mil años después', 'Ruta 3013: a thousand years later', 'Ruta 3013: mil anos depois'),
    ('F030', 'Hoyos negros de lado a lado', 'Black holes across the board', 'Buracos negros de um lado ao outro'),
]
IDIOMAS = ['es', 'en', 'pt']
ORO, TINTA = (255, 211, 106), (20, 24, 52)

def fondo(w, h):
    im = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=(int(14 + 14 * t), int(22 + 22 * t), int(56 + 40 * t)))
    brillo = Image.new('L', (w, h), 0)
    ImageDraw.Draw(brillo).ellipse([w * 0.1, -h * 0.08, w * 0.9, h * 0.22], fill=90)
    brillo = brillo.filter(ImageFilter.GaussianBlur(w * 0.12))
    calido = Image.new('RGB', (w, h), (255, 170, 70))
    return Image.composite(calido, im, brillo)

def partir(texto, fuente, ancho, d):
    palabras, lineas, linea = texto.split(), [], ''
    for p in palabras:
        prueba = (linea + ' ' + p).strip()
        if d.textlength(prueba, font=fuente) <= ancho: linea = prueba
        else: lineas.append(linea); linea = p
    return lineas + [linea]

def armar(cruda, texto, w, h, alto_titulo, ancho_captura):
    im = fondo(w, h)
    d = ImageDraw.Draw(im)
    tam = int(w * 0.082)
    while True:
        f = ImageFont.truetype(FUENTE, tam)
        lineas = partir(texto, f, w * 0.88, d)
        if len(lineas) <= 2 or tam < w * 0.05: break
        tam -= 4
    alto_linea = int(tam * 1.12)
    y0 = (alto_titulo - alto_linea * len(lineas)) // 2 + int(h * 0.01)
    for i, l in enumerate(lineas):
        x = (w - d.textlength(l, font=f)) / 2
        d.text((x, y0 + i * alto_linea), l, font=f, fill=ORO, stroke_width=max(3, tam // 14), stroke_fill=TINTA)
    c = Image.open(cruda).convert('RGB')
    alto = int(c.height * ancho_captura / c.width)
    c = c.resize((ancho_captura, alto), Image.LANCZOS)
    radio, borde = int(ancho_captura * 0.06), max(6, ancho_captura // 140)
    mascara = Image.new('L', c.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, c.width - 1, c.height - 1], radio, fill=255)
    x, y = (w - c.width) // 2, alto_titulo
    sombra = Image.new('L', (w, h), 0)
    ImageDraw.Draw(sombra).rounded_rectangle([x - borde * 3, y - borde * 3, x + c.width + borde * 3, y + c.height + borde * 3], radio + borde * 3, fill=120)
    im = Image.composite(Image.new('RGB', (w, h), (255, 190, 90)), im, sombra.filter(ImageFilter.GaussianBlur(borde * 4)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x - borde, y - borde, x + c.width + borde, y + c.height + borde], radio + borde, fill=ORO)
    im.paste(c, (x, y), mascara)
    return im

def main(crudos, salida):
    for idx, (nombre, *textos) in enumerate(ORDEN, 1):
        cruda = os.path.join(crudos, 's_' + nombre + '.png')
        for idioma, texto in zip(IDIOMAS, textos):
            for tienda, (w, h, alto_titulo, ancho) in {'AppStore': (1320, 2868, 430, 1120), 'GooglePlay': (1080, 1920, 300, 742)}.items():
                carpeta = os.path.join(salida, tienda, idioma)
                os.makedirs(carpeta, exist_ok=True)
                im = armar(cruda, texto, w, h, alto_titulo, ancho)
                im.save(os.path.join(carpeta, '%02d_%s.png' % (idx, nombre)))
    print('listo:', salida)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
