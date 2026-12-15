# Pisten: Gelände-Kanäle und Gewichtung (Gruppe 4, AP 4.3), Stand 14.12.2026

Entscheidung Laurin (14.12.): Bei den Pisten erst das Modell verbessern. Nur wenn das nicht reicht, die Pisten aus amtlichen Daten übernehmen.

## Neu

- `skripte/09_gelaende.py`: Höhe und Hangneigung aus dem Copernicus DEM GLO-30 (frei, offener AWS-Bucket), bilinear auf das Landsat-Gitter (30 m) und das Sentinel-2-Gitter (10 m) der Label-Raster gebracht. Ausgabe `<daten>/gelaende/Gelaende_{landsat30m,s2_10m}.tif` (Höhe in m, Neigung in 0,1°). Lauf ca. 30 s.
- `06_kacheln.py --gelaende`: hängt Höhe und Neigung als 2 Kanäle an (Landsat 14, Sentinel-2 22 Kanäle).
- `07_unet_training.py --gewicht-exponent`: Klassengewicht = 1/Anteil^Exponent (Standard 0,5 wie bisher). Die Helligkeits-Augmentierung wirkt nur noch auf die Spektralkanäle.
- `08_vorhersage.py`: Vorhersage ganzer Bilder. Gelände-Kanäle werden automatisch ergänzt, wenn das Modell sie hat.

## Test an Landsat (CPU, 30 Epochen, Training 2025)

| Lauf | Prüfsatz | Precision Piste | Recall Piste | F1 Piste | Macro-F1 | OA |
|---|---|---|---|---|---|---|
| Basis (13.12.) | 2025 Validierung | 0,06 | 0,03 | 0,04 | 0,685 | 0,888 |
| Basis | 2018 Validierungsblöcke | 0,00 | 0,00 | 0,00 | 0,685 | 0,870 |
| A: + Gelände | 2025 Validierung | 0,09 | 0,27 | 0,14 | **0,716** | 0,882 |
| A: + Gelände | 2018 Validierungsblöcke | 0,04 | 0,21 | 0,07 | 0,699 | 0,854 |
| B: + Gelände, Gewicht 1/Anteil | 2025 Validierung | 0,06 | 0,68 | 0,11 | 0,637 | 0,812 |
| B: + Gelände, Gewicht 1/Anteil | 2018 Validierungsblöcke | 0,04 | 0,55 | 0,08 | 0,630 | 0,785 |

Einschätzung:

- Das Gelände hilft. Der Macro-F1 steigt leicht, und das Modell findet erstmals einen Teil der Pisten (Recall 0,2–0,27). Die Precision bleibt aber sehr niedrig: Es markiert viel zu viele Flächen in passender Höhe und Neigung als Piste.
- Die stärkere Gewichtung (B) verschlechtert alles. Sie wird verworfen, der Standard bleibt bei 0,5.
- **Bei Landsat bleiben Pisten auch mit Gelände unbrauchbar** (F1 0,07 im Prüfjahr 2018). Ein 30-m-Pixel ist für 30–80 m breite Pisten zu grob.
- Offen ist, ob Sentinel-2 mit Gelände reicht (bisher Pisten-F1 0,43 / 0,29 ohne Gelände). Das klärt der nächste Lauf am Uni-Rechner (`s2_lauf2`).

## Folgerung (Vorschlag, noch nicht entschieden)

Für 1990, 2000 und 2010 kann das U-Net die Pisten voraussichtlich nicht liefern. Dafür bräuchte es eine andere Quelle, zum Beispiel:

- die historische Ausdehnung der Skigebiete aus Lift-Baujahren,
- Pistenflächen auf Orthofotos (Südtirol 1989/90, 1999; Tirol ab 1999),

jeweils als dokumentierte Abweichung vom Antrag. Die übrigen Klassen liefert weiterhin das U-Net.
