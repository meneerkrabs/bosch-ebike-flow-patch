# Bosch eBike Flow 1.39.2 - Flow+ patch + extras

Gemodde single APK van Bosch eBike Flow 1.39.2 (com.bosch.ebike.onebikeapp, versionCode 1148), arm64-v8a.

## Release

Laatste release: **v1.39.2-r2** (zie Releases).

| Asset | Package | Grootte | SHA-256 |
|---|---|---|---|
| `flowplus-clone-v2.apk` (release-naam `Bosch-eBike-Flow-1.39.2-flowplus-clone.apk`) | `com.meneerkrabs.ebikepatch` | 99.472.409 | `72d0d6edfe809446b78cc148f925c7a2f381b956dd152bdecabe9a560ec4b2a8` |
| `flowplus-samepackage-v2.apk` (release-naam `Bosch-eBike-Flow-1.39.2-flowplus-samepackage.apk`) | `com.bosch.ebike.onebikeapp` | 99.472.409 | `ff3544e1c6930c31a7221e018f67af4faf2990ecd541c20abc04565d1c893da4` |

Installeren: `adb install <apk>` of het bestand op de telefoon openen.

## Patches in v1.39.2-r2

1. **Flow+**: `DefaultGetAvailableOffers$invoke$1$3.emit` case 19 (isSubscribed-mapper) emit altijd `Boolean.TRUE`; daardoor `DefaultGetRiderSubscriptionStatus` -> `Active`, `DefaultIsRiderSubscribed` -> true, `GetFlowPlusSubscriptionState.Result.Active`.
2. **Hardwarecheck-spoof**: BCM/ConnectModule (`case 25`) en Kiox 300/500 (`BodyProgressKt$BodyProgress$1$2` classId 5) geven altijd `true`; UI-gates zoals "ConnectModule vereist"/"Kiox 300 of Kiox 500 vereist" verdwijnen.
3. **Featureflags/experimenten** (`scripts/apply_extra_patches.py`): `RidingScreenConfiguration`, `systemControllerOnboarding`, `chargingSettingsEnabled`, `TrailNavigationFullMap`, `EnhancedRouteDuration`, `ShowLocationPermissionBhu`, `HelpCenterContentId`, `mobileProdHelpCenterDomain`, `ebaHelpCenterConnectedComponent`, `hideDebugIssues`; `toExperimentAssignment` geforceerd op `EXPERIMENT_GROUP` (CoRider, ActivitySharing). `adjustToolIntegration` bewust uit omdat Adjust is uitgezet.
4. **Privacy**: Adjust SDK niet geïnitialiseerd en gedeactiveerd, Firebase Analytics/Crashlytics/Performance en screen-tracking uit (ook na consent), Mapbox turnstile/performance-telemetrie uit, productielogloglevel `WARN`.
5. **Displayconfiguratie**: de wettelijke restrictie "snelheid en vermogensindicatie op minstens één scherm" is verwijderd door `androidx.tracing.Trace.getTotalNbrSpeedSnailTiles` altijd 3 te laten teruggeven; de laatste SpeedSnail-tegel/scherm kan nu worden gewijzigd of verwijderd en de SaveRestricted/DeleteRestricted-dialogen verschijnen niet meer. Niet op de fiets getest of de displayfirmware zo'n configuratie accepteert.
6. **Crashfix Navigatie + dealer zoeken**: de oude universal clone-APK had `resources.arsc` nog op package `com.bosch.ebike.onebikeapp` terwijl het manifest `com.meneerkrabs.ebikepatch` was. Mapbox zoekt `mapbox_access_token` op via package-naam, kreeg een lege token en wierp `MapboxConfigurationException` bij het maken van een `MapView` (Navigatie-tab en dealerkaart). De nieuwe buildeerst de originele splits mergen (APKEditor), dan met apktool decoderen/renamen/rebouwen, zodat `resources.arsc` gelijk is aan het manifest. Op de Android 15 arm64-emulator geverifieerd: geen "Access token is still empty" en geen `MapboxConfigurationException` meer.

## Wat niet werkt of niet is opgenomen

- eBike Alarm/GPS-tracking en Live SoC blijven gekoppeld aan ConnectModule-hardware en backend-entitlement.
- Snelheidslimiet (25 km/h) zit in de drive unit/regioconfiguratie; alleen te wijzigen via Bosch-dealerdiagnose (zie docs/speed-limit.md).
- Debugmenu: release 1.39.2 heeft de debug-UI door R8 laten wegstrippen (alleen stub-fragmenten en preference-data over); de globale ReleaseCategory-flip is niet aangezet omdat dat de backend-omgeving/defaults omzet en productie-login/Firebase breekt.
- Flow+ trial forceren is bewust overgeslagen (overbodig: app staat al op Active).
- NIET op de telefoon/fiets getest in deze omgeving: runtime gedrag van BLE, login, en of de fiets de aangepaste displayconfiguratie accepteert. Wel op de emulator: app start, Mapbox-token wordt gevonden, geen crash in de onderzochte paden.

## Herbouwen

Vereist: apktool 3.0.3, APKEditor 1.4.9 (alleen voor de eerste merge), Android build-tools 36.0.0, Python 3.

1. Originele XAPK downloaden en splits mergen tot één APK: `java -jar APKEditor.jar m -i original.xapk -o merged.apk -f`
2. `apktool d -f -o merged_tree merged.apk`
3. Patches toepassen:
   - `python3 scripts/patch_flowplus.py merged_tree` (Flow+)
   - `python3 scripts/apply_extra_patches.py merged_tree` (flags + privacy)
   - hardware- en SpeedSnail-patches: zie de release notes; het zijn de vervangingen in `DefaultGetAvailableOffers$invoke$1$3.smali` (`:pswitch_3`, case 25), `BodyProgressKt$BodyProgress$1$2.smali` (`:pswitch_10`), en het vervangen van `getTotalNbrSpeedSnailTiles` in `smali/androidx/tracing/Trace.smali` door `const/4 v0, 0x3; return v0`.
4. `apktool b merged_tree -o patched_unsigned.apk`; `zipalign -f -p 4`; `apksigner sign --ks signing/flowpatch.jks --ks-pass pass:patch12345 --key-pass pass:patch12345 --out out.apk aligned.apk`
5. Clone: kopieer `merged_tree` naar `merged_tree_clone`, pas `scripts/make_clone.py`'s `patch_base()` toe (package, authorities, permission, google_services-json) en bouw/sign zoals in stap 4. Supplier daarna met `aapt2 dump badging` en `aapt2 dump resources` dat de package-naam in manifest en resources.arsc gelijk is.

Sleutel: `signing/flowpatch.jks` (alias `patch`, wachtwoord `patch12345`), certificaat SHA-256 `58DB76396E60AD515BC573519E560D7F3C462C5E303010FF5D6A9AD0C04D68F0`.
