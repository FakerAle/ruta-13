#!/bin/zsh
# Instala la app en el simulador encendido y la abre callada. Con «graba» guarda el sonido del juego en un WAV.
# Hay que decir el simulador (SIM=<udid>): en el iPhone 18 Pro simulado esta la partida de verdad del dueño y no se toca.
U=${SIM:?falta SIM=<udid del simulador de pruebas>}; [ $U = 0C6C8E18-93D4-40BF-A69A-A3D820EDECB3 ] && { echo "ese es el del dueño"; exit 1; }; B=com.jamstechnologies.ruta13
xcrun simctl terminate $U $B 2>/dev/null; [ "$1" = limpio -o "$2" = limpio ] && xcrun simctl uninstall $U $B
xcrun simctl install $U ~/UnityBuilds/dd-ruta13/Build/Products/Release-iphonesimulator/Ruta13.app
D=$(xcrun simctl get_app_container $U $B data)/Documents; mkdir -p $D; rm -f $D/graba.txt $D/errores.txt; touch $D/calla.txt; [ "$1" = graba -o "$2" = graba ] && touch $D/graba.txt
xcrun simctl launch $U $B; echo $D
