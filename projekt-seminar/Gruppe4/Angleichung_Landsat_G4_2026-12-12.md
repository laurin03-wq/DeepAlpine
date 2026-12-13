# Angleichung Landsat 5/7 (TM/ETM+) an Landsat 8/9 (OLI), Stand 12.12.2026

Skript: `Gruppe4/skripte/05_landsat_angleichen.py` · Ergebnis: `Land-San Daten/landsat_angeglichen/` (Mac) · Prüftabellen: `Gruppe4/angleichung/` · Vorschau: `Gruppe4/Vorschau_Landsat_Angleichung_2026-12-12.png`

## Ergebnis

`Landsat_{1990,2000,2010}_{sommer,winter}_angeglichen.tif`: gleiches Gitter, gleiche 6 Bänder (blue, green, red, nir, swir1, swir2), int16, Reflexion × 10000, 0 = keine Daten. Für das Landsat-Modell diese Dateien statt der Rohbilder nehmen. 2018 und 2025 (OLI) bleiben unverändert.

Mittlere Abweichung vom OLI-Mittel 2018/2025 auf stabilen Flächen (Median je Klasse und Band, Betrag gemittelt):

| Jahreszeit | Stichjahr | roh | Roy et al. 2016 | angeglichen | zum Vergleich: OLI 2018 gegen 2025 |
|---|---|---|---|---|---|
| Sommer | 1990 | 15,1 % | 12,9 % | 5,2 % | 3,6 % |
| Sommer | 2000 | 11,2 % | 10,5 % | 4,6 % | 3,3 % |
| Sommer | 2010 | 12,0 % | 10,4 % | 2,3 % | 3,3 % |
| Winter | 1990 | 43,3 % | 34,7 % | 6,2 % | 8,1 % |
| Winter | 2000 | 31,3 % | 23,9 % | 5,0 % | 6,5 % |
| Winter | 2010 | 30,3 % | 24,0 % | 3,9 % | 9,5 % |

Nach der Angleichung liegen die alten Bilder etwa so nah an OLI wie OLI 2018 an OLI 2025, also im Rahmen der natürlichen Schwankung zwischen zwei Jahren.

## Korrektur 2026-12-13

In den Winterbildern 1990, 2000 und 2010 fehlten Pixel, die im Rohbild gültig sind: Skript 05 behielt nur Pixel, bei denen alle sechs Bänder über 0 liegen. Schneepixel mit leicht negativen Werten (meist SWIR2) wurden so zu „keine Daten“. Jetzt gilt ein Pixel nur noch als leer, wenn alle Bänder 0 sind (`gueltig = (alt != 0).any(0)`); Ergebnisse unter 1 werden wie bisher auf 1 gesetzt. Alle sechs Bilder sind neu gerechnet, die alten liegen auf dem Uni-Rechner in `landsat_angeglichen/alt/2026-12-12/`, die alten Prüftabellen in `angleichung/alt/2026-12-12/`.

| Winterbild | zusätzliche Lücken im Gebiet, vorher | nachher | Abweichung auf stabilen Flächen, vorher | nachher |
|---|---|---|---|---|
| 1990 | 2,0 % | 0,0 % | 6,2 % | 6,2 % |
| 2000 | 1,1 % | 0,0 % | 5,0 % | 5,0 % |
| 2010 | 2,8 % | 0,0 % | 3,9 % | 3,9 % |

Im Sommer waren höchstens 0,02 % betroffen, auch dort sind es jetzt 0 %; die Abweichungen (5,2 / 4,6 / 2,3 %) sind unverändert. Dieselbe Regel gilt jetzt in `06_kacheln.py` bei der Normierung.

**Noch offen:** Die OLI-Referenz für Schnee (`schnee_ref`, Zeile 102) wird weiter mit der alten Regel (alle Bänder > 0) ausgewählt. Dadurch fehlen im Winter etwa 23 % der OLI-Schneepixel, vor allem dunkle, und angeglichener Schnee wird zu hell: Median Rot 9.383, bei allen OLI-Schneepixeln 7.483 (Reflexion × 10000). Die Prüftabelle zeigt das nicht, weil sie dieselbe Auswahl benutzt. Ein Test mit der neuen Regel auch in Zeile 102 trifft den Median (7.483), die stabilen Flächen ändern sich dabei um höchstens 0,1 Prozentpunkte.

## Warum nicht die Roy-Koeffizienten?

Roy et al. (2016, Remote Sensing of Environment 185: 57–70, Tab. 2) geben feste Umrechnungen ETM+ → OLI an. Google rät inzwischen davon ab, sie auf Collection-2-Oberflächenreflexion anzuwenden (unsere Daten sind Collection 2): Das Verfahren sei für diese Daten „outdated and not recommended or necessary“ (Earth-Engine-Tutorial „Landsat ETM+ to OLI Harmonization“). Unser Test bestätigt das: Roy verbessert kaum (siehe Tabelle) und verschiebt z. B. Wald-SWIR um +13 bis +25 %. Die rohen TM-Bilder sind vor allem im Sichtbaren deutlich heller (Wald blau bis +65 %), im Winter zusätzlich über Schnee gesättigt.

## Vorgehen

1. **Stabile Pixel**: In den Label-Rastern (Skript 04) im alten Jahr, 2018 und 2025 dieselbe Klasse (2 bis 6), nicht aus einem Gletscherinventar, in allen drei Bildern gültig; im Winter zusätzlich schneefrei (NDSI < 0,2). Sommer ca. 1,8–2,0 Mio. Pixel, Winter 0,16–0,27 Mio.
2. **Referenz**: Mittel aus OLI 2018 und OLI 2025 derselben Jahreszeit.
3. **Quantil-Abgleich je Band**: Die Perzentile 0,5 bis 99,5 der TM-Werte werden den Perzentilen der Referenz zugeordnet (Zuordnungstabelle in `Angleichung_Koeffizienten.csv`, jede 10. Stufe). Eine einfache Gerade reichte nicht: Danach war Wald im Sichtbaren noch +16 bis +39 % zu hell und Grünland zu dunkel.
4. **Schnee**: Für Pixel mit NDSI > 0,4 gibt es eine eigene Zuordnung aus allen Schneepixeln (TM gegen OLI, nicht paarweise, weil der Schnee jedes Jahr anders liegt), dazwischen gleitender Übergang. Gesättigte TM-Werte bekommen das Mittel der passenden OLI-Werte. Ohne diesen Schritt wurde Schnee lila bzw. gelbgrün.

## Grenzen

- Die Angleichung nutzt die Label-Raster; für 1990–2010 sind das grobe CORINE-Labels. Stabil heißt hier: gleiche Klasse laut Label, nicht pixelgenau geprüft.
- Gesättigte Schneepixel im Winter (TM) tragen keine echte Information; ihre Werte sind nur plausibel gesetzt.
- Rest-Abweichungen bis ca. 10–17 % gibt es noch im NIR von Siedlung und Sonstiges (1990/2000).
- Auffällig in der Vorschau: Das Referenzbild OLI 2018 Sommer hat in den Hochlagen dunkle und gelbliche Flecken (Lückenfüllung beim Export). Für 2018 als Prüfjahr im Auge behalten.

## Für den Uni-Rechner

Die sechs angeglichenen Dateien (je ca. 50 MB) wie die anderen Landsat-Bilder hochladen (z. B. nach `01_roh/landsat_angeglichen/`) oder das Skript dort neu laufen lassen (braucht `landsat/` und `labels/`).
