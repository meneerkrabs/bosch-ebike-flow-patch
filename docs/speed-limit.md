# Snelheidslimiet: wat wel en niet in de Flow-app zit

Vraag: kan dezelfde Flow+-patch de fiets ook sneller laten ondersteunen dan de normale limiet?

Kort: nee. De 25 km/h zit in de drive unit (motor), niet in de app. De patch verandert daar niets aan.

## Wat in het APK-model (1.39.2) zit

In het Room-model en de domeinmodellen van de app staat de snelheidsklasse als eigenschap van de fiets/drive unit, niet als schrijfbare instelling:

- `DriveUnit.regionalSpeedConfiguration` (kolom in tabel `DriveUnit`, type `RegionalSpeedConfiguration`)
- `DriveUnit.maxAssistanceSpeed`, `DriveUnit.ibdMaxAssistanceSpeed` (beide `REAL`, uit de fiets gelezen)
- `DriveUnit.isSpeedPedelec`
- `DriveUnit.tuningDetectionIsDetected`, `DriveUnit.tuningDetectionCounter`
- `AssistMode.maximumBikeSpeedMin` / `maximumBikeSpeedMax` / `maximumBikeSpeedUserValue` / `maximumBikeSpeedDefaultValue` / `maximumBikeSpeedIsUserAdjusted`

De enum `com.bosch.ebike.appcore.bike.model.components.RegionalSpeedConfiguration` bevat de regioklassen:

```
Unspecified, EuropeAustralia25Kmh, UsaCanadaNewZeeland20Mph, Japan24Kmh,
SouthKorea25Kmh, Taiwan25Kmh, Europe45Kmh, Usa28Mph, EuropeAthlete25Kmh,
UsaAthlete20mph, SouthAfrica25Kmh, NewZealand45Kmh
```

In de code wordt `regionalSpeedConfiguration` alleen *gelezen* uit de fiets (flow `regionalSpeedConfigurationFlow` in `readers/driveunit/RegioSpeedConfigurationKt`); er is geen schrijfpad, MCSP-commando of Flow-instelling die die waarde naar de drive unit schrijft. De app toont en gebruikt wat de fiets meldt; de drive unit bepaalt de ondersteuningsafsnijding.

De Flow-instelbare modusaanpassingen (assistance, dynamiek, koppel, max. snelheid) worden begrensd door de min/max-waarden die de fiets per assistentiemodus meelevert (`AssistMode.Adjustments`). `AssistModeDetailViewModel` stuurt alleen `userValue`-waarden binnen die grenzen via `SetAssistModeParams` naar de fiets. Daarom kan de app (en dus ook deze Flow+-patch) geen hogere maximumsnelheid forceren dan de drive unit toestaat.

## Wat het forumtopic zegt, en wat de APK daaraan bevestigt

In het topic "Is it possible to unlock/hack the speed limit on the new Bosch motor?" (emtbforums.com/threads/...48514/) beschrijft een poster dat de limiet een regioconfiguratie in de drive unit is, die met Bosch-dealerdiagnosesoftware van EU (25 km/h) naar US (20 mph ≈ 32 km/h) te zetten zou zijn, en dat Speedbox-achtige chips op Smart System worden gedetecteerd (twee detecties, daarna limp mode/permanente beperking).

De APK bevestigt het eerste deel van het model: de regioklassen bestaan als aparte enum-waarden (25/28 mph/45 km/h-varianten), en de app leest ze alleen. Bosch's eigen diagnosegereedschap is niet in deze APK aanwezig; of een dealer die waarde daadwerkelijk kan omzetten en of dat op Gen 4/Gen 5 zonder gevolgen blijft, is niet uit de APK te verifiëren en is in dit project niet uitgevoerd. Het tweede deel (tuningdetectie) is wél in het APK-model zichtbaar: de drive unit rapporteert `tuningDetection` met `isDetected` en `counter`.

Praktisch: via de Flow-app of een aangepaste Flow-APK is de limiet niet te verhogen. De enige route die het forum noemt is een dealer/werkplaats met Bosch-diagnose die de regiowaarde wijzigt (met alle juridische en garantieconsequenties van dien buiten de EU-instelling); dat is geen onderdeel van deze patch.
