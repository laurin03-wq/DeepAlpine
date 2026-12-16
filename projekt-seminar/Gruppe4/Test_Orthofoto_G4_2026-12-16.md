# Unabhängiger Test an Orthofoto-Punkten (AP 4.3.2) – Vorgehen

Gruppe 4 „Landnutzung“ · Stand 16.12.2026 · Skripte 15 und 16

## 1 Warum

Foliensatz 04 („Testen & Validieren“) verlangt getrennte Trainings-, Validierungs- und Testdaten.
Bisher fehlt der Testteil:

- Das beste Modell wird nach Macro-F1 auf den Validierungsblöcken 2025 gewählt, und auf denselben
  Blöcken werden die Kennzahlen berichtet. Das ist eine Validierung, kein Test.
- Alle bisherigen Kennzahlen messen die Übereinstimmung mit den Labels (WorldCover, OSM, tiris,
  CORINE, WSF), nicht mit der Wirklichkeit. 1990–2010 stützen sich auf CORINE (100 m).

Der Antrag sieht dafür in AP 4.3.2 vor: „Kontrolle von etwa 300 zufälligen Punkten je Stichjahr
auf Orthofotos, für 1990 und 2000 vor allem in Südtirol“ und „Berechnung von Gesamtgenauigkeit,
F1-Score und IoU je Klasse“. **Entscheidung Laurin (16.12.):** genau so umsetzen. Am bisherigen
Training ändert sich nichts.

## 2 Stichprobe (Skript 15 `ziehen`)

- **Grundgesamtheit:** alle Landsat-Zellen (30 × 30 m) im Untersuchungsgebiet. Die Bezugsfläche
  eines Punktes ist diese Zelle.
- **300 feste Punkte**, 150 in Nordtirol und 150 in Südtirol. Dieselben Punkte werden in allen
  fünf Stichjahren angesprochen (Panel). Damit lassen sich auch die Übergänge 1990 → 2025 aus
  AP 4.4 prüfen.
- **Geschichtet** nach Region × Klasse des Labels 2025 (0–6). Jede Schicht bekommt mindestens 15
  Punkte, der Rest geht nach Fläche. So haben auch Pisten (0,6 %), Siedlung (1,2 %) und Acker
  (1,0 %) genug Punkte. Wird Skript 15 mit der Veränderungskarte aus Skript 13 aufgerufen
  (`--veraenderung`), kommen die Schichten „Ausbau laut Karte“ und „Nutzungsaufgabe laut Karte“
  hinzu. Das wird empfohlen, weil Veränderung selten ist und sonst kaum Punkte bekommt.
- Mindestabstand 250 m, fester Zufallsstartwert (2026). Die Nummern sind gemischt, damit man beim
  Ansprechen die Schicht nicht erkennt.
- **Südtirol** sind die Gemeinden 1–11 der Gebietsdatei. Skript 15 erkennt sie daran, dass ihr
  Label 2000 aus der Realnutzungskarte Südtirol stammt (Quelle 5).
- Probelauf im Container: 300 Punkte, davon 61 in den 32 Validierungsblöcken. Die Schichten sind
  in Abschnitt 7 aufgeführt.

## 3 Orthofotos je Stichjahr (Skript 15 `chips`, nur am Uni-Rechner)

| Stichjahr | Südtirol (Geoportal) | Nordtirol (tiris, Flugjahr je Ort) |
|---|---|---|
| 1990 | 1989/90 RGB | **keins** (1970–82 zu alt) → 1990 nur Südtirol |
| 2000 | 1999 RGB, sonst 2003 SW | 1999–2004 |
| 2010 | 2011, sonst 2008, 2006 | 2009–2012, sonst 2004–2009, 2013–2015 |
| 2018 | 2017, sonst 2020, 2015 | 2016–2018, sonst 2019–2021, 2013–2015 |
| 2025 | 2023, sonst 2020 | aktuell, sonst 2022, 2019–2021 |

- Genommen wird der erste Jahrgang mit Bilddaten in der Zelle und höchstens 4 Jahren Abstand
  zum Stichjahr. Flugjahr und Abstand stehen in der Tabelle.
- Ausschnitt 300 × 300 m, die 30-m-Zelle ist rot umrandet. Alle Stichjahre eines Punktes stehen
  nebeneinander in `punkte/<nr>.png`.

## 4 Ansprechen und Kontrolle

