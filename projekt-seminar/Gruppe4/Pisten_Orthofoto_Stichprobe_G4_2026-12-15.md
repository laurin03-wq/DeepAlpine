# Pisten-Rekonstruktion (Variante A) – Prüfung an Orthofotos

Gruppe 4 „Landnutzung“ · Stand 15.12.2026

Wir prüfen die Stichprobe aus `Pisten_Lift_Baujahre_G4_2026-12-15.md`: 45 Pisten, davon
25 „neu nach 1990“ und 20 „schon 1990“. Die Frage ist, ob das aus dem Liftbaujahr
abgeleitete Pistenjahr zu dem passt, was auf Orthofotos zu sehen ist.

Kriterium (Entscheidung 15.12.): Ist mehr als etwa 20 % der prüfbaren Pisten falsch,
reicht Variante A nicht, und wir digitalisieren (Variante B).

## 1 Orthofoto-Dienste

Beide Dienste sind öffentlich und vom Uni-Rechner erreichbar. GetCapabilities wurde mit curl
abgefragt, keiner der beiden Dienste ist gesperrt.

| Land | Dienst | Layer (Jahrgang) | Bemerkung |
|---|---|---|---|
| Tirol | tiris, ArcGIS-Dienst „orthofoto“ (WMS 1.3.0, EPSG:3044; OGD, CC BY 4.0) | Image_1940, 1949_1954, **1970_1982** (SW; an allen Stichproben-Pisten Flüge 1970–1974), **1999_2004** (an den Pisten 2001/2003), 2004_2009 (2005/2007/2009), 2009_2012 (2010), 2013_2015 (2015), 2016_2018 (2017), 2019_2021 (2020), 2022, Aktuell_RGB (2023), Aktuell_CIR | Jeder Layer deckt einen Befliegungszeitraum ab. Das Flugjahr an einem Ort liefern die Feature-Layer `Flugjahr_*` über eine REST-Abfrage. **Zwischen 1975 und 1998 gibt es kein Tiroler Orthofoto.** |
| Südtirol | Geoportal Südtirol, MapProxy-WMS (EPSG:25832, höchstens 2000 px je Anfrage) | 1982/85 SW, **1989/90 RGB**, 1992/97 SW, 1999, 2003 SW, 2006, 2008 AgEA, 2011 AgEA, 2014, 2015, 2017, 2016/17 Gletscher, 2020, 2023, 2023 Gletscher, 2024 Etsch | 1989/90 hat auf den Schnalstaler Gletschern Lücken. Ein Orthofoto **2025 gibt es nicht**, das neueste ist 2023. |

Die Mosaike reichen über die Landesgrenze hinaus. Das Skript nimmt deshalb Kandidaten aus
beiden Diensten. Nauders (Nr. 34) ist dadurch im Südtiroler Bild 1989/90 enthalten.

## 2 Vorgehen

Das Skript `skripte/11_orthofoto_chips.py` erzeugt die Bildausschnitte.

- **Ausschnitt:** Pistenfläche plus 150 m Rand, 1 m/Pixel. Der Pistenumriss ist rot
  eingezeichnet. OSM-Linien werden wie in den Skripten 04/10 als 30-m-Band dargestellt.
- **Jahrgangswahl „neu nach 1990“:** der letzte Jahrgang vor `jahr` und der erste ab `jahr`.
- **Jahrgangswahl „schon 1990“ (Abweichung vom Plan):** der neueste Jahrgang bis 1990 und
  der älteste nach 1990, nicht der absolut älteste. Das Tiroler Bild von 1940 sagt über
  1990 nichts aus.
- **Datenprüfung:** Ein Jahrgang wird nur genommen, wenn er mindestens 80 % der
  Pistenfläche mit Bilddaten abdeckt. Das wird an einem Vorschaubild geprüft. Übersprungene
  Jahrgänge stehen in der Jahrgangsliste.
- **Zusatzjahrgänge:** Für Pisten mit Abweichung wurden weitere Jahrgänge geladen, um das
  Baujahr einzugrenzen (`--zusatz`).

Insgesamt wurden 107 Ausschnitte erzeugt. Alle wurden einzeln angesehen.

Ergebnisdateien in `pisten/`:

- `Stichprobe_Ergebnis_2026-12-15.csv`: je Piste und Jahrgang die Spalten `piste_sichtbar`
  (ja/nein/unklar) und `bemerkung`.
