#!/usr/bin/env python3
"""Gráfico destacado 1024x500 e icono 512 de Google Play. Uso: python3 grafico_google.py <salida>"""
import os, sys
from PIL import Image, ImageFilter, ImageDraw
A = os.path.join(os.path.dirname(__file__), '../../Assets/Ruta13/Art')
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
capas = ['Inicio_Cielo', 'Inicio_Montanas', 'Inicio_Terminal', 'Inicio_Bus_Ruta13', 'Inicio_Frente']
base = None
for c in capas:
    im = Image.open(f'{A}/Laminas/{c}.png').convert('RGBA')
    base = im if base is None else Image.alpha_composite(base, im)
W, H = base.size
y0, y1 = 760, 1930                      # casa, palmas y el bus entero con sus ruedas
zona = base.crop((0, y0, W, y1))
nitido = zona.resize((int(W * 500 / (y1 - y0)), 500), Image.LANCZOS)
fondo = zona.resize((1024, int((y1 - y0) * 1024 / W)), Image.LANCZOS)
fondo = fondo.crop((0, (fondo.height - 500) // 2, 1024, (fondo.height - 500) // 2 + 500)).filter(ImageFilter.GaussianBlur(14))
banda = fondo.copy()
borde = Image.new('L', nitido.size, 255); dd = ImageDraw.Draw(borde)
for x in range(90):
    dd.line([(x, 0), (x, 500)], fill=int(255 * x / 90))
banda.paste(nitido, (1024 - nitido.width, 0), borde)
# a la izquierda, un velo de noche para que el escudo se lea
velo = Image.new('L', (1024, 500), 0); d = ImageDraw.Draw(velo)
for x in range(520):
    d.line([(x, 0), (x, 500)], fill=int(150 * (1 - x / 520) ** 1.4))
banda = Image.composite(Image.new('RGBA', (1024, 500), (12, 18, 48, 255)), banda, velo)
esc = Image.open(f'{A}/Iconos/Escudo.png').convert('RGBA')
esc = esc.resize((400, 400), Image.LANCZOS)
halo = Image.new('RGBA', (1024, 500), (0, 0, 0, 0))
h = Image.new('L', (1024, 500), 0); ImageDraw.Draw(h).ellipse([40, 30, 420, 470], fill=120)
halo = Image.composite(Image.new('RGBA', (1024, 500), (255, 190, 90, 255)), halo, h.filter(ImageFilter.GaussianBlur(50)))
banda = Image.alpha_composite(banda, halo)
banda.alpha_composite(esc, (30, 50))
banda.convert('RGB').save(f'{out}/Grafico_GooglePlay_1024x500.png')
Image.open(f'{A}/Marca/Icono_App_1024.png').convert('RGB').resize((512, 512), Image.LANCZOS).save(f'{out}/Icono_GooglePlay_512.png')
print('listo', out)
