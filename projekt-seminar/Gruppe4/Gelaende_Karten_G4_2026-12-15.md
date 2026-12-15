# Gelände-Kanäle am Uni-Rechner und erste Landnutzungskarten (Gruppe 4, AP 4.3), Stand 15.12.2026

Fortsetzung von `Training_UNet_G4_2026-12-14.md` (lauf1 ohne Gelände) und `Pisten_Gelaende_G4_2026-12-14.md` (Gelände-Test mit Landsat auf CPU).

## Ergebnis

- **Sentinel-2:** Mit Gelände findet das Modell mehr Pisten, vor allem im Prüfjahr 2018 (Recall 0,23 → 0,37, F1 0,29 → 0,35). 2025 bleibt das Pisten-F1 gleich (0,43). Macro-F1 und OA ändern sich kaum, die übrigen Klassen etwas: 2018 verliert Acker/Sonderkulturen 0,06 F1, Siedlung und Wald bleiben fast gleich. Für die Karten nehme ich `s2_lauf2_gelaende`.
- **Landsat:** Der Lauf mit Gelände bricht nach 21 Epochen ab, das beste Modell stammt aus Epoche 6, und Pisten erkennt er gar nicht. Er ist schlechter als lauf1 und taugt nicht als Test für das Gelände (Erklärung unten). Für die Karten nehme ich `landsat_lauf1`.
- **Karten:** Pisten sind in keiner Karte als Fläche verwendbar. Sentinel-2 2025 zeigt 41,7 km² Piste, das Label nur 18,0 km². Landsat gibt für 1990 bis 2010 Pisten aus, obwohl es dafür keine Pisten-Labels gibt und die Precision gegen die Labels von 2018/2025 nahe 0 liegt. Die anderen fünf Klassen sind als Zwischenstand brauchbar.

## Läufe

Daten: `03_kacheln_gelaende` (bis auf die Kanäle Höhe und Neigung identisch mit `03_kacheln`; geprüft wurden Index und Normierung, dazu 420 Stichprobenkacheln). Alle übrigen Einstellungen wie lauf1 (60 Epochen, Batch 16, lr 0,001, Geduld 15, Gewicht 1/√Anteil, Seed 42, CPU). Startskript `04_modelle/starte_lauf2_gelaende.sh`.

| Lauf | Kanäle | Epochen | bestes Modell | Rechenzeit |
|---|---|---|---|---|
| s2_lauf1 | 20 | 60 | Epoche 50 | 90 min |
| s2_lauf2_gelaende | 22 | 60 | Epoche 52 | 84 min |
| landsat_lauf1 | 12 | 32 (Abbruch) | Epoche 17 | 5 min |
| landsat_lauf2_gelaende | 14 | 21 (Abbruch) | Epoche 6 | 3 min |

## Pisten: ohne und mit Gelände

| Sensor | Prüfsatz | Lauf | Precision | Recall | F1 | Pisten laut Modell (Label 2,6 km²) |
|---|---|---|---|---|---|---|
| Sentinel-2 | 2025 Validierung | lauf1 | 0,372 | 0,501 | 0,427 | 3,5 km² |
| Sentinel-2 | 2025 Validierung | lauf2 Gelände | 0,357 | 0,538 | 0,429 | 3,9 km² |
| Sentinel-2 | 2018 Validierung | lauf1 | 0,379 | 0,232 | 0,288 | 1,6 km² |
| Sentinel-2 | 2018 Validierung | lauf2 Gelände | 0,326 | 0,370 | 0,347 | 3,0 km² |
| Landsat | 2025 Validierung | lauf1 | 0,042 | 0,027 | 0,033 | 1,7 km² |
| Landsat | 2025 Validierung | lauf2 Gelände | 0,000 | 0,000 | 0,000 | 0 km² |
| Landsat | 2018 Validierung | lauf1 | 0,001 | 0,000 | 0,000 | 1,7 km² |
| Landsat | 2018 Validierung | lauf2 Gelände | 0,000 | 0,000 | 0,000 | 0 km² |

Sentinel-2, Pixel mit Pisten-Label, Vorhersage in %:

| Prüfsatz | Lauf | Piste | Grünland | Sonstiges | Wald | Siedlung |
|---|---|---|---|---|---|---|
| 2025 Validierung | lauf1 | 50,1 | 28,4 | 16,6 | 4,2 | 0,6 |
| 2025 Validierung | lauf2 Gelände | 53,8 | 23,5 | 19,5 | 2,4 | 0,8 |
| 2018 Validierung | lauf1 | 23,2 | 32,2 | 38,8 | 5,4 | 0,4 |
| 2018 Validierung | lauf2 Gelände | 37,0 | 24,6 | 34,9 | 2,6 | 0,8 |

