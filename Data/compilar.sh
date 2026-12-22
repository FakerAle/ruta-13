#!/bin/zsh
# compilar.sh sim|apk|ios — compila en una copia del proyecto, sin pantalla y sin molestar al editor abierto.
# sim y apk son de prueba; ios es la de la App Store (~/UnityBuilds/ruta13-ios-tienda, se firma en Xcode).
# El AAB firmado para Google Play lo hace Herramientas/2_Compilar_AAB_GooglePlay.command (pide la contraseña). No publica nada.
set -e
P=${0:A:h:h}; case $1 in ios) K=sim;; *) K=$1;; esac; C=~/UnityBuilds/ruta13-src-$K; mkdir -p $C
[ -d $C/Library ] || cp -Rc $P/Library $C/Library
rm -f $C/Library/EditorInstance.json; rsync -a --delete $P/Assets $P/Packages $P/ProjectSettings $C/
case $1 in sim) M=SimuladorLote; T=iOS;; ios) M=IosTiendaLote; T=iOS;; apk) M=ApkLote; T=Android;; *) echo "sim, apk o ios"; exit 2;; esac
/Applications/Unity/Hub/Editor/6000.3.29f1/Unity.app/Contents/MacOS/Unity -batchmode -quit -projectPath $C -buildTarget $T -executeMethod Ruta13.Editor.Compilar.$M -logFile ~/UnityBuilds/ruta13-$1.log
grep "\[Ruta 13\]" ~/UnityBuilds/ruta13-$1.log | tail -2
