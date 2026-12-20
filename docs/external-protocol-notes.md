# Externe BES3/Flow-projecten en protocolbevindingen

Overzicht van publieke GitHub-projecten rond Bosch Smart System / eBike Flow en wat we daaruit overnemen. Geraadpleegd op 2026-12-20.

## Projecten

| Repo | Wat het is | Relevantie |
|---|---|---|
| `radiohound/bosch-smart-system-ble` | Reverse-engineered BLE-interface van het Bosch Smart System, met docs over transport, velden, navigatie/feature-streaming (`NAV-PROTOCOL.md`) en een toegankelijkheidsmatrix per adres/transport/verb | Hoog: beschrijft het `FeatureStreamingAlert`-banner, de turn card, kaarttegels, iconen en antwoorden; hun geluidsresultaat is negatief |
| `rweijnen/bosch-bes3-reader` | Read-only diagnose over WebUSB/Node USB, adreslijst en enkele opt-in writes | Naslag voor BES3-adressen en componentinventaris |
| `RobbyPee/Bosch-Smart-System-Ebike-Garmin-Android` | Android-app die BLE-berichten van het smart system analyseert | Analyse/inzicht in berichten |
| `marq24/ha-bosch-ebike-flow`, `alexmv/ha-bosch-ebike-flow`, `gboulvin/gladys-bosch-ebike-flow` | Home Assistant-integraties via de Flow-cloud-API | Clouddata, geen display/fiets-aansturing |
| `digitalhen/bike-bar` | macOS-menubalk + dashboard voor Flow-data | Clouddata |
| `partymola/bosch-flow-mcp`, `clementdevos/bosch-ebike-smartsystem-stats` | MCP-server / statistiekdashboard via Flow-API | Clouddata |
| `namegz/plex-ebike` | Plexamp-bediening in het Flow Ride Screen met de stock LED Remote | Idee voor eigen content op het telefoonscherm |
| `KoenVdH/Tuning-Bosch-Smart-System-with-Rim-magnet` | Snelheidsontgrendeling via rim-magnet (hardware) | Niet onze softwarepatch |
| `meneerkrabs/bosch-ebike-flow-patch` | Deze repo: APK-patch van Flow 1.39.2 | Enige APK-mod in dit overzicht |

## Kernpunten uit `radiohound/bosch-smart-system-ble` (NAV-PROTOCOL)

- Het `FeatureStreamingAlert`-bericht (`MobileApp.featureStreamingAlert`, adres 16514) is een volledige banner/popup: `alert_id`, `alert_template` (DEFAULT/CENTERED/DEFAULT_PLUS_HORIZONTAL_ICON/BANNER_ICON_LEFT), korte en lange strings, `icon_ids`, optionele primaire/secundaire knop en `timeout` (seconden, 0 = verbergen). Antwoorden komen terug via `featureStreamingAlertResponse` (16515): `PRIMARY_BUTTON_PRESSED`, `SECONDARY_BUTTON_PRESSED`, `TIMEOUT`, en fouttypen.
- Bij hen is een eigen alert met tekst en icoon op een Kiox 300 daadwerkelijk gerenderd ("HELLO"); interactief menu-kiezen gaf `OptionResponse{optionGroupId, optionId}` terug.
- Iconen: `WARNING` (1) en `LOCATOR` (89) renderen; `NAVIGATION` (91) gaf `ICON_ERROR`. De iconensubset verschilt per display, dus dit moet per toestel getest worden.
- Geluid is negatief/conclusief: een volledig gerenderde alert gaf geen piep; de Kiox 300 heeft geen buzzer. Hun `PLAY_SOUND` gaf `NO_ROUTE` en `BUZZER` gaf `DENIED`.
- Er is een certificaatmuur voor sommige adressen (statisch adresfilter in de gateway), maar volgens de correctie in hun docs is `DISPLAY_GENERIC_TEXT` daar niet door geblokkeerd.

## Onze eigen on-bike resultaten (2026-12-20)

- Zonder actieve verbinding in de gemodde app geeft de `BluetoothGateway` `NO_ROUTE_FOUND` (link down).
- Op de Batavus Altura CP (Bosch Active Line Plus smart system + Purion 200) gaven de drive-unit `SoundRequest`-testknoppen (`UNLOCK`/`LOCK`, adres 4249) `FAIL DENIED`: het verzoek komt aan maar de fiets weigert het.
- De Purion 200-handleiding zegt dat de **drive unit** de lock-toon (één piep) en unlock-tonen (twee piepjes) geeft; de speaker zit dus in het frame bij de motor.
- Custom `Tones` worden in `PayloadKt` alleen geaccepteerd op `RemoteControlAddresses.PLAY_SOUND` (8841) en `HeadUnitAddresses.PLAY_SOUND` (3373); de drive unit (4249) accepteert alleen `SoundRequest` met vaste `SoundTypeEnum` en `repetitions`. Een Star Wars-melodie via de drive unit is daarmee niet mogelijk via het protocol.
- Conclusie geluid: via de app lijkt custom buzzergeluid op deze fiets een dood spoor; de drive unit weigert `SoundRequest`, en de Purion 200-kant is nog niet bevestigd.

## Vervolg in de app

- L4-pad toegevoegd in v1.39.2-r5: de `FeatureStreamingAlert`-route (banner/popup met korte tekst, icoon en timeout) vanuit de bestaande Flow-provider, met een testknop in de picker en broadcast `com.bosch.ebike.P200_ALERT`.
- Te testen op de Purion 200: of de banner/popup daar rendert, welke iconen geaccepteerd worden en of knoppenantwoorden terugkomen.
