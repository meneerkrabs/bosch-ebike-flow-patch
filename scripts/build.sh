#!/usr/bin/env sh
# End-to-end build for Bosch eBike Flow 1.39.2 Flow+ patch (both variants).
# Requires: apktool 3.0.3, Android build-tools (aapt2, zipalign, apksigner), python3, zip.
# Usage: scripts/build.sh <original.xapk> [workdir]
set -eu

XAPK="${1:?usage: build.sh <original.xapk> [workdir]}"
WORK="${2:-work}"
BT="${ANDROID_BUILD_TOOLS:-$HOME/Library/Android/sdk/build-tools/36.0.0}"
APKTOOL="${APKTOOL:-apktool}"
ZIPALIGN="$BT/zipalign"
APKSIGNER="$BT/apksigner"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
KS="$HERE/signing/flowpatch.jks"
KS_PASS="patch12345"

rm -rf "$WORK"; mkdir -p "$WORK/xapk" "$WORK/out" "$WORK/out-clone"
unzip -q "$XAPK" -d "$WORK/xapk"
XAPK_DIR="$WORK/xapk"

# --- decode base and apply the Flow+ smali patch -------------------------
"$APKTOOL" d -f -o "$WORK/base" "$XAPK_DIR/com.bosch.ebike.onebikeapp.apk"
python3 "$HERE/scripts/patch_flowplus.py" "$WORK/base"

sign() { # sign <in> <out>
  "$ZIPALIGN" -f -p 4 "$1" "$1.aligned"
  "$APKSIGNER" sign --ks "$KS" --ks-pass "pass:$KS_PASS" --key-pass "pass:$KS_PASS" \
    --out "$2" "$1.aligned" 2>/dev/null
}

# --- same-package variant -------------------------------------------------
"$APKTOOL" b "$WORK/base" -o "$WORK/base_unsigned.apk"
sign "$WORK/base_unsigned.apk" "$WORK/out/com.bosch.ebike.onebikeapp.apk"
# splits keep their manifests: re-align + re-sign with the patch key
for s in config.arm64_v8a.apk config.xxxhdpi.apk; do
  "$ZIPALIGN" -f -p 4 "$XAPK_DIR/$s" "$WORK/$s.aligned"
  "$APKSIGNER" sign --ks "$KS" --ks-pass "pass:$KS_PASS" --key-pass "pass:$KS_PASS" \
    --out "$WORK/out/$s" "$WORK/$s.aligned" 2>/dev/null
done

# --- clone variant (installs next to the original app) -------------------
cp -R "$WORK/base" "$WORK/base_clone"
rm -rf "$WORK/base_clone/build"
python3 "$HERE/scripts/make_clone.py" "$WORK/base_clone" "$XAPK_DIR" "$WORK/clone_splits"
"$APKTOOL" b "$WORK/base_clone" -o "$WORK/clone_unsigned.apk"
sign "$WORK/clone_unsigned.apk" "$WORK/out-clone/com.meneerkrabs.ebikepatch.apk"
for s in config.arm64_v8a.apk config.xxxhdpi.apk; do
  "$ZIPALIGN" -f -p 4 "$WORK/clone_splits/$s" "$WORK/clone_splits/$s.aligned"
  "$APKSIGNER" sign --ks "$KS" --ks-pass "pass:$KS_PASS" --key-pass "pass:$KS_PASS" \
    --out "$WORK/out-clone/$s" "$WORK/clone_splits/$s.aligned" 2>/dev/null
done

# --- pack XAPKs -----------------------------------------------------------
python3 - "$XAPK_DIR" "$WORK" <<'PY'
import json, os, sys, zipfile
src_dir, work = sys.argv[1], sys.argv[2]
import glob
xapk = glob.glob(os.path.join(os.path.dirname(src_dir), "*.xapk"))[0]
z = zipfile.ZipFile(xapk)
m = json.loads(z.read("manifest.json")); icon = z.read("icon.png")

def pack(out, pkg, name, base, arm, xxx, base_name):
    d = dict(m); d["package_name"] = pkg; d["name"] = name
    if "locales_name" in d: d["locales_name"] = {k: name for k in d["locales_name"]}
    d["split_apks"] = [{"file": base_name, "id": "base"},
                       {"file": "config.arm64_v8a.apk", "id": "config.arm64_v8a"},
                       {"file": "config.xxxhdpi.apk", "id": "config.xxxhdpi"}]
    d["total_size"] = sum(os.path.getsize(p) for p in (base, arm, xxx))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zo:
        zo.writestr(base_name, open(base, "rb").read(), zipfile.ZIP_STORED)
        zo.writestr("icon.png", icon)
        zo.writestr("config.arm64_v8a.apk", open(arm, "rb").read(), zipfile.ZIP_STORED)
        zo.writestr("config.xxxhdpi.apk", open(xxx, "rb").read(), zipfile.ZIP_STORED)
        zo.writestr("manifest.json", json.dumps(d))
    print("packed", out)

pack(os.path.join(work, "Bosch-eBike-Flow-1.39.2-flowplus-samepackage.xapk"),
     "com.bosch.ebike.onebikeapp", "Flow+ Patch",
     os.path.join(work, "out", "com.bosch.ebike.onebikeapp.apk"),
     os.path.join(work, "out", "config.arm64_v8a.apk"),
     os.path.join(work, "out", "config.xxxhdpi.apk"),
     "com.bosch.ebike.onebikeapp.apk")
pack(os.path.join(work, "Bosch-eBike-Flow-1.39.2-flowplus-clone.xapk"),
     "com.meneerkrabs.ebikepatch", "Flow+ Patch",
     os.path.join(work, "out-clone", "com.meneerkrabs.ebikepatch.apk"),
     os.path.join(work, "out-clone", "config.arm64_v8a.apk"),
     os.path.join(work, "out-clone", "config.xxxhdpi.apk"),
     "com.meneerkrabs.ebikepatch.apk")
PY
echo "done: $WORK"
