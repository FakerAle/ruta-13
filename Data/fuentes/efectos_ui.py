"""Efectos de la interfaz que no venían en el paquete: clic, monedas, panel, desbloqueo, compra, error, perilla, bocina
y puerta. Síntesis original con el mismo timbre de componer.py (madera, marimba, campana, tiple); sin muestras externas.
Python 3 y numpy. El Python del sistema no trae numpy; el de Blender sí:

  ~/Applications/Blender.app/Contents/Resources/4.5/python/bin/python3.11 Data/fuentes/efectos_ui.py

Escribe WAV mono de 16 bits a 48 kHz en Assets/Ruta13/Audio y comprueba duración, pico, silencio en los bordes y que
ninguno se confunda con los del tablero.
"""
import sys, wave
from pathlib import Path
import numpy as np

S = 48000
SALIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / 'Assets/Ruta13/Audio'
azar = np.random.default_rng(1957)  # 23:57


def eje(d): return np.arange(int(round(S * d))) / S
def hz(n): return 440 * 2 ** ((n - 69) / 12)


def borde(t, sube=.002, baja=.02):
    return np.sin(np.clip(t / sube, 0, 1) * np.pi / 2) ** 2 * np.sin(np.clip((t[-1] - t) / baja, 0, 1) * np.pi / 2) ** 2


def ruido(n, bajo, alto):
    """Ruido de banda con faldas suaves, por Fourier."""
    f = np.fft.rfftfreq(n, 1 / S)
    g = 1 / np.sqrt(1 + (bajo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / alto) ** 4)
    x = np.fft.irfft(np.fft.rfft(azar.standard_normal(n)) * g, n)
    return x / x.std()


def madera(n, d):
    t = eje(d); p = 2 * np.pi * hz(n) * t
    return (np.sin(p) * np.exp(-4 * t) + .25 * np.sin(p * 4.02) * np.exp(-16 * t) + .087 * np.sin(p * 7.6) * np.exp(-24 * t)) * borde(t, .003, .046)


def campana(n, d):
    t = eje(d); p = 2 * np.pi * hz(n) * t
    return (np.sin(p) + .36 * np.sin(p * 2.01) * np.exp(-3 * t) + .14 * np.sin(p * 3.94) * np.exp(-9 * t)) * borde(t, .004, .06) * np.exp(-3.9 * t)


def tiple(n, d):
    t = eje(d); p = 2 * np.pi * hz(n) * t
    x = sum(a * np.sin(p * j * np.sqrt(1 + .000072 * j * j) + .25 * j) * np.exp(-(1.85 + .8 * j) * t) for j, a in enumerate([1, .5, .23, .29, .08, .08, .055, .028], 1))
    return (.64 * x + .24 * np.sin(p * 1.003) * np.exp(-3 * t) + .13 * np.sin(p * 1.997) * np.exp(-5 * t)) * borde(t, .003, .04)


def metal(n, d):
    """Una moneda: parciales desafinados como los de una placa."""
    t = eje(d); p = 2 * np.pi * hz(n) * t
    return (np.sin(p) * np.exp(-15 * t) + .55 * np.sin(p * 1.506) * np.exp(-21 * t) + .4 * np.sin(p * 2.76) * np.exp(-32 * t)) * borde(t, .001, .02)


def poner(a, x, en, v=1.):
    i = int(round(S * en)); m = min(len(x), len(a) - i); a[i:i + m] += x[:m] * v


def lienzo(d): return np.zeros(int(round(S * d)))


def clic():
    t = eje(.09)
    return (np.sin(2 * np.pi * (610 * t - 900 * t * t)) * np.exp(-52 * t) + .3 * np.sin(2 * np.pi * 2450 * t) * np.exp(-120 * t) + .1 * ruido(len(t), 900, 4200) * np.exp(-150 * t)) * borde(t, .001, .02)


def monedas():
    a = lienzo(.62)
    for en, n, v in [(0, 95, .8), (.055, 98, .95), (.118, 102, .75), (.17, 98, .9), (.245, 103, 1)]: poner(a, metal(n, .36), en, v)
    poner(a, madera(74, .34), .02, .5); poner(a, madera(79, .4), .2, .6)
    return a


def panel():
    n = len(eje(.24)); t = eje(.24); k = t / t[-1]
    # Un aire que sube: tres bandas que se van turnando.
    aire = sum(ruido(n, c * .7, c * 1.4) * np.exp(-((k - m) / .24) ** 2) for c, m in [(420, .15), (900, .42), (1900, .68)])
    a = aire * np.sin(np.pi * k) ** 1.3 * .22
    poner(a, madera(67, .15), .085, .5)
    return a * borde(t, .01, .04)


def desbloqueo():
    a = lienzo(1.15)
    for i, n in enumerate([67, 71, 74, 79]):
        poner(a, madera(n, .8), .085 * i, .75); poner(a, tiple(n, .9), .085 * i + .006, .42)
    poner(a, campana(86, .72), .36, .42); poner(a, campana(91, .6), .43, .2)
    return a


def compra():
    """Cajón de madera, acorde grave rasgado y un puñado de monedas que se asienta."""
    a = lienzo(1.); t = eje(.12)
    poner(a, (np.sin(2 * np.pi * (190 * t - 300 * t * t)) + .3 * ruido(len(t), 300, 1500)) * np.exp(-34 * t) * borde(t), 0, .5)
    for i, n in enumerate([55, 62, 67, 71]): poner(a, tiple(n, .8), .07 + .016 * i, .42)
    for en, n, v in [(.16, 98, .75), (.2, 103, .6), (.262, 95, .7), (.345, 102, .5), (.45, 98, .38), (.57, 103, .25)]: poner(a, metal(n, .34), en, v)
    return a


