# Landnutzungswandel seit 1990 (AP 4.4) – Methode und erster Test

Gruppe 4 „Landnutzung“ · Stand 16.12.2026

## 1 Vorgehen

Grundlage sind die Landnutzungskarten der Stichjahre 1990, 2000, 2010, 2018 und 2025 aus dem
Landsat-U-Net (Skript 08) und die rekonstruierten Pisten je Stichjahr (Skript 10, an
Orthofotos geprüft, siehe `Pisten_Nachpruefung_G4_2026-12-15.md`).

1. **Karten ohne Pistenklasse:** Skript 08 wird mit `--ohne-klassen 1` gerechnet. Das U-Net
   erkennt Pisten nicht zuverlässig, deshalb gilt dort die beste übrige Klasse.
2. **Pisten einsetzen (Skript 13):** Ein Pixel ist im Stichjahr S Piste, wenn dort eine Piste
   mit Jahr ≤ S liegt und die Karte Grünland, Wald oder Sonstiges zeigt.
3. **Regel aus dem Antrag (AP 4.4.2):** Einmal bebaute oder planierte Flächen bleiben bebaut oder
   planiert. Damit einzelne Fehlpixel nicht bis 2025 fortgeschrieben werden, zählt
   Siedlung/Verkehr in einem Stichjahr nur, wenn sie in einem späteren Stichjahr wieder vorkommt.
   Sonst gilt die Klasse des Folgejahrs. Das ist eine Ergänzung zur Antragsregel.
4. **Übergangsmatrizen** (km²) je Zeitraum und für 1990 → 2025.
5. **Karten von Ausbau und Nutzungsaufgabe** (`Veraenderung_landsat.tif`):
   - **Ausbau:** Grünland, Wald, Sonstiges oder Acker 1990 → später Piste oder Siedlung/Verkehr,
     mit dem Zeitraum des Wechsels.
   - **Nutzungsaufgabe:** Grünland 1990 → Wald/Gebüsch, und zwar durchgehend bis 2025, mit dem
     Zeitraum, ab dem das Pixel Wald bleibt.
6. **Flackern** als Hinweis auf Fehler einzelner Jahre: Die Klasse wechselt und kehrt im nächsten
   Stichjahr zurück (A → B → A).

## 2 Problem: Wald 1990–2010 unterschätzt

Das bisherige Modell wurde nur mit Bildern von 2025 (Landsat 8/9) trainiert. Auf die Bilder von
Landsat 5/7 (1990–2010) überträgt es sich schlecht.

- Auf den CORINE-Labels der Validierungsblöcke 1990 erkennt es nur 72 % des Waldes; 26 % hält es
  für Grünland. 2025 erkennt es 90 % des Waldes.
- Folge: Die Übergangsmatrix zeigt 305 km² Grünland → Wald (1990–2025), ein Viertel des
  Grünlands von 1990. Das ist großteils ein Fehler der alten Karten (Risiko AP 4.4: „Klassifikations-
  fehler einzelner Jahre können als scheinbare Veränderung erscheinen“).

**Entscheidung Laurin (16.12.):** Das Modell wird zusätzlich mit den Trainingsblöcken von
1990, 2000 und 2010 trainiert (CORINE-Labels aus Skript 04). Neue Option in Skript 07:
`--zusatz-jahre 1990 2000 2010`. Das beste Modell wird weiter nach Macro-F1 auf 2025 gewählt.
Das ist eine Abweichung vom bisherigen Plan „Training nur mit 2025“.

## 3 Erster Test im Container

Der Testlauf im Container brach zweimal ab, weil die Umgebung neu startete. Der Vergleich nutzt
das beste Zwischenmodell (Epoche 11 von 30). Der vollständige Lauf folgt am Uni-Rechner.
Tabellen: `veraenderung/container_test_2026-12-16/` (`nur2025` = bisheriges Modell,
`mit1990_2010` = nachtrainiert).

| | nur 2025 | mit 1990–2010 |
|---|---:|---:|
| Wald-Recall 1990 gegen CORINE-Label (alle Pixel, nur Hinweis) | 0,64 | 0,81 |
| Wald 1990 / 2025 (% der Fläche) | 19,1 / 29,2 | 24,3 / 28,1 |
| Grünland 1990 / 2025 (%) | 41,9 / 31,6 | 34,0 / 30,5 |
| Grünland → Wald 1990–2025 (km²) | 305 | 135 |
| Ausbau Siedlung/Verkehr 1990–2025 (km²) | 35,8 | 35,3 |
| Ausbau Piste 1990–2025 (km²) | 1,9 | 1,9 |
| OA 2025 gegen Label | 0,892 | 0,877 |

Die scheinbare Nutzungsaufgabe halbiert sich. Der Rest (135 km², 3,8 km² pro Jahr) ist
plausibler, aber noch nicht geprüft.

