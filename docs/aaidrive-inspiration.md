# Inspiratie uit meneerkrabs/AAIdrive

Bij het uitbouwen van de Flow-mod (v8 / r6) is gekeken naar de eigen AAIdrive+-fork voor BMW/MINI: https://github.com/meneerkrabs/AAIdrive

Overgenomen patronen:

| AAIdrive-onderdeel | Wat we overnamen in de Flow-mod |
|---|---|
| `notifications/NotificationParser.kt` (`navigationLines()`) | Bij navigatiemeldingen alle tekstvelden combineren: `EXTRA_TITLE`, `EXTRA_TITLE_BIG`, `EXTRA_TEXT`, `EXTRA_BIG_TEXT`, `EXTRA_TEXT_LINES`, `EXTRA_SUB_TEXT`, `EXTRA_SUMMARY_TEXT`, `EXTRA_INFO_TEXT`; regels ontdubbelen en navigatie herkennen aan pakket plus `CATEGORY_NAVIGATION` (in `FlowMediaService.collectNavLines`) |
| `notifications/NotificationParser.kt` (`SUPPRESSED_POPUP_PACKAGES`, importance) | Spotify's "een andere app bedient dit"-meldingen niet als aparte popup tonen; alerts komen uit de echte MediaSession-metadata |
| `music/MusicSessions.kt`, `music/controllers/*` | Actieve `MediaController`-sessies via `MediaSessionManager.getActiveSessions(ComponentName(nls))`, `MediaController.Callback` op metadata/playback, TransportControls en `AudioManager.dispatchMediaKeyEvent`-fallback |
| `AppSettings.kt` (`KEYS`-patroon) | Instellingen als toggles in SharedPreferences (`p200_display_prefs`: `media_enabled`, `nav_enabled`, `media_timeout`), gespiegeld in de picker-UI |
| `notifications/ReplyController.kt` / quick replies | Idee van vooraf ingestelde acties op meldingen vertaald naar primaire/secundaire alertknoppen (Play/Pause, Volgende); antwoorden komen via `FeatureStreamingAlertResponse` (16515) en worden `MEDIA_CMD`-opdrachten |
| `MusicAppDiscovery` / `GenericMusicAppController` | Generiek houden van de mediabron (niet hard vastzetten op één speler); nu Spotify en YouTube ondersteund, uitbreidbaar met andere `MediaSession`-apps |
| `docs/emulator-tests.md`, CI en releaseverificatie | Emulator-smoketests op logcat-markers (`P200MEDIA`, `P200POC`) en package-/signingcontroles vóór publicatie |

Verschil met AAIdrive: die app praat met het BMW Connected Apps-protocol en heeft een rijke head-unit-UI; onze mod draait in de Bosch Flow-app en moet het doen met de Purion 200-mogelijkheden (FeatureStreamingAlert, feature-streaming-tegels, `navigationAdvice`). De AAIdrive-patronen zijn daarom overgenomen als gedrag en datastromen, niet als UI-code.
