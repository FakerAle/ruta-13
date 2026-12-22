# -*- coding: utf-8 -*-
"""Laminas Inicio_Bus_* de la tercera entrega: misma camara, sitio, luces y revelado que r13_laminas.py.
Uso: Blender -b -P r13_laminas3.py -- [prueba] Manigua Trasnocho ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r13_laminas as L
from r13_base import *
FOCOS = {}                                                   # nombre: [(derecho), (izquierdo)] si los faros no van en (+-.1185, .505, .177)
COLOR = {'Trasnocho': '#E4FFA8', 'Tuerca': '#B8F0FF'}
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]; L.PRUEBA = 'prueba' in arg
    if L.PRUEBA: L.ESC = 1 / 3; L.MU = 48
    L.FOCOS.update(FOCOS); haz = L.faros_bus
    for n in arg:
        if n == 'prueba': continue
        L.faros_bus = lambda M, e=9, alcance=1, focos=None, color='#FFDB95', n=n: haz(M, e, alcance, focos, COLOR.get(n, color))
        L.inicio(f'R13_Bus_{n}_Fino', True); L.compon_inicio(n)
    print('R13 puntos', {k: v for k, v in L.PTS.items() if 'faro del bus' in k}, flush=True)
