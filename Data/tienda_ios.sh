#!/bin/zsh
# tienda_ios.sh [sube] — despues de «compilar.sh ios»: archiva, firma a mano el permiso de entrar con Apple y prepara el IPA.
# Sin «sube» deja el IPA en ~/UnityBuilds/ruta13-ipa y comprueba el permiso; con «sube» lo manda a App Store Connect (no lo envia a revision).
set -e; export LANG=en_US.UTF-8; export PATH=$PATH:$HOME/.gem/ruby/2.6.0/bin; B=~/UnityBuilds; X=$B/Ruta13.xcarchive; cd $B/ruta13-ios-tienda
[ -d Unity-iPhone.xcworkspace ] || pod install > $B/ruta13-pods.log 2>&1
rm -rf $X; xcodebuild -workspace Unity-iPhone.xcworkspace -scheme Unity-iPhone -configuration Release -destination 'generic/platform=iOS' -archivePath $X DEVELOPMENT_TEAM=P8DU86NWW8 CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" archive > $B/ruta13-archivo.log 2>&1 || { grep -E "error:|FAILED" $B/ruta13-archivo.log | sort -u | tail; exit 1; }
# El archivo sin firmar pierde los permisos: se ponen aqui o el IPA sale sin «Sign in with Apple».
cat > $B/ruta13-ent.plist <<P
<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd"><plist version="1.0"><dict>
<key>application-identifier</key><string>P8DU86NWW8.com.jamstechnologies.ruta13</string><key>com.apple.developer.team-identifier</key><string>P8DU86NWW8</string>
<key>com.apple.developer.applesignin</key><array><string>Default</string></array><key>get-task-allow</key><false/></dict></plist>
P
A=$X/Products/Applications/Ruta13.app; for x in $A/Frameworks/*; do codesign -f -s - $x; done; codesign -f -s - --entitlements $B/ruta13-ent.plist $A
D=export; [ "$1" = sube ] && D=upload
cat > $B/ruta13-export.plist <<P
<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd"><plist version="1.0"><dict>
<key>method</key><string>app-store-connect</string><key>destination</key><string>$D</string><key>signingStyle</key><string>automatic</string><key>teamID</key><string>P8DU86NWW8</string></dict></plist>
P
xcodebuild -exportArchive -archivePath $X -exportPath $B/ruta13-ipa -exportOptionsPlist $B/ruta13-export.plist -allowProvisioningUpdates -authenticationKeyPath ~/.appstoreconnect/private_keys/AuthKey_W97C3JNUR3.p8 -authenticationKeyID W97C3JNUR3 -authenticationKeyIssuerID 458216fc-4c01-4e17-bdea-49a176793c8a | tail -2
if [ $D = export ]; then T=$(mktemp -d); unzip -q $B/ruta13-ipa/*.ipa -d $T; codesign -d --entitlements - $T/Payload/Ruta13.app 2>/dev/null | grep -A3 applesignin || echo "FALTA el permiso de entrar con Apple"; rm -rf $T; fi
