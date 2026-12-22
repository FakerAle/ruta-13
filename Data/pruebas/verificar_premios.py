"""Modelo de eventos locales. No incluye código de tiendas, Unity, red o publicidad."""
import sys,json
from pathlib import Path
if not __debug__:sys.exit('Ejecutar sin -O para activar las comprobaciones.')
cfg=json.loads((Path(__file__).resolve().parent.parent/'datos/economia.json').read_text(encoding='utf8'))
entradas={}
def acreditar(clave,cantidad,confirmada=True):
    if clave in entradas or not confirmada:return 0
    entradas[clave]=cantidad
    return cantidad
def ganar(index):
    if not (1<=index<=130):return 0
    return acreditar(('victoria',index),cfg['premio'])
def video(index,confirmado):
    if not ('victoria',index) in entradas:return 0
    return acreditar(('video',index),cfg['premio'],confirmado)
def saldo():return sum(entradas.values())
assert acreditar('kit',cfg['inicio'])==300 and acreditar('kit',300)==0
assert video(1,True)==0 and ganar(1)==140 and ganar(1)==0
assert video(1,False)==0 and saldo()==440
assert ganar(2)==140 and video(1,True)==140 and video(1,True)==0 and saldo()==720
assert ganar(131)==0
assert acreditar(('compra','A'),900,False)==0 and saldo()==720
assert acreditar(('compra','A'),900)==900 and acreditar(('compra','A'),900)==0 and saldo()==1620
assert acreditar(('compra','B'),900)==900 and saldo()==2520
assert sum(c for n,t,c in cfg['catalogo'] if t=='monedas')==8800
assert sum(c for n,t,c in cfg['catalogo'] if t=='COP')-cfg['oferta']['COP']==4900
assert (300+130*140-8680-8800)==1020
assert (300+130*140*2)==36700
assert (300+130*100-8680)==4620
print('Modelo de premios correcto. Kit único, repeticiones, video tardío, compra pendiente y duplicada, dúo y saldos de control.')
