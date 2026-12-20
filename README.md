# Bosch eBike Flow 1.39.2 - Flow+ patch + extras

Gemodde single APK van Bosch eBike Flow 1.39.2 (com.bosch.ebike.onebikeapp, versionCode 1148), arm64-v8a.

## Release

Laatste release: **v1.39.2-r12** (zie Releases).

| Asset | Package | Grootte | SHA-256 |
|---|---|---|---|
| `poc-v14-clone.apk` | `com.meneerkrabs.ebikepatch` | 99.603.668 | `11f17a75fd1660f351ccdff0cf3e35dae663e4afad001b6cc8891bcd1324d3fd` |
| `poc-v14-samepackage.apk` | `com.bosch.ebike.onebikeapp` | 99.603.668 | `4a900acaa14fa835b505862a92a16d78b75ef618ec4875f5fb6ad0a0defd0dad` |

Oudere releases: r2 (`flowplus-*-v2.apk`), r3 (`poc-v3-full-*.apk`), r4 (`poc-v5-*.apk`), r5 (`poc-v7-*.apk`), r6 (`poc-v8-*.apk`), r7 (`poc-v9-*.apk`), r8 (`poc-v10-*.apk`), r9 (`poc-v11-*.apk`), r10 (`poc-v12-*.apk`), r11 (`poc-v13-*.apk`).

Installeren: `adb install <apk>` of het bestand op de telefoon openen.

## Patches in v1.39.2-r2

1. **Flow+**: `DefaultGetAvailableOffers$invoke$1$3.emit` case 19 (isSubscribed-mapper) emit altijd `Boolean.TRUE`; daardoor `DefaultGetRiderSubscriptionStatus` -> `Active`, `DefaultIsRiderSubscribed` -> true, `GetFlowPlusSubscriptionState.Result.Active`.
2. **Hardwarecheck-spoof**: BCM/ConnectModule (`case 25`) en Kiox 300/500 (`BodyProgressKt$BodyProgress$1$2` classId 5) geven altijd `true`; UI-gates zoals "ConnectModule vereist"/"Kiox 300 of Kiox 500 vereist" verdwijnen.
3. **Featureflags/experimenten** (`scripts/apply_extra_patches.py`): `RidingScreenConfiguration`, `systemControllerOnboarding`, `chargingSettingsEnabled`, `TrailNavigationFullMap`, `EnhancedRouteDuration`, `ShowLocationPermissionBhu`, `HelpCenterContentId`, `mobileProdHelpCenterDomain`, `ebaHelpCenterConnectedComponent`, `hideDebugIssues`; `toExperimentAssignment` geforceerd op `EXPERIMENT_GROUP` (CoRider, ActivitySharing). `adjustToolIntegration` bewust uit omdat Adjust is uitgezet.
4. **Privacy**: Adjust SDK niet geïnitialiseerd en gedeactiveerd, Firebase Analytics/Crashlytics/Performance en screen-tracking uit (ook na consent), Mapbox turnstile/performance-telemetrie uit, productielogloglevel `WARN`.
5. **Displayconfiguratie**: de wettelijke restrictie "snelheid en vermogensindicatie op minstens één scherm" is verwijderd door `androidx.tracing.Trace.getTotalNbrSpeedSnailTiles` altijd 3 te laten teruggeven; de laatste SpeedSnail-tegel/scherm kan nu worden gewijzigd of verwijderd en de SaveRestricted/DeleteRestricted-dialogen verschijnen niet meer. Niet op de fiets getest of de displayfirmware zo'n configuratie accepteert.
6. **Crashfix Navigatie + dealer zoeken**: de oude universal clone-APK had `resources.arsc` nog op package `com.bosch.ebike.onebikeapp` terwijl het manifest `com.meneerkrabs.ebikepatch` was. Mapbox zoekt `mapbox_access_token` op via package-naam, kreeg een lege token en wierp `MapboxConfigurationException` bij het maken van een `MapView` (Navigatie-tab en dealerkaart). De nieuwe buildeerst de originele splits mergen (APKEditor), dan met apktool decoderen/renamen/rebouwen, zodat `resources.arsc` gelijk is aan het manifest. Op de Android 15 arm64-emulator geverifieerd: geen "Access token is still empty" en geen `MapboxConfigurationException` meer.

## Aanvullingen in r12 (v14: alles downloaden + metadata-export)

