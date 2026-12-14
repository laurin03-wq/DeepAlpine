# Kacheln und U-Net-Training (Gruppe 4, AP 4.3), Stand 13.12.2026

Skripte: `Gruppe4/skripte/06_kacheln.py`, `Gruppe4/skripte/07_unet_training.py`

## Ablauf am Uni-Rechner

1. **Daten hochladen** (vom Mac `Land-San Daten/`): `labels/` und `landsat_angeglichen/` nach `/mnt/data1/G4_Landnutzung/01_roh/`. Dort liegen schon `landsat/` und `sentinel2/`.
2. **Umgebung**: `pip install torch rasterio geopandas pandas` (oder conda). GPU prüfen: `nvidia-smi` und `python -c "import torch; print(torch.cuda.is_available())"`.
3. **Kacheln** (ca. 1 min für Landsat, länger für Sentinel-2):
   ```
   python projekt-seminar/Gruppe4/skripte/06_kacheln.py --daten /mnt/data1/G4_Landnutzung/01_roh \
       --aus /mnt/data1/G4_Landnutzung/03_kacheln --nur-bloecke 5      # erst Test
   python projekt-seminar/Gruppe4/skripte/06_kacheln.py --daten /mnt/data1/G4_Landnutzung/01_roh \
       --aus /mnt/data1/G4_Landnutzung/03_kacheln                      # dann alles
   ```
4. **Training** (Sentinel-2 zuerst, dann Landsat; mit `nohup … &` starten, damit es weiterläuft):
   ```
   python projekt-seminar/Gruppe4/skripte/07_unet_training.py --kacheln /mnt/data1/G4_Landnutzung/03_kacheln \
       --sensor s2 --aus /mnt/data1/G4_Landnutzung/04_modelle/s2_lauf1
   python projekt-seminar/Gruppe4/skripte/07_unet_training.py --kacheln /mnt/data1/G4_Landnutzung/03_kacheln \
       --sensor landsat --aus /mnt/data1/G4_Landnutzung/04_modelle/landsat_lauf1
   ```
   Wichtige Schalter: `--epochen` (60), `--batch` (16), `--lr` (0,001), `--basis` (32 Filter), `--geduld` (15).
5. **Ergebnis** je Lauf: `kennzahlen.csv` (Precision, Recall, F1, IoU je Klasse und Prüfsatz), `konfusion_*.csv`, `verlauf.csv`, `modell_bestes.pt`.

## Kacheln (Skript 06)

- Je Stichjahr Sommer und Winter gestapelt: Landsat 12 Kanäle (1990–2010 angeglichen), Sentinel-2 20 Kanäle (2018, 2025).
- Kacheln liegen ganz in einem 5-km-Block. Landsat 64 × 64 px, Sentinel-2 128 × 128 px. In Trainingsblöcken überlappen sie zur Hälfte, in Validierungsblöcken nicht.
- Kacheln mit mehr als 50 % Klasse 0 entfallen; Pixel ohne Bilddaten werden 0.
- Normierung (Mittel/Std je Kanal) aus den Trainingskacheln 2025.
- Test hier mit Landsat: 2025 ergibt 1.434 Trainings- und 111 Validierungskacheln (537 MB für alle 5 Jahre).

## Training (Skript 07)

- U-Net (4 Ebenen, BatchNorm, 32 Startfilter), Verlust Kreuzentropie mit `ignore_index=0` und Klassengewichten 1/√Anteil (Pisten und Acker/Sonderkulturen etwa 6- bis 7-mal stärker als Wald).
- Augmentierung: Drehen/Spiegeln; bei Landsat zusätzlich Helligkeit je Kanal ±10 % (robuster gegen Sensorunterschiede).
- Bestes Modell nach Macro-F1 auf den Validierungsblöcken 2025; Abbruch, wenn es 15 Epochen nicht besser wird.
- Prüfsätze: 2025 Validierung · 2018 Validierungsblöcke (Prüfjahr, räumlich und zeitlich unabhängig) · 2018 alle Blöcke · bei Landsat 1990/2000/2010 Validierungsblöcke (nur grobe CORINE-Labels, als Hinweis).

