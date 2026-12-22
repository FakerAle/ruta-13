"""El tema de Ruta 3013 y el sonido del hoyo negro. La misma partitura y las mismas cuatro notas de siempre, tocadas
mil años después: colchones anchos, un arpegio que no para, un bombo que respira y un canto de vidrio. Síntesis propia
con los timbres de musica_temas.py. Con el Python de Blender:

  ~/Applications/Blender.app/Contents/Resources/4.5/python/bin/python3.11 Data/fuentes/musica_futuro.py [carpeta]
"""
import sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import efectos_ui as e, musica_temas as m
from efectos_ui import S, SALIDA, eje, hz, borde, ruido, campana, poner, lienzo
from musica_temas import ACORDES, MELODIA, B, N, T, bajo, parche, capa, en, sala, sonoridad, suena, tiple

azar = np.random.default_rng(3013)
e.azar = np.random.default_rng(3013); m.azar = np.random.default_rng(3013)


def sierra(n, d, brillo, desafina=.0):
    """Diente de sierra sin pasarse de agudos: «brillo» en Hz."""
    t = eje(d); f = hz(n) * 2 ** (desafina / 1200); x = 0
    for j in range(1, int(min(11000 / f, 26))): x = x + np.sin(2 * np.pi * f * j * t + 1.7 * j) / j / (1 + (j * f / brillo) ** 4)
    return x


def nube(n, d, brillo):
    """Tres sierras que se separan unos centavos: el colchón ancho de los sintetizadores viejos."""
    t = eje(d); return (sierra(n, d, brillo) + .8 * sierra(n, d, brillo, 9) + .8 * sierra(n, d, brillo, -8)) * borde(t, min(.5, d * .3), min(.8, d * .35)) * (.85 + .15 * np.sin(2 * np.pi * .4 * t))


def punto(n, d=.2, brillo=2600):
    t = eje(d); x = np.zeros(len(t))
    for j in range(1, 14, 2):
        if j * hz(n) < 9000: x += np.sin(2 * np.pi * hz(n) * j * t) / j * np.exp(-(9 + 3.2 * j) * t) / (1 + (j * hz(n) / brillo) ** 2)
    return x * borde(t, .003, .04)


def vidrio(n, d):
    """La voz que canta: un vidrio que se frota, con vibrato que llega tarde y un poco de portamento."""
    t = eje(d); f = hz(n) * (1 + .0045 * np.sin(2 * np.pi * 5.3 * t) * np.clip((t - .2) / .35, 0, 1) - .03 * np.exp(-38 * t)); p = 2 * np.pi * np.cumsum(f) / S
    return (np.sin(p) + .22 * np.sin(2 * p) + .1 * np.sin(3 * p) + .05 * np.sin(5 * p)) * borde(t, .028, min(.2, d / 3)) * (.78 + .22 * np.exp(-3 * t))


def futuro():
    base, arpegio, pulso, canto = capa(), capa(), capa(), capa()
    for i, (grave, notas) in enumerate(ACORDES):
        c = 4 * i
        for k in range(8):                                                       # bajo en corcheas, la última salta una octava
            if i in (7, 15) and k > 5: continue
            en(base, (sierra(grave, .3, 420) * .6 + np.sin(2 * np.pi * hz(grave) * eje(.3))) * borde(eje(.3), .006, .07) * np.exp(-4 * eje(.3)), c + k * .5, .1 if k % 2 else .062)
        en(base, bajo(grave, 2.3, 1.), c, .1)
        abre = 900 + 700 * np.sin(np.pi * ((i + .5) % 8) / 8)                    # el filtro se abre y se cierra cada ocho compases
        for n in notas: en(base, nube(n, 2.75, abre), c - .2, .0105)
        sube = [notas[0], notas[2], notas[3], notas[1] + 12, notas[2] + 12, notas[1] + 12, notas[3], notas[2]]
        for k in range(16):
            en(arpegio, punto(sube[k % 8] + 12 * (k >= 8 and i % 4 == 3), .22, 1500 + abre), c + k * .25, .055 * (1.2 if k % 4 == 0 else .85))
        for k in (0, 2): en(pulso, parche(52, 12, 2.4, .32), c + k, .16)           # bombo blando
        for k in (1, 3):                                                          # palma con su sala
            t = eje(.2); en(pulso, ruido(len(t), 900, 4200) * np.exp(-24 * t) * borde(t, .002, .03), c + k, .05)
        for k in range(8):
            t = eje(.05); en(pulso, ruido(len(t), 6500, 12500) * np.exp(-70 * t) * borde(t, .001, .02), c + k * .5, .012 if k % 2 else .006, .003)
        for j, (k, n) in enumerate(MELODIA[i]):
            sigue = MELODIA[i][j + 1][0] if j + 1 < len(MELODIA[i]) else min(4, k + 1.7)
            d = (sigue - k) * B + .1; en(canto, vidrio(n, d), c + k, .1 if j == 0 else .086); en(canto, tiple(n + 12, .7), c + k, .022)   # el tiple de papá sigue ahí, detrás
        if i in (0, 4, 8, 12): en(canto, campana(MELODIA[i][0][1] + 12, 1.5), c + MELODIA[i][0][0], .03)
    respira = np.ones(N)                                                          # todo se agacha un poco en cada bombo
    for g in range(32): t = (T - g * 2 * B) % 40; respira *= 1 - .34 * np.exp(-t * 9) * (t < 1)
    eco = arpegio + sum(np.roll(arpegio, int(round(B * .75 * k * S))) * v for k, v in [(1, .42), (2, .2), (3, .09)])
    largo = canto + sum(np.roll(canto, int(round(B * .75 * k * S))) * v for k, v in [(1, .2), (2, .09)])
    return sala(base * respira, 1.8, .12) + .75 * sala(eco, 1.5, .18) * respira, sala(pulso, .9, .16, 3000), sala(largo, 2.8, .34)