- Firmware-scherm heeft nu knoppen **"Download alles"** en **"Exporteer metadata"**. "Download alles" haalt elk pakket uit alle update sets op en bewaart ze als `<fileHash>.ucf` (of `<productCode>_<versie>.ucf` als de hash ontbreekt) in `Android/data/com.meneerkrabs.ebikepatch/files/Download/`; daarnaast wordt daar `update-set-metadata.json` geschreven met per update set alle entries: `softwareType`, `productCode`, `partNumber`, `serialNumber`, `softwareVersion`, `fileSizeBytes`, `fileHash`, `pki`, `downloadUrl`, `savedAs` en release notes.
- De metadata-export gebeurt ook automatisch na "Zoek updates", zodat je zonder downloads al kunt zien welke firmware- en bootloader-entries de backend teruggeeft.
- Emulator geverifieerd: beide knoppen aanwezig; automatische metadata-export schrijft `update-set-metadata.json` (zonder login/fiets met de "Geen fiets gevonden"-melding); geen crash.
- Handig voor de volgende stap: op de telefoon staat de map onder Android/data; via `adb pull /sdcard/Android/data/com.meneerkrabs.ebikepatch/files/Download/` haal je alle `.ucf`-bestanden plus de JSON in één keer naar de Mac.

## Aanvullingen in r11 (v13: firmware-scherm in de app)

- Het firmware-downloadscherm is niet langer een apart launcher-icoon maar zit **in de app**: bovenaan "Flow geluiden" (bereikbaar via Flow → Instellingen → Aanpassing → "Flow geluiden") staat nu een knop **"Firmware-updates"** die `FirmwareDownloadActivity` opent; de launcher-entry is verwijderd en de activity is niet-exported.
- Emulator geverifieerd: knop "Firmware-updates" aanwezig in de picker; tikken opent `com.meneerkrabs.ebikepatch.firmware.FirmwareDownloadActivity` als top-resumed activity; geen crash; toont "Firmware downloaden", "Zoek updates", "Terug" en de melding "Geen fiets gevonden: koppel eerst een fiets in de Flow-app.".

## Aanvullingen in r10 (v12: firmware-downloadscherm)

- **Firmware downloaden** (`com.meneerkrabs.ebikepatch.firmware.FirmwareDownloadActivity`, extra `classes9.dex`, eigen launcher-icoon "Firmware downloaden"): gebruikt de bestaande Flow-login en het gekoppelde fietsprofiel om `POST /bikes/{bikeId}/update-sets` aan te roepen, toont per update-set de firmware- en bootloader-entries (productCode, partNumber, versie, grootte, hash, release-opmerkingen, download-URL) en heeft per entry `Download` (opslaan in de app-map, `Accept: application/octet-stream`) en `Kopieer URL`. Zonder login/gekoppelde fiets toont het scherm een duidelijke melding; op de emulator geverifieerd: activity start zonder crash en toont "Firmware downloaden", "Zoek updates", "Terug" en de melding "Geen fiets gevonden: koppel eerst een fiets in de Flow-app.".
- Met een ingelogde Flow-account haalt het scherm de Purion 200 (BRC3800) firmware-URL's op zodra de backend een update-set voor de fiets uitgeeft.

## Aanvullingen in r9 (v11: rechtenpaneel + async emulator-CI)

- **Rechtenpaneel** bovenaan de picker: statusregels voor `Meldingen-toegang`, `POST_NOTIFICATIONS`, `BLUETOOTH_SCAN`, `BLUETOOTH_CONNECT`, `ACCESS_FINE_LOCATION`, `ACCESS_BACKGROUND_LOCATION` en `CAMERA`, met OK/ONTBREEKT; rode waarschuwing als meldingen-toegang ontbreekt; knoppen `Open Meldingen-toegang`, `Open App-info (Beperkte instellingen)`, `Vraag rechten aan` en `Herlaad status`. Media-testacties (Spotify/YouTube, play/pause, volgende) worden geblokkeerd tot meldingen-toegang aanwezig is. Op de emulator geverifieerd: status flipt naar ONTBREEKT na `disallow_listener` en terug naar OK na `allow_listener`.
- **Async emulator-CI** (los van release): `.github/workflows/emulator-ci.yml` met `workflow_dispatch` (`release_tag`, `asset_name`), wekelijkse cron en push op `ci/**`; macOS-14 arm64-runner met Android 15 AOSP-emulator; downloadt een release-APK, bouwt de mock-apps (Organic Maps, Google Maps, Spotify, YouTube, WhatsApp, Signal) en draait `ci/emulator_ci.sh` met 58 assertions over UI-secties, navigatie, media, berichten, Negative-listener-test, fake button, spellen, dashboard, Teletekst en morse. Logs en uiautomator-dumps gaan als artifact omhoog.
- Lokaal is `ci/emulator_ci.sh` tegen `poc-v11-clone.apk` op de emulator gedraaid: exit 0, 58 PASS, 0 FAIL (Maps/YouTube-mocks overgeslagen omdat die systeempackages in het Play-image staan; de CI gebruikt AOSP waar ze wel installeren).