1. **Ansprache:** Claude in VS Code sieht sich jedes Bild an und füllt `Test_Referenz.csv` aus.
   Je Punkt und Jahr gibt es die Spalten `klasse` (1–6, 9 = nicht beurteilbar), `sicher` (1/0),
   `misch` (1, wenn keine Klasse über die Hälfte der Zelle hat) und `bemerkung`. Die Ansprache ist
   blind: Sie nutzt weder die Schicht noch die Karten noch die Labels.
2. **Kontrolle durch die Gruppe:** `15_test_stichprobe.py kontrolle` listet alle unsicheren
   Ansprachen und zufällig 10 % der sicheren, ohne die vergebene Klasse. Laurin, Yufei und Ben
   tragen dort ihre Klasse ein (auch auf eine Datei je Person verteilt, `Test_Kontrolle_<Name>.csv`;
   Skript 16 liest alle `Test_Kontrolle*.csv`, auch aus Excel mit Semikolon). Zählt die Kontrolle, gilt sie. Die Übereinstimmung zwischen
   Ansprache und Kontrolle wird berichtet.
3. **Aufwand:** Bei 300 Bildern mit 5 Jahren ergeben sich etwa 1.350 Ansprachen (1990 nur 150). Das
   macht Claude. Für die Gruppe bleiben voraussichtlich 250–400 Kontrollen, bei etwa 20 Sekunden
   je Ansprache rund 2 Stunden, aufgeteilt auf drei Personen.

### Interpretationsschlüssel

Es gilt die Klasse mit dem **größten Flächenanteil in der roten 30-m-Zelle**. Die Definitionen
folgen den Labels (Skript 04).

| Klasse | Erkennbar an | Grenzfälle |
|---|---|---|
| 1 Piste/Planierung | Skipisten, planierte oder eingesäte Schneisen, Erdbau im Skigebiet, Speicherteiche | Naturbelassene Almwiese im Skigebiet ohne Planierspuren → 3 |
| 2 Siedlung/Verkehr | Gebäude, Hofflächen, Parkplätze, Straßen (breiter als Wirtschaftswege), Bahn, Gewerbe | Einzelnes Gebäude: nur bei mehr als der halben Zelle, sonst `misch` = 1 |
| 3 Grünland | Wiesen, Weiden, Almen, alpine Rasen mit mindestens halber Pflanzendecke | Lärchwiese mit weniger als halber Kronendeckung → 3 mit Bemerkung |
| 4 Wald/Gebüsch | Baumkronen, Latschen, Grünerlen, geschlossene Zwergstrauchheide | Junge Aufforstung mit erkennbaren Bäumen → 4 |
| 5 Sonstiges | Fels, Schutt, Gletscher, Wasser, offene Böden, Vegetation unter der halben Zelle | Moräne mit lückigem Rasen → 5, wenn mehr als die Hälfte offen ist |
| 6 Acker/Sonderkulturen | Obstanlagen (Reihen), Weinberge, Äcker | Wiese zwischen Obstreihen gehört zu 6 |
| 9 nicht beurteilbar | Schnee, tiefer Schatten, Wolke, Bildlücke, unscharf | Lieber 9 als raten |

`sicher` = 0, wenn zwei Klassen plausibel sind. Das Schwarzweiß-Bild (Südtirol 2003) und die
Bilder von 1989/90 sind unschärfer, dort ist mehr Unsicherheit zu erwarten.

## 5 Auswertung (Skript 16)

- **Gewichte:** Ein Punkt der Schicht h steht für N_h / n_h Zellen. Daraus entsteht die
  Fehlermatrix in Flächenanteilen (Stehman 2014, Schichten ≠ Kartenklassen). Ungewichtete
  Punktzahlen wären wegen der überproportionalen seltenen Klassen verzerrt.
- **Kennzahlen je Karte und Stichjahr:** Gesamtgenauigkeit (OA), Macro-F1 sowie je Klasse UA
  (Precision), PA (Recall), F1 und IoU. Dazu die Flächen je Klasse laut Karte und laut Referenz
  (fehlerbereinigte Flächenschätzung). Alle Werte mit 95-%-Konfidenzintervall
  (Bootstrap innerhalb der Schichten).
- **Gebiete:** gesamt, Nordtirol, Südtirol und „Validierungsblöcke“ (nur Flächen, die das Modell im
  Training nie gesehen hat). 1990 gibt es nur Südtirol.
