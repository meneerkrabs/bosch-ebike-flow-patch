# Bosch eBike Flow 1.39.2 - Flow+ patch

Lokale wijziging op de Flow APK (package `com.bosch.ebike.onebikeapp`, versie 1.39.2, versionCode 1148) waardoor de app denkt dat er een actief Flow+-abonnement is. Bedoeld voor eigen toestel, geen publieke distributie van de originele app: de releases bevatten alleen de gemodde XAPK's.

## Releases

| Bestand | Package | Gebruik |
|---|---|---|
| `Bosch-eBike-Flow-1.39.2-flowplus-clone.xapk` | `com.meneerkrabs.ebikepatch` | **Naast de originele app.** Installeert zonder de Play-versie te overschrijven. |
| `Bosch-eBike-Flow-1.39.2-flowplus-samepackage.xapk` | `com.bosch.ebike.onebikeapp` | Vervangt de originele app. Eerst origineel verwijderen (nieuwe signatuur). Play-updates werken daarna niet meer. |

Installeren:

1. XAPK in een XAPK-installer (SAI, APKPure-installer), of
2. `unzip Bosch-eBike-Flow-1.39.2-flowplus-clone.xapk -d flowpatch && adb install-multiple flowpatch/*.apk`

Bij de clone-variant blijft de Play-versie in de persoonlijke profielomgeving staan; de patch is een aparte app met naam "Flow+ Patch" in de launcher.

## Losse universele APK's (gemerged uit de splits)

Ook als gewone single APK te installeren (APKEditor 1.4.9 merge van base + arm64 + xxxhdpi, daarna opnieuw uitgelijnd en gesigneerd), in dezelfde release:

| Bestand | Package | Grootte | SHA-256 |
|---|---|---|---|
| `flowplus-clone-universal.apk` (lokaal: `Bosch-eBike-Flow-1.39.2-flowplus-clone.apk`) | `com.meneerkrabs.ebikepatch` | 99.489.565 | `2544079ea865e82dee8feffe0a7fad69816ac22de9a7e3fbf970d2edbd33b591` |
| `flowplus-samepackage-universal.apk` (lokaal: `Bosch-eBike-Flow-1.39.2-flowplus-samepackage.apk`) | `com.bosch.ebike.onebikeapp` | 99.489.565 | `9671d403f940a4e56dfa85974e0ed72c000ed8d2119642438beaac7d70145ccd` |

Bevat alle 8 arm64-v8a libs en de xxxhdpi-resources; `aapt2 dump badging` toont geen split-attributen meer, `zipalign -c -p 4` en `apksigner verify` zijn akkoord.

## Wat de patch doet

Er zit precies een smali-wijziging in (`patches/flowplus-smali.diff`), in de gemergede lambdaklasse `com.bosch.ebike.subscription.services.internal.DefaultGetAvailableOffers$invoke$1$3`, case 19 van `emit` (de mapper van `DefaultSubscriptionLocalSource.isSubscribed`):

```smali
-    sget-object p0, .../SubscriptionLocalSourceKt;->SUBSCRIPTION_STATE_KEY:...Preferences$Key;
-    invoke-virtual {p1, p0}, ...MutablePreferences;->get(...)Ljava/lang/Object;
-    move-result-object p0
-    check-cast p0, Ljava/lang/Boolean;
-    if-eqz p0, :cond_31
-    invoke-virtual {p0}, Ljava/lang/Boolean;->booleanValue()Z
-    move-result v1
-    :cond_31
-    invoke-static {v1}, Ljava/lang/Boolean;->valueOf(Z)Ljava/lang/Boolean;
-    move-result-object p0
+    sget-object p0, Ljava/lang/Boolean;->TRUE:Ljava/lang/Boolean;
```

Dus: de DataStore-key `subscriptionStateKey` uit `subscription.preferences_pb` wordt niet meer gelezen; de flow levert altijd `true`.

Gevolg in de app:

- `DefaultGetRiderSubscriptionStatus.subscriptionStatus` emit `Active` (de tak `if (isSubscribed) Active.INSTANCE`).
- `DefaultIsRiderSubscribed` -> `true`; daarmee ook `DefaultEntityConfigurationFactory.isSubscribed` (navigatie), `GetIsFlowPlusUserCondition`, `DefaultIsFlowPlusFromStore`-gerelateerde UI, de promotiekaarten en de Flow+ sales state (`GetFlowPlusSubscriptionState$Result.Active`).
- `DefaultSyncPurchasesWithRemote` mag de lokale boolean nog steeds op `false` zetten; de mapper negeert dat.

