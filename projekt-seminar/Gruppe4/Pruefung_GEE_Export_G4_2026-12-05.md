# Prüfung GEE-Export Gruppe 4 (AP 4.2)

Stand 05.12.2026 · Drive-Ordner „G4_GEE_Export" (25 Dateien) · erstellt mit Claude

## Kurz gesagt

- **Ja, das sind die offiziellen Daten.** Earth Engine (GEE) hostet nur eine Kopie: Landsat kommt unverändert von der USGS (Collection 2, Level 2 = atmosphärenkorrigierte Bodenreflexion), Sentinel-2 von ESA/Copernicus (Level 2A, mit dem ESA-Programm Sen2Cor gerechnet). Selbst gerechnet hat nur euer Skript: Wolken ausmaskiert und je Jahreszeit den Median (mittleren Wert) mehrerer Aufnahmen gebildet.
- **Vollständig für Laurins Teil (GEE):** Alle Stichjahre, beide Sensoren, Sommer und Winter, CORINE, Höhenmodell (DEM) und GHSL sind da.
- **Geöffnet und in Ordnung:** CORINE, GHSL und DEM (richtige Projektion, Gebiet ganz abgedeckt, plausible Werte).
- **Nicht geöffnet:** Die Landsat- (60–80 MB) und Sentinel-2-Dateien (je ca. 1 GB) waren für den Download hier zu groß. Die Dateigrößen sprechen gegen große Lücken. Prüfskript liegt bereit (siehe unten).
- **Fünf Punkte vor dem Training klären:** NoData = 0, Gitter leicht versetzt, Landsat-Bilder mischen drei Jahre, Sentinel-2 Winter 2018 auf Lücken prüfen, Sensorunterschied Landsat 5 ↔ 8/9.

## Was im Drive liegt

Exportiert mit `Gruppe4/skripte/G4_Satellitenbilder_GEE.js` (Dateinamen passen zu diesem Skript, nicht zu `01_gee_export.py`). Sentinel-2 am 01.12., alles andere am 05.12. (09:30–09:54 Uhr UTC).

| Datei | Anzahl | Größe | Inhalt |
| --- | --- | --- | --- |
| Landsat_JJJJ_sommer/winter.tif | 10 (1990, 2000, 2010, 2018, 2025 × 2) | 59–81 MB | 30 m, 6 Bänder (Blau, Grün, Rot, NIR, SWIR1, SWIR2), Reflexion × 10.000 |
| S2_JJJJ_sommer/winter.tif | 4 (2018, 2025 × 2) | 1,02–1,11 GB | 10 m, 10 Bänder (B2–B8, B8A, B11, B12), Reflexion × 10.000 |
| CORINE_JJJJ.tif | 5 (1990, 2000, 2006, 2012, 2018) | ca. 100 KB | 100 m, Landbedeckungsklassen (3-stelliger Code) |
| GHSL_JJJJ.tif | 5 (1990, 2000, 2010, 2020, 2025) | ca. 90 KB | 100 m, bebaute Fläche in m² je Pixel (0–10.000) |
| DEM_GLO30.tif | 1 | 10 MB | 30 m, Höhe in m (243–3.738 m) |

## Vollständigkeit gegen Plan und Antrag

| Vorgabe | Stand | Bewertung |
| --- | --- | --- |
| Stichjahre 1990/2000/2010/2018/2025 (2018 statt 2020, entschieden 25.11.) | Landsat alle 5, S2 2018 + 2025 | passt |
| Landsat und Sentinel-2 getrennt | getrennte Dateien | passt |
| Sommer (1. Aug.) und Winter (1. März) | je Jahr beide | passt |
| CORINE als Backup + Vergleich 2000–2018 | 1990–2018, alle 5 Stände | passt |
| Copernicus DEM | GLO-30 (aktuelle Version 2024_1) | passt |
| GHSL zum Vergleich | 1990–2025 | passt (2025 ist hochgerechnet) |
| WSF zum Vergleich (Antrag) | nicht im Drive | gehört laut Aufteilung nicht zu Laurins GEE-Teil, bei Ben/Yufei nachfragen |
| Gebiet + 1 km Puffer | Rechteck 10,388–11,255° O, 46,553–47,254° N deckt den Puffer ganz ab | passt |

