# -*- coding: utf-8 -*-
"""Iconos de la tercera entrega de la flota: mismo encuadre, luz y acabado que r13_iconos.py.
Uso: Blender -b -P r13_iconos3.py -- Manigua Trasnocho ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r13_iconos as I
from r13_base import *
HALO = {'Trasnocho': '#C8FF7A', 'Batiscafo': '#FFE0A0', 'Tuerca': '#7AE8FF'}
def _bus(n):
    def f(): s = bpy.context.scene; I.trae('R13_BusFino', R('Z', 180)); ref = [o for o in s.objects if o.type == 'MESH']; I.trae(f'R13_Bus_{n}_Fino', R('Z', 180)); return dict(az=-38, el=13, halo=(HALO.get(n, '#FFC860'), 20, .30), llenado=.92, ref=ref)
    return f
if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--') + 1:]: I.ICONOS['Bus_' + n] = _bus(n); I.hace('Bus_' + n)
