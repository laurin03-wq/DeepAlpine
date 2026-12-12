# Fehlende Daten und Jahres-Check Gruppe 4 (Stand 12.12.2026)

## 1. Satellitenbilder: vollständig
| Stichjahr | Landsat (Sommer + Winter) | Sentinel-2 | Hinweis |
|---|---|---|---|
| 1990 | Landsat 5 TM ✓ | – (gibt es erst ab 2015) | |
| 2000 | Landsat 5 + 7 ✓ | – | |
| 2010 | Landsat 5 TM ✓ | – | L5 lief bis Nov. 2011, passt |
| 2018 | Landsat 8 OLI ✓ | ✓ | |
| 2025 | Landsat 8 + 9 OLI ✓ | ✓ | |

Achtung: Das Landsat-Modell lernt auf OLI-Bildern (2018/2025) und wird auf TM-Bilder (1990–2010) angewendet. Vor dem Training die Bänder angleichen (z. B. Koeffizienten nach Roy et al. 2016). Das ist ein Aufbereitungsschritt, keine fehlenden Daten.

## 2. Labels zum Trainieren (nur für 2018 und 2025 nötig)
| Klasse | Nordtirol 2025 | Südtirol 2025 | 2018 (beide) |
|---|---|---|---|
| 1 Piste | OSM (Ben) fehlt; tiris „Schianlage“ ✓ (nur Zone) | Skipistenplan ✓ | OSM-Stand 2018 fehlt |
| 2 Siedlung/Verkehr | tiris Landnutzung, Gebäude, Verkehrswege ✓ | OSM (Ben) fehlt | OSM-Stand 2018 fehlt; CORINE 2018 ✓ |
| 3 Grünland | tiris Landnutzung ✓ (Almen, Grünland) | fehlt | INVEKOS 2018 fehlt; CORINE 2018 ✓ |
| 4 Wald | tiris Landnutzung ✓ | fehlt | CORINE 2018 ✓ |
| 5 Sonstiges | tiris Gletscher ✓, Fels = nicht kartiert | Gletscher fehlen | Gletscherinventar Ötztal 2017 fehlt |

Empfehlung (Idee): Trainieren mit 2025 (beste Labels), 2018 als unabhängiger Prüfjahrgang mit CORINE 2018, INVEKOS 2018 und Gletschern 2017. Dann fehlt für 2018 kein OSM-Verlauf.

## 3. Prüfdaten für 1990, 2000, 2010 (das Modell klassifiziert diese Jahre ohne Labels)
| Stichjahr | Orthofoto Nordtirol (tiris-Dienst) | Orthofoto Südtirol | Weitere Vergleichsdaten |
|---|---|---|---|
| 1990 | **keins** (Lücke 1982–1999, nur kostenpflichtige Luftbilder) | 1989/90 RGB ✓ | CORINE 1990 ✓, WSF ✓, GHSL ✓ |
| 2000 | 1999–2003 ✓ | 1999 RGB ✓ | CORINE 2000 ✓, Gletscher GI 2 (1998) fehlt, Realnutzungskarte Südtirol (~2000) fehlt |
| 2010 | 2009/2010 ✓ | 2008, 2011 ✓ | CORINE 2012 ✓, Gletscher GI 3 (2006) fehlt, WSF ✓ |
| 2018 | 2016–2018 ✓ | 2017 ✓ | s. o. |
| 2025 | 2023/2025 ✓ | 2025 ✓ | |
Orthofotos werden nicht heruntergeladen, sondern als Dienst in QGIS eingebunden.

## 4. Was noch fehlt (Liste)
1. OSM-GeoPackage von Ben (Pisten, Lifte, Gebäude, Straßen, Siedlungsflächen; v. a. für Südtirol nötig). Bisher liegt nur der Pisten-Export vom 15.11. vor.
2. Grünland/Wald Südtirol 2025: kein amtlicher aktueller Datensatz. Vorschlag: ESA WorldCover 2021 (10 m) über Earth Engine.
3. Gletscherumrisse: Österreich GI 2 (1998) und GI 3 (2006) [PANGAEA 844988], Ötztal 2017 [PANGAEA 965798]; Südtirol von Gruppe 1.
4. Realnutzungskarte Südtirol (WFS, Stand ~2000), nur für die Prüfung 2000.
5. INVEKOS 2018 (Nordtirol), nur wenn 2018 geprüft bzw. trainiert wird. INVEKOS 2025 ist durch tiris Landnutzung ersetzbar.
6. Orthofoto-Dienste in QGIS: Tirol https://gis.tirol.gv.at/arcgis/rest/services/Service_Public/orthofoto/MapServer, Südtirol über Geokatalog (p_bz:Orthoimagery).

## Stand 12.12.2026, 14:40 Uhr: alle Punkte 1–5 besorgt
- Punkt 1 OSM: Gebäude, Verkehr, Flächen (landuse/natural/Parkplätze/Orte) vom 12.12. plus Pisten/Lifte vom 15.11. in `weitere_Daten/osm/` (ODbL). Kein OSM-Stand 2018 (wie empfohlen: 2018 nur als Prüfjahr).
- Punkte 2–5: WorldCover, Gletscher, Realnutzungskarte Südtirol, INVEKOS 2018 in `weitere_Daten/`.
- Gletscher Südtirol: Landesinventar 1997, 2005, 2017, 2023 (WFS p_bz-Hydrology:GlaciersInventory). 2025 gibt es nicht; 2023 als Label für 2025 nehmen.
- Offen bleibt nur Punkt 6 (Orthofotos per WMS, kein Download nötig) und die Sensorangleichung TM↔OLI beim Aufbereiten.
