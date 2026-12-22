"""Los cuatro temas nuevos de Ruta 13 y sus cinco bucles: costa (temporada 2), páramo (3), desierto al amanecer (4) y
La curva 32. Síntesis original sobre la partitura de componer.py (misma armonía, mismas cuatro notas, 96 pulsos, 16
compases, 40 s), sin muestras externas. Con el Python de Blender, que trae numpy:

  ~/Applications/Blender.app/Contents/Resources/4.5/python/bin/python3.11 Data/fuentes/musica_temas.py [carpeta]

Cada tema son las mismas capas del original (1 cuerdas, 2 pulso, 3 llamada; la curva trae además su 4 tensión), así que
se cambian una por otra sin tocar la mezcla: los compases 15, 16 y 1 siguen en sol. Todo se suma en círculo: los bucles
no tienen costura. Al final comprueba duración, pico, costura, volumen frente a la capa original y las cuatro notas.
"""
import sys, wave
from pathlib import Path
import numpy as np
sys.argv, AQUI = sys.argv[:1] + sys.argv[1:2], Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import efectos_ui as e
from efectos_ui import S, SALIDA, eje, hz, borde, ruido, madera, campana, tiple

B, N = .625, S * 40                      # un pulso; una capa
T = np.arange(N) / S
azar = np.random.default_rng(3232)
e.azar = np.random.default_rng(3232)

# bajo y acorde de cada compás, y la melodía (pulso, nota): los de componer.py
ACORDES = [(43, [55, 59, 62, 69]), (42, [54, 57, 62, 66]), (40, [52, 55, 59, 62]), (36, [52, 55, 60, 62]),
           (33, [52, 55, 60, 64]), (35, [50, 55, 59, 62]), (36, [52, 55, 60, 67]), (38, [50, 57, 62, 66]),
           (40, [52, 55, 59, 62]), (36, [52, 55, 60, 64]), (43, [50, 55, 59, 62]), (38, [54, 57, 62, 64]),
           (33, [52, 55, 60, 64]), (38, [54, 57, 62, 69]), (43, [55, 59, 62, 69]), (43, [50, 55, 59, 62])]
MELODIA = [[(0, 74), (1, 71), (1.5, 69), (2, 67)], [(1, 66), (2, 69), (2.5, 71)], [(0, 67), (1.5, 71), (2, 74), (3, 76)], [(0, 72), (1, 71), (2, 67)],
           [(.5, 69), (1, 72), (1.5, 76), (2.5, 74)], [(0, 71), (1, 69), (2, 67)], [(0, 64), (1.5, 67), (2, 69), (3, 72)], [(0, 69), (2, 66)],
           [(0, 71), (1, 67), (1.5, 64), (2, 62)], [(0, 64), (2, 67), (2.5, 69)], [(0, 71), (1, 74), (2.5, 71)], [(0, 69), (2, 66)],
           [(0, 69), (1, 72), (1.5, 76), (2, 79)], [(0, 78), (1, 76), (2, 74), (3, 69)], [(0, 71), (1.5, 69), (2, 67)], [(0, 74), (1, 71), (1.5, 69), (2, 67)]]


# ---- Timbres ----

def guitarra(n, d, apagada=0.):
    t = eje(d); p = 2 * np.pi * hz(n) * t
    x = sum(a * np.sin(p * j * np.sqrt(1 + .000072 * j * j) + .25 * j) * np.exp(-(1.85 + .8 * j + apagada) * t) for j, a in enumerate([1, .42, .14, .16, .09, .04, .045, .02], 1))
    return (x + .03 * ruido(len(t), 450, 3800) * np.exp(-64 * t)) * borde(t, .003, .04)


def armonico(n, d):
    """Cuerda rozada en el traste doce: casi una campana, sin golpe."""
    t = eje(d); p = 2 * np.pi * hz(n) * t
    return (np.sin(p) * np.exp(-1.5 * t) + .3 * np.sin(2 * p) * np.exp(-2.6 * t) + .07 * np.sin(3 * p) * np.exp(-5 * t)) * borde(t, .006, .2)


def bajo(n, d, cae=2.3):
    t = eje(d); p = 2 * np.pi * hz(n) * t
    return (np.sin(p) + .43 * np.sin(2 * p) + .16 * np.sin(3 * p) + .05 * np.sin(4 * p)) * borde(t, .012, .09) * np.exp(-cae * t)