- `Stichprobe_Ergebnis_Pisten_2026-12-15.csv`: das Urteil je Piste, das Baujahr laut
  Orthofoto und das betroffene Stichjahr.
- `Stichprobe_Jahrgaenge_2026-12-15.csv`: die verwendeten Layer, das Flugjahr und der
  Datenanteil.

Die Orthofoto-PNGs liegen nur auf dem Projektrechner.

**Urteil je Piste:**

- **„bestätigt“:** Die Piste fehlt im Bild davor und ist im Bild danach sichtbar. Bei
  „schon 1990“ ist sie bis 1990 sichtbar.
- **„Piste älter“ / „Piste jünger“:** Das Bild widerspricht dem rekonstruierten Jahr.
- **„unklar“:** Die Piste ist auf Orthofotos nicht erkennbar, oder die Bilder grenzen das
  Jahr nicht ein.
- **Prüfbar** sind die Pisten mit den Urteilen „bestätigt“, „älter“ oder „jünger“.

## 3 Ergebnis

| Teilmenge | n | bestätigt | falsch | unklar | prüfbar | falsch / prüfbar |
|---|---|---|---|---|---|---|
| alle | 45 | 15 | 3 | 27 | 18 | **17 %** |
| neu nach 1990 | 25 | 12 | 3 | 10 | 15 | 20 % |
| schon 1990 | 20 | 3 | 0 | 17 | 3 | 0 % |
| Tirol | 37 | 12 | 3 | 22 | 15 | 20 % |
| Südtirol | 8 | 3 | 0 | 5 | 3 | 0 % |
| lift_sicher = 1 | 33 | 12 | 1 | 20 | 13 | 8 % |
| lift_sicher = 0 | 12 | 3 | 2 | 7 | 5 | 40 % |

„Land“ ist hier das Feld `land` der Stichprobe. Nr. 1 ist dort als Südtirol (Schnals)
geführt, liegt aber in Nordtirol am Hintereisferner.

**Die drei Abweichungen:**

| Nr. | Skigebiet / Piste | rekonstruiert | laut Orthofoto | falsches Stichjahr |
|---|---|---|---|---|
| 19 | Hochoetz, Balbach (Methode „Netz“, lift_sicher = 1) | 1998 | Wald bis 2017, Schneise im Bau 2020, fertig 2023 → **jünger**, Bau 2018–2020 | 2000, 2010, 2018 |
| 7 | Kaunertal, Vronitunnel (nächster Lift, lift_sicher = 0) | 2025 | 2003 und 2010 keine Piste, 2015 planiert → **älter**, Bau 2010–2015 | 2018 |
| 25 | Rifflsee, Almrosen (Muttenkopf, lift_sicher = 0) | 2004 | 2003 schon planiert → **älter** | 2000 nur, falls vor 2000 gebaut (nicht eingrenzbar) |

**Bestätigt** sind 12 neue Pisten: Nr. 2–6, 9, 13–15, 17, 21 und 23. Bei den Tiroler Pisten
zeigt das Bild davor den Stand von 1970–1974. Bestätigt heißt dort nur: gebaut zwischen
1974 und 2001/2003. Bei Nr. 5 (1999–2003) und Nr. 23 (2010–2015) ist das Jahr eng
eingegrenzt.

Für den Stand 1990 gibt es drei direkte Nachweise, alle im Südtiroler Bildflug:

- Nr. 34 (Nauders) im Bild 1989/90
- Nr. 39 (Pfelders) im Bild 1982/85
- Nr. 44 (Schnals) im Bild 1982/85

## 4 Grenzen

- **Kein Tiroler Bild 1975–1998.** Bei Pisten „schon 1990“, deren Lift 1975–1989 gebaut
  wurde (Nr. 26–30, 41), zeigt das Altbild den Zustand vor dem Liftbau. Der Stand 1990 ist
  dort nicht prüfbar. Deshalb sind 17 der 20 Pisten „schon 1990“ unklar.
- **Viele Pisten sind auf Orthofotos unsichtbar.** Das gilt für Gletscherpisten (Nr. 11, 32,
  33, 40, 45), Skirouten und Couloirs (Nr. 1, 10, 12, 18, 20, 31), Skiwege auf bestehenden
  Wegen (Nr. 8) und Forstwege (Nr. 24). Auf Wiesen ohne Planierung (Nr. 22, 36, 38) ist die
  Piste nicht abgrenzbar. Für diese Pisten liefert auch Variante B kein sicheres Baujahr.
  Sie sind aber für den Habitatverlust weniger wichtig.
