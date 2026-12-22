# -*- coding: utf-8 -*-
"""Laminas Inicio_Bus_* de los tres Elementos (1.1.0): misma camara, sitio, luces y revelado que r13_laminas.py.
Uso: Blender -b -P r13_laminas4.py -- [prueba] Candela Aguacero Centella"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r13_laminas as L
from r13_base import *
FOCOS = {}                                                   # nombre: [(derecho), (izquierdo)] si los faros no van en (+-.1185, .505, .177)
COLOR = {'Candela': '#FFC070', 'Aguacero': '#DDF6FF', 'Centella': '#B8F0FF'}
BRILLO = {'Candela': '#FF7A2A', 'Aguacero': '#4AD0FF', 'Centella': '#A07AFF'}            # lo que alumbra cada uno a su alrededor
def alumbra(n):
    for q, e in (((0, .10, .98), 5), ((.62, .10, .16), 2.2), ((-.62, .10, .16), 2.2), ((0, .98, .10), 1.6)): L.luz('POINT', L.MB @ Vector(q), e, BRILLO[n], .10, nombre='brillo')
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]; L.PRUEBA = 'prueba' in arg
    if L.PRUEBA: L.ESC = 1 / 3; L.MU = 48
    L.FOCOS.update(FOCOS); haz = L.faros_bus
    for n in arg:
        if n == 'prueba': continue
        L.faros_bus = lambda M, e=9, alcance=1, focos=None, color='#FFDB95', n=n: (haz(M, e, alcance, focos, COLOR.get(n, color)), alumbra(n))
        L.inicio(f'R13_Bus_{n}_Fino', True); L.PRUEBA or L.compon_inicio(n)
    print('R13 puntos', {k: v for k, v in L.PTS.items() if 'faro del bus' in k}, flush=True)