- **Referenz „alle“ und „nur sicher“:** Die zweite Variante dient als Empfindlichkeitsprüfung.
- **Veränderung** je Paar von Stichjahren: stabil / Ausbau (→ Piste oder Siedlung) / Zuwachsen
  (Grünland → Wald) / andere Änderung. Berichtet werden UA, PA und F1 sowie die Fläche je Kategorie
  laut Karte und Referenz. Das prüft direkt die Kernaussagen aus AP 4.4 (z. B. Grünland → Wald).
- **Karten, die geprüft werden:** die Endkarten aus AP 4.4 (Skript 13, mit und ohne GHSL-Maske), die U-Net-Karten von
  `landsat_lauf3_hist` und `landsat_lauf1`, Sentinel-2 `s2_lauf2_gelaende` (2018/2025) und
  zum Vergleich die Labels selbst. Damit wird auch die Güte der Labels sichtbar.
- **Prüfung im Container:** mit künstlicher Referenz (Label plus 15 % Zufallsfehler) und
  verrauschten Karten. Die geschätzte Pistenfläche der Label-Karte 2025 trifft die bekannten
  18,0 km² genau, die OA liegt beim erwarteten Wert. Den Schritt `chips` habe ich mit nachgebildeten
  WMS-Antworten geprüft. Am echten WMS ist er noch nicht gelaufen, weil die Dienste aus dem
  Container gesperrt sind.

## 6 Abweichungen vom Antrag (dokumentieren)

- **1990 nur Südtirol** mit 150 Punkten statt 300: Für Nordtirol gibt es kein Orthofoto zwischen
  1982 und 1999. Der Antrag nennt das als Risiko AP 4.2.
- **Sechs Klassen** statt fünf (Acker/Sonderkulturen, Entscheidung 12.12.).
- Die Punkte sind fest über alle Jahre (Panel), nicht je Jahr neu gezogen. Das ist mit „300
  zufälligen Punkten je Stichjahr“ vereinbar und erlaubt zusätzlich die Prüfung der Veränderung.
- Die Ansprache macht Claude, die Gruppe kontrolliert Unsicheres und eine Zufallsauswahl.
  Das gehört in die KI-Dokumentation.

## 7 Schichten im Probelauf (ohne Veränderungsschichten)

| Schicht | Fläche km² | Punkte |
|---|---:|---:|
| Nordtirol: ohne Label / Piste / Siedlung / Grünland / Wald / Sonstiges / Acker | 127,6 / 13,2 / 20,9 / 459,9 / 508,1 / 653,7 / 0,7 | 18 / 15 / 16 / 27 / 28 / 31 / 15 |
| Südtirol: ohne Label / Piste / Siedlung / Grünland / Wald / Sonstiges / Acker | 80,0 / 4,9 / 14,0 / 346,3 / 383,8 / 307,9 / 30,1 | 18 / 15 / 16 / 28 / 30 / 27 / 16 |

Die endgültige Stichprobe zieht Claude in VS Code am Uni-Rechner mit der Veränderungskarte von
`landsat_lauf3_hist`. Dann haben die großen Klassen je Region etwa 19–20 Punkte, Ausbau und
Nutzungsaufgabe je 15–16.

## 8 Ablauf am Uni-Rechner

Prompt: `Prompt_VSCode_Test_Orthofoto_2026-12-16.md` (Projektdateien).

1. Wenn Skript 13 mit `landsat_lauf3_hist` und GHSL-Maske gelaufen ist: `15 ziehen --veraenderung …`.
2. `15 chips` (WMS, etwa 1–2 Stunden für 300 Punkte; Neustart überspringt fertige Bilder).
3. Claude in VS Code spricht an und schreibt `Test_Referenz.csv`.
4. `15 kontrolle`, dann kontrolliert die Gruppe.
5. `16` für alle Karten, Ergebnis in `Gruppe4/test/` und Abschnitt „Ergebnis“ in diesem Bericht.

Literatur: Stehman, S. V. (2014). Estimating area and map accuracy for stratified random sampling
when the strata are different from the map classes. International Journal of Remote Sensing,
35(13), 4923–4939. Olofsson, P. et al. (2014). Good practices for estimating area and assessing
accuracy of land change. Remote Sensing of Environment, 148, 42–57.