**Offene Punkte für die Bewertung (AP 4.4.3):**

- Das Modell zeigt in allen Jahren etwa doppelt so viel Siedlung/Verkehr wie die Labels
  (2025: 2,4 % statt 1,3 %). Der Ausbau von Siedlung/Verkehr ist daher vermutlich überschätzt.
  Ein Abgleich mit GHSL oder WSF steht aus.
- Sonstiges → Grünland 59 km²: Ein Teil davon ist Begrünung nach Gletscherrückgang, ein Teil
  Fehler. Das wird stichprobenhaft an Orthofotos geprüft.
- Am meisten flackert Acker/Sonderkulturen (9 %), danach Siedlung (7 %) und Grünland (4–5 %).

## 4 Nächste Schritte

1. Uni-Rechner: Modell `landsat_lauf3_hist` mit `--zusatz-jahre 1990 2000 2010` voll trainieren,
   dann Karten (08 `--ohne-klassen 1`) und Veränderung (13) rechnen und mit `landsat_lauf1`
   vergleichen.
2. Plausibilität (AP 4.4.3):
   - Siedlungszuwachs gegen GHSL/WSF prüfen.
   - Stichprobe der Nutzungsaufgabe an Orthofotos prüfen (Skript 11).
3. Danach AP 4.5: Score-Karte.

## 5 Ergebnis Uni-Rechner

Neues Modell `landsat_lauf3_hist` (Skript 07 mit `--zusatz-jahre 1990 2000 2010`):
- 5362 Trainingskacheln (2025 und 1990/2000/2010), auf 32 Kernen.
- Abbruch nach 57 von 60 Epochen, weil Macro-F1 auf 2025 seit 15 Epochen nicht stieg.
- Das beste Modell stammt aus Epoche 42.

Zum Vergleich `landsat_lauf1` (nur 2025). Beide Kartensätze wurden mit Skript 08
`--ohne-klassen 1` und Skript 13 gerechnet, die Pisten stammen aus der Nachprüfung vom 15.12.

Dateien:
- `modell/landsat_lauf3_hist_2026-12-16/`: Kennzahlen, Verlauf, Konfusionsmatrizen.
- `veraenderung/landsat_lauf3_hist_2026-12-16/` und `veraenderung/landsat_lauf1_2026-12-16/`:
  CSVs aus Skript 13, `Abgleich_landsat.csv` aus Skript 08, Vorschau (Karte 1990, Karte 2025,
  Veränderungskarte).

### Kennzahlen auf den Validierungsblöcken (Skript 07)

| Prüfsatz | OA alt | OA neu | Macro-F1 alt | Macro-F1 neu |
|---|---:|---:|---:|---:|
| 2025 Validierung | 0,880 | 0,887 | 0,688 | 0,705 |
| 2018 Validierungsblöcke | 0,866 | 0,866 | 0,690 | 0,670 |
| 1990 Validierungsblöcke (CORINE) | 0,872 | 0,891 | 0,809 | 0,771 |
| 2000 Validierungsblöcke (CORINE) | 0,851 | 0,863 | 0,671 | 0,654 |
| 2010 Validierungsblöcke (CORINE) | 0,859 | 0,878 | 0,805 | 0,801 |

**Wald 1990 (Validierungsblöcke, `konfusion_1990_…csv`):**
- Der Recall steigt von 0,84 auf 0,91.
- Der Anteil des Label-Walds, der als Grünland vorhergesagt wird, sinkt von 15 % auf 8 %.

Macro-F1 1990 und 2000 sinkt trotzdem. Das liegt an zwei kleinen Klassen:
- Siedlung/Verkehr: Precision 0,55 → 0,42 (1990).
- Acker: Recall 0,78 → 0,44 (1990).

### Vergleich wie in Abschnitt 3

| | lauf1 (nur 2025) | lauf3_hist (mit 1990–2010) |
|---|---:|---:|
| Wald-Recall 1990 gegen CORINE-Label (alle Pixel, nur Hinweis) | 0,80 | 0,94 |
| Wald 1990 / 2025 (% der Fläche) | 24,6 / 30,1 | 31,2 / 31,3 |
| Grünland 1990 / 2025 (%) | 34,3 / 29,1 | 26,5 / 27,6 |
| Grünland → Wald 1990–2025 (km², Nutzungsaufgabe) | 175 | 62 |
| Wald → Grünland 1990–2025 (km², Gegenrichtung) | 13 | 50 |
| Ausbau Siedlung/Verkehr 1990–2025 (km²) | 30,5 | 41,0 |
| Ausbau Piste 1990–2025 (km²) | 1,9 | 1,9 |
| Siedlung/Verkehr 2025 (% der Fläche; Labels 1,3 %) | 1,8 | 2,7 |
| OA 2025 gegen Label (alle Pixel) | 0,886 | 0,883 |