- **Kleine Stichprobe.** 18 Pisten sind prüfbar. Eine Abweichung mehr oder weniger
  verschiebt den Anteil um etwa 5 Prozentpunkte. Das exakte 95-%-Intervall (Clopper-Pearson)
  für 3/18 reicht etwa von 4 % bis 41 %.
- **Kein Bild ab 2025.** Für Nr. 7 (rekonstruiert 2025) gibt es in Tirol kein Orthofoto ab
  2025. Die Abweichung ergibt sich aus den älteren Jahrgängen.
- **Einzelne Bewertung.** Die Bilder hat eine einzige Person bewertet (Claude), ohne zweite
  Meinung. Grenzfälle sind in der Bemerkung vermerkt.

## 5 Bewertung und Empfehlung

- **Gesamtanteil:** 3 von 18 prüfbaren Pisten sind falsch, das sind 17 %. Variante A liegt
  damit **knapp unter der 20-%-Grenze**.
- **Pisten „neu nach 1990“:** Hier liegt der Anteil genau bei 20 %. Diese Gruppe bestimmt
  den Pistenzuwachs zwischen den Stichjahren.
- **Unsichere Zuordnungen:** Bei `lift_sicher = 0` sind es 40 % (2 von 5).
- **Stichjahre:** Nur Nr. 7 und Nr. 19 ändern sicher ein Stichjahr.

Vorschlag:

1. **Variante A beibehalten.** Ein Wechsel zu Variante B ist nicht zwingend.
2. **Gezielt nachdigitalisieren**, und zwar:
   - alle Pisten mit `lift_sicher = 0`,
   - alle Pisten mit der Methode „nächster Lift“ oder „Netz“,
   - neue Pisten in Waldgebieten (Schneisen wie Nr. 19).

   Für diese Pisten das Baujahr an den Orthofoto-Jahrgängen 2001/03, 2010, 2015, 2017, 2020
   und 2023 ablesen. Das Skript kann die Ausschnitte dafür liefern (`--zusatz`).
3. **Die drei Abweichungen direkt korrigieren:** Nr. 19 auf 2020, Nr. 7 auf 2015 und
   Nr. 25 auf ≤ 2003.
4. **Im Bericht festhalten,** dass der Stand 1990 in Nordtirol nicht mit Orthofotos
   belegbar ist. Er beruht nur auf den Liftbaujahren.

## 6 Entscheidung und gezielte Nachprüfung (15.12.2026)

Entscheidung Laurin 15.12.: Variante A bleibt. Die drei Abweichungen werden korrigiert, und die
riskanten Pisten werden gezielt an Orthofotos nachgeprüft.

**Korrekturen.** `pisten/Pisten_Korrekturen_Orthofoto.csv` (osm_id, jahr, quelle, bemerkung):
Nr. 19 → 2020, Nr. 7 → 2015, Nr. 25 → 2003. Skript 10 liest die Datei mit `--korrekturen`. Ein
korrigiertes Jahr ersetzt die Zuordnung (Methode „Orthofoto“) und wird über Abzweige an
anschließende Pisten weitergegeben. Pistenfläche danach (km²):

| 1990 | 2000 | 2010 | 2018 | 2025 |
|---|---|---|---|---|
| 15,02 | 16,06 | 16,69 | 16,83 | 16,90 |

Die Fassung ohne Korrektur liegt in `pisten/alt/`.

**Auswahl für die Nachprüfung.** Skript `12_pisten_auswahl_nachpruefung.py` wählt
214 Pisten mit 4,16 km² (Datei `pisten/Nachpruefung_Pisten_2026-12-15.geojson`, Nr. 101–314):

- 166 Waldschneisen: Im Ring bis 90 m um die Piste sind mindestens 50 % Wald in der
  Landsat-Karte 2025. Schneisen sind zu schmal für die Landsat-Karten; bei Nr. 19 zeigt die
  Karte auch 2025 noch 96 % Wald auf der Piste.
- 52 unsichere neue Pisten: Jahr nach 1990 und Liftbaujahr nur angenommen oder Zuordnung
  über „Netz“/„nächster Lift“ (4 davon auch Waldschneise).
- Nur Pisten ab 0,2 ha; die Stichprobe (Nr. 1–45) ist ausgenommen.

Die Prüfung läuft wie bei der Stichprobe mit Skript 11. Abweichungen kommen als neue Zeilen in
die Korrekturdatei, danach wird Skript 10 neu gerechnet.
