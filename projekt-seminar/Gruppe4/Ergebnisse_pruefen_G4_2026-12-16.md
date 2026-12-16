# Wo liegen die Ergebnisse, und wie prüfe ich die Klassifizierung?

Gruppe 4 „Landnutzung“ · Stand 16.12.2026 · Anleitung für VS Code (Uni-Rechner) und GitHub

Kurz gesagt: **Zahlen und Berichte** liegen im Repo (GitHub und VS Code-Ordner
`DeepAlpine_G4_korrektur`), **die Karten selbst (TIFs)** liegen nur auf dem Uni-Rechner unter
`/mnt/data1/G4_Landnutzung`. Am schnellsten prüft man die Klassifizierung mit den
Vergleichsbildern aus Skript 17 (Schritt 4).

Maßgeblich sind derzeit:
- Modell **`landsat_lauf3_hist`** (nachtrainiert mit 1990–2010)
- Endkarten **mit GHSL-Abgleich** (`veraenderung/landsat_lauf3_hist_ghsl_2026-12-16/`)

Alle anderen Ordner sind ältere Läufe zum Vergleich.

---

## 1 Im Repo: Berichte, Kennzahlen, Vorschaubilder

Ort im Repo: `projekt-seminar/Gruppe4/`.
- GitHub: https://github.com/laurin03-wq/deepalpine/tree/main/projekt-seminar/Gruppe4
- VS Code: Explorer links → `projekt-seminar` → `Gruppe4`

### Was wo liegt

| Was | Datei / Ordner | Wozu |
|---|---|---|
| Hauptbericht AP 4.4 | `Veraenderung_AP44_G4_2026-12-16.md` (Abschnitt 5 und 7) | Flächen je Jahr, Übergangsmatrix, Ausbau/Aufgabe, Einschätzung |
| Training und Kennzahlen | `Training_UNet_G4_2026-12-13.md`, `Training_UNet_G4_2026-12-14.md`, `Gelaende_Karten_G4_2026-12-15.md` | Ablauf der Läufe, Vergleich Landsat/S2 |
| Labels | `Labels_Stichjahre_G4_2026-12-12.md`, `labels/Label_Klassenanteile.csv`, `Vorschau_Labels_2026-12-12.png` | Woraus die „Wahrheit“ gebaut ist |
| Pisten | `Pisten_Lift_Baujahre_G4_2026-12-15.md`, `Pisten_Nachpruefung_G4_2026-12-15.md`, `pisten/` | Pisten kommen nicht vom U-Net, sondern aus Skript 10 |
| **Kennzahlen des Modells** | `modell/landsat_lauf3_hist_2026-12-16/kennzahlen.csv` | Precision, Recall, F1 je Klasse und Prüfsatz |
| **Konfusionsmatrizen** | `modell/landsat_lauf3_hist_2026-12-16/konfusion_*.csv` | Welche Klasse wird mit welcher verwechselt |
| Trainingsverlauf | `modell/<lauf>/verlauf.csv` | Verlust und Macro-F1 je Epoche |
| Abgleich ganze Karte vs. Label | `veraenderung/landsat_lauf3_hist_2026-12-16/Abgleich_landsat.csv` | wie Kennzahlen, aber alle Pixel (enthält Trainingsflächen, nur Hinweis) |
| Siedlung vs. Label | `veraenderung/landsat_lauf3_hist_ghsl_2026-12-16/Siedlung_Abgleich_Label.csv` | Siedlung ohne/mit GHSL-Maske |
| **Endergebnis AP 4.4** | `veraenderung/landsat_lauf3_hist_ghsl_2026-12-16/` | `Flaechen_final_…`, `Uebergangsmatrix_…_1990_2025.csv`, `Ausbau_Aufgabe_…`, `Flackern_…` |
| **Vorschau Karten** | `veraenderung/landsat_lauf3_hist_ghsl_2026-12-16/Vorschau_landsat_lauf3_hist_ghsl.png` | Karte 1990, Karte 2025, Veränderung (ganzes Gebiet) |
| ältere Vorschau | `Vorschau_Karten_Landsat_2026-12-14.png`, `veraenderung/landsat_lauf1_2026-12-16/Vorschau_landsat_lauf1.png` | zum Vergleich mit dem alten Modell |
| Code-Notebook | noch nicht in `main`: PR 14 (Branch `claude/project-thread-webiw6`) | alle Schritte mit Erklärung in einem Notebook |
| Unabhängiger Test | noch nicht in `main`: PR 15 | Orthofoto-Punkte, Ergebnisse später in `Gruppe4/test/` |