## Aanvullingen in r8 (v10: spellen, teletekst, morse, dashboard, Signal/WhatsApp, Home Assistant)

- **Spellen**: Tetris (10×16, SRS, 194 tests), Pac-Man (15×6, 2216 checks), Chrome-Dino-runner (263 checks) en Snake (1424 checks) in de picker onder "Spellen"; `FlowContentReceiver` (classes8.dex) draait de spellus op een HandlerThread en stuurt elke tick een 6×15-tegel via `com.bosch.ebike.P200_TILE` (l0..l5, standaard tileId 63501). Besturing via `BikeButtonBridge` (`RemoteControl.buttonEvent` 8258 → `BIKE_BUTTON`-broadcast, PLUS/MINUS/ENTER/MODE, plus dynamische knopcontrole 8370) en via de picker-knoppen; testactie `com.bosch.ebike.P200_FAKE_BUTTON`.
- **Teletekst**: `TeletekstEngine` haalt `teletekst-data.nos.nl/json?p=<pagina>` op, decodeert 25×40 en herverpakt naar stukjes van 6×15; picker-sectie "Teletekst" met pagina, vorige/volgende pagina en stuk (861+ tests).
- **Morse licht**: `MorseEngine` (tijdlijn in ms, 1116 asserts) en `FlowContentReceiver` schakelt de drive-unitlamp via `MessageBus.driveUnit.bikeLight` (adres 6172, `BooleanMessage` write via `WritableDataPoint.write-WPwdCS8$default`) met stop/herstel; picker-sectie "Morse licht" (tekst, eenheid 60..2000 ms, SOS, stop).
- **Dashboard**: 1s-tegel met tijd, datum, telefoonaccu en laatst gekozen spel.
- **WhatsApp & Signal**: `FlowMediaService` leest berichten van `com.whatsapp`, `com.whatsapp.w4b` en `org.thoughtcrime.securesms`, toont afzender+bericht als alert met "Antwoord"/"OK", en stuurt het standaardantwoord (`reply_text`) via RemoteInput/PendingIntent terug; schakelaar en antwoordtekst in picker-sectie "Berichten".
- **Home Assistant**: webhook-URL in `p200_ha_prefs`, picker-sectie "Home Assistant" (URL, events-schakelaar, testknop); `FlowContentReceiver` POST JSON `{"event":"…","source":"bosch-ebike-flow-mod"}` naar de webhook (5s timeout).
- Emulator: nieuwe picker-secties zichtbaar; Snake start/stop, dashboard, Teletekst pagina 100 (9 stukken), fake PLUS-knop en morse-test E draaiden zonder crash; 0 FATAL EXCEPTION. Echte fietschecks (BLE, knoppen, weergave, lamp bij 6172, RemoteInput-antwoord) staan nog open.

## Aanpassing in r7 (v9)

- De rij **"Flow geluiden"** staat niet meer onder Profiel → "Service & contact", maar in het nieuwe eBike-instellingenscherm onder de sectie **"Aanpassing"** (`CustomizationSection` in `smali/coil/util/-FileSystems.smali`); de oude ProfileScreenKt-injectie is verwijderd. Flow → Instellingen (eBike-instellingen) → Aanpassing → "Flow geluiden".
- Verder identiek aan r6 (FlowMediaService, Spotify/YouTube/navigatie, alertknoppen, picker, profielvrij).

## Aanvullingen in r6 (v8, mediaservice + weergave-instellingen)

