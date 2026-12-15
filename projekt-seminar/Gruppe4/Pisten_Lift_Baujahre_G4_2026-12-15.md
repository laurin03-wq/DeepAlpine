# Pisten je Stichjahr aus Lift-Baujahren (Gruppe 4), Stand 15.12.2026

**Entscheidung Laurin (15.12.):** Pisten aus dem U-Net sind auch mit Sentinel-2 und Gelände zu ungenau. Für 2025 markiert das Modell 41,7 km² statt 18 km². Deshalb werden die Pisten für alle Stichjahre aus Fremddaten rekonstruiert. Variante A: Lift-Baujahre, geprüft an Orthofotos. Reicht das nicht, folgt Variante B: Pisten auf Orthofotos digitalisieren.

**Abweichung vom Antrag (dokumentieren):** Im Antrag sollte das U-Net auch die Klasse Piste/Planierung liefern. Jetzt kommen die Pisten aus OSM und der Liftgeschichte. Das U-Net liefert weiter die übrigen fünf Klassen.

## Vorgehen (Skript `skripte/10_pisten_historisch.py`)

1. **Lifte:** 187 Lifte aus OSM im Gebiet (+500 m). Für jeden Lift wird das erste Jahr festgehalten, in dem auf seiner Trasse überhaupt ein Lift fuhr, Vorgängeranlagen eingeschlossen. Die Tabelle steht in `pisten/Lifte_Baujahre_G4_2026-12-15.csv` (Spalten `erstes_jahr`, `quelle`, `sicher`).
   - Quellen: Seilbahn-Datenbank lift-world.info, Chronik der Bergbahnen Sölden, Historie der Schnalstaler Gletscherbahnen, Firmengeschichte Kaunertaler Gletscher.
   - 107 Lifte sind belegt (`sicher = 1`). 80 beruhen auf einer Annahme oder einer unklaren Zuordnung, meist kleine Lifte und Randgebiete (Vent, Pfelders, Stubai-Rand, Venet). Für sie gilt standardmäßig 1980.
   - 9 reine Transportseilbahnen (Texelbahn, Aschbach u. a.) zählen nicht.
2. **Pisten:** 1.058 heutige OSM-Pisten (downhill) im Gebiet. Je Piste wird ihr höchster Punkt (Höhenmodell, Skript 09) bestimmt. Das Jahr der Piste ergibt sich daraus so:
   - **Zugang** (613 Pisten, 14,1 km²): Eine Bergstation liegt höchstens 300 m vom Startpunkt entfernt. Es zählt das früheste Jahr dieser Lifte.
   - **Netz** (421 Pisten, 6,9 km²): Die Piste zweigt höchstens 50 m entfernt von einer anderen Piste ab und übernimmt deren Jahr.
   - **nächster Lift** (24 Pisten, 0,8 km²): sonst der nächstgelegene Lift.
3. **Raster:** Die Rasterung folgt den Regeln aus Skript 04 (Pistenflächen als Fläche, Pistenlinien als 30-m-Band). Ausgabe sind `Pisten_Jahr_{landsat30m,s2_10m}.tif` mit Band 1 = Jahr der Fläche und Band 2 = Jahr der Linie. Im Stichjahr S liegt eine Piste vor, wenn 0 < Jahr ≤ S.

## Ergebnis: Pistenfläche im Untersuchungsgebiet (km²)