def flauta(n, d, aire=.06, vibra=.0035):
    """Quena o gaita: aire en el ataque y un vibrato que llega tarde."""
    t = eje(d); f = hz(n) * (1 + vibra * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .16) / .35, 0, 1) - .012 * np.exp(-34 * t)); p = 2 * np.pi * np.cumsum(f) / S
    x = np.sin(p) + .27 * np.sin(2 * p) + .12 * np.sin(3 * p) + .03 * np.sin(5 * p)
    return (x * (.82 + .18 * np.exp(-3 * t)) + aire * ruido(len(t), hz(n) * .8, hz(n) * 2.6) * (1 + 2.2 * np.exp(-17 * t))) * borde(t, .05, min(.16, d / 3))


def acordeon(n, d):
    t = eje(d); x = 0
    for j in range(1, 10):
        g = j ** -1.25 * (1 + .9 * np.exp(-((j * hz(n) - 1250) / 420) ** 2)) / (1 + (j * hz(n) / 4200) ** 4)
        x = x + g * (np.sin(2 * np.pi * hz(n) * j * t + .7 * j) + .8 * np.sin(2 * np.pi * hz(n) * 1.0055 * j * t + 1.9 * j))
    return x * borde(t, .03, .07) * (.9 + .1 * np.sin(np.pi * t / t[-1]))


def colchon(n, d):
    t = eje(d); p = 2 * np.pi * hz(n) * t
    return (.6 * np.sin(p) + .34 * np.sin(.9965 * p + 1) + .3 * np.sin(1.0035 * p + 2) + .2 * np.sin(2.001 * p) + .06 * np.sin(3.003 * p)) * borde(t, min(.9, d * .35), min(1.1, d * .4))


def cajita(n, d):
    """Peine de una cajita de música: la púa, el diente y sus parciales desafinados."""
    t = eje(d); p = 2 * np.pi * hz(n) * t
    x = np.sin(p) * np.exp(-2.4 * t) + .3 * np.sin(2.003 * p) * np.exp(-4.5 * t) + .22 * np.sin(5.42 * p) * np.exp(-10 * t) + .07 * np.sin(8.9 * p) * np.exp(-24 * t)
    return (x + .05 * ruido(len(t), 2500, 9000) * np.exp(-260 * t)) * borde(t, .0012, .12)


def parche(f, cae, sube, d=.3):
    """Cuero: f es la nota a la que se asienta y sube lo que cae al principio."""
    t = eje(d); return np.sin(2 * np.pi * (f * t + sube * (1 - np.exp(-34 * t)))) * np.exp(-cae * t) * borde(t, .003, .05)


# ---- Lienzo en círculo ----

def capa(): return np.zeros(N)


def en(a, x, pulso, v=1., suelto=0.):
    i = int(round((pulso * B + (azar.uniform(0, suelto) if suelto else 0)) * S)) % len(a)
    j = min(len(x), len(a) - i); a[i:i + j] += x[:j] * v
    if j < len(x): a[:len(x) - j] += x[j:] * v


def ecos(a, v=1.):
    return a + v * sum(np.roll(a, int(round(t * S))) * g for t, g in [(.023, .079), (.037, .071), (.068, .071), (.105, .061), (.133, .046), (.294, .035), (.47, .022)])


def sala(a, dura, v, alto=4200):
    """Cola larga: se convoluciona en círculo con ruido que se apaga. «dura» = segundos hasta −60 dB."""
    t = eje(min(dura * 1.15, len(a) / S)); ir = ruido(len(t), 180, alto) * np.exp(-6.9 * t / dura) * np.clip(t / .02, 0, 1)
    ir /= np.sqrt((ir ** 2).sum())
    return a + v * np.fft.irfft(np.fft.rfft(a) * np.fft.rfft(ir, len(a)), len(a))


def vaiven(n, *ondas):
    """Subidas y bajadas lentas con vueltas enteras en todo el bucle: (vueltas, cuánto)."""
    t = np.arange(n) / n; return 1 + sum(v * np.sin(2 * np.pi * k * t + azar.uniform(0, 6.3)) for k, v in ondas)


def tramo(desde, hasta, cruce=2.):
    """1 entre dos compases, con cruce de «cruce» segundos a cada lado. Se puede pasar del final."""
    x = np.zeros(N)
    for v in (-40, 0, 40): x = np.maximum(x, np.clip((T - desde * 2.5 - v) / cruce + .5, 0, 1) * np.clip((hasta * 2.5 + v - T) / cruce + .5, 0, 1))
    return np.sin(x * np.pi / 2) ** 2


