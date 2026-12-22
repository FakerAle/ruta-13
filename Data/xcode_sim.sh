#!/bin/zsh
# Compila lo exportado en ~/UnityBuilds/ruta13-sim para el simulador. Sin firma de tienda.
# Desde la 1.1.0 hay librerias de fuera (anuncios y Google): se compila el .xcworkspace que deja CocoaPods.
export LANG=en_US.UTF-8; export PATH=$PATH:$HOME/.gem/ruby/2.6.0/bin
cd ~/UnityBuilds/ruta13-sim; [ -d Unity-iPhone.xcworkspace ] || pod install > ~/UnityBuilds/ruta13-pods.log 2>&1 || { tail -5 ~/UnityBuilds/ruta13-pods.log; exit 1; }
xcodebuild -workspace Unity-iPhone.xcworkspace -scheme Unity-iPhone -configuration Release -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' -derivedDataPath ~/UnityBuilds/dd-ruta13 ARCHS=arm64 CODE_SIGNING_ALLOWED=YES CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="-" CODE_SIGN_STYLE=Manual DEVELOPMENT_TEAM="" PROVISIONING_PROFILE_SPECIFIER="" build > ~/UnityBuilds/ruta13-xcode.log 2>&1
r=$?; grep -E "error:|BUILD " ~/UnityBuilds/ruta13-xcode.log | sort -u | tail -8; ls -d ~/UnityBuilds/dd-ruta13/Build/Products/Release-iphonesimulator/*.app; [ $r = 0 ] || exit $r
# La firma local (sin cuenta ni certificado) la pone Xcode, con los permisos simulados: puesta a mano con «codesign --entitlements», el simulador no abre la app.
codesign --verify --deep ~/UnityBuilds/dd-ruta13/Build/Products/Release-iphonesimulator/Ruta13.app && echo "firma local puesta"
