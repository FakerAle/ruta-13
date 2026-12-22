import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent))
from pruebas.verificar import *
import random
rng=random.Random(131319)
def output(fname,obj):
    (BASE/fname).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def camino(w,h,length,start,end):
    def dfs(a):
        i=a[-1]; r,c=divmod(i,w); re,ce=divmod(end,w)
        if i==end: return a if len(a)==length else None
        if abs(r-re)+abs(c-ce)>length-len(a):return
        d=[pos(i,w,j) for j in range(4)];rng.shuffle(d)
        for x in d:
            if 0<=x<w*h and x not in a:
                p=dfs(a+[x])
                if p:return p
    return dfs([start])
def di(a,b,w):return 1<<[pos(a,w,i) for i in range(4)].index(b)
dims=[(3,5),(4,5),(4,6),(5,6),(5,7),(5,7),(6,7),(6,8),(7,8),(7,9)]
niveles=[];seen=set()
for num in range(1,141):
    x=num>130
    ch=num-130 if x else (num-1)//13+1
    ij=13 if x else (num-1)%13+1
    for intento in range(3000):
        w,h=dims[ch-1]
        if x:w,h=min(7,w+1),min(9,h+1)
        start=(h-1)*w+rng.randrange(0,max(1,w//2))
        end=rng.randrange(w//2,w)
        if num in (1,8,126,130):start,end=(h-1)*w,w-1
        long0=(h-1+end-start%w)+1
        ll=long0+2*rng.randint(0 if ch==1 and ij<=6 else 1,1+ch//2+(2 if x else 0))
        if num==1: p=[12,13,10,7,4,5,2]
        else: p=camino(w,h,ll,start,end)
        if not p or (w,tuple(p)) in seen:continue
        grid=[0]*(w*h)
        for a,b in zip(p,p[1:]):
            grid[a]|=di(a,b,w); grid[b]|=di(b,a,w)
        paradas=sorted(rng.sample(p[1:-1],min(3,(ch-1)//3+(1 if x else 0))),key=p.index)
        bridges=[]
        if ch>=3:
            stra=[i for i in p[1:-1] if grid[i] in [5,10] and i not in paradas]
            if stra:bridges=[rng.choice(stra)]
            elif ij==13:continue
        aux=[i for i in p[1:-1] if i not in bridges and i not in paradas]
        want= 1+(ij-1)//3 if ch==1 else 2+ch+(ij-1)//4
        want+=2 if x else 0
        if num==126:want=14
        if len(aux)<want:continue
        mov=[7] if num==1 else rng.sample(aux,want)
        for i in mov:
            t=1 if num<=8 or grid[i] in (5,10) or rng.random()<.69 else rng.choice([2,3])
            grid[i]=rot(grid[i],4-t)
        for i,m in enumerate(grid):
            if not m and num>=4 and rng.random()<min(.70,.15+ch*.052):
                grid[i]=rng.choice([5,10,3,6,12,9]+([15] if ch>=5 else []))
                if grid[i]!=15 and rng.random()<(0 if num<6 else .4):mov.append(i)
        b=dict(id=('X%02d'%ch if x else 'N%03d'%num),capitulo=ch,ancho=w,alto=h,salida=start,meta=end,mascaras=grid,moviles=sorted(mov),paradas=paradas,puentes=bridges)
        paths=resolver(b)
        if paths and paths[0][0]>=want and paths[0][2]==p:
            minimo,toques,path=paths[0]
            if num==126 and minimo!=16:continue
            if minimo>want+max(1,(want+1)//3) or (ij==13 and minimo<want+1):continue
            limite=minimo+(0 if num==1 else 4 if ch<=2 else 3 if ch<=6 else 2)
            b.update(minimo=minimo,limite=limite,toques=toques,camino=path)
            niveles.append(b);seen.add((w,tuple(p)));break
    else:raise ValueError(num)
# Añadir pasos a desnivel solo donde hay espacio lateral y la solución no cambia.
for b in niveles:
    if b['capitulo']<5:continue
    w=b['ancho'];g=b['mascaras'];p=b['camino']
    for i in p[1:-1]:
        if g[i] not in (5,10) or i in b['moviles']+b['paradas']+b['puentes']:continue
        extra=10 if g[i]==5 else 5
        lados=[pos(i,w,d) for d in range(4) if extra&(1<<d)]
        if any(j<0 or j>=len(g) or j in p for j in lados): continue
        nuevo=g.copy();nuevo[i]=15
        for j in lados:
            if j not in b['moviles']:nuevo[j]=extra
        q=resolver(dict(b,mascaras=nuevo))
        if len(q)==1 and q[0]==(b['minimo'],b['toques'],p):
            b['mascaras']=nuevo;break

output('niveles.json',niveles)
for ch in range(10):
    print(ch+1,[n['minimo'] for n in niveles[13*ch:13*ch+13]])
print('adicionales',[n['minimo'] for n in niveles[-10:]])
cfg=dict(inicio=300,kit=[3,3,1],premio=140,costes=[100,60,160],paquete_monedas=[[900,4900],[2000,9900],[4500,19900]],catalogo=[['Ruta 13','base',0],['Brisa','nivel',13],['Mirador','monedas',1800],['Lucero','monedas',2800],['Niebla','monedas',4200],['Chiva Cafetera','COP',9900],['Órbita 13','COP',14900]],oferta={'nombre':'Dúo de carretera','COP':19900,'incluye':['Chiva Cafetera','Órbita 13']})
output('economia.json',cfg)
profiles=[
 ('Sin ayudas',0,0,0,0),('Pistas ocasionales',16,0,0,0),('Solo deshacer',0,43,0,0),('Uso medio',43,33,19,0),('Uso medio y 13 videos',43,33,19,13),('Uso medio y 65 videos',43,33,19,65),('Uso medio y 130 videos',43,33,19,130),('Muchas pistas',99,22,10,0),('Uso intensivo',80,60,40,0),('Sin saldo suficiente',120,110,100,0),('Paquete de 900',43,33,19,0),('Sin ayudas y 130 videos',0,0,0,130)]
tab=[]
with (BASE/'saldos.csv').open('w',newline='',encoding='utf-8-sig') as f:
    wr=csv.writer(f);wr.writerow('perfil nivel anterior compra pista deshacer extra gasto base video saldo rechazadas'.split())
    for ix,(name,ps,ds,es,vs) in enumerate(profiles,1):
        stock=cfg['kit'].copy();bal=cfg['inicio'];cost=0;den=0;used=[0,0,0];minimum=bal
        for n in range(1,131):
            prev=bal; purchase=900 if ix==11 and n==8 else 0;bal+=purchase;gasto=0;real=[0,0,0];fallos=0
            for j,count in enumerate([ps,ds,es]):
                if n<4 or (n-3)*count//127==(n-4)*count//127:continue
                price=cfg['costes'][j]
                if stock[j]>0:stock[j]-=1
                elif bal>=price:bal-=price;gasto+=price
                else:fallos+=1;continue
                used[j]+=1;real[j]+=1
            minimum=min(minimum,bal)
            video=140*(n*vs//130-(n-1)*vs//130)
            cost+=gasto;den+=fallos
            bal+=140+video
            wr.writerow([ix,n,prev,purchase,*real,gasto,140,video,bal,fallos])
        tab.append([ix,name,ps,ds,es,vs,cost,den,bal,minimum,used])
output('perfiles.json',tab)
print(*tab,sep='\n')