Mit Gelände verwechselt Sentinel-2 Pisten seltener mit Grünland. Die falschen Pisten liegen weiter vor allem auf Sonstiges (38–42 %) und Grünland (19–23 %).

- Das Gelände hilft vor allem bei der Übertragung auf ein anderes Jahr: Höhe und Neigung ändern sich nicht, das Bild 2018 schon.
- Der Gewinn 2018 (+0,06 F1) ist nicht viel größer als die Schwankung zwischen Epochen (Pisten-F1 0,34–0,43 in den letzten zehn Epochen von lauf2). Es gibt nur einen Lauf je Variante, das Ergebnis ist also ein Hinweis und kein Beweis.

## Alle Klassen

F1 je Klasse, Macro-F1, OA (L1 = lauf1, L2 = lauf2 mit Gelände):

| Klasse | S2 2025 L1 | S2 2025 L2 | S2 2018 L1 | S2 2018 L2 | LS 2025 L1 | LS 2025 L2 | LS 2018 L1 | LS 2018 L2 |
|---|---|---|---|---|---|---|---|---|
| Piste/Planierung | 0,427 | 0,429 | 0,288 | 0,347 | 0,033 | 0,000 | 0,000 | 0,000 |
| Siedlung/Verkehr | 0,721 | 0,721 | 0,676 | 0,671 | 0,685 | 0,648 | 0,710 | 0,663 |
| Grünland | 0,875 | 0,876 | 0,820 | 0,828 | 0,832 | 0,835 | 0,809 | 0,808 |
| Wald/Gebüsch | 0,929 | 0,928 | 0,903 | 0,905 | 0,902 | 0,902 | 0,891 | 0,892 |
| Sonstiges | 0,942 | 0,941 | 0,927 | 0,931 | 0,933 | 0,936 | 0,916 | 0,920 |
| Acker/Sonderkulturen | 0,850 | 0,829 | 0,783 | 0,726 | 0,745 | 0,778 | 0,813 | 0,786 |
| **Macro-F1** | **0,791** | **0,787** | **0,733** | **0,735** | **0,688** | **0,683** | **0,690** | **0,678** |
| **OA** | **0,908** | **0,906** | **0,879** | **0,879** | **0,880** | **0,883** | **0,866** | **0,868** |

„2018 alle Blöcke“ (enthält Trainingsflächen): Sentinel-2 Macro-F1 0,695 → 0,727, Pisten-F1 0,205 → 0,305; Landsat 0,644 → 0,629.

### Warum der Landsat-Lauf mit Gelände nichts aussagt

Die Lernrate folgt einem OneCycle-Plan über 60 Epochen und steigt in den ersten Epochen erst an. Das beste Modell stammt aus Epoche 6. Danach wird der Macro-F1 auf den nur 111 Validierungskacheln nicht mehr besser, und nach 15 Epochen bricht das Training ab, noch bevor die Lernrate gesunken ist. Pisten lernt das Modell bis dahin nicht (F1 höchstens 0,02). Im CPU-Test vom 14.12. mit 30 festen Epochen erreichte Landsat mit Gelände Pisten-Recall 0,21–0,27. Ein fairer Landsat-Vergleich bräuchte also mehr Geduld (z. B. `--geduld 60`) oder mehrere Seeds.

## Karten (Skript 08)

Ausgabe: `/mnt/data1/G4_Landnutzung/05_karten/<lauf>/` mit `Karte_<sensor>_<jahr>.tif` (Band 1 Klasse, Band 2 Sicherheit), `Flaechen_<sensor>.csv` und `Abgleich_<sensor>.csv`. Gebiet: `G4_Gemeinden_25832.shp` (33 Gemeinden, 2.951 km², keine Datenlücken im Gebiet). Startskript `05_karten/starte_karten.sh`. Rechenzeit: Landsat ca. 9 s je Jahr, Sentinel-2 ca. 2 min je Jahr.

Anteile der Klassen in % der Gebietsfläche (`modell/Klassenanteile_Karten_2026-12-15.csv`):

| Klasse | LS 1990 | LS 2000 | LS 2010 | LS 2018 | LS 2025 | S2 2018 | S2 2025 |
|---|---|---|---|---|---|---|---|
| Piste/Planierung ⚠ | 0,52 | 0,09 | 0,20 | 0,45 | 0,10 | 0,61 | 1,41 |
| Siedlung/Verkehr | 0,83 | 1,06 | 1,27 | 1,48 | 1,70 | 2,08 | 1,94 |
| Grünland | 34,27 | 32,35 | 31,46 | 28,86 | 29,40 | 26,27 | 29,06 |
| Wald/Gebüsch | 24,63 | 25,88 | 28,01 | 29,16 | 30,19 | 30,19 | 29,92 |
| Sonstiges | 39,03 | 39,90 | 38,07 | 39,17 | 37,48 | 39,35 | 36,25 |
| Acker/Sonderkulturen | 0,73 | 0,72 | 0,99 | 0,89 | 1,12 | 1,50 | 1,42 |

