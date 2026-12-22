#!/bin/zsh
# regenera la fase 1: ./todo.sh [carretera] [deco] [bus] [muestra:kit,deco,bus,N126]
B=~/Applications/Blender.app/Contents/MacOS/Blender; D=${0:a:h}
for a in $@; do case $a in
 muestra:*) $B -b --python-exit-code 1 -P $D/r13_muestra.py -- ${(s:,:)${a#muestra:}} ;;
 *) $B -b --python-exit-code 1 -P $D/r13_$a.py ;;
esac; done 2>&1 | grep -E "R13|Error|File|falta|line"