## Erster Landsat-Lauf (hier auf CPU, als Basiswert)

Training mit Landsat 2025 (1.434 Kacheln), 30 Epochen, ca. 13 min auf CPU, bestes Modell aus Epoche 23. Ergebnisse in `Gruppe4/modell/landsat_cpu_2026-12-13/` (`kennzahlen.csv`, Konfusionsmatrizen, Verlauf; das Modell `modell_bestes.pt` mit 30 MB nur in den Projektdateien, nicht im Repo).

F1 je Klasse:

| Prüfsatz | Piste | Siedlung | Grünland | Wald | Sonstiges | Acker/Sonderk. | Macro-F1 | OA |
|---|---|---|---|---|---|---|---|---|
| 2025 Validierung | 0,04 | 0,63 | 0,85 | 0,91 | 0,94 | 0,76 | 0,69 | 0,89 |
| 2018 Validierungsblöcke | 0,00 | 0,64 | 0,82 | 0,90 | 0,92 | 0,83 | 0,69 | 0,87 |
| 2018 alle Blöcke | 0,04 | 0,66 | 0,81 | 0,88 | 0,93 | 0,66 | 0,66 | 0,87 |
| 1990 Val. (CORINE) | – | 0,58 | 0,77 | 0,81 | 0,96 | 0,85 | 0,80* | 0,85 |
| 2000 Val. (CORINE) | 0,00 | 0,61 | 0,80 | 0,84 | 0,92 | 0,84 | 0,67 | 0,84 |
| 2010 Val. (CORINE) | – | 0,57 | 0,78 | 0,86 | 0,96 | 0,77 | 0,79* | 0,86 |

\* 1990 und 2010 haben in den Validierungsblöcken keine Pisten-Labels; der Macro-F1 mittelt dort nur 5 Klassen und ist deshalb nicht direkt vergleichbar.

Einschätzung:

- **Grünland, Wald, Sonstiges** werden schon im ersten Lauf gut erkannt (F1 0,8–0,94), auch im unabhängigen Prüfjahr 2018 und auf den angeglichenen Bildern 1990–2010. Die Angleichung TM → OLI wirkt also.
- **Acker/Sonderkulturen** (Klasse 6) klappt mit F1 0,66–0,85 überraschend gut. Die Rückfalloption (mit Grünland zusammenlegen) ist vorerst nicht nötig.
- **Siedlung/Verkehr** F1 ≈ 0,6: Das Modell findet Siedlung meist (Recall 0,77), zeichnet sie aber zu breit (Precision 0,52). Bei 30 m Pixeln für schmale Straßen erwartbar.
- **Pisten** werden praktisch nicht erkannt (F1 ≈ 0,04). In der Konfusionsmatrix landen Pisten-Pixel fast ganz in Grünland und Sonstiges: Im Sommer sieht eine planierte Piste wie Wiese oder Schutt aus, und die Pisten-Labels sind schmale 30-m-Bänder aus Linien. Das ist die wichtigste Baustelle, weil Pisten ein Kern des Themas sind.

Ideen für Pisten (am Uni-Rechner prüfen):

1. Sentinel-2 mit 10 m: Pisten sind dort 3-mal breiter in Pixeln.
2. Höhenmodell und Hangneigung (DEM_GLO30) als zusätzliche Kanäle; Planierungen glätten das Gelände.
3. Pisten stärker gewichten (z. B. `1/Anteil` statt `1/√Anteil`) oder Focal Loss.
4. Falls das nicht reicht: Pisten nicht pixelweise lernen, sondern aus amtlichen Pistenflächen übernehmen (Landnutzung Tirol, Skipistenplan Südtirol) und das U-Net nur für die übrigen Klassen nutzen. Das wäre als Abweichung vom Antrag zu dokumentieren.

## Nächste Schritte

- Sentinel-2 am Uni-Rechner trainieren und mit Landsat vergleichen.
- Skript 08: Vorhersage für ganze Bilder (alle Stichjahre), Kacheln mit Überlappung zusammensetzen.
- Danach AP 4.4: Übergangsmatrix 1990 → 2025.