### So öffnest du die Dateien

- **Berichte (`.md`):**
  - GitHub zeigt sie formatiert an.
  - In VS Code: Datei anklicken, dann `Strg+Umschalt+V` (Mac: `Cmd+Umschalt+V`) für die Vorschau.
- **Bilder (`.png`):** In GitHub und VS Code einfach anklicken.
- **Tabellen (`.csv`):**
  - Am bequemsten auf GitHub, das zeigt CSVs als Tabelle.
  - In VS Code sieht man sie als Text. Lesbarer wird es mit der Erweiterung „Rainbow CSV“, die
    Spalten farbig macht.
  - Excel geht auch: auf GitHub „Download raw file“ klicken und die Datei öffnen.
- **Notebook (`.ipynb`):**
  - GitHub zeigt es mit allen Ausgaben an. Dafür in PR 14 auf „Files changed“ gehen.
  - VS Code öffnet es direkt.

---

## 2 Auf dem Uni-Rechner: die Karten selbst

Die Repo-Ansicht in VS Code zeigt `/mnt/data1` nicht. So holst du den Ordner dazu:

1. In VS Code: **Datei → Ordner zum Arbeitsbereich hinzufügen…**
2. `/mnt/data1/G4_Landnutzung` eingeben und bestätigen.

Danach steht er links im Explorer unter dem Repo.

| Ordner | Inhalt |
|---|---|
| `01_roh/landsat/`, `01_roh/landsat_angeglichen/` | Satellitenbilder (Sommer/Winter je Stichjahr; 1990–2010 angeglichen) |
| `01_roh/labels/` | `Label_<jahr>_landsat30m.tif` (Band 1 Klasse, Band 2 Quelle) |
| `01_roh/ghsl/` | `Siedlung_Maske_landsat30m.tif` |
| `04_modelle/landsat_lauf3_hist/` | `modell_bestes.pt`, Kennzahlen, Verlauf |
| `05_karten/landsat_lauf3_hist_ohne_pisten/` | Rohkarten aus Skript 08: `Karte_landsat_<jahr>.tif` (Band 1 Klasse, **Band 2 Sicherheit in %**) |
| `05_karten/veraenderung_landsat_lauf3_hist_ghsl/` | **Endkarten** `Karte_final_landsat_<jahr>.tif` und `Veraenderung_landsat.tif` |
| `05_karten/pisten/` | `Pisten_Jahr_landsat30m.tif` |
| `06_test/` | unabhängiger Test (sobald gestartet) |

VS Code kann TIFs nicht als Karte anzeigen. Dafür gibt es zwei Wege:
- die Vergleichsbilder aus Schritt 4
- die TIFs in QGIS öffnen (Schritt 3)

---

## 3 Karten in QGIS ansehen (auf dem Mac)

1. **Herunterladen:** In VS Code im Explorer mit Rechtsklick auf die Datei → **„Herunterladen…“**.
   Das brauchst du für:
   - `Karte_final_landsat_1990.tif` und `Karte_final_landsat_2025.tif` (je unter 1 MB)
   - `Veraenderung_landsat.tif`
   - die Rohkarten mit Sicherheit, falls du sie willst

   Labels und Landsat-Bilder hast du schon auf dem Mac in `Land-San Daten/labels/` und
   `Land-San Daten/landsat/` bzw. `landsat_angeglichen/`.
2. **Öffnen:** Alle TIFs in QGIS hineinziehen.
   - Karten und Labels bringen ihre Farbtabelle mit. Sie erscheinen gleich in den Klassenfarben:
     lila Piste, rot Siedlung, hellgrün Grünland, dunkelgrün Wald, grau Sonstiges, orange Acker.
3. **Satellitenbild in Echtfarben:** Landsat-Bild → Eigenschaften → Symbolisierung → Mehrkanalfarbe.
   - Rot = Band 3, Grün = Band 2, Blau = Band 1 (Reihenfolge blue, green, red, nir, swir1, swir2).
   - Strecken: „Min/Max-Werteinstellungen“ → Kumulativer Zählschnitt 2–98 %.
4. **Hintergrund zum Vergleichen:**
   - XYZ-Kachel „Google Satellite“ oder „Esri World Imagery“.
   - Für Tirol der tiris-Orthofoto-WMS: `https://gis.tirol.gv.at/arcgis/services/Service_Public/orthofoto/MapServer/WMSServer`.
   - Für Südtirol der WMS des Geoportals Südtirol: `https://geoservices.buergernetz.bz.it/mapproxy/wms`.
