"""Maqueta musical original de Ruta 13. Python 3, numpy y scipy. Audio sintético sin muestras externas."""
import numpy as np, math
from pathlib import Path
from scipy import signal
from scipy.io import wavfile
D=Path(__file__).resolve().parent.parent/'audio'
D.mkdir(exist_ok=True)
r=np.random.default_rng(2313)
s=48000;b=.625; ln=40*s
sec=lambda t:int(round(s*t))
def timeline(d):return np.arange(sec(d))/s
def noise(t,lo,hi):
    n=signal.sosfilt(signal.butter(2,[lo,hi],fs=s,btype='bandpass',output='sos'),r.standard_normal(len(t)))
    return n/np.std(n)
def edge(t,att=.003,rel=.025):
    return np.sin(np.clip(t/att,0,1)*np.pi*.5)**2*np.sin(np.clip((t[-1]-t)/rel,0,1)*np.pi*.5)**2
def tone(n,d,kind='g'):
    t=timeline(d);f=440*2**((n-69)/12); p=2*np.pi*f*t
    if kind in ('g','t'):
        spec=[1,.42,.14,.16,.09,.04,.045,.02] if kind=='g' else [1,.5,.23,.29,.08,.08,.055,.028]
        w=sum(a*np.sin(p*j*np.sqrt(1+.000072*j*j)+.25*j)*np.exp(-(1.85+.8*j)*t) for j,a in enumerate(spec,1))
        if kind=='t':
            w=.64*w+.24*np.sin(p*1.003)*np.exp(-3*t)+.13*np.sin(p*1.997)*np.exp(-5*t)
        w+=.03*noise(t,450,3800)*np.exp(-64*t)
        return w*edge(t,.003,.038)
    if kind=='bass':return (np.sin(p)+.43*np.sin(2*p)+.12*np.sin(3*p))*edge(t,.014,.095)*np.exp(-2.3*t)
    if kind=='wood':return (np.sin(p)*np.exp(-4*t)+.25*np.sin(p*4.02)*np.exp(-16*t)+.087*np.sin(p*7.6)*np.exp(-24*t))*edge(t,.004,.046)
    if kind=='bell':return (np.sin(p)+.36*np.sin(p*2.01)*np.exp(-3*t)+.14*np.sin(p*3.94)*np.exp(-9*t))*edge(t,.006,.08)*np.exp(-3.9*t)
    if kind=='pad':return (.66*np.sin(p)+.34*np.sin(.996*p)+.19*np.sin(p*1.997))*edge(t,.43,.67)
def place(a,y,at,vol=1):
    i=sec(at)%len(a);j=min(len(y),len(a)-i)
    a[i:i+j]+=y[:j]*vol
    if j<len(y):a[:len(y)-j]+=y[j:]*vol
def note(a,n,beat,vol,dur=1,kind='g'):place(a,tone(n,dur,kind),beat*b,vol)
def space(a,depth=1):
    return a+depth*sum(np.roll(a,sec(t))*v for t,v in [(0.023,.079),(.037,.071),(.068,.071),(.105,.061),(.133,.046),(.294,.035),(.47,.022)])
def save(name,a):
    assert abs(a).max()<.991,(name,abs(a).max())
    wavfile.write(str(D/(name+'.wav')),s,np.round(32767*a).astype('int16'))
base,pulso,motivo,tens=[np.zeros(ln) for _ in range(4)]
ch=[(43,[55,59,62,69]),(42,[54,57,62,66]),(40,[52,55,59,62]),(36,[52,55,60,62]),
    (33,[52,55,60,64]),(35,[50,55,59,62]),(36,[52,55,60,67]),(38,[50,57,62,66]),
    (40,[52,55,59,62]),(36,[52,55,60,64]),(43,[50,55,59,62]),(38,[54,57,62,64]),
    (33,[52,55,60,64]),(38,[54,57,62,69]),(43,[55,59,62,69]),(43,[50,55,59,62])]
for i,(bass,notes) in enumerate(ch):
    beat=4*i
    for off,proj in [(0,0),(.5,1),(1.5,2),(2.5,1),(3,3),(3.5,2)]:
        if i in (3,7,11,15) and off>=3:continue
        note(base,notes[proj],beat+off+r.uniform(0,.013),r.uniform(.076,.101),1.48)
    for off in (.75,2.75):
        if i==15:continue
        for k,n in enumerate(notes[1:]):note(base,n,beat+off+.016*k,.039,.47,'t')
    note(base,bass,beat,.14,1.13,'bass');note(base,bass+7,beat+2,.085,.73,'bass')
    for lag,vol in [(0,.107),(1.77,.052),(2.5,.069)]:
        t=timeline(.26)
        place(pulso,np.sin(2*np.pi*(65*t+1.31*(1-np.exp(-34*t))))*np.exp(-17*t)*edge(t),b*(beat+lag),vol)
    for j in range(8):
        t=timeline(.129)
        place(pulso,noise(t,5200,11000)*edge(t,.012,.026)*np.exp(-21*t),b*(beat+j*.5+.012*(j%2)),.015 if j%2 else .008)
    for off in (1,3):
        t=timeline(.155)
        place(pulso,(noise(t,800,4600)*.21+np.sin(1100*t)+.4*np.sin(3100*t))*np.exp(-35*t)*edge(t),b*(beat+off+.012),.066)
    for n in notes[:3]:note(tens,n,beat,.030,2.93,'pad')
    for o in (0,.75,1.5,2,2.75,3.5):note(tens,bass+12,beat+o,.049,.25,'wood')
