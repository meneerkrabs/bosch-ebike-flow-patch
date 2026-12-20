#!/usr/bin/env python3
"""Force Flow+ subscription state to Active in a decoded apktool tree of
Bosch eBike Flow 1.39.2 (com.bosch.ebike.onebikeapp).

Usage: patch_flowplus.py <decoded_base_dir>

Modifies smali_classes3/.../DefaultGetAvailableOffers$invoke$1$3.smali:
the isSubscribed mapper (case 19 of emit) emits Boolean.TRUE instead of
reading SUBSCRIPTION_STATE_KEY from the subscription DataStore.
"""
import sys
from pathlib import Path

TARGET = Path(
    "smali_classes3/com/bosch/ebike/subscription/services/internal/"
    "DefaultGetAvailableOffers$invoke$1$3.smali"
)

OLD = """    .line 710
    .line 711
    sget-object p0, Lcom/bosch/ebike/subscription/datasources/local/SubscriptionLocalSourceKt;->SUBSCRIPTION_STATE_KEY:Landroidx/datastore/preferences/core/Preferences$Key;

    .line 712
    .line 713
    invoke-virtual {p1, p0}, Landroidx/datastore/preferences/core/MutablePreferences;->get(Landroidx/datastore/preferences/core/Preferences$Key;)Ljava/lang/Object;

    .line 714
    .line 715
    .line 716
    move-result-object p0

    .line 717
    check-cast p0, Ljava/lang/Boolean;

    .line 718
    .line 719
    if-eqz p0, :cond_31

    .line 720
    .line 721
    invoke-virtual {p0}, Ljava/lang/Boolean;->booleanValue()Z

    .line 722
    .line 723
    .line 724
    move-result v1

    .line 725
    :cond_31
    invoke-static {v1}, Ljava/lang/Boolean;->valueOf(Z)Ljava/lang/Boolean;

    .line 726
    .line 727
    .line 728
    move-result-object p0
"""

NEW = """    .line 710
    .line 711
    sget-object p0, Ljava/lang/Boolean;->TRUE:Ljava/lang/Boolean;

    .line 726
    .line 727
    .line 728
"""


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    base = Path(sys.argv[1])
    target = base / TARGET
    if not target.is_file():
        print(f"target smali not found: {target}", file=sys.stderr)
        return 1
    text = target.read_text(encoding="utf-8")
    if NEW in text:
        print("already patched")
        return 0
    if text.count(OLD) != 1:
        print("expected block not found exactly once", file=sys.stderr)
        return 1
    target.write_text(text.replace(OLD, NEW), encoding="utf-8")
    print(f"patched {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