def error():
    a = lienzo(.34); t = eje(.2)
    for n, en, v in [(59, 0, 1), (55, .12, .85)]:
        p = 2 * np.pi * hz(n) * t
        poner(a, (np.sin(p) + .3 * np.sin(2 * p) + .08 * ruido(len(t), 200, 800)) * np.exp(-17 * t) * borde(t, .004, .05), en, v)
    return a


def perilla():
    a = lienzo(.07)
    for en, f, v in [(0, 1850, 1), (.017, 1380, .6)]:
        t = eje(.04); poner(a, (np.sin(2 * np.pi * f * t) * np.exp(-190 * t) + .35 * ruido(len(t), 1500, 6000) * np.exp(-320 * t)) * borde(t, .0006, .01), en, v)
    return a


def bocina():
    """Dos toques cortos de bus viejo: tercera mayor de sol, un poco nasal."""
    a = lienzo(.66)
    for en, d in [(0, .13), (.2, .34)]:
        t = eje(d); x = 0
        for n in (67, 71):
            f = hz(n) * (1 - .018 * np.exp(-38 * t)); p = 2 * np.pi * np.cumsum(f) / S
            for j in range(1, 13):
                r = j * hz(n); g = (1 / j) * (1 + 1.6 * np.exp(-((r - 1150) / 420) ** 2)) / (1 + (r / 3300) ** 4)
                x = x + g * np.sin(j * p + .4 * j)
        poner(a, np.tanh(.55 * x) * borde(t, .016, .05), en)
    return a


def puerta():
    """La puerta plegable: suelta el aire, corren las hojas y topa."""
    a = lienzo(1.05); t = eje(.5)
    poner(a, ruido(len(t), 1700, 6500) * (np.exp(-9 * t) + .25 * np.exp(-3 * t)) * borde(t, .012, .12), 0, .32)
    t = eje(.42); poner(a, ruido(len(t), 160, 620) * np.sin(np.pi * t / t[-1]) ** 2 * (1 + .5 * np.sin(2 * np.pi * 17 * t)), .28, .2)
    for en, f, v in [(.62, 148, 1), (.705, 188, .55)]:
        t = eje(.26); poner(a, (np.sin(2 * np.pi * (f * t - 90 * t * t)) * np.exp(-21 * t) + .22 * ruido(len(t), 500, 2400) * np.exp(-58 * t)) * borde(t, .002, .05), en, v)
    return a


# nombre: (función, pico, duración máxima). Los picos siguen a los del paquete (0,18 a 0,30).
EFECTOS = {'ui_clic': (clic, .18, .1), 'ui_monedas': (monedas, .22, .7), 'ui_panel': (panel, .15, .3), 'ui_desbloqueo': (desbloqueo, .28, 1.2),
           'ui_compra': (compra, .27, 1.1), 'ui_error': (error, .20, .4), 'ui_perilla': (perilla, .17, .1), 'bocina': (bocina, .24, .7), 'puerta': (puerta, .24, 1.1)}


def leer(ruta):
    with wave.open(str(ruta)) as w:
        assert (w.getnchannels(), w.getframerate(), w.getsampwidth()) == (1, S, 2), ruta
        return np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768


def huella(x):
    """Reparto de energía en bandas de media octava y en el tiempo, para comparar dos efectos."""
    f = np.fft.rfftfreq(S * 2, 1 / S); e = np.abs(np.fft.rfft(x, S * 2)) ** 2
    b = np.array([e[(f >= lo) & (f < lo * 2 ** .5)].sum() for lo in 60 * 2 ** (np.arange(15) / 2)])
    v = np.array([(x[int(S * .05 * i):int(S * .05 * (i + 1))] ** 2).sum() for i in range(24)])
    u = np.concatenate([np.sqrt(b / b.sum()), np.sqrt(v / v.sum())]); return u / np.linalg.norm(u)


def escribir(efectos):
    """Escribe los WAV, los compara con todos los de la carpeta y devuelve cuántos están mal."""
    SALIDA.mkdir(parents=True, exist_ok=True)
    for nombre, (hacer, pico, tope) in efectos.items():
        x = hacer(); x = x - x.mean() * np.hanning(len(x)) * 2; x = x / np.abs(x).max() * pico
        with wave.open(str(SALIDA / (nombre + '.wav')), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(S); w.writeframes(np.round(x * 32767).astype('<i2').tobytes())
    todos = {p.stem: leer(p) for p in sorted(SALIDA.glob('*.wav')) if not p.stem[0].isdigit() and not p.stem.endswith('8s')}
    h = {k: huella(x) for k, x in todos.items()}; mal = 0
    for nombre, (_, pico, tope) in efectos.items():
        x = todos[nombre]; otro, parecido = max(((k, float(h[nombre] @ h[k])) for k in h if k != nombre), key=lambda z: z[1])
        f = np.fft.rfftfreq(len(x), 1 / S); e = np.abs(np.fft.rfft(x)) ** 2
        bien = len(x) / S <= tope and abs(np.abs(x).max() - pico) < .002 and np.abs(x[:2]).max() < .01 and np.abs(x[-48:]).max() < .003 and abs(x.mean()) < .001 and parecido < .93
        mal += not bien
        print(f'{nombre:14} {len(x) / S * 1000:5.0f} ms  pico {np.abs(x).max():.3f}  centro {(f * e).sum() / e.sum():5.0f} Hz  al final {np.abs(x[-48:]).max():.4f}  mas parecido a {otro} ({parecido:.2f})  {"bien" if bien else "MAL"}')
    return mal


if __name__ == '__main__': sys.exit(1 if escribir(EFECTOS) else 0)
