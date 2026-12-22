# -*- coding: utf-8 -*-
"""Los tres Elementos (1.1.0): Candela (fuego), Aguacero (agua) y Centella (rayo), uno por archivo (r13_b4_<nombre>.py).
Pinturas:  python3 r13_pintura_flota4.py [Nombre ...]      (antes que los modelos)
Modelos:   Blender -b -P r13_buses4.py -- Candela Aguacero Centella [tablero] [alta] [fino]
Muestras:  Blender -b -P r13_buses4.py -- Candela hoja     (ArtSource/Renders/muestra_bus_<Nombre>.png)
Fotos:     R13_SAL=/carpeta Blender -b -P r13_buses4.py -- Candela fotos:abt:1
Iconos:    Blender -b -P r13_iconos4.py -- <Nombre ...>    (salen del _Fino)
Laminas:   Blender -b -P r13_laminas4.py -- <Nombre>       (salen del _Fino)
Materiales: r13_mat_flota4.py (los suma r13_materiales.py)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r13_flota3 import *
from importlib import import_module
for _n in ('candela', 'aguacero', 'centella'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'r13_b4_{_n}.py')): import_module(f'r13_b4_{_n}')
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]
    if any(a in ('tablero', 'alta', 'fino') for a in A) or all(a in BUSES for a in A): principal()
    for n in [a for a in A if a in BUSES]:
        for a in A:
            if a == 'hoja': hoja(n)
            if a.startswith('fotos:'): q = a.split(':'); fotos(n, q[1], int(q[2]) if len(q) > 2 else 1, int(q[3]) if len(q) > 3 else 760)
