#!/usr/bin/env python3
"""Extra client patches for Bosch eBike Flow 1.39.2 (beyond the Flow+ patch).

Applies to a decoded apktool tree (base_smali):
  1. Feature flags / experiments / ride-screen configuration
  2. Privacy: Adjust, Firebase Analytics/Crashlytics/Perf, Mapbox telemetry, log level

Usage: apply_extra_patches.py <decoded_base_dir>
Idempotent: exits 0 if every patch is already present.
"""
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def patch_exact(base: Path, rel: str, old: str, new: str, label: str) -> None:
    p = base / rel
    t = p.read_text(encoding="utf-8")
    if new in t and old not in t:
        print(f"skip (already applied): {label}")
        return
    n = t.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected 1 occurrence in {rel}, found {n}")
    p.write_text(t.replace(old, new, 1), encoding="utf-8")
    print(f"patched: {label}")


def insert_after_method_locals(base: Path, rel: str, method_line: str, insert_lines: list[str], label: str) -> None:
    p = base / rel
    t = p.read_text(encoding="utf-8")
    lines = t.split("\n")
    start = None
    for i, l in enumerate(lines):
        if l.startswith(".method") and method_line in l:
            start = i
            break
    if start is None:
        raise SystemExit(f"{label}: method not found in {rel}: {method_line}")
    # find .locals within the method
    for j in range(start, min(len(lines), start + 12)):
        if lines[j].strip().startswith(".locals"):
            if insert_lines[0] in lines[j + 1:j + 4]:
                print(f"skip (already applied): {label}")
                return
            lines[j + 1:j + 1] = insert_lines
            p.write_text("\n".join(lines), encoding="utf-8")
            print(f"patched: {label}")
            return
    raise SystemExit(f"{label}: .locals not found in {rel}")


# ---------------------------------------------------------------------------
# 1. feature flags / experiments
# ---------------------------------------------------------------------------
FLAG_KEYS = [
    # UI / experimental + behaviour keys known to the app (all except adjustToolIntegration,
    # which stays off because the Adjust SDK is disabled by the privacy patches)
    "RidingScreenConfiguration",
    "systemControllerOnboarding",
    "chargingSettingsEnabled",
    "TrailNavigationFullMap",
    "EnhancedRouteDuration",
    "ShowLocationPermissionBhu",
    "HelpCenterContentId",
    "mobileProdHelpCenterDomain",
    "ebaHelpCenterConnectedComponent",
    "hideDebugIssues",
]


def patch_feature_flags(base: Path) -> None:
    rel = "smali_classes3/com/bosch/ebike/configuration/production/featureflags/BuildConfig.smali"
    p = base / rel
    t = p.read_text(encoding="utf-8")
    if '"RidingScreenConfiguration"' in t:
        print("skip (already applied): feature flag keys")
    else:
        anchor = '    invoke-virtual {v0, v1}, Ljava/util/AbstractCollection;->add(Ljava/lang/Object;)Z\n'
        # anchor after the kmpCloudDataSource add
        idx = t.find('const-string v1, "kmpCloudDataSource"')
        if idx < 0:
            raise SystemExit("feature flags: kmpCloudDataSource anchor not found")
        add_idx = t.find(anchor, idx)
        if add_idx < 0:
            raise SystemExit("feature flags: add anchor not found")
        block = "".join(
            f'\n    const-string v1, "{k}"\n    invoke-virtual {{v0, v1}}, Ljava/util/AbstractCollection;->add(Ljava/lang/Object;)Z\n'
            for k in FLAG_KEYS
        )
        end = add_idx + len(anchor)
        t = t[:end] + block + t[end:]
        p.write_text(t, encoding="utf-8")
        print("patched: feature flag keys")

    # C: force ExperimentAssignment -> EXPERIMENT_GROUP
    rel2 = "smali_classes3/com/bosch/ebike/experiment/internal/DefaultExperimentService.smali"
    p2 = base / rel2
    t2 = p2.read_text(encoding="utf-8")
    sig = ".method public static toExperimentAssignment(Ljava/lang/Boolean;)Lcom/bosch/ebike/experiment/api/ExperimentAssignment;"
    s = t2.find(sig)
    if s < 0:
        raise SystemExit("toExperimentAssignment method not found")
    e = t2.find(".end method", s)
    if e < 0:
        raise SystemExit("toExperimentAssignment end not found")
    new_method = (
        sig + "\n"
        "    .locals 1\n\n"
        "    sget-object v0, Lcom/bosch/ebike/experiment/api/ExperimentAssignment;->EXPERIMENT_GROUP:Lcom/bosch/ebike/experiment/api/ExperimentAssignment;\n\n"
        "    return-object v0\n"
    )
    if t2[s:e] == new_method:
        print("skip (already applied): toExperimentAssignment")
        return
    p2.write_text(t2[:s] + new_method + t2[e:], encoding="utf-8")
    print("patched: toExperimentAssignment")


