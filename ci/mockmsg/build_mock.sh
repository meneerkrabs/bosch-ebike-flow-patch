#!/bin/bash
# Build signed debug mock messaging APKs (WhatsApp + Signal package names) for
# FlowMediaService end-to-end tests. Self-contained: templates live in ./tmpl,
# keystore is generated on demand, SDK/build-tools paths are parameterized.
#
# Env overrides:
#   ANDROID_HOME / ANDROID_SDK_ROOT  SDK root (default: $HOME/Library/Android/sdk)
#   BUILD_TOOLS                      build-tools version (e.g. 35.0.0) or absolute directory
#   ANDROID_JAR                      android.jar path (default: platforms/android-35/android.jar)
set -euo pipefail

BASE="$(cd "$(dirname "$0")" && pwd)"
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Library/Android/sdk}}"

if [ -n "${BUILD_TOOLS:-}" ]; then
  case "$BUILD_TOOLS" in
    /*) BT="$BUILD_TOOLS" ;;
    *)  BT="$SDK/build-tools/$BUILD_TOOLS" ;;
  esac
else
  BT=""
  for d in "$SDK/build-tools"/*; do
    [ -x "$d/aapt2" ] || continue
    BT="$d"
    if [ "$(basename "$d")" = "35.0.0" ]; then break; fi
  done
fi
if [ -z "$BT" ] || [ ! -x "$BT/aapt2" ]; then
  echo "ERROR: aapt2 not found (SDK=$SDK, BUILD_TOOLS=${BUILD_TOOLS:-auto})" >&2
  exit 1
fi

if [ -z "${ANDROID_JAR:-}" ]; then
  ANDROID_JAR="$SDK/platforms/android-35/android.jar"
  if [ ! -f "$ANDROID_JAR" ]; then
    for d in "$SDK/platforms"/android-*; do
      [ -f "$d/android.jar" ] && ANDROID_JAR="$d/android.jar"
    done
  fi
fi
if [ ! -f "$ANDROID_JAR" ]; then
  echo "ERROR: android.jar not found (SDK=$SDK); install platforms;android-35" >&2
  exit 1
fi
echo "Using build-tools: $BT"
echo "Using android.jar: $ANDROID_JAR"

KS="$BASE/debug.keystore"
if [ ! -f "$KS" ]; then
  keytool -genkeypair -keystore "$KS" -storepass android -keypass android \
    -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=Mock Debug,O=Mock,C=US" -noprompt >/dev/null
  echo "Generated $KS"
fi

build_one() {
  local name="$1" pkg="$2" tag="$3" label="$4"
  local out="$BASE/build/$name"
  rm -rf "$out"
  mkdir -p "$out/src" "$out/classes" "$out/dex"
  local pkgpath="${pkg//./\/}"
  mkdir -p "$out/src/$pkgpath"
  sed -e "s/__PKG__/$pkg/g" -e "s/__TAG__/$tag/g" "$BASE/tmpl/TestReceiver.java" > "$out/src/$pkgpath/TestReceiver.java"
  sed -e "s/__PKG__/$pkg/g" -e "s/__TAG__/$tag/g" "$BASE/tmpl/ReplyReceiver.java" > "$out/src/$pkgpath/ReplyReceiver.java"
  sed -e "s/__PKG__/$pkg/g" -e "s/__LABEL__/$label/g" "$BASE/tmpl/AndroidManifest.xml" > "$out/AndroidManifest.xml"

  javac --release 11 -classpath "$ANDROID_JAR" -d "$out/classes" \
    "$out/src/$pkgpath/TestReceiver.java" "$out/src/$pkgpath/ReplyReceiver.java"
  # shellcheck disable=SC2046
  "$BT/d8" --lib "$ANDROID_JAR" --min-api 29 --output "$out/dex" \
    $(find "$out/classes" -name '*.class')
  "$BT/aapt2" link -I "$ANDROID_JAR" --manifest "$out/AndroidManifest.xml" \
    -o "$out/unsigned.apk" --min-sdk-version 29 --target-sdk-version 35
  (cd "$out/dex" && zip -q "$out/unsigned.apk" classes.dex)
  "$BT/zipalign" -f -p 4 "$out/unsigned.apk" "$out/aligned.apk"
  rm -f "$BASE/mock-$name.apk" "$BASE/mock-$name.apk.idsig"
  "$BT/apksigner" sign --ks "$KS" --ks-pass pass:android --key-pass pass:android \
    --ks-key-alias androiddebugkey --out "$BASE/mock-$name.apk" "$out/aligned.apk"
  "$BT/apksigner" verify --print-certs "$BASE/mock-$name.apk" | head -2
  echo "BUILT $BASE/mock-$name.apk"
}

build_one whatsapp com.whatsapp MOCKWA MockWhatsApp
build_one signal org.thoughtcrime.securesms MOCKSIGNAL MockSignal
