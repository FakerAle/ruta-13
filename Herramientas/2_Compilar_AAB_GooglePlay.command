#!/bin/bash
# Ruta 13 — compila el AAB FIRMADO que se sube a Google Play.
# Uso: doble clic en Finder (o que Claude la abra en una pestaña). Pide la contraseña de la llave sin mostrarla y no la guarda.
# Se compila en una copia del proyecto (~/UnityBuilds/ruta13-src-apk) para no chocar con el editor abierto.

cd "$(dirname "$0")/.." || exit 1
PROYECTO="$(pwd)"
LLAVE="$HOME/Documents/JAMS-llaves/ruta13-upload.keystore"
COPIA="$HOME/UnityBuilds/ruta13-src-apk"
SALIDA="$HOME/UnityBuilds/ruta13.aab"
UNITY="/Applications/Unity/Hub/Editor/6000.3.29f1/Unity.app/Contents/MacOS/Unity"
REGISTRO="$HOME/UnityBuilds/ruta13-aab.log"
cerrar() { echo; read -n 1 -s -r -p "Pulsa una tecla para cerrar esta ventana..."; echo; exit "$1"; }

echo ""
echo "=== RUTA 13: archivo AAB para Google Play ==="
echo ""
[ -f "$LLAVE" ] || { echo "Falta la llave: $LLAVE"; echo "Primero usa 1_Crear_llave_Android.command"; cerrar 1; }
[ -x "$UNITY" ] || { echo "No encuentro Unity 6000.3.29f1 en: $UNITY"; cerrar 1; }

read -r -s -p "Contraseña de la llave de Ruta 13 (no se ve al escribir): " CLAVE; echo
[ -n "$CLAVE" ] || { echo "No escribiste la contraseña."; cerrar 1; }

echo ""
echo "1/3  Copiando el proyecto ($COPIA)..."
mkdir -p "$COPIA"
[ -d "$COPIA/Library" ] || cp -Rc "$PROYECTO/Library" "$COPIA/Library"
rm -f "$COPIA/Library/EditorInstance.json"
rsync -a --delete "$PROYECTO/Assets" "$PROYECTO/Packages" "$PROYECTO/ProjectSettings" "$COPIA/"
rm -f "$SALIDA"

echo "2/3  Compilando: tarda de 3 a 15 minutos. No cierres esta ventana."
R13_KEYSTORE="$LLAVE" R13_KEY_ALIAS="ruta13" R13_KEYSTORE_PASS="$CLAVE" R13_KEY_PASS="$CLAVE" \
  "$UNITY" -batchmode -quit -projectPath "$COPIA" -buildTarget Android \
  -executeMethod Ruta13.Editor.Compilar.AabTiendaLote -logFile "$REGISTRO"
R=$?

# Unity escribe la contraseña en archivos internos de la compilación: se borran los que la tengan.
grep -rlF -- "$CLAVE" "$COPIA/Library/Bee" "$COPIA/Temp" 2>/dev/null | while IFS= read -r f; do rm -f "$f"; done
CLAVE="$CLAVE" perl -pi -e 's/\Q$ENV{CLAVE}\E/********/g' "$REGISTRO" 2>/dev/null
unset CLAVE

echo ""
if [ $R -eq 0 ] && [ -f "$SALIDA" ]; then
  echo "3/3  LISTO:  $SALIDA"
  grep -E "\[Ruta 13\]" "$REGISTRO" | tail -1
  echo "Dile a Claude que ya está (él lo sube a Google Play)."
  cerrar 0
else
  echo "Algo falló. Avísale a Claude (el registro está en $REGISTRO)."
  echo "Si la contraseña estaba mal, vuelve a intentarlo."
  grep -E "\[Ruta 13\]|keystore was tampered|password" "$REGISTRO" | grep -v "R13_" | tail -4
  cerrar 1
fi