# ---------------------------------------------------------------------------
# 2. privacy: Adjust, Firebase, Mapbox, logs
# ---------------------------------------------------------------------------
def patch_privacy(base: Path) -> None:
    S3 = "smali_classes3"
    S4 = "smali_classes4"

    # P1a Adjust never initialized
    patch_exact(base, f"{S3}/com/bosch/ebike/riding/views/RidingViewKt$RidingView$2$1.smali",
                "    invoke-static {v2}, Lcom/adjust/sdk/Adjust;->onCreate(Lcom/adjust/sdk/AdjustConfig;)V",
                "    nop",
                "P1a Adjust.onCreate -> nop")

    # P1b force setEnabled(false)
    patch_exact(base, f"{S3}/com/bosch/ebike/home/views/home/HomeViewModel$isBikePaired$2.smali",
                "    :cond_13\n    invoke-static {p0}, Lcom/adjust/sdk/Adjust;->setEnabled(Z)V",
                "    :cond_13\n    const/4 p0, 0x0\n    invoke-static {p0}, Lcom/adjust/sdk/Adjust;->setEnabled(Z)V",
                "P1b Adjust.setEnabled(false)")

    # P1c logAdjust no-op
    insert_after_method_locals(base, "smali/com/bosch/ebike/analytics/adjust/DefaultAdjustAnalyticsTracking.smali",
                               "public static logAdjust(", ["    return-void"], "P1c logAdjust return-void")

    # P1d lifecycle callbacks nop
    rel = "smali/com/bosch/ebike/adjust/initializer/DefaultAdjustInitializer$AdjustLifecycleCallbacks.smali"
    patch_exact(base, rel, "    invoke-static {}, Lcom/adjust/sdk/Adjust;->onPause()V", "    nop", "P1d onPause -> nop")
    patch_exact(base, rel, "    invoke-static {}, Lcom/adjust/sdk/Adjust;->onResume()V", "    nop", "P1d onResume -> nop")

    # P2a force LegalConsent.granted false in MapViewModel consent applier
    rel = f"{S3}/com/bosch/ebike/map/MapViewModel$onEvent$1.smali"
    patch_exact(base, rel,
                "    iget-boolean v1, v0, Lcom/bosch/ebike/termsandconditions/services/LegalConsentService$LegalConsent;->granted:Z",
                "    const/4 v1, 0x0",
                "P2a consent granted -> v1 false")
    patch_exact(base, rel,
                "    iget-boolean v0, v0, Lcom/bosch/ebike/termsandconditions/services/LegalConsentService$LegalConsent;->granted:Z",
                "    const/4 v0, 0x0",
                "P2a consent granted -> v0 false (FCM bigquery flag)")

    # P2b analytics/logging wrappers no-op
    insert_after_method_locals(base, f"{S3}/com/bosch/ebike/analytics/firebase/internal/FirebaseAnalyticsTracking.smali",
                               "public final log(", ["    return-void"], "P2b FirebaseAnalyticsTracking.log")
    insert_after_method_locals(base, f"{S3}/com/bosch/ebike/analytics/firebase/internal/FirebaseAnalyticsTracking.smali",
                               "public final setUserProperty(", ["    return-void"], "P2b FirebaseAnalyticsTracking.setUserProperty")
    insert_after_method_locals(base, f"{S3}/com/bosch/ebike/analytics/firebase/internal/DefaultScreenTracking.smali",
                               "public final invoke(", ["    return-void"], "P2b DefaultScreenTracking.invoke")
    insert_after_method_locals(base, f"{S3}/com/bosch/ebike/firebase/initializer/internal/DefaultFirebase.smali",
                               "public static setAnalyticsUserProperty(", ["    return-void"], "P2b DefaultFirebase.setAnalyticsUserProperty")

    # P3a Mapbox telemetry
    rel = f"{S4}/com/mapbox/maps/module/telemetry/MapTelemetryImpl.smali"
    insert_after_method_locals(base, rel, "public onAppUserTurnstileEvent()", ["    return-void"], "P3a onAppUserTurnstileEvent")
    insert_after_method_locals(base, rel, "public onPerformanceEvent(", ["    return-void"], "P3a onPerformanceEvent")
    insert_after_method_locals(base, rel, "private final enableTelemetryCollection(Z)", ["    const/4 p1, 0x0"], "P3a enableTelemetryCollection false")

    # P4 production log level DEBUG -> WARN
    patch_exact(base, f"{S3}/com/bosch/ebike/logging/LoggingSettings$Defaults$Production.smali",
                "    sget-object v0, Lcom/bosch/ebike/logging/LogLevel;->DEBUG:Lcom/bosch/ebike/logging/LogLevel;",
                "    sget-object v0, Lcom/bosch/ebike/logging/LogLevel;->WARN:Lcom/bosch/ebike/logging/LogLevel;",
                "P4 production log level WARN")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    base_dir = Path(sys.argv[1])
    patch_feature_flags(base_dir)
    patch_privacy(base_dir)