melody=[[(0,74),(1,71),(1.5,69),(2,67)],[(1,66),(2,69),(2.5,71)],[(0,67),(1.5,71),(2,74),(3,76)],[(0,72),(1,71),(2,67)],
[(.5,69),(1,72),(1.5,76),(2.5,74)],[(0,71),(1,69),(2,67)],[(0,64),(1.5,67),(2,69),(3,72)],[(0,69),(2,66)],
[(0,71),(1,67),(1.5,64),(2,62)],[(0,64),(2,67),(2.5,69)],[(0,71),(1,74),(2.5,71)],[(0,69),(2,66)],
[(0,69),(1,72),(1.5,76),(2,79)],[(0,78),(1,76),(2,74),(3,69)],[(0,71),(1.5,69),(2,67)],[(0,74),(1,71),(1.5,69),(2,67)]]
for i,bar in enumerate(melody):
    for j,(o,n) in enumerate(bar):
        beat=i*4+o
        note(motivo,n,beat,.138 if j==0 else .109,1.16,'t')
        note(motivo,n,beat+.012,.071,1.27,'wood')
        if i in [0,15,4,12] and j==0:note(motivo,n,beat,.034,1.1,'bell')
base=space(base);motivo=space(motivo,1.42);tens=space(tens)
for name,x in zip(['01_cuerdas','02_pulso','03_llamada','04_tension'],[base,pulso,motivo,tens]):save(name,x)
def fx(name,a,peak):
    x=a/np.max(abs(a))*peak;save(name,x);return x
t=timeline(.19)
giro=fx('giro',(noise(t,550,3100)*.24+np.sin(2*np.pi*(378*t-430*t*t)))*np.exp(-37*t)*edge(t)+.43*tone(74,.19,'wood')*np.exp(-28*t),.26)
t=timeline(.23)
tope=fx('tope',(.4*noise(t,190,690)+np.sin(2*np.pi*(168*t-130*t*t)))*np.exp(-16*t)*edge(t),.18)
def chime(name,seq,peak,length):
    a=np.zeros(sec(length))
    for tm,n,v in seq:place(a,tone(n,min(.85,length-tm),'bell'),tm,v)
    return fx(name,a,peak)
conexion=chime('conexion',[(0,71,1),(.105,74,.8)],.26,.65)
parada=chime('parada',[(0,79,.7)],.18,.46)
llegada=chime('llegada',[(0,74,1),(.30,71,.8),(.45,69,.82),(.6,67,.92),(.6,79,.27)],.30,1.5)
t=timeline(.49)
radio=fx('radio',(noise(t,700,3600)*.11+np.sin(2*np.pi*883*t)*.36*(t<.071))*np.exp(-6*t)*edge(t,.005,.11),.21)
t=timeline(8)
def unir(y):
    f=sec(.19);w=np.linspace(0,1,f);a=y[:-f].copy()
    a[:f]=y[-f:]*np.cos(w*np.pi/2)+y[:f]*np.sin(w*np.pi/2)
    return a
tt=timeline(8.19)
rain=fx('lluvia_8s',unir(noise(tt,380,6700)*.33+noise(tt,120,1250)*.42),.102)
phase=2*np.pi*(46*t+.6*np.sin(2*np.pi*t*.5))
bus=fx('motor_8s',(.36*np.sin(phase)+.53*np.sin(phase*2)+.27*np.sin(phase*3)+.12*np.sin(phase*6)+.08*unir(noise(tt,121,933)))*(.78+.17*np.cos(phase*.5)),.21)
t=timeline(40)
def ramp(a,d):return np.clip((t-a)/d,0,1)
def zona(x,y,z=.4):return ramp(x,z)-ramp(y-z,z)
mix=base*(.94-.32*zona(19.5,30))+pulso*(zona(4.6,19.9)*.86+zona(20,35)*.66)+motivo*(1-.87*zona(9.5,29.8)-.76*zona(37.2,40,.15))+tens*zona(19,30.4)
mix+=np.tile(rain,5)*(.78*zona(0,9)+.43*zona(19,30)) + np.tile(bus,5)*(.43*zona(5.2,9.1)+.69*zona(30.5,37.5))
for t0,son in [(2.58,radio),(10.4,giro),(11.65,giro),(12.33,conexion),(14.4,giro),(15.23,parada),(17.1,giro),(18.27,tope),(21.72,giro),(23.91,giro),(25.15,parada),(27.0,giro),(28.72,giro),(29.31,conexion),(33.5,parada),(37.5,llegada)]:place(mix,son,t0)
mix*=ramp(0,.018)*(1-ramp(39.22,.78))
st=np.column_stack((mix+.084*np.roll(motivo,750),mix+.08*np.roll(base,1190)))*(1-ramp(39.86,.14))[:,None]
st=st/(np.max(abs(st)))*.845
save('escucha',st)
print('s',len(st)/s,'peak',abs(st).max(),'rms',np.sqrt(np.mean(st**2)))