def hoyo():
    """Entra por un hoyo negro y sale por el otro: el aire se lo traga, un instante sin nada, y lo devuelve al revés."""
    a = lienzo(1.15); t = eje(.46); k = t / t[-1]
    f = 620 * np.exp(-3.1 * k) * (1 + .05 * np.sin(2 * np.pi * (9 + 26 * k) * t)); p = 2 * np.pi * np.cumsum(f) / S
    cae = (np.sin(p) + .4 * np.sin(2.01 * p) + .16 * np.sin(3.02 * p)) * np.sin(np.pi * np.clip(k * 1.02, 0, 1)) ** .6
    poner(a, cae, 0, .62); poner(a, ruido(len(t), 300, 2400) * k ** 2 * np.clip((1 - k) / .05, 0, 1), 0, .3)
    t = eje(.3); k = t / t[-1]; f = 150 + 800 * k ** 1.7; p = 2 * np.pi * np.cumsum(f) / S
    poner(a, (np.sin(p) + .35 * np.sin(2 * p)) * k ** .6 * borde(t, .004, .03), .52, .5); poner(a, parche(88, 14, 1.6, .3), .8, .85); poner(a, campana(91, .33), .81, .3)
    return a


if __name__ == '__main__':
    SALIDA.mkdir(parents=True, exist_ok=True); mal = e.escribir({'hoyo': (hoyo, .26, 1.2)})
    for nombre, x, meta in zip(('01_cuerdas', '02_pulso', '03_llamada'), futuro(), (-25.9, -36.5, -27.9)):
        x = x - x.mean(); x = x * 10 ** ((meta - sonoridad(x)) / 20); archivo = SALIDA / (nombre + '_futuro.wav')
        with wave.open(str(archivo), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(S); w.writeframes(np.round(x * 32767).astype('<i2').tobytes())
        x = e.leer(archivo); pico = np.abs(x).max(); paso = np.abs(np.diff(x)).max(); costura = abs(x[0] - x[-1]); bien = len(x) == N and pico < .45 and costura <= paso and abs(sonoridad(x) - meta) < .3; extra = ''
        if nombre[:2] == '03': d = [suena(x, n, k * B + .05, frase=[q for _, q in MELODIA[0]]) for k, n in MELODIA[0]]; bien &= min(d) > 2; extra = '  las cuatro notas destacan x' + ' x'.join(f'{v:.0f}' for v in d)
        if nombre[:2] == '01': g = [suena(x, 43, c * 2.5 + .02, 1.) for c in (14, 15, 0)]; bien &= min(g) > 2; extra = '  sol en los compases 15, 16 y 1: x' + ' x'.join(f'{v:.0f}' for v in g)
        mal += not bien; print(f'{nombre}_futuro  pico {pico:.3f}  {sonoridad(x):.1f} LUFS  costura {costura:.4f} (paso mayor {paso:.4f}){extra}  {"bien" if bien else "MAL"}')
    sys.exit(1 if mal else 0)
