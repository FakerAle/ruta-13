"""Pruebas de datos de Ruta 13. Python 3.9+ sin dependencias."""
import json, csv, sys
from pathlib import Path
from collections import Counter
BASE=Path(__file__).resolve().parent.parent/'datos'
DIR=[(-1,0),(0,1),(1,0),(0,-1)]
def rot(m,q=1):
    return ((m<<q)|(m>>(4-q)))&15
def pos(i,w,d):
    r,c=divmod(i,w); y,x=DIR[d]
    return -1 if c+x<0 or c+x>=w or r+y<0 else (r+y)*w+c+x
def resolver(b):
    w=b['ancho']; grid=b['mascaras']; n=len(grid); mov=set(b['moviles']); stops=b['paradas']
    paths=[]
    def rec(i,incoming,vis,path,cost,k,taps):
        if i<0 or i>=n or not grid[i] or i in vis: return
        if i in stops:
            if k==len(stops) or i!=stops[k]:return
            k+=1
        if i==b['meta']:
            if k==len(stops) and grid[i]&(1<<incoming):
                paths.append((cost,taps,path+[i]))
            return
        for t in range((2 if grid[i] in (5,10) else 4) if i in mov else 1):
            m=rot(grid[i],t)
            if incoming!=None and not m&(1<<incoming):continue
            for d in range(4):
                if d==incoming or not m&(1<<d) or (m==15 and d!=(incoming+2)%4):continue
                rec(pos(i,w,d),(d+2)%4,vis|{i},path+[i],cost+t,k,taps+([[i,t]] if t else []))
    rec(b['salida'],None,set(),[],0,0,[])
    return sorted(paths)
def sigue(b,grid):
    w=b['ancho']; visited=[];i=b['salida']; inc=None
    while 0<=i<len(grid) and i not in visited:
        m=grid[i]
        if inc!=None and not m&(1<<inc):break
        visited.append(i)
        if i==b['meta']:return visited if [x for x in visited if x in b['paradas']]==b['paradas'] else []
        ds=[d for d in range(4) if (m>>d)&1 and d!=inc]
        if m==15:d=(inc+2)%4
        elif len(ds)==1:d=ds[0]
        else:break
        i=pos(i,w,d);inc=(d+2)%4
    return []
def revisar_niveles():
    niveles=json.loads((BASE/'niveles.json').read_text(encoding='utf8'))
    assert [a['id'] for a in niveles]==['N%03d'%i for i in range(1,131)]+['X%02d'%i for i in range(1,11)]
    layouts=set(); unicos=set(); enlaces=Counter()
    for b in niveles:
        grid=b['mascaras'][:]; n=b['alto']*b['ancho']; w=b['ancho']
        assert n==len(grid) and (w,tuple(grid)) not in unicos
        unicos.add((w,tuple(grid)))
        assert all(m in (0,1,2,4,8,3,6,12,9,5,10,15) for m in grid)
        assert all(0<=i<n and grid[i] in (3,6,9,12,5,10) for i in b['moviles'])
        assert len(b['moviles'])==len(set(b['moviles']))
        assert all(0<=i<n and grid[i] in (5,10) and i not in b['moviles'] for i in b['puentes'])
        assert not sigue(b,grid)
        paths=resolver(b)
        assert paths and paths[0]==(b['minimo'],b['toques'],b['camino']) and 0<b['minimo']<=b['limite']
        assert (w,tuple(b['camino'])) not in layouts
        layouts.add((w,tuple(b['camino']))); enlaces[len(paths)]+=1
        assert b['limite']-b['minimo']>=0
        left=b['limite']
        for i,t in b['toques']:
            assert i in b['moviles'] and 1<=t<=3
            for _ in range(t):
                old=grid[i]; grid[i]=rot(old); left-=1
                assert rot(grid[i],3)==old
                if left>b['limite']-b['minimo']:assert not sigue(b,grid)
        assert left>=0 and sigue(b,grid)==b['camino']
        assert all(i in b['camino'] for i in b['puentes'])
        if len(b['paradas'])>=2:
            assert not sigue(dict(b,paradas=b['paradas'][::-1]),grid)
    print('Tableros únicos, inicio sin resolver, mínimo y trazado reproducido:',len(niveles))
    print('Número de soluciones de trazado y cantidad de niveles:',dict(enlaces))
def revisar_saldos():
    with (BASE/'saldos.csv').open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
    precio=json.loads((BASE/'economia.json').read_text(encoding='utf8'))
    assert len(rows)==1560
    for k in range(1,13):
        saldo=precio['inicio']; stock=precio['kit'].copy();registros=[x for x in rows if int(x['perfil'])==k]
        assert len(registros)==130
        for nivel,row in enumerate(registros,1):
            a={q:int(v) for q,v in row.items()}
            assert a['nivel']==nivel and a['anterior']==saldo and a['base']==precio['premio'] and a['video'] in (0,precio['premio'])
            assert a['compra']==(precio['paquete_monedas'][0][0] if k==11 and nivel==8 else 0)
            saldo+=a['compra']
            gasto=0
            for j,q in enumerate(['pista','deshacer','extra']):
                usado=a[q];precio_u=precio['costes'][j]
                gratis=min(stock[j],usado); stock[j]-=gratis
                assert usado>=0
                gasto+=(usado-gratis)*precio_u
            assert saldo>=gasto==a['gasto']
            saldo+=a['base']+a['video']-gasto
            assert saldo==a['saldo'] and saldo>=0
        print('Perfil %02d, saldo %d'%(k,saldo))
        if k==4:assert saldo==9820
if __name__=='__main__':
    if not __debug__:sys.exit('Ejecutar sin -O para activar las comprobaciones.')
    revisar_niveles();revisar_saldos()
