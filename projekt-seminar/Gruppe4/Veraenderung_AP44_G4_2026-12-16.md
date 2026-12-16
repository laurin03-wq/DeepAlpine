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