`landsat_lauf1` ergibt hier 175 km² Grünland → Wald, im Containertest 305 km². Die Karten in
Abschnitt 3 stammen aus der Container-Umgebung. Die Ursache des Unterschieds ist nicht geklärt,
die Richtung ist dieselbe.

### Flächen je Stichjahr, lauf3_hist (km², nach Skript 13)

| Klasse | 1990 | 2000 | 2010 | 2018 | 2025 |
|---|---:|---:|---:|---:|---:|
| Piste/Planierung | 14,9 | 15,8 | 16,3 | 16,5 | 16,4 |
| Siedlung/Verkehr | 39,1 | 57,2 | 66,3 | 72,4 | 80,4 |
| Grünland | 783,0 | 785,1 | 757,7 | 770,6 | 815,1 |
| Wald/Gebüsch | 920,4 | 893,8 | 938,4 | 917,9 | 922,3 |
| Sonstiges | 1171,9 | 1171,9 | 1142,3 | 1144,1 | 1083,6 |
| Acker/Sonderkulturen | 21,9 | 27,3 | 30,1 | 29,7 | 33,2 |

### Übergangsmatrix 1990 → 2025, lauf3_hist (km²)

| 1990 \ 2025 | Piste | Siedlung/Verkehr | Grünland | Wald/Gebüsch | Sonstiges | Acker | Summe |
|---|---:|---:|---:|---:|---:|---:|---:|
| Piste/Planierung | 14,57 | 0,32 | 0 | 0 | 0 | 0 | 14,89 |
| Siedlung/Verkehr | 0 | 39,06 | 0 | 0 | 0 | 0 | 39,06 |
| Grünland | 0,53 | 31,51 | 666,39 | 62,12 | 11,83 | 10,58 | 782,96 |
| Wald/Gebüsch | 0,21 | 7,09 | 49,87 | 857,35 | 2,57 | 3,33 | 920,42 |
| Sonstiges | 1,14 | 0,53 | 98,75 | 2,25 | 1069,21 | 0 | 1171,88 |
| Acker/Sonderkulturen | 0 | 1,89 | 0,09 | 0,61 | 0 | 19,28 | 21,87 |
| Summe | 16,45 | 80,40 | 815,10 | 922,33 | 1083,61 | 33,19 | 2951,08 |

lauf1 zum Vergleich:
- Grünland → Wald 175,10 km², Wald → Grünland 12,76 km².
- Grünland → Siedlung 20,49 km², Sonstiges → Grünland 72,38 km².
- Matrix in `veraenderung/landsat_lauf1_2026-12-16/`.

### Ausbau und Nutzungsaufgabe je Zeitraum (km², in Klammern km²/Jahr)

| Zeitraum | Ausbau Piste | Ausbau Siedlung/Verkehr | Aufgabe Grünland → Wald |
|---|---:|---:|---:|
| 1990–2000 | 1,05 (0,11) | 17,98 (1,80) | 15,16 (1,52) |
| 2000–2010 | 0,60 (0,06) | 9,06 (0,91) | 14,67 (1,47) |
| 2010–2018 | 0,16 (0,02) | 6,07 (0,76) | 10,16 (1,27) |
| 2018–2025 | 0,09 (0,01) | 7,89 (1,13) | 22,13 (3,16) |
| **1990–2025** | **1,89 (0,05)** | **41,01 (1,17)** | **62,12 (1,77)** |

lauf1 für 1990–2025: Piste 1,91, Siedlung/Verkehr 30,53, Aufgabe 175,10 km².

**Flackern (A → B → A), Anteil der Pixel-Jahre:**

| Klasse | lauf1 | lauf3_hist |
|---|---:|---:|
| Acker | 11,1 % | 5,6 % |
| Siedlung/Verkehr | 8,6 % | 4,7 % |
| Grünland | 4,8 % | 5,9 % |
| Wald | 2,2 % | 2,4 % |

### Einschätzung

1. **Wald 1990–2010:** Das Nachtraining behebt den größten Fehler. Wald liegt jetzt in allen
   Stichjahren bei 30–32 %, statt von 25 % auf 30 % zu „wachsen“. Die scheinbare Nutzungsaufgabe
   fällt von 175 auf 62 km².
2. **Nutzungsaufgabe noch nicht belastbar:**
   - Den 62 km² Grünland → Wald stehen 50 km² Wald → Grünland gegenüber. Netto bleibt der Wald
     fast gleich (+2 km²).
   - Der Wald schwankt zwischen den Jahren (2000: 894 km², 2010: 938 km²).
   - Der Wert 2018–2025 (3,2 km²/Jahr) ist doppelt so hoch wie davor. Wahrscheinlich ist er
     teils ein Sensorwechsel-Effekt, weil das Modell 2025 am besten kennt.
   - Die 62 km² sind eher eine Obergrenze. Vor einer Aussage braucht es die Orthofoto-Stichprobe
     (Abschnitt 4, Schritt 2).
