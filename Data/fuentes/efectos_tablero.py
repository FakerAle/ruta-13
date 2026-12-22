"""Efectos de la segunda entrega: la gente que sube, las losas nuevas, la talanquera, el casete y La curva 32. Síntesis
original con los timbres de efectos_ui.py y musica_temas.py; sin muestras externas ni voces. Con el Python de Blender:

  ~/Applications/Blender.app/Contents/Resources/4.5/python/bin/python3.11 Data/fuentes/efectos_tablero.py [carpeta]

Hace las mismas comprobaciones que efectos_ui.py: duración, pico, bordes en silencio y que ninguno se confunda con otro.
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import efectos_ui as e, musica_temas as m
from efectos_ui import S, eje, borde, ruido, madera, campana, metal, poner, lienzo
from musica_temas import cajita, parche

azar = np.random.default_rng(1303)
e.azar = np.random.default_rng(1303)


def chasquido(f, cae, ruidoso=.6):
    t = eje(.07); return (np.sin(2 * np.pi * f * t) * np.exp(-cae * t) + ruidoso * ruido(len(t), f * .6, f * 2.4) * np.exp(-cae * 1.6 * t)) * borde(t, .0005, .02)


def suben(cuantos):
    """Dos peldaños por persona, cada una con su paso, y al final un toque de timbre: ya estamos."""
    def hacer():
        fin = .12 + .17 * cuantos; a = lienzo(fin + .62)
        for p in range(cuantos):
            peso = [1, 1.28, .84][p]
            for k, v in [(0, .85), (.12, 1)]:
                t = eje(.15); x = np.sin(2 * np.pi * (128 * peso * t - 150 * t * t)) * np.exp(-30 * t) + .3 * ruido(len(t), 700 * peso, 2600 * peso) * np.exp(-58 * t)
                poner(a, x * borde(t, .002, .04), .17 * p + k + azar.uniform(0, .014), v * .72)
        poner(a, campana(93, .5), fin, .5); poner(a, campana(98, .34), fin + .005, .16)
        return a
    return hacer


def cadena():
    """El engrane de las losas amarradas: los dientes pasan por el trinquete y la cadena se tensa."""
    a = lienzo(.42)
    for k in range(7): poner(a, chasquido(1450 + 130 * (k % 3) + 40 * k, 120, .5), .028 * k * (1 + .07 * k), .42 + .07 * k)
    for k, n in enumerate([100, 104, 97, 102]): poner(a, metal(n + azar.uniform(-.3, .3), .2), .15 + .026 * k, .34 - .05 * k)
    poner(a, parche(205, 26, .5, .14), .2, .75)
    return a


def desliza():
    """Piedra sobre madera: el roce va a saltitos y se detiene en su marco."""
    t = eje(.25); k = t / t[-1]; a = lienzo(.42)
    poner(a, ruido(len(t), 260, 1500) * (.6 + .4 * np.sin(2 * np.pi * (42 * t - 34 * t * t))) * np.sin(np.pi * np.clip(k * 1.04, 0, 1)) ** .8, 0, .33)
    t = eje(.14); poner(a, (np.sin(2 * np.pi * (246 * t - 210 * t * t)) + .3 * ruido(len(t), 500, 2300) * np.exp(-50 * t)) * np.exp(-30 * t) * borde(t, .002, .04), .235, .95)
    return a


def agrieta():
    """La raja corre: un golpe seco y cuatro chasquidos que se alejan."""
    a = lienzo(.4); poner(a, parche(172, 30, .9, .14), 0, .7)
    for en, f, v in [(0, 2300, 1), (.045, 3300, .55), (.072, 2750, .7), (.13, 3900, .4), (.205, 3050, .28), (.22, 4400, .16)]: poner(a, chasquido(f, 130, 1.2), en, v)
    return a


def rompe():
    """Se parte del todo y caen los pedazos."""
    a = lienzo(.95); poner(a, parche(96, 13, 1.7, .4), 0, 1); t = eje(.22)
    poner(a, ruido(len(t), 700, 5200) * np.exp(-30 * t) * borde(t, .001, .04), 0, .4)
    for i in range(17):
        en = .05 + .62 * (i / 17) ** 1.25 + azar.uniform(0, .02); poner(a, chasquido(azar.uniform(900, 3000), azar.uniform(70, 130), .7), en, azar.uniform(.4, .8) * (1 - en))
    poner(a, parche(140, 24, .7, .16), .31, .42); poner(a, parche(168, 28, .6, .14), .47, .26)
    return a


def hoja():
    """Papel viejo: se despega, se alisa y se dobla. La nota la pone la cajita (nota.wav)."""
    a = lienzo(.46)
    for en, d, f, v in [(0, .13, 3400, 1), (.11, .16, 2300, .8), (.27, .12, 4300, .62)]:
        t = eje(d); roce = np.interp(t, np.linspace(0, d, 26), azar.uniform(.1, 1, 26) ** 2)      # el crujido: granos desiguales
        poner(a, ruido(len(t), f * .6, f * 2.1) * roce * np.sin(np.pi * t / d) ** .8, en, v)
    return a


def nota(): return cajita(86, 1.5)


def talanquera():
    """Suelta el pestillo, el brazo sube chirriando un poco y topa arriba."""
    a = lienzo(1.35); poner(a, metal(79, .3), 0, .55); poner(a, parche(160, 24, .6, .16), .01, .8)
    t = eje(.82); k = t / t[-1]; f = 92 + 46 * np.sin(np.pi * k / 2); p = 2 * np.pi * np.cumsum(f) / S
    poner(a, (sum(np.sin(j * p) / j ** 1.3 for j in range(1, 7)) * .24 + .07 * ruido(len(t), 500, 1900)) * np.sin(np.pi * k) ** .55, .13, 1)
    t = eje(.34); f = 620 + 240 * t / t[-1]; p = 2 * np.pi * np.cumsum(f) / S
    poner(a, (np.sin(p + 1.6 * np.sin(2.01 * p)) * (.6 + .4 * np.sin(2 * np.pi * 31 * t))) * np.sin(np.pi * t / t[-1]) ** 2, .38, .2)
    poner(a, parche(134, 20, .8, .22), .95, .95); poner(a, parche(134, 24, .5, .2), 1.07, .34); poner(a, campana(79, .36), .96, .16)
    return a


def casete():
    """Se hunde la tecla, engancha y arranca el motorcito."""
    a = lienzo(.6); poner(a, chasquido(1250, 80), 0, .5); poner(a, parche(182, 32, .7, .13), .075, 1); poner(a, chasquido(2500, 120), .08, .7)
    t = eje(.46); f = 118 * (1 - np.exp(-11 * t)); p = 2 * np.pi * np.cumsum(f) / S
    poner(a, ((np.sin(p) + .5 * np.sin(2 * p) + .42 * np.sin(4 * p) + .2 * np.sin(6 * p)) * .13 + .06 * ruido(len(t), 2600, 8500)) * borde(t, .06, .2), .13, 1)
    return a


def pierde():
    """Se pierde en la curva: un golpe grave, la cuerda de la cajita se acaba a mitad de las cuatro notas y queda el viento."""
    a = lienzo(2.7); t = eje(1.5)
    f = 98 * np.exp(-.5 * t); p = 2 * np.pi * np.cumsum(f) / S
    poner(a, (np.sin(p) + .5 * np.sin(2 * p) + .34 * np.sin(3.01 * p) + .16 * np.sin(4.02 * p)) * np.exp(-2.1 * t) * borde(t, .006, .3), 0, .85)
    for en, n, v, cede in [(.18, 86, .6, .1), (.62, 82, .56, .5), (1.24, 81, .5, 1.6)]:                    # cada diente cede un poco más: baja de tono
        t = eje(1.3); f = e.hz(n) * 2 ** (-cede * (1 - np.exp(-2.2 * t)) / 12); p = 2 * np.pi * np.cumsum(f) / S
        poner(a, (np.sin(p) * np.exp(-2.6 * t) + .3 * np.sin(2.003 * p) * np.exp(-5 * t) + .18 * np.sin(5.42 * p) * np.exp(-11 * t)) * borde(t, .0015, .2), en, v)
    t = eje(2.2); k = t / t[-1]; poner(a, ruido(len(t), 240, 900) * np.sin(np.pi * k ** .7) ** 2, .45, .075)
    return a


# nombre: (función, pico, duración máxima)
EFECTOS = {'suben_1': (suben(1), .22, 1), 'suben_2': (suben(2), .22, 1.2), 'suben_3': (suben(3), .22, 1.3), 'cadena': (cadena, .2, .45), 'desliza': (desliza, .2, .45),
           'agrieta': (agrieta, .34, .45), 'rompe': (rompe, .3, 1), 'hoja': (hoja, .3, .5), 'nota': (nota, .2, 1.6), 'talanquera': (talanquera, .3, 1.4), 'casete': (casete, .28, .65), 'pierde': (pierde, .3, 2.8)}

if __name__ == '__main__': sys.exit(1 if e.escribir(EFECTOS) else 0)
