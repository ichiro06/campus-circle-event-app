#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
OUT="$RUNNER_TEMP/pr51-focus-apk"
mkdir -p "$OUT"/{classes,dex}
SDK="$ANDROID_HOME"
B="$SDK/build-tools/35.0.0"
if [[ ! -f "$SDK/platforms/android-35/android.jar" || ! -x "$B/d8" ]]; then
  sdkmanager --install 'platforms;android-35' 'build-tools;35.0.0'
fi
A="$SDK/platforms/android-35/android.jar"
javac -source 8 -target 8 -classpath "$A" -d "$OUT/classes" "$DIR/Focus.java"
"$B/d8" --min-api 28 --lib "$A" --output "$OUT/dex" "$OUT/classes/com/houkuru/qa/focus/Focus.class"
"$B/aapt" package -f -M "$DIR/focus-AndroidManifest.xml" -I "$A" -F "$OUT/qa.apk"
(cd "$OUT/dex" && "$B/aapt" add "$OUT/qa.apk" classes.dex)
"$B/zipalign" -f 4 "$OUT/qa.apk" "$OUT/aligned.apk"
keytool -genkeypair -keystore "$OUT/key.jks" -storepass disposable -keypass disposable -dname "CN=PR51 Android Emulator QA" -alias qa -keyalg RSA -validity 30 >/dev/null 2>&1
"$B/apksigner" sign --ks "$OUT/key.jks" --ks-pass pass:disposable --key-pass pass:disposable --out "$OUT/signed.apk" "$OUT/aligned.apk"
adb install "$OUT/signed.apk"