Clone-variant (`scripts/make_clone.py`): naast de smali-patch worden alleen identifiers vervangen die anders met het origineel botsen:

- `package` in de base-manifest -> `com.meneerkrabs.ebikepatch`
- de 5 provider-authorities (`bikepass.fileprovider`, `sendlogs.fileprovider`, `servicebook.fileprovider`, `helpfeedback.provider`, `androidx-startup`) en de bijbehorende const-strings in smali
- de aangepaste signature-permission `...DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`
- `package_name` in `res/raw/google_services_*.json` (de app controleert die naam bij Firebase-init; anders valt push-init terug op een foutpad)
- package-naam in de manifests van de twee config-splits (in-place UTF-16LE, gelijke lengte, daarna opnieuw uitgelijnd en gesigneerd)

## Wat het niet doet

- Geen server-side entitlements: eBike Alarm/GPS-tracking en alles wat de Bosch-backend aan een echte aankoop hangt, blijft server-afhankelijk. Alleen de client-gates vallen weg.
- Flow+ geeft geen hogere ondersteuningssnelheid. De snelheidslimiet zit in de drive unit, niet in de app. Zie `docs/speed-limit.md` voor de velden in het APK-model (`maxAssistanceSpeed`, `maximumBikeSpeedMin/Max`, `tuningDetectionIsDetected/Counter`).
- Nieuwe signatuur: de Play Store beschouwt de app als vreemde app. Een Play-abonnement kan niet meer worden verlengd/beheerd in de gemodde app, en updates via Play overschrijven de mod niet.

## Niet op toestel getest

De APK's zijn gebouwd, opnieuw gesigneerd en met `apksigner verify` en `aapt2 dump badging` gecontroleerd (package, split-namen, versie, signatuur). Er was tijdens de build geen Android-toestel/emulator aangesloten; runtime-gedrag (BLE-verbinding, login-deeplink, push) is dus niet in deze omgeving bevestigd.

Bekende aandachtspunten voor de clone-variant:

- De originele app en de clone registreren dezelfde custom schemes (`flowApp://`, `onebikeapp://`). Bij de OAuth-loginredirect kan Android een keuzemelding tonen; kies dan de patch.
- `autoVerify` App Links voor de Bosch-hosts blijven op de originele app geverifieerd; de clone krijgt die verificatie niet (andere signatuur), dus zulke https-links openen in de browser.
- De clone en het origineel hebben elk hun eigen Android-appdata; de fiets moet in de clone opnieuw gekoppeld worden.

## Herbouwen

Vereist: apktool 3.0.3, Android build-tools (aapt2, zipalign, apksigner), Python 3.

```sh
# 1. Originele XAPK downloaden (APKPure/Play) en uitpakken
mkdir work && unzip ../com.bosch.ebike.onebikeapp.xapk -d work

# 2. Base decoderen
apktool d -f -o work/base work/com.bosch.ebike.onebikeapp.apk

# 3. Flow+ patch toepassen
python3 scripts/patch_flowplus.py work/base

# 4a. Same-package variant bouwen
apktool b work/base -o work/patched_unsigned.apk
<build-tools>/zipalign -f 4 work/patched_unsigned.apk work/patched_aligned.apk
<build-tools>/apksigner sign --ks signing/flowpatch.jks --ks-pass pass:patch12345 \
  --key-pass pass:patch12345 --out work/com.bosch.ebike.onebikeapp.apk work/patched_aligned.apk
# splits (config.arm64_v8a.apk, config.xxxhdpi.apk) opnieuw zipalignen en met dezelfde sleutel signeren

# 4b. Clone variant: extra stappen
python3 scripts/make_clone.py work/base work/splits work/signing
```

`signing/flowpatch.jks` (alias `patch`, wachtwoord `patch12345`) is de patchsleutel; certificaat SHA-256 `58DB76396E60AD515BC573519E560D7F3C462C5E303010FF5D6A9AD0C04D68F0`. Houd dezelfde sleutel aan voor toekomstige builds, anders moet de same-package variant opnieuw worden geïnstalleerd en is een update over een bestaande patchinstallatie niet mogelijk.

## Release-artefacten (1.39.2)

| Bestand | Grootte | SHA-256 |
|---|---|---|
| `Bosch-eBike-Flow-1.39.2-flowplus-clone.xapk` | 125.549.719 | `92edb4b08a689534bfa6daedc84b71934366d7cf6c6caa07900c73e9654b148b` |
| `Bosch-eBike-Flow-1.39.2-flowplus-samepackage.xapk` | 125.549.709 | `29bfbe8cfcf3bd1ebfbac2431824af43595b9a9e4e555d61aa1fbd806686df01` |
