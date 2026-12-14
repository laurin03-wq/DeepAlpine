# U-Net: Sentinel-2 gegen Landsat (Gruppe 4, AP 4.3), Stand 14.12.2026

Fortsetzung von `Training_UNet_G4_2026-12-13.md` (dort: Kacheln, Modell, Aufruf). Beide Läufe am Uni-Rechner mit denselben Einstellungen, trainiert mit 2025.

## Ergebnis

- Sentinel-2 ist beim Macro-F1 in allen drei Prüfsätzen besser (+0,04 bis +0,10), bei der Gesamtgenauigkeit (OA) um 0,01 bis 0,03.
- Pisten erkennt nur Sentinel-2, und auch das nur schwach: F1 0,43 (2025) und 0,29 (2018, Validierungsblöcke). Landsat erkennt sie praktisch nicht (F1 höchstens 0,03).
- In den Validierungsblöcken 2018 kommt der Vorsprung beim Macro-F1 allein von den Pisten. Ohne sie liegen beide gleichauf (Sentinel-2 0,822, Landsat 0,828); Siedlung und Acker sind dort mit Landsat sogar etwas besser.

## Läufe

| | Sentinel-2 (`s2_lauf1`) | Landsat (`landsat_lauf1`) |
|---|---|---|
| Pixelgröße, Kanäle | 10 m, 20 | 30 m, 12 |
| Kacheln Training / Validierung | 3.222 / 244 | 1.434 / 111 |
| Epochen, bestes Modell | 60, Epoche 50 | 32 (Abbruch), Epoche 17 |
| Rechenzeit (CPU) | ca. 90 min | ca. 5 min |
| Helligkeits-Augmentierung | keine | ±10 % |

`landsat_lauf1` ist ein neuer Lauf und nicht der Basiswert vom 13.12. (`modell/landsat_cpu_2026-12-13/`); die Zahlen weichen deshalb leicht ab.

## Vergleich

F1 je Klasse, Macro-F1 und OA. S2 = Sentinel-2, LS = Landsat.

| Klasse | 2025 Val. S2 | 2025 Val. LS | 2018 Val. S2 | 2018 Val. LS | 2018 alle S2 | 2018 alle LS |
|---|---|---|---|---|---|---|
| 1 Piste/Planierung | 0,427 | 0,033 | 0,288 | 0,000 | 0,205 | 0,002 |
| 2 Siedlung/Verkehr | 0,721 | 0,685 | 0,676 | 0,710 | 0,697 | 0,643 |
| 3 Grünland | 0,875 | 0,832 | 0,820 | 0,809 | 0,816 | 0,800 |
| 4 Wald/Gebüsch | 0,929 | 0,902 | 0,903 | 0,891 | 0,901 | 0,878 |
| 5 Sonstiges | 0,942 | 0,933 | 0,927 | 0,916 | 0,937 | 0,924 |
| 6 Acker/Sonderkulturen | 0,850 | 0,745 | 0,783 | 0,813 | 0,614 | 0,614 |
| **Macro-F1** | **0,791** | **0,688** | **0,733** | **0,690** | **0,695** | **0,644** |
| Macro-F1 ohne Pisten | 0,863 | 0,819 | 0,822 | 0,828 | 0,793 | 0,772 |
| **OA** | **0,908** | **0,880** | **0,879** | **0,866** | **0,880** | **0,861** |

## Pisten (Klasse 1)

| Prüfsatz | Sensor | F1 | Precision | Recall | Pisten laut Label | Pisten laut Modell |
|---|---|---|---|---|---|---|
| 2025 Validierung | S2 | 0,427 | 0,372 | 0,501 | 2,6 km² | 3,5 km² |
| 2025 Validierung | LS | 0,033 | 0,042 | 0,027 | 2,6 km² | 1,7 km² |
| 2018 Validierung | S2 | 0,288 | 0,379 | 0,232 | 2,6 km² | 1,6 km² |
| 2018 Validierung | LS | 0,000 | 0,001 | 0,000 | 2,6 km² | 1,7 km² |
| 2018 alle Blöcke | S2 | 0,205 | 0,294 | 0,157 | – | – |
| 2018 alle Blöcke | LS | 0,002 | 0,003 | 0,002 | – | – |

Für „alle Blöcke“ stehen keine Flächen, weil sich die Kacheln in den Trainingsblöcken überlappen und Pixel mehrfach zählen.

**Übersehene Pisten:** Was sagt das Modell auf Pixeln mit Pisten-Label? (Anteil in %)

