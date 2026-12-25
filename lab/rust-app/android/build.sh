#!/usr/bin/env bash
# The APK without Gradle: the manifest by aapt2, NetworkWord.java by javac and d8, the two libraries, signed with a
# throwaway key. android:debuggable lets the runner reach the app's files through run-as.
#   lab/rust-app/android/build.sh LIBRUST_APP.so LIBDECODE.so OUT.apk    ANDROID_HOME= the SDK; JDK= a JDK 17
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CORE=$1 DECODE=$2 APK=$3
TOOLS="$ANDROID_HOME/build-tools/36.0.0" JAR="$ANDROID_HOME/platforms/android-36/android.jar"
WORK="$(mktemp -d)"

"$TOOLS/aapt2" link -o "$WORK/base.apk" --manifest "$HERE/AndroidManifest.xml" -I "$JAR"
"$JDK/bin/javac" -d "$WORK/classes" -classpath "$JAR" --release 11 "$HERE/java/net/wtpacs/rustapp/NetworkWord.java"
"$TOOLS/d8" --min-api 26 --lib "$JAR" --output "$WORK" "$WORK"/classes/net/wtpacs/rustapp/*.class
mkdir -p "$WORK/lib/x86_64"
cp "$CORE" "$WORK/lib/x86_64/librust_app.so"
cp "$DECODE" "$WORK/lib/x86_64/libdecode.so"
(cd "$WORK" && zip -q base.apk classes.dex lib/x86_64/*.so)
"$TOOLS/zipalign" -f -p 4 "$WORK/base.apk" "$WORK/aligned.apk"
"$JDK/bin/keytool" -genkeypair -keystore "$WORK/key.jks" -storepass throwaway -alias app -keyalg EC -dname CN=lab -validity 2 2>/dev/null
"$TOOLS/apksigner" sign --ks "$WORK/key.jks" --ks-pass pass:throwaway --out "$APK" "$WORK/aligned.apk"
ls -l "$APK"
