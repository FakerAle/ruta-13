#!/bin/bash
# Ruta 13 — crea la LLAVE DE SUBIDA de Google Play. Se hace UNA sola vez.
# Uso: doble clic en Finder (o que Claude la abra en una pestaña). La contraseña la escribes tú; no se guarda en ningún archivo.

CARPETA="$HOME/Documents/JAMS-llaves"
LLAVE="$CARPETA/ruta13-upload.keystore"
KEYTOOL="/Applications/Unity/Hub/Editor/6000.3.29f1/PlaybackEngines/AndroidPlayer/OpenJDK/bin/keytool"
[ -x "$KEYTOOL" ] || KEYTOOL="$(command -v keytool)"
cerrar() { echo; read -n 1 -s -r -p "Pulsa una tecla para cerrar esta ventana..."; echo; exit "$1"; }

echo ""
echo "=== RUTA 13: llave de subida para Google Play ==="
echo ""
if [ -f "$LLAVE" ]; then
  echo "Ya tienes una llave en:"
  echo "  $LLAVE"
  echo "No se crea otra: Google solo acepta las versiones firmadas con la misma llave."
  cerrar 0
fi
[ -n "$KEYTOOL" ] || { echo "No encuentro 'keytool' (viene con el módulo de Android de Unity). Avísale a Claude."; cerrar 1; }

mkdir -p "$CARPETA" && chmod 700 "$CARPETA"
echo "Se va a crear:  $LLAVE"
echo ""
echo "Te pedirá una CONTRASEÑA dos veces (mínimo 6 caracteres)."
echo "Mientras la escribes no se ve nada en la pantalla: es normal."
echo "Anótala en un lugar seguro: sin ella no se puede actualizar Ruta 13 en Google Play."
echo ""

"$KEYTOOL" -genkeypair -keystore "$LLAVE" -storetype PKCS12 -alias ruta13 \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -dname "CN=JAMS Technologies, O=JAMS Technologies"

echo ""
if [ -f "$LLAVE" ]; then
  chmod 600 "$LLAVE"
  echo "LISTO. Llave creada en:"
  echo "  $LLAVE"
  echo ""
  echo "Copia la carpeta JAMS-llaves a una USB o a tu nube y guarda la contraseña en un lugar seguro."
  echo "Dile a Claude que la llave ya está creada (SIN la contraseña)."
  cerrar 0
else
  echo "No se creó la llave. Vuelve a intentarlo."
  cerrar 1
fi