1 % entspricht 29,5 km².

Einschätzung:

- **Pisten (⚠) nicht als Flächenbilanz verwenden.** Laut Label gibt es im Gebiet 2018 wie 2025 rund 18 km² Piste (0,6 %). Sentinel-2 trifft 2018 zufällig die Gesamtfläche (18,1 km²), findet aber nur gut ein Drittel der Pistenpixel (Abgleich mit Label: Precision 0,36, Recall 0,35). 2025 markiert es 41,7 km², mehr als doppelt so viel wie im Label. Der Sprung von 0,61 auf 1,41 % ist ein Modellfehler und keine Veränderung. Landsat schwankt ohne erkennbaren Verlauf (0,09–0,52 %); seine Pistenpixel stimmen fast nie mit dem Label überein (Precision 0,004 für 2018, 0,065 für 2025).
- **Landsat-Zeitreihe der übrigen Klassen:** Wald nimmt von 1990 bis 2025 stetig zu (24,6 → 30,2 %, etwa +165 km²), Grünland ab (34,3 → 29,4 %), Siedlung wächst (0,8 → 1,7 %). Das passt zur Fragestellung (Almaufgabe, Verbuschung, Siedlungswachstum), ist aber noch nicht abgesichert: Das Modell wurde nur mit 2025 trainiert, die älteren Bilder wurden angeglichen, und für 1990–2010 gibt es nur grobe CORINE-Labels zur Kontrolle (Macro-F1 0,63–0,79 ohne Pisten).
- **Sensoren nicht mischen:** 2018 und 2025 unterscheiden sich die beiden Sensoren um bis zu 2,6 Prozentpunkte (Grünland 2018: Landsat 28,9 %, Sentinel-2 26,3 %). Veränderungen deshalb nur innerhalb eines Sensors ablesen; für 1990 → 2025 nur Landsat.
- Der Abgleich der ganzen Karte mit dem Label (`Abgleich_*.csv`) enthält die Trainingsflächen und ist deshalb zu gut; die Prüfwerte oben gelten.

## Folgerungen und nächste Schritte

1. Sentinel-2 mit Gelände ist der beste Stand für 2018/2025. Die Pisten bleiben aber auch damit für Flächenbilanzen zu ungenau (F1 0,35 im Prüfjahr, 2025 mehr als doppelt so viel Fläche wie im Label).
2. Damit steht die Folgerung aus `Pisten_Gelaende_G4_2026-12-14.md` noch klarer: Pisten aus einer anderen Quelle übernehmen, mindestens für 1990–2010, wahrscheinlich auch für 2018/2025. Das wäre als Abweichung vom Antrag zu dokumentieren; die Entscheidung steht noch aus.
3. Optional: Landsat mit Gelände und `--geduld 60` wiederholen (ca. 10 min), damit der Landsat-Vergleich fair ist.
4. AP 4.4: Übergangsmatrix 1990 → 2025 aus den Landsat-Karten für die fünf Klassen ohne Pisten.

## Dateien im Repo

- `modell/s2_lauf2_gelaende_2026-12-14/`, `modell/landsat_lauf2_gelaende_2026-12-14/`: Kennzahlen, Konfusionsmatrizen, Verlauf, Einstellungen.
- `modell/landsat_lauf1_2026-12-13/`: wie oben (bisher nicht im Repo, Basis für den Vergleich).
- `Flaechen_*.csv` und `Abgleich_*.csv` liegen im Ordner des Modells, mit dem die Karte gerechnet wurde.
- `modell/Klassenanteile_Karten_2026-12-15.csv`: Tabelle oben in Langform (km², %, mittlere Sicherheit).
- Modelle (`.pt`) und Karten (`.tif`) nur auf dem Uni-Rechner.

## Technischer Hinweis Uni-Rechner

In `venv_unet` fehlen `rasterio` und `geopandas`. 09 und 06 liefen deshalb mit Miniconda-Base, 08 mit dem neuen `/mnt/data1/G4_Landnutzung/venv_karten` (torch 2.15 CPU, rasterio 1.5, geopandas 1.2). Für dieses venv müssen `PROJ_DATA`, `GDAL_DATA` und `GDAL_DRIVER_PATH` (aus Miniconda gesetzt) leer sein, sonst erkennt rasterio das Koordinatensystem nicht. `starte_karten.sh` macht das schon.