3. **Siedlung/Verkehr wird stärker überschätzt als bisher:**
   - 2025 sind es 2,7 % statt 1,3 % in den Labels. Die Precision liegt bei 0,40–0,45, der Recall
     bei 0,8–0,9.
   - Der Ausbau steigt auf 41 km², davon 18 km² schon 1990–2000.
   - Die Regel „bebaut bleibt bebaut“ schreibt jedes einmal bestätigte Fehlpixel bis 2025 fort.
   - Für den Siedlungsausbau ist lauf1 (30,5 km²) näher an den Labels. Beide Werte brauchen den
     Abgleich mit GHSL/WSF.
4. **Pisten:** Der Ausbau ist in beiden Läufen gleich (1,9 km², davon gut die Hälfte 1990–2000).
   Er kommt aus Skript 10 und hängt nicht vom Modell ab.
5. **Sonstiges → Grünland:** Es steigt auf 99 km² (lauf1: 72 km²). Ein Teil ist Begrünung nach
   Gletscherrückgang und Schneegrenze, ein Teil Fehler. Die Orthofoto-Stichprobe sollte das
   mitprüfen.
6. **Vorschlag zur Entscheidung (Laurin):**
   - lauf3_hist für Wald, Grünland und Nutzungsaufgabe verwenden.
   - Siedlung/Verkehr nicht aus dem U-Net ableiten, sondern über GHSL/WSF prüfen oder ersetzen.
   - Ein kleineres Klassengewicht für Siedlung hilft vermutlich wenig. In lauf3_hist ist es
     schon von 1,47 auf 1,07 gesunken, trotzdem sagt das Modell mehr Siedlung voraus.

## 6 Abgleich Siedlung/Verkehr mit GHSL (16.12.2026)

**Entscheidung Laurin (16.12.):** Siedlung/Verkehr aus dem Modell zählt nur, wo GHSL im selben
Jahr Bebauung zeigt oder eine Straße liegt. 30-m-Detail und Zeitpunkt bleiben vom Modell.

- **Skript 14 (`14_siedlung_maske.py`):**
  - GHSL Built-up Surface (R2023A, 100 m, aus dem GEE-Export im Drive). Epochen 1990, 2000,
    2010, 2020 (für 2018), 2025. Eine Zelle gilt als bebaut ab 100 m² bebauter Fläche (1 %).
  - Dazu Straßen und Bahnen von heute (OSM + tiris, Breiten wie Skript 04), für alle Jahre gleich.
  - Ausgabe `Siedlung_Maske_landsat30m.tif`, ein Band je Stichjahr.
- **Skript 13 `--siedlung-maske`:** Siedlung außerhalb der Maske bekommt die Klasse des zeitlich
  nächsten Stichjahrs ohne Siedlung (sonst Grünland). Danach folgen die Schritte wie bisher.

**Test im Container** (Zwischenmodell mit 1990–2010 aus Abschnitt 3; Tabellen in
`veraenderung/container_test_2026-12-16/mit1990_2010_ghsl/`):

| | ohne Maske | mit GHSL-Maske |
|---|---:|---:|
| Siedlung/Verkehr außerhalb der Maske (km², 1990 / 2025) | – | 17,5 / 20,4 |
| Siedlung/Verkehr 1990 / 2025 (km², nach Skript 13) | 41,9 / 77,4 | 27,6 / 51,8 |
| Ausbau Siedlung/Verkehr 1990–2025 (km²) | 35,3 | 24,1 |
| Precision Siedlung 2025 gegen Label (alle Pixel) | 0,42 | 0,55 |
| Recall Siedlung 2025 gegen Label | 0,81 | 0,78 |
| Anteil Siedlung 2025 (Label 1,27 %) | 2,46 % | 1,82 % |

Wald, Grünland und Nutzungsaufgabe ändern sich dadurch kaum (Grünland → Wald 136 statt 135 km²).

**Plausibilität (AP 4.4.3):**
- GHSL selbst zeigt im Gebiet 6,0 km² bebaute Grundfläche 1990 und 10,1 km² 2025, also +68 %.
- Die Karte zeigt Siedlung/Verkehr 27,6 → 51,8 km², also +88 %. Sie enthält Straßen, Plätze und
  Gärten und ist deshalb größer als die reine Gebäudefläche.
- Die Zunahme liegt in derselben Größenordnung wie bei GHSL. Etwas Überschätzung bleibt (1,8 %
  statt 1,3 % im Jahr 2025).

**Nächster Schritt:** Lauf am Uni-Rechner mit `landsat_lauf3_hist` und der Maske.