5. **Vergleichen:**
   - Karte über das Satellitenbild legen und die Deckkraft auf 50 % stellen.
   - Oder mit dem Werkzeug „Karten vergleichen“ bzw. dem Plugin „MapSwipe Tool“ hin und her wischen.
   - Mit dem Werkzeug „Objekte abfragen“ (i) siehst du an jedem Pixel Klasse, Label und
     Sicherheit nebeneinander.

---

## 4 Vergleichsbilder mit Skript 17 (am schnellsten)

Skript `skripte/17_vergleich_ausschnitte.py` macht für etwa 16 Ausschnitte (je 3 × 3 km) je ein
Bild. Es liest nur und ändert nichts am Modell oder an den Karten.

**Aufbau jedes Bildes:**
- Zwei Zeilen: 1990 und 2025.
- Spalten 1–3: Landsat-Sommerbild, Label, Endkarte.
- Spalte 4: oben die Sicherheit des Modells, unten die Veränderungskarte.

**Welche Ausschnitte:**
- 4 feste Orte: Sölden, Obergurgl/Hochgurgl, Längenfeld, Gepatschferner.
- Je 2 Ausschnitte mit den meisten Pixeln zu jeder Prüffrage aus Abschnitt 5:
  - Grünland → Wald
  - Wald → Grünland
  - Sonstiges → Grünland
  - Siedlung zu viel
  - Acker unklar
  - Wald/Grünland 2025 vertauscht

Dazu kommt `Ausschnitte.csv` mit Koordinaten, Google-Maps-Link und einer leeren Spalte
`Mein_Urteil` zum Ausfüllen.

Aufruf im VS-Code-Terminal (Repo-Ordner, nach `git pull`):

```bash
env -u PROJ_DATA -u GDAL_DATA -u GDAL_DRIVER_PATH \
  /mnt/data1/G4_Landnutzung/venv_karten/bin/python projekt-seminar/Gruppe4/skripte/17_vergleich_ausschnitte.py \
  --daten /mnt/data1/G4_Landnutzung/01_roh \
  --karten /mnt/data1/G4_Landnutzung/05_karten/veraenderung_landsat_lauf3_hist_ghsl \
  --rohkarten /mnt/data1/G4_Landnutzung/05_karten/landsat_lauf3_hist_ohne_pisten \
  --aus /mnt/data1/G4_Landnutzung/07_pruefung/ausschnitte
```

Die Bilder liegen danach in `/mnt/data1/G4_Landnutzung/07_pruefung/ausschnitte/`. In VS Code
anklicken, dann mit den Pfeiltasten durchblättern.

Weitere Optionen:
- `--je-frage 4`: mehr Ausschnitte je Prüffrage
- `--groesse-km 5`: größere Ausschnitte
- `--jahre 2000 2018`: andere Jahre

---

## 5 Worauf achten? Prüffragen zur Klassifizierung

Allgemein:
- **Precision** = Wie viel von dem, was die Karte als Klasse X zeigt, ist laut Label wirklich X?
- **Recall** = Wie viel vom echten X findet die Karte?
- In den Konfusionsmatrizen sind die Zeilen das Label und die Spalten die Vorhersage. Die
  Diagonale ist richtig, alles andere sind Verwechslungen.

Werte aus `modell/landsat_lauf3_hist_2026-12-16/` (Validierungsblöcke 2025, nicht trainiert):

| Klasse | Precision | Recall | F1 | Einschätzung |
|---|---:|---:|---:|---|
| Wald/Gebüsch | 0,91 | 0,91 | 0,91 | gut |
| Sonstiges | 0,94 | 0,94 | 0,94 | gut |
| Grünland | 0,87 | 0,82 | 0,84 | ordentlich, Verwechslung mit Wald |
| Acker/Sonderkulturen | 0,81 | 0,86 | 0,84 | gut 2025, 1990 schwächer |
| Siedlung/Verkehr | 0,41 | 0,77 | 0,53 | **zu viel** (deshalb GHSL-Maske) |
| Piste/Planierung | 0,26 | 0,13 | 0,17 | unbrauchbar, deshalb Pisten aus Skript 10 |
| **Gesamt** | | | Macro-F1 0,71 | OA 0,89 |

### a) Wald ↔ Grünland

- **Konfusion 2025:**
  - Von 122.298 Grünland-Pixeln hält das Modell 10.246 (8 %) für Wald.
  - Von 135.097 Wald-Pixeln hält es 8.677 (6 %) für Grünland.
