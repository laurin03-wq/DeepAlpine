# Pisten-Nachprüfung an Orthofotos (Gruppe 4, 15.12.2026)

Fortsetzung der Stichprobe (`Pisten_Orthofoto_Stichprobe_G4_2026-12-15.md`, Abschnitt 6).
Variante A bleibt. Nachgeprüft wurden alle 214 riskanten Pisten aus
`pisten/Nachpruefung_Pisten_2026-12-15.geojson` (Nr. 101–314, 4,16 km²). Die Auswahl umfasst
Waldschneisen (Ring ≥ 50 % Wald) und unsichere „neu nach 1990“.

## Vorgehen

- `skripte/11_orthofoto_chips.py` hat je Piste ein Vergleichsbild erzeugt: Jahrgang bis 1990 und
  erster Jahrgang nach 1990. Quellen sind die öffentlichen WMS von Tirol (tiris) und Südtirol.
- Wo nach 1990 noch Wald stand, kamen weitere Jahrgänge über `--zusatz NR:LAYER` dazu
  (Tirol 2005–2023, Südtirol 1999–2023).
- Bewertung je Jahrgang mit ja / nein / unklar, Urteil je Piste:
  - **„schon 1990“:** Ist die Schneise im Bild bis 1990 sichtbar, gilt sie als bestätigt. Ist sie
    erst im ersten Bild nach 1990 sichtbar, gilt sie als unklar (Bau 1974–2003); das Lift-Jahr
    bleibt. Fehlt sie auch dort, wurde mit Zusatz-Jahrgängen eingegrenzt.
  - **„neu nach 1990“:** Vorher nicht da und danach da heißt bestätigt, sonst wurde eingegrenzt.
  - **Korrekturjahr:** das erste Flugjahr, auf dem die Piste sichtbar ist, auch im Bau. Das gilt
    ebenso, wenn dieses Flugjahr vor dem Lift-Jahr liegt.
- **Konventionen:**
  - Unklar sind Piste auf Weide, Almwiese, lichtem Wald, Gletscher, im Hochgebirge oder auf einem
    schon vorhandenen Weg.
  - Eine Weg-Schneise im Wald, die vor 1990 sichtbar ist, gilt als bestätigt.
  - „Falsch“ gilt nur, wenn der überwiegende Teil der Piste vorher Wald war und später sichtbar
    gerodet ist. Wurde nur ein Teilstück später gerodet, ist das Urteil unklar ohne Korrektur
    (Nr. 119, 127, 176).

## Ergebnis

| Kriterium | Gruppe | bestätigt | falsch | unklar | gesamt |
|---|---|---:|---:|---:|---:|
| Waldschneise | schon 1990 | 52 | 7 | 98 | 157 |
| Waldschneise | neu nach 1990 | 2 | 0 | 3 | 5 |
| Waldschneise + unsicher neu | neu nach 1990 | 2 | 0 | 2 | 4 |
| unsicher neu | neu nach 1990 | 7 | 3 | 38 | 48 |
| **gesamt** | | **63** | **10** | **141** | **214** |

- **Nach Land:**
  - Tirol: 51 bestätigt, 5 falsch, 117 unklar.
  - Südtirol: 12 bestätigt, 5 falsch, 24 unklar.
- **Fläche:** bestätigt 1,81 km², falsch 0,09 km², unklar 2,26 km².
- **Anteil falsch:** 10 von 73 entscheidbaren Pisten, also 14 %. Davon ändern nur 7 ein Stichjahr:
  Bei den drei Kaunertaler Pisten liegen Lift-Jahr 2025 und Korrekturjahr 2020 beide zwischen den
  Stichjahren 2018 und 2025.
- **Gründe für „unklar“ (141 Pisten):**
  - 40 Schneisen sind erst 2001/03 sichtbar (Bau 1974–2003, Lift-Jahr bleibt).
  - 92 liegen auf Weide, Alm, Gletscher, im Hochgebirge, auf schon vorhandenen Wegen oder in
    lichtem Wald.
  - 7 sind in keinem Jahrgang bis 2023 als Schneise sichtbar: Nr. 111, 112, 114, 200, 220, 232
    und 285 (Westteil). Vermutlich sind das schmale Skiwege oder die OSM-Lage ist verschoben.
  - 2 sind Teilflächen: Nr. 119 und 176.
- **Skigebiete mit Korrekturen:**
  - Schöneben (4 Pisten): Rodungen 2009–2011 und 2016–2020 mit neuen Liftstationen.
  - Kaunertal (3), Hochzeiger (1), Pfelders (1), ohne Zuordnung (1, Tirol an der Grenze zu Südtirol).
  - Hochoetz, Sölden und Nauders bestätigen sich überwiegend oder bleiben unklar.

Dateien:
- `pisten/Nachpruefung_Ergebnis_2026-12-15.csv`: je Piste und Jahrgang.
- `pisten/Nachpruefung_Ergebnis_Pisten_2026-12-15.csv`: Urteil je Piste, mit `korrektur_jahr`
  und `falsches_stichjahr`.

## Korrekturen

Neu in `pisten/Pisten_Korrekturen_Orthofoto.csv`, Quelle „Orthofoto-Nachprüfung 2026-12-15 Nr. N“:

| Nr. | Skigebiet | Piste | Jahr alt | Jahr neu | falsche Stichjahre | Befund |
|---:|---|---|---:|---:|---|---|
| 159 | Hochzeiger | Zirben-Abfahrt | 1986 | 2010 | 1990, 2000 | 2005 lichter Wald, 2010 gerodet mit neuem Gebäude |
| 169 | Kaunertaler Gletscher | 18 Wiesejaggl | 2025 | 2020 | – | 2015 Geröll, 2020 Lift und Planierung |
| 170 | Kaunertaler Gletscher | 14 | 2025 | 2020 | – | 2003 Gletscher, 2020 Lift und Planierung |
| 174 | Kaunertaler Gletscher | Wiesejaggl | 2025 | 2020 | – | 2020 planiert mit Schneedepots |
| 236 | Pfelders | – | 1980 | 2020 | 1990–2018 | Waldbogen bis 2015 Wald, 2020 gerodet |
| 259 | Schöneben | – | 1972 | 2020 | 1990–2018 | bis 2015 Wald, 2020 gerodet |
| 260 | Schöneben | Hölltentl | 1972 | 2020 | 1990–2018 | bis 2015 Wald, 2020 gerodet |
| 264 | Schöneben | 12: Erlebnisabfahrt Haideralm | 1972 | 2020 | 1990–2018 | bis 2015 Wald, 2020 gerodet mit Liftstation |
| 271 | Schöneben | Talabfahrt Schöneben | 1988 | 2011 | 1990–2010 | bis 2008 Wald, 2011 gerodet an neuer Station |
| 312 | ohne Zuordnung | – | 1980 | 1997 | 1990 | 1989/90 Wald, 1992–97 frisch geschlagen; Flugjahr im Mosaik unbekannt, 1997 als Obergrenze |

Für Südtirol fehlen 2014 und 2017 für diese Pisten (Datenanteil 0 %). 2015 war vorhanden.

## Pistenfläche je Stichjahr (km², `10_pisten_historisch.py --korrekturen`)

| Stichjahr | ohne Korrektur | nach Stichprobe (3 Korr.) | nach Nachprüfung (13 Korr.) |
|---:|---:|---:|---:|
| 1990 | siehe `pisten/alt/` | 15,02 | **14,98** |
| 2000 | | 16,06 | **16,03** |
| 2010 | | 16,69 | **16,67** |
| 2018 | | 16,83 | **16,81** |
| 2025 | | 16,90 | **16,90** |

- Die Nachprüfung verschiebt höchstens 0,04 km² (1990). Der Zuwachs 1990–2025 steigt dadurch von
  1,88 auf 1,92 km².
- Die bisherige Tabelle liegt in
  `pisten/alt/Pisten_Flaeche_je_Stichjahr_2026-12-15_Stichprobe.csv`.

**Änderung an Skript 10:**
- Fehler: Korrigierte Pisten verloren ihr Skigebiet, wenn sie über „Netz“ statt „Zugang“
  zugeordnet waren. Sie landeten dann in „ohne Zuordnung“. Das betraf auch Nr. 19 (Hochoetz) aus
  der Stichprobe.
- Jetzt erben sie das Skigebiet vom Netz-Nachbarn oder vom nächsten Lift. Die Jahre und die
  GESAMT-Werte ändert das nicht, nur die Aufteilung nach Skigebieten.

**Änderung an Skript 11:** Der Lauf brach bei Pisten ohne Skigebiet ab (Nr. 309–314). Die
Ausgabezeile ist jetzt robust; 309–314 wurden nachgerechnet.

## Grenzen der Prüfung

- **Bildlücken:**
  - Tirol hat keine Orthofotos aus 1975–1998. Schneisen, die erst 2001/03 sichtbar sind, lassen sich
    nur auf 1974–2003 eingrenzen. Wo 1970–74 ohne Daten war, kam 1950–54 als Vorbild zum Einsatz
    (Eingrenzung dann 1954–2003).
  - Südtirol 1992–97 ist ein Mosaik ohne Flugjahr je Kachel.
  - Es gibt kein Orthofoto ab 2025; der letzte Jahrgang ist 2023.
- **Nicht unterscheidbar:** Weide, Almwiese, lichter Wald, Gletscher und bestehende Fahrwege sind
  von einer Piste nicht zu trennen. Deshalb sind 66 % der Pisten unklar. Für die Daten heißt das:
  Das Lift-Jahr bleibt.
- **Auflösung und Lage:** Schmale Skiwege im Wald sind bei 1 m teils nicht sichtbar. Bei einigen
  Pisten weicht die OSM-Lage um einige Meter ab (Nr. 232).
- **Teilflächen:** Liegen sie nur teilweise in später gerodetem Wald, werden sie nicht korrigiert
  (Nr. 119, 127, 176). Die Fläche 1990–2018 ist dort leicht überschätzt.
- **Ein Prüfer, keine Zweitbewertung.** Die Bewertung ist in den CSVs je Jahrgang nachvollziehbar.
  Die Bilder liegen am Uni-Rechner, nicht im Repo.