Nicht Teil des GEE-Exports (andere Aufgaben): OSM (Ben), INVEKOS, Realnutzungskarte, Orthofotos, Gletscher.

## Herkunft: Sind das die offiziellen Daten?

| GEE-Sammlung | Herkunft | Verarbeitungsstufe | Hinweise |
| --- | --- | --- | --- |
| LANDSAT/LT05/C02/T1_L2 (1990, 2000, 2010) | USGS | Level 2 Bodenreflexion (LEDAPS) | Tier 1 = beste Lagegenauigkeit; Daten bis 11/2011 |
| LANDSAT/LE07/C02/T1_L2 (nur 2000) | USGS | Level 2 | nur bis 2002 genutzt, also ohne den Streifenfehler (SLC-off ab Mai 2003) |
| LANDSAT/LC08 + LC09/C02/T1_L2 (2018, 2025) | USGS | Level 2 (LaSRC) | Landsat 9 erst ab Ende 2021, 2018 also nur Landsat 8 |
| COPERNICUS/S2_SR_HARMONIZED (2018, 2025) | ESA/Copernicus | Level 2A (Sen2Cor) | „harmonized" = der Werte-Versatz von +1.000 bei Szenen ab 25.01.2022 ist herausgerechnet, 2018 und 2025 sind vergleichbar |
| GOOGLE/CLOUD_SCORE_PLUS (Wolkenmaske S2) | Google | Wolkenwahrscheinlichkeit | Schwelle 0,6 entspricht der Google-Empfehlung |
| COPERNICUS/CORINE/V20/100m | Copernicus (EEA) | fertige Karte | |
| COPERNICUS/DEM/GLO30_2024_1 | Copernicus | fertiges Höhenmodell | |
| JRC/GHSL/P2023A/GHS_BUILT_S | EU-JRC | fertige Karte | |

- Skalierung stimmt: Landsat × 0,0000275 − 0,2 (USGS-Vorgabe), Sentinel-2 ÷ 10.000; beides als Reflexion × 10.000 gespeichert.
- Sentinel-2 Level 2A gibt es in GEE ab 28.03.2017. Für 2017/18 warnt GEE, dass die Abdeckung „nicht global" ist. Für 2018 also prüfen, ob das Gebiet ganz gefüllt ist (die Dateigröße spricht dafür).
- Kein Landsat 7 nach 2003 im Export, also keine Streifenlücken.

## Qualität

**Geprüft (Dateien geöffnet):**

- CORINE, GHSL: EPSG:25832, 100 m, 679 × 795 Pixel, Ursprung 605.000 / 5.235.900, keine Lücken.
- CORINE 1990: 3,9 % des Rechtecks ohne Daten (Code 999), ein Streifen am Westrand in der Schweiz. Im Untersuchungsgebiet 0 %, im 1-km-Puffer 0,2 %. Unproblematisch.
- CORINE 1990 weicht methodisch von den späteren Ständen ab (z. B. Wiesen/Weiden 321: 14,6 % 1990, 19,2 % 2000). Für Vergleiche ab 2000 nutzen, 1990 nur vorsichtig.
- DEM: 30 m, 243–3.738 m (243 m = Etschtal bei Meran), lückenlos.
- GHSL: Siedlungsanteil steigt plausibel (bebaute Pixel 5,4 % 1990 → 6,8 % 2025).

**Nicht geöffnet (zu groß für den Download hier), nur über die Dateigröße abgeschätzt:**