# ---- Temporada 2: la costa. Cumbia despacio: guacharaca, tambora, bajo de dos y acordeón lejano ----

def costa():
    base, pulso, canto = capa(), capa(), capa()
    for i, (grave, notas) in enumerate(ACORDES):
        c = 4 * i
        en(base, bajo(grave, 1.0), c, .15); en(base, bajo(grave + 7, .62, 3.2), c + 2, .1); en(base, bajo(grave + 12, .5, 3.6), c + 3, .085)
        for k, cual in [(0, 0), (1, 2), (1.5, 1), (2, 3), (3, 2), (3.5, 1)]:
            if i in (7, 15) and k >= 3: continue
            en(base, guitarra(notas[cual], 1.2), c + k, azar.uniform(.066, .086), .012)
        for k in (.5, 1.5, 2.5, 3.5):                                        # el «chas» a contratiempo, apagado con la palma
            for j, n in enumerate(notas[1:]): en(base, tiple(n + 12, .16) * np.exp(-9 * eje(.16)), c + k + .014 * j, .034)
        if i % 4 == 3:                                                       # la marimba responde al final de cada frase
            for j, n in enumerate([notas[1], notas[2], notas[3], notas[2]]): en(base, madera(n + 12, .5), c + 2 + .25 * j, .04)
        for k in range(4):                                                   # guacharaca: raspa larga y dos cortas
            for off, largo, v in [(0, .2, .5), (.5, .07, .8), (.75, .07, 1)]:
                t = eje(largo); raspa = ruido(len(t), 3200, 8200) * (.55 + .45 * np.sign(np.sin(2 * np.pi * (70 if largo > .1 else 95) * t))) * np.sin(np.pi * t / t[-1]) ** .7
                en(pulso, raspa, c + k + off, .017 * v, .006)
        for k in (.5, 1.5, 2.5, 3.5): en(pulso, parche(232, 17, .5, .2), c + k, .05, .004)           # llamador
        for k, v in [(0, .13), (1.75, .06), (3, .1)]: en(pulso, parche(78, 11, 1.1, .34), c + k, v)   # tambora
        for j, (k, n) in enumerate(MELODIA[i]):
            sigue = MELODIA[i][j + 1][0] if j + 1 < len(MELODIA[i]) else 4
            en(canto, madera(n, 1.1), c + k, .16); en(canto, madera(n + 12, .6), c + k, .045)
            if sigue - k >= 1:                                               # la nota larga tiembla, como en la marimba de chonta
                for r in range(1, int((sigue - k) * 4) - 1): en(canto, madera(n, .3), c + k + .25 * r, .05 * .86 ** r)
            en(canto, acordeon(n, max(.22, (sigue - k) * B * .8)), c + k + .02, .019)
    return ecos(base), pulso, sala(ecos(canto, 1.2), 1.1, .16)


# ---- Temporada 3: el páramo. Casi nada: cuerdas rozadas, un bombo lejos y una quena ----

def paramo():
    base, pulso, canto = capa(), capa(), capa()
    for i, (grave, notas) in enumerate(ACORDES):
        c = 4 * i
        en(base, bajo(grave + 12, 2.4, 1.1), c, .085); en(base, bajo(grave, 2.2, 1.2), c, .075)
        for j, n in enumerate(notas[:3]): en(base, colchon(n, 3.3), c - .35, .021 + .004 * (j == 1))
        for k, n in [(.5, notas[1]), (1.5, notas[3]), (3, notas[2])]:
            if i % 4 == 3 and k == 3: continue
            en(base, guitarra(n, 1.9), c + k, .078, .02); en(base, armonico(n + 12, 2.2), c + k + .5, .03, .02)
        en(pulso, parche(62, 6, 1.5, .7), c, .13); en(pulso, parche(62, 8, 1., .5), c + 2.5, .06)
        t = eje(2.2); en(pulso, ruido(len(t), 700, 2600) * np.sin(np.pi * t / t[-1]) ** 2, c + .3, .0065)   # escobilla, como un respiro
        for j, (k, n) in enumerate(MELODIA[i]):
            sigue = MELODIA[i][j + 1][0] if j + 1 < len(MELODIA[i]) else min(4, k + 1.8)
            en(canto, flauta(n, (sigue - k) * B + .12, .03), c + k, .1 if j == 0 else .084)
        if i in (0, 4, 8, 12, 15): en(canto, campana(MELODIA[i][0][1] + 12, 1.6), c + MELODIA[i][0][0], .035)
    return sala(ecos(base), 2.4, .22), sala(pulso, 2.2, .3, 1500), sala(canto, 3.2, .42)


