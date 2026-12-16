# Projektseminar „Deep Learning in der Umweltfernerkundung“ – Gruppe 4 Landnutzung

Ablage aller Arbeitsstände von Gruppe 4 (Landnutzung) im Projektseminar
*Maschinelles Lernen / Deep Learning in der Umweltfernerkundung* (WiSe 2026/27).
Das Gesamtprojekt heißt **DeepAlpine** und bewertet die klimawandelbedingte
**Vulnerabilität der Ötztaler Alpen**. Fünf Gruppen (Gletscher, Schneedynamik,
Vegetation, Landnutzung, Naturgefahren) liefern je eine Score-Karte (0–4), die
am Ende zu einem gemeinsamen Vulnerabilitätsindex zusammengeführt werden.

## Thema Gruppe 4: Habitatverlust durch Landnutzungswandel seit 1990

- **Methode:** U-Net zur Segmentierung der Landnutzung, danach Übergangsmatrix
  und Score 0–4 je 100-m-Zelle.
- **Klassen:** Piste/Planierung, Siedlung + Verkehr, Grünland (inkl. alpiner
  Rasen), Wald/Gebüsch, Sonstiges.
- **Stichjahre:** 1990, 2000, 2010, 2018, 2025, je eine Sommer- und eine
  Winteraufnahme (Landsat 5/8/9 und Sentinel-2 getrennt trainiert).
- **Referenzdaten:** CORINE Land Cover (2018 als Label-Basis), OSM (Pisten,
  Siedlung, Verkehr), GHSL, Copernicus DEM, Orthofotos Südtirol zur Validierung.
- **Zweiter Treiber:** Aufgabe von Almflächen.
- **Grundlage:** der abgegebene Projektantrag
  [`Antrag/final/Antrag_final_2026-11-22.pdf`](Antrag/final/Antrag_final_2026-11-22.pdf).
  Alle Arbeitspakete (AP 4.1–4.6) richten sich danach.

## Ordnerübersicht

| Ordner | Inhalt |
|---|---|
| `Antrag/` | Projektantrag: Word-Zwischenstände (17./18.11.), `final/` mit Abgabefassung (PDF 22.11., Word 21.11.), `skripte/` zum Kürzen und Formatieren der Word-Datei |
| `Daten/` | Kleine Vektordaten: Untersuchungsgebiet (Shapefile EPSG:25832, GeoJSON WGS84, Puffer 1 km, Karte) und OSM-Export Pisten/Lifte/Skigebiete (15.11.) |
| `Gruppe4/` | **Code-Notebook `G4_Code_Notebook_2026-12-16.ipynb`** (führt der Reihe nach durch alle Skripte und Ergebnisse) und **Conda-Umgebung `environment.yml`** für alle Skripte; Arbeitsstände der Gruppe: Personalkosten und Gantt, Datenprüfung, Plan Datenbeschaffung (AP 4.2), Prüfung GEE-Export, Argumentation Almaufgabe, Label-Raster je Stichjahr (`Labels_Stichjahre_G4_2026-12-12.md`, `labels/` nur Blockaufteilung und Klassenanteile, die GeoTIFFs liegen nicht im Repo); `skripte/` für den Google-Earth-Engine-Export, die Umwandlung des OSM-Exports (`03_osm2geojson.py`), die Label-Erstellung (`04_labels_raster.py`) und die Landsat-Angleichung TM → OLI (`05_landsat_angleichen.py`, Bericht `Angleichung_Landsat_G4_2026-12-12.md`, Prüftabellen in `angleichung/`), das Zerlegen in Trainingskacheln (`06_kacheln.py`) und das U-Net-Training (`07_unet_training.py`, Gelände-Kanäle aus `09_gelaende.py`, Vorhersage ganzer Bilder mit `08_vorhersage.py`, Pisten je Stichjahr aus Lift-Baujahren mit `10_pisten_historisch.py`, Veränderungsanalyse AP 4.4 mit `13_veraenderung.py` (Bericht `Veraenderung_AP44_G4_2026-12-16.md`, Tabellen in `veraenderung/`) (Bericht `Pisten_Lift_Baujahre_G4_2026-12-15.md`, Tabellen in `pisten/`; Prüfung an Orthofotos mit `11_orthofoto_chips.py`, Bericht `Pisten_Orthofoto_Stichprobe_G4_2026-12-15.md`, Nachprüfung der riskanten Pisten `Pisten_Nachpruefung_G4_2026-12-15.md`), Anleitung und erster Landsat-Lauf `Training_UNet_G4_2026-12-13.md`, Kennzahlen in `modell/`), `Gruppen-Doc/` Skripte für das Gruppen-Arbeitsdokument, `skills/` Claude-Skills für Fernerkundung, `alt/` ältere Fassungen |
| `Gemeinsame_Dokumente/` | Abschriften gemeinsamer Dokumente aller Gruppen (z. B. KI-Dokumentation) |
| `Notizen/` | Themenvorschläge und Literaturnotizen zu Kapitel 4 (Verwertungsplan) |
| `Literatur/` | Download-Liste der Literatursammlung (nur Metadaten, keine PDFs) |
| `Praesentation/` | Folien und Vortragszettel zur Verteidigung des Projektantrags, Layoutvorlagen, Vorschaubilder, `G4_skripte/` zum Erzeugen der Folien, `alt/` ältere Fassungen |

## Bewusst nicht im Repository

Das Repository ist öffentlich. Deshalb fehlen hier:

- **Kursmaterial (`Pro Sem/`)**: Vorlesungsfolien, Syllabus, Bekanntmachung,
  Hilfsmittel (Preislisten, Kalkulationsvorlagen) und Antragsformulare der
  Dozierenden. Nicht unser Material, teils über 50 MB.
- **Fachbücher und Literatur-PDFs** (`Pro Sem/Literatur-…`, Literatursammlung):
  urheberrechtlich geschützt. Nur die Liste liegt in `Literatur/download_liste.tsv`.
- **Handout der Dozierenden** zu satellite-image-deep-learning (Auswahl-PDF).
  Die Quelle ist öffentlich: <https://github.com/satellite-image-deep-learning>.
- **Alpenfoto** aus der Präsentationsvorlage (Herkunft und Lizenz unklar).
- **Frühe Seminar-Notizen** (03.11.) mit Namen anderer Teilnehmender.
- **Links zu Google Docs/Sheets** des Seminars: in Text und Skripten durch
  `<Google-Link entfernt (öffentliches Repo)>` ersetzt, damit die
  bearbeitbaren Seminardokumente nicht öffentlich verlinkt sind.
- **Rasterdaten** (Landsat, Sentinel-2, CORINE, GHSL, DEM): zu groß; sie liegen
  im Google Drive (Ordner `G4_GEE_Export`) bzw. auf dem Uni-Rechner und werden
  mit den Skripten in `Gruppe4/skripte/` neu erzeugt.
- **Zugangsdaten** (Server, Google-Earth-Engine-Projekt): gehören nie ins Repo.

## Hinweise

- Die Personen und E-Mail-Adressen im Antrag (Domains `nuf.de`, `zug.de`) sind
  Teil des fiktiven Antrags-Szenarios.
- Der OSM-Export steht unter der Open Database License (© OpenStreetMap-Mitwirkende).
- Die Skills unter `Gruppe4/skills/` stammen von Muhammed Enes Duran (MIT-Lizenz,
  siehe jeweilige `SKILL.md`).
- Neue Arbeitsstände kommen in die passende Unterordner; ältere Fassungen
  nach `alt/` statt sie zu überschreiben.