| Prüfsatz | Sensor | Piste (richtig) | Grünland | Sonstiges | Wald | Siedlung | Acker |
|---|---|---|---|---|---|---|---|
| 2025 Validierung | S2 | 50,1 | 28,4 | 16,6 | 4,2 | 0,6 | 0,0 |
| 2025 Validierung | LS | 2,7 | 40,9 | 49,7 | 6,1 | 0,7 | 0,0 |
| 2018 Validierung | S2 | 23,2 | 32,2 | 38,8 | 5,4 | 0,4 | 0,0 |
| 2018 Validierung | LS | 0,0 | 39,6 | 53,0 | 6,9 | 0,5 | 0,0 |
| 2018 alle Blöcke | S2 | 15,7 | 38,5 | 39,4 | 6,1 | 0,3 | 0,0 |
| 2018 alle Blöcke | LS | 0,2 | 45,2 | 48,2 | 5,9 | 0,5 | 0,0 |

**Falsche Pisten:** Welches Label haben Pixel, die das Modell als Piste ausgibt? (Anteil in %)

| Prüfsatz | Sensor | Piste (richtig) | Grünland | Sonstiges | Wald | Siedlung | Acker |
|---|---|---|---|---|---|---|---|
| 2025 Validierung | S2 | 37,2 | 15,7 | 44,2 | 1,2 | 1,7 | 0,0 |
| 2025 Validierung | LS | 4,2 | 2,2 | 93,4 | 0,2 | 0,1 | 0,0 |
| 2018 Validierung | S2 | 37,9 | 11,9 | 44,5 | 1,8 | 1,3 | 2,6 |
| 2018 Validierung | LS | 0,1 | 24,4 | 75,1 | 0,5 | 0,0 | 0,0 |
| 2018 alle Blöcke | S2 | 29,4 | 36,1 | 31,0 | 0,9 | 1,1 | 1,4 |
| 2018 alle Blöcke | LS | 0,3 | 35,7 | 62,1 | 1,9 | 0,0 | 0,0 |

- Pisten werden fast nur mit Grünland und Sonstiges (Fels, Schutt, Gletscher, Wasser) verwechselt, kaum mit Wald, Siedlung oder Acker.
- Von 2025 auf 2018 halbiert sich der Recall bei Sentinel-2 (0,50 → 0,23), die Precision bleibt gleich. Das Modell übersieht 2018 also mehr Pisten, vor allem zugunsten von Sonstiges (17 % → 39 %).
- Mögliche Gründe, nicht geprüft: andere Schnee- und Aufnahmebedingungen 2018 und fehlende Helligkeits-Augmentierung bei Sentinel-2. Außerdem stammen die Pisten-Labels 2018 aus heutigen OSM-Daten; nach 2018 gebaute Pisten zählen dort als Fehler.

## Einschränkungen

- Die Pixelgrößen sind verschieden: Jeder Sensor wird gegen Labels in seiner eigenen Auflösung geprüft. Die Validierungsfläche ist fast gleich (370 und 369 km²). Ein strenger Vergleich müsste beide auf 30 m auswerten.
- 2025 Validierung diente auch zur Auswahl des besten Modells, die Werte sind daher eher zu gut. Aussagekräftiger sind die Validierungsblöcke 2018.
- „2018 alle Blöcke“ enthält die Trainingsblöcke (anderes Jahr, gleicher Ort) und ist räumlich nicht unabhängig.
- Je Sensor gibt es nur einen Lauf. Das Pisten-F1 schwankte bei Sentinel-2 in den letzten zehn Epochen zwischen 0,39 und 0,44; kleine Unterschiede nicht überbewerten.
- OSM-Pistenlinien sind in den Labels pauschal 30 m breit, ein Teil der Pistenfehler kann daher aus den Labels kommen.

## Folgerungen und nächste Schritte

1. Für 2018 und 2025 Sentinel-2 nehmen, wenn Pisten gebraucht werden. Für die Zeitreihe ab 1990 bleibt nur Landsat, und dort sind Pisten aus dem Modell nicht verwendbar.
2. Für Pisten bei Landsat amtliche Pistenflächen übernehmen (Idee 4 im Bericht vom 13.12.); das wäre als Abweichung vom Antrag zu dokumentieren.
3. Sentinel-2 mit Helligkeits-Augmentierung wiederholen (`--helligkeit 0.1`) und prüfen, ob der Recall 2018 steigt. Danach Höhenmodell und Hangneigung als Kanäle testen.
4. Skript 08 (Vorhersage ganzer Bilder), dann AP 4.4.

## Dateien

Kennzahlen, Konfusionsmatrizen, Verlauf und Einstellungen von Sentinel-2: `Gruppe4/modell/s2_lauf1_2026-12-13/` (Datum des Laufs). Landsat und beide Modelle (`modell_bestes.pt`) liegen nur auf dem Uni-Rechner unter `/mnt/data1/G4_Landnutzung/04_modelle/`.
