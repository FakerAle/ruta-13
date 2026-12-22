"""Comprueba el formato PCM y la duración. No sustituye las pruebas de escucha."""
from pathlib import Path
import wave, array, sys
if not __debug__:sys.exit('Ejecutar sin -O para activar las comprobaciones.')
folder=Path(__file__).resolve().parent.parent/'audio'
names={'01_cuerdas':40,'02_pulso':40,'03_llamada':40,'04_tension':40,'giro':.19,'conexion':.65,'tope':.23,'parada':.46,'radio':.49,'llegada':1.5,'lluvia_8s':8,'motor_8s':8}
for a,b in names.items():
    with wave.open(str(folder/(a+'.wav')),'rb') as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(48000,1,2)
        assert f.getnframes()==round(48000*b)
        data=array.array('h',f.readframes(f.getnframes()))
        if sys.byteorder!='little':data.byteswap()
        assert 128<max(abs(max(data)),abs(min(data)))<32767
        print(a,'correcto',f.getnframes(),'muestras')
