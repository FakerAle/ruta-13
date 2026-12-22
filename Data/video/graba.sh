#!/bin/zsh
# Con una carpeta <carpeta>/datos (perfil.json, demo.txt) arranca desde esa partida y sigue ese guion.
# graba.sh empieza|termina <carpeta> : graba la pantalla del iPhone simulado y, dentro del juego, su sonido (el Mac no suena).
U=${SIM:-$(xcrun simctl list devices booted | grep -oE '[0-9A-F-]{36}' | head -1)}; B=com.jamstechnologies.ruta13; C=$2; mkdir -p $C; ms() { perl -MTime::HiRes=time -e 'printf "%d", time*1000'; }
if [ "$1" = empieza ]; then
  xcrun simctl terminate $U $B 2>/dev/null; xcrun simctl uninstall $U $B; xcrun simctl install $U ~/UnityBuilds/dd-ruta13/Build/Products/Release-iphonesimulator/Ruta13.app
  D=$(xcrun simctl get_app_container $U $B data)/Documents; mkdir -p $D; touch $D/calla.txt $D/graba.txt; [ -d $C/datos ] && cp $C/datos/* $D/; echo $D > $C/datos.txt; rm -f $C/video.mov $C/rec.log
  nohup xcrun simctl io $U recordVideo --codec=h264 --force $C/video.mov > $C/rec.log 2>&1 & echo $! > $C/rec.pid
  for i in {1..200}; do grep -q "Recording started" $C/rec.log 2>/dev/null && break; sleep 0.02; done; ms > $C/inicio.txt
  xcrun simctl launch $U $B -AppleLanguages "(${IDIOMA:-es})" -AppleLocale ${IDIOMA:-es}_CO; ms > $C/abre.txt
else
  kill -INT $(cat $C/rec.pid); sleep 3; D=$(cat $C/datos.txt); xcrun simctl launch $U com.apple.Preferences >/dev/null; sleep 2; W=$(ls $D/sonido_*.wav | tail -1); cp $W $C/sonido.wav; xcrun simctl terminate $U $B 2>/dev/null; xcrun simctl terminate $U com.apple.Preferences; s=${${W:t:r}#sonido_}
  echo "desfase $(( ($(cat $C/inicio.txt) - s) / 1000.0 )) · abre en $(( ($(cat $C/abre.txt) - $(cat $C/inicio.txt)) / 1000.0 ))"; ls -la $C; [ -s $D/errores.txt ] && cat $D/errores.txt
fi
