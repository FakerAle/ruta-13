"""Río en el fondo: la señal sonora del capítulo 03 (pág. 9), que no venía en el paquete. Síntesis original, sin
muestras externas. Con el Python de Blender, que trae numpy:

  ~/Applications/Blender.app/Contents/Resources/4.5/python/bin/python3.11 Data/fuentes/rio.py

Escribe Assets/Ruta13/Audio/rio_8s.wav: mono, 16 bits, 48 kHz, 8 s. Todo se suma en círculo, así que el bucle no
tiene costura. Comprueba el pico, la costura y que no se confunda con la lluvia (más grave y con borboteo).
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import efectos_ui as e

S, N = e.S, e.S * 8
azar = np.random.default_rng(803)
e.azar = np.random.default_rng(803)
t = np.arange(N) / S


def vaiven(*ondas):
    """Subidas y bajadas lentas con un número entero de vueltas en 8 s."""
    return 1 + sum(v * np.sin(2 * np.pi * k * t / 8 + azar.uniform(0, 6.3)) for k, v in ondas)


agua = .9 * e.ruido(N, 90, 420) * vaiven((1, .14), (3, .10), (7, .07))      # el cauce
agua += .34 * e.ruido(N, 420, 1500) * vaiven((2, .22), (5, .16), (11, .12))  # el agua contra las piedras
agua += .05 * e.ruido(N, 1500, 3800) * vaiven((3, .3), (8, .2))
for _ in range(210):                                                         # borboteo: burbujas que suben de tono
    d = azar.uniform(.03, .11); x = e.eje(d); f = azar.uniform(230, 820)
    b = np.sin(2 * np.pi * (f * x + f * azar.uniform(1.5, 4) * x * x)) * np.sin(np.pi * x / x[-1]) ** 2 * azar.uniform(.2, .75)
    agua[(int(azar.integers(N)) + np.arange(len(b))) % N] += b
agua -= agua.mean()
agua = np.tanh(agua / np.abs(agua).max() * 1.25)
agua *= .105 / np.abs(agua).max()

ruta = e.SALIDA / 'rio_8s.wav'
with e.wave.open(str(ruta), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(S); w.writeframes(np.round(agua * 32767).astype('<i2').tobytes())

x = e.leer(ruta); lluvia = e.leer(e.SALIDA / 'lluvia_8s.wav'); f = np.fft.rfftfreq(N, 1 / S)
centro = lambda y: float((f * np.abs(np.fft.rfft(y)) ** 2).sum() / (np.abs(np.fft.rfft(y)) ** 2).sum())
rms = lambda y: 20 * np.log10(np.sqrt((y ** 2).mean()))
paso = np.abs(np.diff(x)).max(); costura = abs(x[0] - x[-1])
bien = len(x) == N and np.abs(x).max() < .106 and costura <= paso and centro(x) < .6 * centro(lluvia)
print(f'rio_8s  pico {np.abs(x).max():.3f}  {rms(x):.1f} dB (lluvia {rms(lluvia):.1f})  centro {centro(x):.0f} Hz (lluvia {centro(lluvia):.0f})  costura {costura:.4f} (paso mayor {paso:.4f})  {"bien" if bien else "MAL"}')
sys.exit(0 if bien else 1)