# ---- Temporada 4: el desierto al amanecer. Un trote en las cuerdas graves, sonajero y alguien que silba ----

def desierto():
    base, pulso, canto = capa(), capa(), capa()
    sol = .55 + .45 * np.sin(np.pi * np.clip((T / 2.5 - 3) / 11, 0, 1)) ** 2   # la luz sube del compás 4 al 14 y vuelve
    claro = capa()
    for i, (grave, notas) in enumerate(ACORDES):
        c = 4 * i
        en(base, bajo(grave, 1.5, 1.7), c, .13)
        for k, v in [(0, 1), (.75, .6), (1, .8), (2, 1), (2.75, .6), (3, .8)]: en(base, guitarra(grave + 12, .34, 5.5), c + k, .085 * v, .006)
        for k, n in [(.5, notas[2]), (1.5, notas[3]), (2.5, notas[1] + 12), (3.5, notas[3])]:
            if i in (3, 11, 15) and k > 3: continue
            en(base, tiple(n, 1.3), c + k, .05, .014)
        for n in (notas[0] + 12, notas[2], notas[3]): en(claro, colchon(n, 3.4), c - .4, .02)
        for k in range(16):                                                  # sonajero de semillas
            t = eje(.07); en(pulso, ruido(len(t), 4200, 10500) * np.exp(-38 * t) * borde(t, .009, .02), c + k * .25, (.022, .008, .013, .01)[k % 4], .005)
        for k, v in [(0, .12), (1.5, .07), (2, .05), (2.75, .07)]: en(pulso, parche(88, 12, .8, .32), c + k, v)
        for j, (k, n) in enumerate(MELODIA[i]):
            sigue = MELODIA[i][j + 1][0] if j + 1 < len(MELODIA[i]) else min(4, k + 1.5)
            en(canto, tiple(n, 1.3), c + k, .12 if j == 0 else .1)
            d = (sigue - k) * B + .06; t = eje(d); f = hz(n + 12) * (1 + .006 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .12) / .2, 0, 1) - .03 * np.exp(-26 * t)); p = 2 * np.pi * np.cumsum(f) / S
            en(canto, (np.sin(p) + .04 * np.sin(2 * p) + .03 * ruido(len(t), hz(n + 12) * .9, hz(n + 12) * 1.4)) * borde(t, .045, .09), c + k, .026)   # el silbido
        if i in (0, 15): en(canto, campana(86, 1.4), c, .04)
    return sala(ecos(base) + claro * sol, 1.8, .13), pulso, sala(ecos(canto), 2.6, .26)


# ---- La curva 32. Sin terceras en el dron: la campana de llegada, que es en sol mayor, siempre le queda bien ----

MENOR = [74, 70, 69, 67]   # las cuatro notas, con si bemol


