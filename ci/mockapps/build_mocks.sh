#!/bin/bash
# Build the minimal signed mock APKs for FlowMediaService coupling tests (nav + media).
#   nav:   app.organicmaps, com.google.android.apps.maps
#   media: com.spotify.music, com.google.android.youtube
# AOSP emulator images do not ship Maps/YouTube, so those package names are installable mocks.
#
# Env overrides:
#   ANDROID_HOME / ANDROID_SDK_ROOT  SDK root (default: $HOME/Library/Android/sdk)
#   BUILD_TOOLS                      build-tools version (e.g. 35.0.0) or absolute directory
#   ANDROID_JAR                      android.jar path (default: platforms/android-35/android.jar)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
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

JAR="${ANDROID_JAR:-}"
if [ -z "$JAR" ]; then
  JAR="$SDK/platforms/android-35/android.jar"
  if [ ! -f "$JAR" ]; then
    for d in "$SDK/platforms"/android-*; do
      [ -f "$d/android.jar" ] && JAR="$d/android.jar"
    done
  fi
fi
if [ ! -f "$JAR" ]; then
  echo "ERROR: android.jar not found (SDK=$SDK); install platforms;android-35" >&2
  exit 1
fi
echo "Using build-tools: $BT"
echo "Using android.jar: $JAR"

OUT="$ROOT/build"
mkdir -p "$OUT"
KS="$ROOT/debug.keystore"
if [ ! -f "$KS" ]; then
  keytool -genkeypair -keystore "$KS" -alias mock -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass mockpass -keypass mockpass -dname "CN=Mock Apps, OU=PoC, O=Local, C=NL" -noprompt >/dev/null
  echo "Generated $KS"
fi

build_app() {
  local NAME="$1" MANIFEST="$2" SRCDIR="$3"
  echo "=== building $NAME ==="
  rm -rf "$OUT/$NAME-classes" "$OUT/$NAME-dex" "$OUT/$NAME-link.apk" "$OUT/$NAME-unaligned.apk" \
    "$OUT/$NAME-aligned.apk" "$OUT/$NAME.apk" "$OUT/$NAME.apk.idsig"
  mkdir -p "$OUT/$NAME-classes" "$OUT/$NAME-dex"
  "$BT/aapt2" link -I "$JAR" --manifest "$MANIFEST" --min-sdk-version 29 --target-sdk-version 35 \
    -o "$OUT/$NAME-link.apk"
  # shellcheck disable=SC2046
  javac --release 17 -nowarn -classpath "$JAR" -d "$OUT/$NAME-classes" $(find "$SRCDIR" -name '*.java')
  # shellcheck disable=SC2046
  "$BT/d8" --lib "$JAR" --min-api 29 --output "$OUT/$NAME-dex" $(find "$OUT/$NAME-classes" -name '*.class')
  cp "$OUT/$NAME-link.apk" "$OUT/$NAME-unaligned.apk"
  (cd "$OUT/$NAME-dex" && zip -q "$OUT/$NAME-unaligned.apk" classes.dex)
  "$BT/zipalign" -f 4 "$OUT/$NAME-unaligned.apk" "$OUT/$NAME-aligned.apk"
  "$BT/apksigner" sign --ks "$KS" --ks-key-alias mock --ks-pass pass:mockpass \
    --key-pass pass:mockpass --out "$OUT/$NAME.apk" "$OUT/$NAME-aligned.apk"
  "$BT/apksigner" verify --print-certs "$OUT/$NAME.apk" | head -3
  ls -l "$OUT/$NAME.apk"
}

build_app "organicmaps" "$ROOT/nav_app.organicmaps/AndroidManifest.xml" "$ROOT/src/nav"
build_app "maps" "$ROOT/nav_com.google.android.apps.maps/AndroidManifest.xml" "$ROOT/src/nav_maps"
build_app "spotify" "$ROOT/media_com.spotify.music/AndroidManifest.xml" "$ROOT/src/media"
build_app "youtube" "$ROOT/media_com.google.android.youtube/AndroidManifest.xml" "$ROOT/src/media_youtube"
