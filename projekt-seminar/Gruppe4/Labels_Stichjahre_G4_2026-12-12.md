# Label-Raster je Stichjahr (Gruppe 4, AP 4.2.3), Stand 12.12.2026

Skript: `Gruppe4/skripte/04_labels_raster.py` · Ergebnis: `Land-San Daten/labels/` (Mac) bzw. `Gruppe4/labels/` (Projektordner, nicht im Repo) · Vorschau: `Gruppe4/Vorschau_Labels_2026-12-12.png`

## 1. Ergebnis

Klassen: **0** ignorieren · **1** Skipiste und Planierfläche · **2** Siedlung und Verkehr · **3** Grünland (inkl. alpine Rasen) · **4** Wald und Gebüsch · **5** Sonstiges (Fels, Schutt, Gletscher, Wasser) · **6** Acker und Sonderkulturen (Acker, Obst, Wein).

**Abweichung vom Antrag** (Entscheidung Laurin, 12.12.2026): Der Antrag nennt fünf Klassen. Klasse 6 kam dazu, weil die Ausdehnung des Obstbaus auf frühere Wiesen (v. a. Vinschgau) ein Landnutzungswandel mit Habitatverlust ist. Unter Grünland wäre er unsichtbar, unter Sonstiges falsch gelesen. Wird Klasse 6 bei der Validierung zu schlecht erkannt, wird sie mit Grünland zu „landwirtschaftlich genutzt“ zusammengefasst (Risikoteil des Antrags: Klassen zusammenfassen).

| Datei | Gitter | Anteile im Gebiet (2.951 km²): 0 / 1 / 2 / 3 / 4 / 5 / 6 in % |
|---|---|---|
| Label_1990_landsat30m.tif | Landsat 30 m | 18,4 / 0 / 0,7 / 22,5 / 27,7 / 30,0 / 0,7 |
| Label_2000_landsat30m.tif | Landsat 30 m | 12,6 / 0 / 1,2 / 27,4 / 26,9 / 31,1 / 0,8 |
| Label_2010_landsat30m.tif | Landsat 30 m | 23,7 / 0 / 1,2 / 20,3 / 27,2 / 26,7 / 0,9 |
| Label_2018_landsat30m.tif | Landsat 30 m | 7,0 / 0,6 / 1,2 / 27,7 / 29,9 / 32,6 / 1,0 |
| Label_2018_s2_10m.tif | Sentinel-2 10 m | 6,7 / 0,6 / 1,5 / 27,7 / 29,8 / 32,6 / 1,0 |
| Label_2025_landsat30m.tif | Landsat 30 m | 7,0 / 0,6 / 1,2 / 27,3 / 30,2 / 32,6 / 1,0 |
| Label_2025_s2_10m.tif | Sentinel-2 10 m | 6,7 / 0,6 / 1,5 / 27,3 / 30,2 / 32,8 / 1,0 |

- Gitter exakt wie die Satellitenbilder: Landsat 2262 × 2649 Pixel ab 605010/5235870, Sentinel-2 6784 × 7944 Pixel ab 605020/5235860, EPSG:25832 (geprüft: Transform und Größe identisch).
- Band 1 = Klasse (mit Farbtabelle für QGIS), Band 2 = Quelle, die das Pixel gesetzt hat (1 WorldCover, 2 OSM-Flächen, 3 tiris, 4 INVEKOS, 5 Realnutzungskarte, 6 Gletscherinventar, 7 Pisten, 8 Gebäude/Straßen, 9 WSF, 10 CORINE). Damit lassen sich z. B. reine CORINE-Pixel beim Prüfen ausblenden.
- Außerhalb des Untersuchungsgebiets ist alles 0.
- Klassenanteile je Datei: `Label_Klassenanteile.csv`.

## 2. Vorgehen

Alles wird auf ein 10-m-Gitter gemalt (am Landsat-Gitter ausgerichtet), Ebenen übereinander, spätere gewinnen (Klasse 6 s. Abschnitt 4):