def curva():
    dron = capa()
    def voces(raiz, gana):
        x = capa()
        for paso, v in [(0, .55), (7, .55), (12, 1), (19, .9), (24, .75), (31, .42), (36, .24)]:
            f = hz(raiz + paso); f1, f2 = round(f * 40) / 40, round((f + azar.uniform(.35, .8)) * 40) / 40   # múltiplos de 1/40 Hz: dan vueltas enteras
            x += v * (np.sin(2 * np.pi * f1 * T + azar.uniform(0, 6)) + .85 * np.sin(2 * np.pi * f2 * T)) * vaiven(N, (int(azar.integers(3, 9)), .24), (int(azar.integers(9, 17)), .13))
        return x * gana
    medio = tramo(8, 11.6, 3.)                                               # del compás 9 al 12 sube medio tono y vuelve
    dron = voces(43, 1 - medio) + voces(44, .9 * medio) + .36 * ruido(N, 90, 330) * vaiven(N, (5, .4), (11, .25))
    for c in (3.5, 9.75, 13): t = eje(1.6); en(dron, ruido(len(t), 240, 520) * np.sin(2 * np.pi * (3 + 2.5 * t) * t) ** 8 * np.sin(np.pi * t / t[-1]), 4 * c, 1.1)   # madera que cruje
    viento = .55 * ruido(N, 160, 620) * vaiven(N, (3, .45), (8, .3), (13, .14))
    for f in (430, 560, 735, 910, 1180):                                     # el silbido pasa de una rendija a otra
        viento += .34 * ruido(N, f * .965, f * 1.035) * np.clip(vaiven(N, (int(azar.integers(2, 6)), .9), (int(azar.integers(6, 12)), .6)) - .55, 0, None)
    caja = capa()
    for c, frase in [(0, zip((0, 2, 3, 4), MENOR)), (6, zip((0, 2, 3), MENOR)), (10, [(1, 70), (3.5, 69)]), (13, [(1, 67)])]:
        for k, n in frase: en(caja, cajita(n + 12 + azar.uniform(-.06, .06), 2.6), 4 * c + k, .16, .03)
    nervio = capa()
    for i in range(16):
        for k in range(16):                                                  # sol y la bemol rozados con el arco, muy seguido
            t = eje(.17)
            for n, v in [(55, 1), (56, .8), (62, .5), (68, .22)]:
                p = 2 * np.pi * hz(n) * t; en(nervio, sum(np.sin(j * p + j) / j ** 1.1 for j in range(1, 7)) * np.sin(np.pi * t / t[-1]), 4 * i + k * .25, .02 * v * (1.25 if k % 4 == 0 else 1), .008)
        for k, v in [(0, 1), (.42, .62), (2, 1), (2.42, .62)]: en(nervio, parche(58, 13, 1.3, .32) + .22 * parche(150, 24, .8, .32), 4 * i + k, .2 * v)   # el corazón
    return sala(dron, 3, .1, 900), viento, sala(caja, 3.6, .5), sala(nervio, 1.6, .12)


# ---- Bucles de 8 s para la radio ----

def mar():
    n = S * 8; t = np.arange(n) / S; a = np.zeros(n)
    def ola(desde, sube, baja, v):
        k = (t - desde) % 8; crece = np.clip(k / sube, 0, 1) ** 2.2; cae = np.exp(-np.clip(k - sube, 0, None) / baja); rompe = np.exp(-((k - sube - .12) / .42) ** 2)
        fin = np.clip((8 - k) / .6, 0, 1)
        return v * (.9 * ruido(n, 110, 520) * crece * cae + .42 * ruido(n, 500, 2400) * (crece ** 2 * cae + .7 * rompe) + .2 * ruido(n, 2200, 7000) * (rompe + .55 * np.clip((k - sube) / .5, 0, 1) * np.exp(-np.clip(k - sube, 0, None) / (baja * 1.5)))) * fin
    a = ola(0, 2.5, 1.5, 1) + ola(4.4, 2.1, 1.1, .58) + .13 * ruido(n, 100, 700)
    return a


def viento():
    n = S * 8; a = .6 * ruido(n, 170, 640) * vaiven(n, (1, .42), (3, .22), (7, .1))
    for f in (470, 640, 830): a += .3 * ruido(n, f * .96, f * 1.04) * np.clip(vaiven(n, (int(azar.integers(1, 3)), .85), (int(azar.integers(3, 6)), .5)) - .6, 0, None)
    return a + .16 * ruido(n, 1400, 4200) * np.clip(vaiven(n, (2, .9)) - .5, 0, None)


def cinta():
    """Soplo de casete, el motor de la grabadora y la rueda, que roza una vez por vuelta."""
    n = S * 8; t = np.arange(n) / S
    a = ruido(n, 2600, 9000) * vaiven(n, (5, .07), (13, .05)) + .5 * ruido(n, 300, 1100) + .5 * np.sin(2 * np.pi * 120 * t) * vaiven(n, (9, .2)) + .22 * np.sin(2 * np.pi * 240 * t)
    for k in range(8):
        x = eje(.06); en(a, ruido(len(x), 1200, 3600) * np.exp(-60 * x) * borde(x, .004, .02), (k + .1) / B, 1.1 if k % 2 else .8)
    return a


def grillos():
    """Tres grillos, cada uno con su compás: caben enteros en los 8 s. Se callan ellos, no la noche."""
    n = S * 8; a = np.zeros(n)
    for f, cantos, pulsos, v in [(4180, 13, 4, 1), (4630, 10, 3, .6), (3890, 7, 5, .38)]:
        for k in range(cantos):
            for j in range(pulsos):
                t = eje(.021); en(a, np.sin(2 * np.pi * (f * t + 90 * np.sin(np.pi * t / t[-1]) * .021)) * np.sin(np.pi * t / t[-1]) ** 1.4, (k * 8 / cantos + .034 * j + f * .00007) / B, v * (.6 + .4 * min(1, (j + 1) / 2)), .004)
    return sala(a, 1.2, .25, 7000)


