# -*- coding: utf-8 -*-
"""Tercera entrega de la flota: siete modelos, uno por archivo (r13_b3_<nombre>.py), con los ayudantes de r13_flota3.py.
Pinturas:  python3 r13_pintura_flota3.py [Nombre ...]      (antes que los modelos)
Modelos:   Blender -b -P r13_buses3.py -- Manigua Trasnocho Greca Rugido Batiscafo Paletero Tuerca [tablero] [alta] [fino]
Iconos:    Blender -b -P r13_iconos3.py -- <Nombre ...>    (salen del _Fino)
Laminas:   Blender -b -P r13_laminas3.py -- <Nombre>       (salen del _Fino)
Materiales: r13_mat_flota3.py (los suma r13_materiales.py)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota3 import *
import r13_b3_manigua, r13_b3_trasnocho, r13_b3_greca, r13_b3_rugido, r13_b3_batiscafo, r13_b3_paletero, r13_b3_tuerca
if __name__ == '__main__': principal()
