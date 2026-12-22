#!/bin/bash
# Compila el núcleo, los servicios y el sonido fuera de Unity (C# 9, .NET Standard 2.1) y pasa las mismas
# pruebas NUnit de Assets/Ruta13/Tests. El sonido se compila contra los UnityEngine*.dll, pero aquí solo se
# prueba lo que no los usa (mezcla, turnos, motor y limitador). No abre el editor.
#   Data/pruebas/probar_nucleo.sh [filtro]      p. ej. probar_nucleo.sh N126
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
UNITY="${UNITY_RUTA:-/Applications/Unity/Hub/Editor/6000.3.29f1/Unity.app}/Contents/Resources"
DOTNET="$UNITY/Scripting/NetCoreRuntime/dotnet"
CSC="$UNITY/Scripting/DotNetSdkRoslyn/csc.dll"
NETSTD="$UNITY/Scripting/NetStandard/ref/2.1.0/netstandard.dll"
MSCORLIB="$(find "$UNITY/Scripting/NetStandard/compat" -name mscorlib.dll | head -1)"
NUNIT="$UNITY/PackageManager/BuiltInPackages/com.unity.ext.nunit/net40/unity-custom/nunit.framework.dll"
SAL="${SALIDA_PRUEBAS:-${TMPDIR:-/tmp}/ruta13_pruebas}"
mkdir -p "$SAL"
cd "$RAIZ"

compilar() { # nombre tipo referencias... -- archivos...
  local nombre="$1" tipo="$2"; shift 2
  local refs=(-r:"$NETSTD")
  while [ "$1" != "--" ]; do refs+=(-r:"$1"); shift; done; shift
  "$DOTNET" "$CSC" -nologo -noconfig -nostdlib+ -langversion:9.0 -nullable:disable -deterministic -optimize+ -debug:portable \
    -warn:4 -warnaserror+ -nowarn:1701,1702 -target:"$tipo" -out:"$SAL/$nombre.dll" "${refs[@]}" "$@"
  echo "compilado $nombre"
}
lista() { find "$@" -name '*.cs' | sort; }

IFS=$'\n'
# RUTA13_NUCLEO y RUTA13_TABLEROS cambian el núcleo y los tableros por otros, para programar los servicios antes de que estén los de verdad.
compilar Ruta13.Nucleo library -- $(lista "${RUTA13_NUCLEO:-Assets/Ruta13/Scripts/Nucleo}")
compilar Ruta13.Servicios library "$SAL/Ruta13.Nucleo.dll" -- $(lista Assets/Ruta13/Scripts/Servicios)
compilar Ruta13.Sonido library "$SAL/Ruta13.Nucleo.dll" "$SAL/Ruta13.Servicios.dll" $(ls "$UNITY"/Scripting/Managed/UnityEngine/UnityEngine.{Core,Audio}Module.dll) -- \
  $(lista Assets/Ruta13/Scripts/Sonido)
compilar Ruta13.Pruebas exe "$SAL/Ruta13.Nucleo.dll" "$SAL/Ruta13.Servicios.dll" "$SAL/Ruta13.Sonido.dll" "$NUNIT" "$MSCORLIB" -- \
  $(lista Assets/Ruta13/Tests/EditMode) Data/pruebas/consola/Corredor.cs
cp "$NUNIT" "$SAL/"
VERSION="$(ls "$UNITY/Scripting/NetCoreRuntime/shared/Microsoft.NETCore.App" | head -1)"
echo "{\"runtimeOptions\":{\"tfm\":\"net6.0\",\"framework\":{\"name\":\"Microsoft.NETCore.App\",\"version\":\"$VERSION\"}}}" > "$SAL/Ruta13.Pruebas.runtimeconfig.json"
if [ -n "${1:-}" ]; then exec "$DOTNET" "$SAL/Ruta13.Pruebas.dll" "$1"; fi
# Sin filtro: las cinco clases a la vez (no comparten nada) y un resumen al final.
CLASES="PruebasJuegoEntero
PruebasNucleo
PruebasServicios
PruebasSonido
PruebasTableros"
for c in $CLASES; do "$DOTNET" "$SAL/Ruta13.Pruebas.dll" "$c." > "$SAL/$c.txt" 2>&1 & done
wait
mal=0
for c in $CLASES; do
  grep -A8 "^  MAL" "$SAL/$c.txt" && mal=1
  echo "$c: $(tail -1 "$SAL/$c.txt")"
  grep -q ", 0 mal," "$SAL/$c.txt" || mal=1
done
exit $mal