1. **Grundlage**: 2018 und 2025 ESA WorldCover 2021 (10 m); 1990/2000/2010 CORINE 1990/2000/2012 (100 m, aus dem GEE-Export, liegt jetzt in `Land-San Daten/corine/`).
2. **OSM-Flächen** (nur 2018/2025): Wald, Wiesen, Fels, Schutt, Gletscher, Wasser, Wohn-/Gewerbegebiete, Parkplätze.
3. **Amtliche Landnutzung**: 2025 tiris Landnutzung (Nordtirol), 2018 INVEKOS 2018 (Nordtirol), 2000 Realnutzungskarte Südtirol (~2000; Lifte/Seilbahnen → Klasse 1).
4. **Gletscher** des Stichjahrs → 5: 1990 und 2000 GI 2 (1997) + Südtirol 1997, 2010 GI 3 (2006) + Südtirol 2005, 2018 Ötztal 2017 + Alpen-Inventar 2015 + Südtirol 2017, 2025 GI 5 (2023) + Südtirol 2023. Ein älteres Inventar ist unschädlich: Eis und freigewordener Fels/Schutt sind beide Klasse 5.
5. **Pisten** (2018/2025) → 1: OSM-Pistenflächen, OSM-Pistenlinien als 30 m breites Band (nur über Grünland/Sonstiges, nicht über Wald), Skipistenplan Südtirol.
6. **Siedlung und Verkehr** → 2: 2025 Gebäude tiris + OSM, 2018 nur tiris-Gebäude mit Aufnahme bis 2018; Straßen aus OSM und tiris mit Breite je Straßentyp (10–25 m), ohne Tunnel, Fuß-/Wanderwege und Forstwege; 1990–2018 zusätzlich WSF (Bebauung bis zum Stichjahr, WSF endet 2015).

Landsat-Label: häufigste Klasse der 3 × 3 Teilpixel; ist sie in weniger als 5 von 9 Teilpixeln, wird das Pixel 0 (Mischpixel). Sentinel-2-Label: 10-m-Gitter um ein Pixel versetzt ausgeschnitten.

## 3. Prüfung

- Lage: Siedlungspixel haben im Landsat-Bild 2025 genau ohne Versatz den niedrigsten NDVI (Median 0,56; bei 1 Pixel Versatz 0,60–0,63). Kein Gitterversatz.
- NDVI-Median je Klasse (Landsat Sommer 2025): Piste 0,56, Siedlung 0,56, Grünland 0,69, Wald 0,81, Sonstiges 0,12 → plausible Reihenfolge.
- Sichtprüfung Sölden (Vorschau): Pisten, Ort, Wald und Fels passen zum Bild.
- Klasse 6: Historisches „Ackerland“ ist nicht verlässlich. Realnutzungskarte „Ackerland“ (~2000) ist 2025 zu 77 % Wiese, CORINE „Ackerland“ zu 48–71 %. Es wird deshalb 0 (ignorieren). Obst- und Weinbau sind dagegen stabil: Realnutzung „Dauerkulturen“ ist 2025 zu 86 % Klasse 6, CORINE „Obst“ zu 72–76 %. Klasse 6 wächst von 0,7 % (1990) auf 1,0 % (2025), was zur Ausdehnung des Obstbaus passt.
- Korrektur im Lauf: tiris „Almen“ und INVEKOS „Almfutterfläche“ werden **nicht** als Grünland übernommen, weil diese Flächen bis in Fels und Schutt reichen (Grünland 2018 lag sonst bei 40 % statt 28 %). Im Almbereich entscheidet WorldCover bzw. OSM.

## 4. Grenzen und Entscheidungen (bitte prüfen)