| Skigebiet | 1990 | 2000 | 2010 | 2018 | 2025 |
|---|---|---|---|---|---|
| Sölden | 4,63 | 4,85 | 4,85 | 4,85 | 4,85 |
| Obergurgl-Hochgurgl | 1,92 | 1,97 | 1,97 | 1,97 | 1,97 |
| Nauders am Reschenpass | 1,53 | 1,53 | 1,60 | 1,60 | 1,60 |
| Pitztaler Gletscher | 1,33 | 1,33 | 1,33 | 1,33 | 1,33 |
| Schnalstal | 0,46 | 0,59 | 1,12 | 1,12 | 1,12 |
| Hochzeiger | 1,02 | 1,02 | 1,02 | 1,02 | 1,02 |
| Kaunertaler Gletscher | 0,39 | 0,72 | 0,72 | 0,72 | 0,81 |
| Schöneben - Belpiano | 0,76 | 0,76 | 0,76 | 0,76 | 0,76 |
| Hochoetz | 0,39 | 0,47 | 0,47 | 0,57 | 0,57 |
| Stubai (Rand) | 0,54 | 0,54 | 0,54 | 0,54 | 0,54 |
| Rifflsee | 0,28 | 0,47 | 0,50 | 0,50 | 0,50 |
| Vent | 0,47 | 0,47 | 0,47 | 0,47 | 0,47 |
| Fendels | 0,23 | 0,28 | 0,28 | 0,28 | 0,28 |
| Watles | 0,26 | 0,26 | 0,26 | 0,26 | 0,26 |
| Venet | 0,25 | 0,25 | 0,25 | 0,25 | 0,25 |
| Pfelders | 0,25 | 0,25 | 0,25 | 0,25 | 0,25 |
| ohne Zuordnung | 0,25 | 0,25 | 0,25 | 0,25 | 0,25 |
| Serfaus-Fiss-Ladis, Galtwiesen | 0,06 | 0,06 | 0,06 | 0,06 | 0,06 |
| **Gesamt** | **15,02** | **16,08** | **16,71** | **16,81** | **16,90** |

Die Pistenfläche wächst von 1990 bis 2025 um 1,9 km² (+13 %), vor allem bis 2010. Den größten Zuwachs haben Schnals (Hintereis 1991, Teufelsegg 2001, Roter Kofel 2002), Kaunertal (Ochsenalm 1991/94, Falginjoch 1997), Rifflsee (Grubenkopf 1996) und Sölden (Gletscherexpress, Seekogl, Einzeiger 1998, Schwarzkogl 1999). Zum Vergleich: Das Label 2025 hat 18,0 km², weil dort zusätzlich die Planungszonen des Skipistenplans Südtirol enthalten sind.

## Grenzen

- **Nur heutige Pisten:** Aufgelassene Pisten (z. B. Wiesejaggl im Kaunertal, abgebaut 2003) fehlen in den frühen Jahren. Die Fläche 1990 ist dadurch eher zu klein.
- **Erweiterungen ohne neuen Lift** werden nicht erfasst. Gemeint sind Pisten, die an einer alten Trasse verbreitert, planiert oder neu angelegt wurden. Die Zunahme ist dadurch eher zu klein.
- **Zuordnung über die Bergstation:** Bei dichten Liftnetzen (Sölden, Gurgl) kann eine Piste einem älteren Nachbarlift zugeordnet werden.
- **Annahmen** (`sicher = 0`) betreffen 7,3 km² der Pisten (Summe der Einzelflächen vor dem Zusammenführen). Den größten Teil davon machen Randgebiete aus, in denen sich vermutlich wenig geändert hat.

## Nächster Schritt: Stichprobe an Orthofotos

`pisten/Stichprobe_Orthofotos_2026-12-15.geojson` enthält 45 Pisten:

- 25 laut Rekonstruktion nach 1990 neu: die größten je Skigebiet.
- 20 laut Rekonstruktion schon 1990 vorhanden: je Skigebiet bis zu 2 zufällig gewählte.

Zu prüfen ist jeweils, ob die Piste auf dem Orthofoto vor bzw. nach dem rekonstruierten Jahr zu sehen ist. Verfügbare Orthofotos: Tirol ab 1999 (tiris), Südtirol 1989/90, 1999, 2008/11, 2017, 2025. Wenn mehr als etwa 20 % der Stichprobe falsch liegen, wird Variante B nötig (Digitalisieren).