- **1990** war das früher der Hauptfehler: Wald wurde für Grünland gehalten. Nach dem
  Nachtraining (lauf3_hist) liegt der Wald-Recall 1990 bei 0,91 statt 0,84.
- **Worauf im Bild achten:**
  - Lichte Lärchenwälder, Waldränder und Latschen an der Waldgrenze.
  - Schattige Nordhänge.
  - Wo der Wald im Satellitenbild klar dunkel ist, die Karte aber Grünland zeigt, ist es ein
    Modellfehler.
- **Folge:** Grünland → Wald (63 km²) und Wald → Grünland (50 km²) gleichen sich fast aus. Beide
  sind eher Obergrenzen.
- **Prüfen:** Ausschnitte `Gruenland_zu_Wald`, `Wald_zu_Gruenland` und `Wald_Gruenland_2025`.
  - Echte Aufgabe sieht man als zusammenhängende Flächen am Waldrand oder auf Almen.
  - Fehler sieht man als verstreute Einzelpixel oder als Wechsel, die im Satellitenbild nicht
    zu sehen sind.

### b) Siedlung/Verkehr zu hoch

- Die Karte zeigt 2025 1,9 % Siedlung, das Label 1,3 % (vor der GHSL-Maske waren es 2,8 %).
- **Worauf achten:**
  - Rote Pixel auf Schotterflächen, Kiesbänken, Geröll, hellen Felsflächen, Parkplätzen oder
    Baustellen.
  - Rote Pixel entlang von Bächen.
- **Prüfen:** Ausschnitte `Siedlung_zu_viel` und Sölden.
  - Sind die roten Flächen im Label nicht da, im Satellitenbild aber bebaut (neue Häuser,
    Straßen), dann ist das **Label** veraltet und nicht die Karte.

### c) Pisten

- Pisten kommen aus Skript 10 (Lift-Baujahre, an Orthofotos geprüft), nicht aus dem U-Net.
- **Worauf achten:** Lila Flächen sollten zu sichtbaren Pistenschneisen passen
  (Obergurgl/Hochgurgl, Sölden).
- Waldschneisen erkennt das Landsat-Modell selbst nicht.

### d) Acker/Sonderkulturen

- Kommt praktisch nur im Süden vor: Vinschgau, Obst und Wein.
- 1990 ist der Recall nur 0,44. Viele alte Acker-Pixel hält das Modell für Grünland.
- **Prüfen:** Ausschnitte `Acker_unklar`.
  - Obstanlagen sind im Satellitenbild regelmäßige, gestreifte Flächen im Talboden.

### e) Sonstiges → Grünland (99 km²)

- Der größte Übergang in der Matrix.
- Möglich sind drei Ursachen:
  - echte Begrünung im Gletschervorfeld oder über der Schneegrenze
  - Schnee bzw. Schatten im Bild von 1990
  - ein Unterschied der Labels (CORINE 1990 gegen WorldCover 2025)
- **Prüfen:** Ausschnitte `Sonstiges_zu_Gruenland` und Gepatschferner.
  - Liegt das Grünland 2025 dort, wo 1990 noch Eis oder frischer Moränenschutt war, ist es echt.
  - Liegt es auf Fels in Steilhängen, ist es ein Fehler.
- Das fließt nicht in Ausbau oder Aufgabe ein, ist aber für die Bewertung wichtig.

### f) Allgemein

- **Sicherheit unter etwa 60 %** (Spalte 4 oben) zeigt, wo das Modell selbst unsicher ist.
- **Flackern** (`Flackern_landsat.csv`): Die Klasse wechselt und kehrt im nächsten Stichjahr
  zurück. Am häufigsten passiert das bei Grünland (5,6 %) und Acker (4,8 %). Das sind fast
  immer Fehler einzelner Jahre.
- **Labels sind nicht fehlerfrei.**
  - 1990–2010 kommen sie aus CORINE (100 m, grob).
  - Wenn Karte und Satellitenbild übereinstimmen, aber das Label abweicht, ist meist das
    Label falsch.
- Für die belastbare Genauigkeit gilt später der unabhängige Test an 300 Orthofoto-Punkten
  (PR 15). Die Kennzahlen hier vergleichen nur mit den Labels.

### Vorschlag zum Festhalten

In `Ausschnitte.csv` je Ausschnitt in `Mein_Urteil` eintragen:
- `passt`
- `Karte falsch: …`
- `Label falsch: …`

Dann sieht man, welche Fehler sich häufen. Die ausgefüllte CSV kann ins Repo nach
`Gruppe4/pruefung/` (keine PNGs ins Repo).