1. **Klasse 6 Acker und Sonderkulturen** neu (s. o.). Quellen 2025: WorldCover „Cropland“, OSM orchard/vineyard/farmland, tiris Ackerland/Spezialkulturen; 2018 zusätzlich INVEKOS-Ackerkulturen; 2000 Realnutzung „Dauerkulturen“; CORINE nur Obst/Wein (221–223). Klasse 6 ist klein (≈ 1 %): Klassengewichte nötig.
2. **Moos/Flechten** (WorldCover) und **spärliche Vegetation** (CORINE 333) → 0, weil zwischen Grünland und Fels nicht eindeutig. CORINE 142 (Sport/Freizeit, meist Skigebiete, je Version anders erfasst) → 0.
3. **2018** nutzt die heutigen OSM-Pisten und -Straßen (keinen OSM-Stand 2018). Für Wald/Grünland/Gletscher/Gebäude ist 2018 unabhängig von 2025, für Pisten und Straßen nicht ganz.
4. **1990/2000/2010** stützen sich auf CORINE (100 m, Mindestfläche 25 ha) → nur grobe Prüf-Labels, keine Pisten. Gut genug für Flächenbilanzen und Plausibilität, nicht für pixelgenaue Genauigkeit. Feine Kontrolle weiter mit Orthofotos (WMS). 1990 fehlen CORINE-Daten für einen Teil Südtirols (Wert 999 → 0).
5. Pistenbreite 30 m für OSM-Linien und Straßenbreiten sind Annahmen (im Skript oben einstellbar).

## 5. Skizze: Trainingskacheln (Blöcke 5 × 5 km, 75/25)

- `Gruppe4/labels/Bloecke_5km_Vorschlag.geojson`: 129 Blöcke à 5 × 5 km (am S2-Gitter, ≥ 25 % im Gebiet), zufällig 97 Training / 32 Validierung (Seed 370, so gewählt, dass die Anteile der Klassen 1–6 in beiden Teilen höchstens 8,5 % relativ abweichen; Pisten 139 k / 39 k, Klasse 6 237 k / 67 k S2-Pixel).
- Kacheln nur innerhalb eines Blocks schneiden, nie über Blockgrenzen (sonst sehen Training und Validierung dieselben Flächen). Vorschlag: Sentinel-2 128 × 128 px (1,28 km, 9 je Block), Landsat 64 × 64 px (1,92 km, 4 je Block). Kacheln mit > 50 % Klasse 0 weglassen; Klasse 0 im Verlust ignorieren (`ignore_index=0`).
- Gleiche Blockaufteilung für alle Jahre und beide Sensoren. Training mit 2025, 2018 als Prüfjahr (alle Blöcke), Validierung 2025 in den 32 Validierungsblöcken.
- Pisten (0,6 %) und Klasse 6 (1 %) sind selten: Klassengewichte oder Kacheln mit diesen Klassen häufiger ziehen.

## 6. Skizze: Sensorangleichung Landsat 5/7 (TM/ETM+) → Landsat 8/9 (OLI)

- Das Landsat-Modell lernt auf OLI (2018/2025) und wird auf TM (1990–2010) angewendet. Vor dem Kacheln die TM/ETM+-Bilder linear auf OLI umrechnen: OLI = a · TM + b je Band, Koeffizienten nach Roy et al. (2016, Remote Sensing of Environment 185; OLS-Koeffizienten für Oberflächenreflexion, Werte vor Gebrauch im Paper nachsehen). Achtung: Unsere Bilder sind Reflexion × 10000, der Achsenabschnitt b also auch × 10000.
- Kontrolle mit stabilen Flächen: Pixel, die 2010 und 2018 dieselbe Klasse haben (z. B. Waldinneres, Fels), Histogramme je Band und Klasse vor/nach der Umrechnung vergleichen. Bleibt ein Versatz, zusätzlich Histogrammabgleich auf diesen Flächen.
- Winterbilder L5: Blau/Grün/Rot/NIR über Schnee gesättigt (bekannt aus der Prüfung 06.12.); diese Pixel bei der Angleichung auslassen.
- Optional: Augmentierung beim Training (Helligkeit/Kontrast je Band ±10 %), damit das Modell robuster gegen Sensorunterschiede ist.

## Lizenzen

tiris (CC BY 4.0, Land Tirol), INVEKOS (CC BY 4.0, © Agrarmarkt Austria), Realnutzungskarte und Gletscher Südtirol (offene Daten Provinz Bozen), Gletscherinventare (PANGAEA, CC BY), ESA WorldCover (CC BY 4.0), WSF (CC BY 4.0, DLR), CORINE (Copernicus), OpenStreetMap (ODbL, © OpenStreetMap-Mitwirkende). Abgeleitete Label-Raster aus OSM unterliegen der ODbL.