- **`FlowMediaService`** (`classes7.dex`): NotificationListenerService die Google Maps/Organic Maps/OsmAnd-navigatiemeldingen parseert naar navigatie-advies (`P200_TEXT` mode 1, wissen bij verwijderen) en Spotify/YouTube-sessies uitleest via `MediaSessionManager`/`MediaController` (titel, artiest, playstatus) en als `FeatureStreamingAlert` naar de Purion 200 stuurt (`P200_ALERT`, korte label Spotify/YouTube, 60-byte tekst, time-out). Navigatie-tekstvelden worden verzameld zoals in AAIdrive's `NotificationParser.navigationLines()` (`EXTRA_TITLE`, `EXTRA_TITLE_BIG`, `EXTRA_TEXT`, `EXTRA_BIG_TEXT`, `EXTRA_TEXT_LINES`, `EXTRA_SUB_TEXT`, `EXTRA_SUMMARY_TEXT`, `EXTRA_INFO_TEXT`), ontdubbeld en aan pakket plus `CATEGORY_NAVIGATION` herkend.
- **Mediabeheer**: primaire/secundaire alertknoppen (Play/Pause, Volgende) en een hook in `BhuAlertResponseRegistrar$provider$1.onWrite` die `FeatureStreamingAlertResponse` (16515) afvangt en voor onze alert-id's een `MEDIA_CMD`-broadcast (`playpause`/`next`/`timeout`) stuurt. `MEDIA_CMD` wordt afgehandeld via `FlowMediaService` (MediaController TransportControls, fallback mediakeys). Testactie `com.bosch.ebike.P200_FAKE_RESPONSE` simuleert een knopdruk.
- **Picker-UI**: sectie **"Weergave (Spotify / YouTube / navigatie)"** met schakelaars `media_enabled`/`nav_enabled` en `media_timeout` in SharedPreferences `p200_display_prefs`, plus testknoppen voor Spotify-melding, YouTube-melding, navigatie (`120 m rechtsaf`), play/pause en volgende.
- **Oude NavNotificationListener**-manifestentry verwijderd zodat navigatie niet dubbel gestuurd wordt; de nieuwe `FlowMediaService` neemt dit over (manifest-entry met `BIND_NOTIFICATION_LISTENER_SERVICE`, exported).
- **AAIdrive-inspiratie**: zie `docs/aaidrive-inspiration.md`.
- Emulator: listener gekoppeld, picker toont de nieuwe sectie, `MEDIA_CMD`/`ALERT_RESPONSE`/`MEDIA_CMD_SENT` en `ALERT_SHOW btn1=Play/Pause btn2=Volgende` in logcat, geen crashes. Nog niet op de fiets getest: echte BLE-weergave, echte Spotify/YouTube/Maps-meldingen, fysieke 16515-knopdruk en same-package runtime.

## Aanvullingen in r3 t/m r5 (Purion 200 PoC)

- **Displaytekst/pijlen** (`P200Poc`): L1 `MobileApp.navigationAdvice` (icoon 38 rechts, 44 links, 68 rechtdoor, 59 U-turn), L2 `GenericText` (8842), L3 `FeatureStreamingTileContent` (8380), capability-probe 8374; `NavNotificationListener` leest Google Maps/Organic Maps/OsmAnd-meldingen.
- **Custom buzzermelodie-PoC**: `P200ToneReceiver` stuurt `PlaySound{pattern=CUSTOM, customPattern=Tones}` naar `RemoteControl.playSound` (8841), max 10 tonen; preset `starwars7`. Diagnostiek toont het echte antwoord van de fiets en kan ook ingebouwde patronen en drive-unit `SoundRequest` (4249) testen.
- **Geluiden-picker**: in-app rij **"Flow geluiden"** onder Flow → Profiel → "Service & contact" (plus los launcher-icoon) met presets (Star Wars-fanfare, Imperial March, keygen-arpeggio's, jingles), Test/Stop, eigen-noten-editor (Hz/ms) en "Speel bij vergrendelen"; lock-hook in `DefaultUnlockService$propagateUnlockResultOnSystemUnlocked$3`.
- **Verbindingsdiagnostiek**: picker toont `Verbinding: pkg=… pid=… linkUp=…` uit `BluetoothGateway.isLinkUp()` en of de originele Play-app draait.
- **L4 FeatureStreamingAlert** (v7): broadcast `com.bosch.ebike.P200_ALERT` en picker-knop "Test popup (FeatureStreamingAlert)" bouwen via Koin `BhuAlertRegistrar.show(...)` een banner/popup met korte/lange tekst, icoon, timeout en hide (timeout 0), ids vanaf 777001. Zie `docs/external-protocol-notes.md` voor de onderbouwing.
- **On-bike observaties**: drive-unit `SoundRequest` UNLOCK/LOCK gaf `FAIL DENIED`; `NO_ROUTE_FOUND` als de app geen actieve BLE-link heeft. Zie `docs/external-protocol-notes.md`.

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