- Unkomprimiert hätte ein Landsat-Bild ca. 72 MB, ein Sentinel-2-Bild ca. 1.078 MB. Die Dateien sind fast so groß. Leere Flächen würden die Datei deutlich kleiner machen, große Lücken sind also unwahrscheinlich. Am kleinsten sind Landsat 2018 Sommer (59 MB) und 2000 Sommer (62 MB), dort am ehesten kleine Lücken.

**Problematisch bzw. vor dem Training beachten:**

1. **NoData = 0 ohne Kennung.** Earth Engine schreibt ausmaskierte Pixel (Wolken, Lücken) als 0 in alle Bänder, die Datei sagt das aber nicht. Beim Einlesen Pixel mit 0 in allen Bändern als „keine Daten" behandeln.
2. **Gitter leicht versetzt.** DEM (und vermutlich Landsat) beginnen bei x = 605.010, CORINE/GHSL bei 605.000 (das JS-Skript nutzt kein gemeinsames Gitter, anders als `01_gee_export.py`). Beim Kacheln alles auf ein Gitter umrechnen (z. B. `gdalwarp -tap`).
3. **Landsat-Bilder mischen drei Jahre.** Das Skript nimmt das Fenster ±20 Tage um den Stichtag im Stichjahr **und** im Jahr davor und danach. „Landsat 2025" enthält also 2024–2026, „1990" 1989–1991. Bei Abständen von 7–10 Jahren vertretbar, aber im Methodenteil erwähnen. Sentinel-2 nutzt nur das Stichjahr.
4. **Sentinel-2 Winter 2018** hatte laut Szenenabfrage (25.11.) nur 3 wolkenarme Tage. Das Skript hat (anders als geplant) nicht auf 2019 ausgewichen. Auf Lücken prüfen.
5. **Sensorunterschied.** Landsat 5/7 und Landsat 8/9 messen leicht unterschiedliche Wellenlängen. Weil das Landsat-Modell an 2018/2025 (Landsat 8/9) lernt und auf 1990–2010 (Landsat 5) angewendet wird, ist eine Angleichung sinnvoll (z. B. Roy et al. 2016) oder mindestens ein Test, wie stark sich die Werte unterscheiden.

Kleinere Punkte: Die 20-m-Bänder von Sentinel-2 sind beim Export auf 10 m vergrößert (gleiche Werte in 2 × 2 Pixeln). Winterbilder sind Mediane über mehrere Tage, die Schneegrenze ist also gemittelt. Die Konsole im Code-Editor zeigte je Bild „Aufnahmen" und „Abdeckung" – diese Zahlen ins Datenprotokoll übernehmen.

## Empfehlung

- [ ] Landsat- und Sentinel-2-Dateien auf den Uni-Rechner (/mnt/data1/G4_Landnutzung/01_roh/) oder auf den Mac laden und `Gruppe4/skripte/02_pruefe_export.py` laufen lassen. Es zeigt je Datei Projektion, Gitter, Wertebereiche, Anteil ohne Daten und Anteil sehr heller Pixel (Schnee oder Wolkenreste).
- [ ] Ab ca. 10 % „ohne Daten" im Gebiet das Bild neu exportieren (Fenster vergrößern, bei S2 Winter 2018 auf März 2019 ausweichen).
- [ ] Beim Kacheln: 0 als NoData, ein gemeinsames Gitter, Sensorangleichung Landsat testen.
- [ ] Konsolenwerte (Aufnahmen, Abdeckung) und die Methode (Median, ±20 Tage, Landsat ±1 Jahr) ins Datenprotokoll.
- [ ] WSF bei Ben/Yufei abfragen.

## Quellen

- GEE-Katalog Sentinel-2 SR Harmonized: https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED
- GEE-Katalog Landsat 5 C2 L2: https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LT05_C02_T1_L2
- USGS, Skalierung Level-2-Produkte: https://usgs.gov/faqs/how-do-i-use-scale-factor-landsat-level-2-science-products
- USGS, Collection 2 Surface Reflectance: https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-reflectance
