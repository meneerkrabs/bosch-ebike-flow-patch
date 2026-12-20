#!/usr/bin/env python3
"""Clone variant for the patched Bosch eBike Flow 1.39.2 build.

Rewrites the decoded base tree (after patch_flowplus.py) so the APK installs
next to the original Flow app instead of replacing it:

  package com.bosch.ebike.onebikeapp -> com.meneerkrabs.ebikepatch
  provider authorities / signature permission / androidx-startup authority
  package_name inside res/raw/google_services_*.json
  package name inside the binary manifests of the two config splits

The clone package name has exactly the same length (26 bytes) as the original
so the UTF-16LE manifest string inside the config splits can be replaced
byte-for-byte without touching the AXML string pool.

Usage:
  make_clone.py <decoded_base_dir> <original_splits_dir> <out_splits_dir>
"""
import os
import sys
import zipfile
from pathlib import Path

OLD_PKG = "com.bosch.ebike.onebikeapp"
NEW_PKG = "com.meneerkrabs.ebikepatch"
assert len(OLD_PKG) == len(NEW_PKG) == 26

# original authority -> clone authority
AUTHORITIES = {
    "com.bosch.ebike.bikepass.fileprovider": NEW_PKG + ".bikepass.fileprovider",
    "com.bosch.ebike.sendlogs.fileprovider": NEW_PKG + ".sendlogs.fileprovider",
    "com.bosch.ebike.servicebook.fileprovider": NEW_PKG + ".servicebook.fileprovider",
    "com.bosch.ebike.helpfeedback.provider": NEW_PKG + ".helpfeedback.provider",
}


def patch_base(base: Path) -> None:
    manifest = base / "AndroidManifest.xml"
    s = manifest.read_text(encoding="utf-8")
    s = s.replace(f'package="{OLD_PKG}"', f'package="{NEW_PKG}"', 1)
    s = s.replace(
        f"{OLD_PKG}.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION",
        f"{NEW_PKG}.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION",
    )
    s = s.replace(f"{OLD_PKG}.androidx-startup", f"{NEW_PKG}.androidx-startup")
    for old, new in AUTHORITIES.items():
        s = s.replace(old, new)
    manifest.write_text(s, encoding="utf-8")

    # const-string authorities in smali
    for root, _, files in os.walk(base):
        if os.sep + "build" in root:
            continue
        for f in files:
            if not f.endswith(".smali"):
                continue
            p = Path(root) / f
            t = p.read_text(encoding="utf-8")
            o = t
            for old, new in AUTHORITIES.items():
                t = t.replace(f'"{old}"', f'"{new}"')
            if t != o:
                p.write_text(t, encoding="utf-8")
                print("patched smali", p)

    # google-services raw json: runtime initializer matches package_name
    raw = base / "res" / "raw"
    for jf in sorted(raw.glob("google_services_*.json")):
        t = jf.read_text(encoding="utf-8")
        t2 = t.replace(f'"package_name": "{OLD_PKG}"', f'"package_name": "{NEW_PKG}"')
        t2 = t2.replace(f'"package_name":"{OLD_PKG}"', f'"package_name":"{NEW_PKG}"')
        if t != t2:
            jf.write_text(t2, encoding="utf-8")
            print("patched", jf)


def patch_splits(splits_dir: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    old16 = OLD_PKG.encode("utf-16le")
    new16 = NEW_PKG.encode("utf-16le")
    for name in ("config.arm64_v8a.apk", "config.xxxhdpi.apk"):
        src = splits_dir / name
        if not src.is_file():
            print(f"missing split {src}", file=sys.stderr)
            sys.exit(1)
        dst = out_dir / name
        zin = zipfile.ZipFile(src)
        with zipfile.ZipFile(dst, "w") as zout:
            for info in zin.infolist():
                data = zin.read(info.filename)
                if info.filename == "AndroidManifest.xml":
                    n = data.count(old16)
                    if n != 1:
                        print(f"{name}: expected 1 UTF-16 package name, got {n}", file=sys.stderr)
                        sys.exit(1)
                    data = data.replace(old16, new16)
                zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                zi.compress_type = info.compress_type
                zi.external_attr = info.external_attr
                zi.internal_attr = info.internal_attr
                zi.create_system = info.create_system
                zi.extra = b""
                zout.writestr(zi, data)
        zin.close()
        print("wrote", dst)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    patch_base(Path(sys.argv[1]))
    patch_splits(Path(sys.argv[2]), Path(sys.argv[3]))