# ---- Escribir y comprobar ----

def sonoridad(x):
    """LUFS con la ponderación K de BS.1770, dando la vuelta al bucle."""
    f = np.fft.rfftfreq(len(x), 1 / S); z = np.exp(-2j * np.pi * f / S)
    k = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z ** 2) / (1 - 1.69065929318241 * z + .73248077421585 * z ** 2) * (1 - 2 * z + z ** 2) / (1 - 1.99004745483398 * z + .99007225036621 * z ** 2)
    return 10 * np.log10((np.fft.irfft(np.fft.rfft(x) * k, len(x)) ** 2).mean()) - .691


def suena(x, nota, desde, dura=.28, frase=()):
    """Cuánto destaca una nota sobre las de al lado que no son de la misma frase (la anterior sigue sonando)."""
    i = int(desde * S); w = np.take(x, np.arange(i, i + int(dura * S)), mode='wrap') * np.hanning(int(dura * S)); t = np.arange(len(w)) / S
    g = lambda n: abs((w * np.exp(-2j * np.pi * hz(n) * t)).sum())
    return g(nota) / max(g(nota + d) for d in (-1, 1, -2, 2) if nota + d not in frase)


# archivo: (qué, volumen en LUFS). Las capas 1, 3 y 4 quedan al volumen de las originales; el pulso nuevo se oye un poco más.
def todo():
    r = {}
    for tema, hacer, lufs in [('costa', costa, (-25.9, -35.5, -27.9)), ('paramo', paramo, (-25.9, -40, -27.9)), ('desierto', desierto, (-25.9, -36.5, -27.9)), ('curva', curva, (-25.5, -32.5, -33, -30.8))]:
        for nombre, x, v in zip(('01_cuerdas', '02_pulso', '03_llamada', '04_tension'), hacer(), lufs): r[f'{nombre}_{tema}'] = (x, v)
    return {**r, 'mar_8s': (mar(), -30.5), 'viento_8s': (viento(), -30.8), 'cinta_8s': (cinta(), -33), 'grillos_8s': (grillos(), -33)}


if __name__ == '__main__':
    SALIDA.mkdir(parents=True, exist_ok=True); mal = 0
    for nombre, (x, meta) in todo().items():
        x = x - x.mean(); x = x * 10 ** ((meta - sonoridad(x)) / 20)
        assert np.abs(x).max() < .99, (nombre, np.abs(x).max())
        with wave.open(str(SALIDA / (nombre + '.wav')), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(S); w.writeframes(np.round(x * 32767).astype('<i2').tobytes())
        x = e.leer(SALIDA / (nombre + '.wav')); pico = np.abs(x).max(); paso = np.abs(np.diff(x)).max(); costura = abs(x[0] - x[-1]); dura = 8 if nombre.endswith('8s') else 40
        bien = len(x) == dura * S and pico < .45 and costura <= paso and abs(sonoridad(x) - meta) < .3; extra = ''
        if nombre.startswith('03'):
            notas = [(k * B + .03, n + 12 if 'curva' in nombre else n) for k, n in (zip((0, 2, 3, 4), MENOR) if 'curva' in nombre else MELODIA[0])]
            d = [suena(x, n, t0, frase=[n for _, n in notas]) for t0, n in notas]; bien &= min(d) > 2; extra = '  las cuatro notas destacan x' + ' x'.join(f'{v:.0f}' for v in d)
        if nombre.startswith('01'):
            g = [suena(x, 43 + 12 if 'curva' in nombre else 43, c * 2.5 + .02, 1.) for c in (14, 15, 0)]; bien &= min(g) > 2; extra = '  sol en los compases 15, 16 y 1: x' + ' x'.join(f'{v:.0f}' for v in g)
        mal += not bien
        print(f'{nombre:22} {len(x) / S:.0f} s  pico {pico:.3f}  {sonoridad(x):.1f} LUFS  costura {costura:.4f} (paso mayor {paso:.4f}){extra}  {"bien" if bien else "MAL"}')
    sys.exit(1 if mal else 0)
