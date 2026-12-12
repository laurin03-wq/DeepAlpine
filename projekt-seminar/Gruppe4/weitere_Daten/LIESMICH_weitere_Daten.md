# Weitere Daten (Punkte 2–5 der Fehlliste), Stand 12.12.2026

Ablage: `~/Downloads/Land-San Daten/weitere_Daten/`. Heruntergeladen und geprüft von Laurin (mit Claude).
Gebietsflächen beziehen sich auf das Untersuchungsgebiet mit 1 km Puffer (3.270 km²).

## worldcover/
- **ESA_WorldCover_10m_2021_v200_N45E009_Map.tif** (107 MB): ESA WorldCover 2021 v200, 10 m, EPSG:4326, Kachel 9–12° O / 45–48° N. Lizenz CC BY 4.0 (© ESA WorldCover project 2021, Zanaga et al. 2022).
- Anteile im Gebiet: Wald 30,4 %, Grasland 30,4 %, kahl/spärlich 12,7 %, Schnee/Eis 12,6 %, Moos/Flechten 11,7 %, Gebüsch 0,6 %, bebaut 0,9 %.
- Zweck: Grünland (30) und Wald (10) als Label für Südtirol 2025. Moos/Flechten (100) im Hochgebirge eher Sonstiges oder 0.

## gletscher/ (Zips, unverändert)
| Datei | Inventar | Aufnahme | Im Gebiet | Zweck |
|---|---|---|---|---|
| GI_2.zip | Österr. Gletscherinventar GI 2 (Kuhn et al. 2015, PANGAEA 844984) | Ötztal 1997 | 211 Gletscher, 151 km² | Prüfung 2000 (und grob 1990) |
| GI_3_2026.zip | GI 3 (Fischer et al. 2015, Version 2026, PANGAEA 844985) | Ötztal 2006 | 205 Gletscher, 137 km² | Prüfung 2010 |
| GI_4_2015.zip | GI 4 (Buckel & Otto 2018, PANGAEA 887415) | 2015 | 305 Gletscher, 136 km² | Vergleich 2018 |
| c3s_gi_rgi11_s2_2015_v2.zip | Alpen-Inventar aus Sentinel-2 (Paul et al. 2019, PANGAEA 909133) | 2015/16 | 393 Gletscher, 168 km², **inkl. Südtirol** | Label Sonstiges 2018, Südtirol |
| Oetztaler_Alpen_GI5.zip | Ötztal 2017 (Helfricht et al. 2024, PANGAEA 965798) | 2017 | 201 Gletscher, 114 km² | Label Sonstiges 2018 |
| GI5_vector_files.zip | GI 5 (Hartig et al. 2026, PANGAEA 991106), darin Oetztaler_Alpen_GI5_proc2.geojson | Ötztal 2023 | 185 Gletscher, 100 km² | Label Sonstiges 2025 (Nordtirol) |
| Suedtirol_Gletscherinventar_1997-2023_AOI_25832.geojson | Gletscherinventar Südtirol (Landesagentur für Umwelt, WFS p_bz-Hydrology:GlaciersInventory, geoservices1.civis.bz.it), Feld YEAR_RIL | 1997 / 2005 / 2017 / 2023 | im Gebiet: 1997 113 Gl., 37,9 km²; 2005 134, 32,6 km²; 2017 165, 27,6 km²; 2023 205, 23,4 km² | Label Sonstiges Südtirol (2023 für 2025, 2017 für 2018, 1997 für 2000) |

Alle CC BY (Südtirol: offene Daten der Provinz, Lizenz im Geokatalog prüfen). Die Südtirol-Datei enthält alle 751 Umrisse im Rechteck, EPSG:25832, alle Geometrien gültig; vor Gebrauch nach YEAR_RIL filtern. Für 1990 gibt es kein Inventar (GI 1 = 1969). Ein Inventar 2025 gibt es weder für Nord- noch für Südtirol; 2023 ist jeweils das neueste.

## suedtirol_realnutzung/
- **Suedtirol_Realnutzungskarte_AOI.zip** (Shapefile, EPSG:25832): Realnutzungskarte Südtirol (WFS p_bz-LandUse:RealLandUseMap-Polygons), 22.914 Flächen, CC0. Erstellt aus Luftbildern um 2000.
- Im Gebiet 1.319 km²: Wald 402, Grasland 319, Lockermaterial 216, Fels 177, Ackerland 76, Gletscher 36, Dauerkulturen 35 km², Siedlung/Verkehr ca. 20 km².
- Zweck: Prüfung 2000 in Südtirol. Pisten sind keine eigene Klasse (stecken im Grasland).

## invekos/
- **INVEKOS_Schlaege_2018_AOI.geojson** (57 MB, WGS84): INVEKOS Schläge Österreich 2018 (AMA, OGC-API gis.lfrz.gv.at, Collection invekos_schlaege_2018_polygon), 44.468 Schläge im Rechteck, 27.456 im Gebiet = 818 km². CC BY 4.0, „© Agrarmarkt Austria“.
- Nutzung im Gebiet: Almfutterfläche 721 km², Mähwiesen/-weiden 61 km², Hutweide 20 km², einmähdige Wiese 9 km², Bergmähder 4 km².
- 5 Schläge doppelt (Überlappung beim seitenweisen Abruf), beim Aufbereiten entfernen.
- Zweck: Grünland Nordtirol 2018. Gleiche Quelle hat auch 2015–2026 (z. B. invekos_schlaege_2025_2_polygon).


## osm/ (Stand 12.12.2026)
OpenStreetMap, © OpenStreetMap-Mitwirkende, Lizenz ODbL. Abgerufen über Overpass (maps.mail.ru, Datenstand 12.12.2026 12:17 UTC) für das Rechteck 10,388–11,255 O / 46,553–47,254 N, umgewandelt in GeoJSON (WGS84), alle OSM-Merkmale als Spalten, `osm_id` = Typ + Nummer (w = Weg, r = Relation, n = Punkt).
- **OSM_Gebaeude_2026-12-12_WGS84.geojson** (41 MB): 111.321 Gebäude, davon 61.734 im Gebiet (10,8 km² Grundfläche). Nord- und Südtirol einheitlich.
- **OSM_Flaechen_Landuse_Natural_2026-12-12_WGS84.geojson** (51 MB): 52.654 Objekte mit landuse=*, natural=* (Flächen), amenity=parking und Orte (place). Im Gebiet u. a. Wald (landuse=forest) 850 km², Schutt 359 km², Fels 306 km², Grasland 162 km², Wiesen 161 km², Gletscher 139 km², Gebüsch 91 km², Wohngebiet 31 km², Parkplätze 2.057. Flächen können sich überlappen.
- **OSM_Verkehr_2026-12-12_WGS84.geojson** (46 MB): 77.725 Wege mit highway=* und Bahnen (rail, narrow_gauge, funicular, light_rail), in 4 Kacheln abgerufen, 206 doppelte Wege an den Kachelrändern entfernt. Im Gebiet 45.006 Wege, u. a. Forst-/Feldwege (track) 3.912 km, Pfade 4.326 km, Hauptstraßen (primary/secondary/tertiary) 606 km, Autobahn 32 km, Bahn 69 km. Für Siedlung/Verkehr nur befahrbare Straßen nehmen (Pfade, Steige, track grade3–5 weglassen).
- **OSM_Pisten_Lifte_Skigebiete_2026-11-15_WGS84.geojson** (3,6 MB): Abruf vom 15.11.2026, 1.592 Pistenlinien, 326 Pistenflächen, 469 Lifte, 25 Skigebietsflächen. Neuer Abruf am 12.12. scheiterte am Server; der Stand vom 15.11. reicht.
- `_roh_overpass/`: Rohantworten und Zips, nur zur Nachvollziehbarkeit (kann gelöscht werden).
- Zweck: Siedlung/Verkehr und Pisten 2025 für beide Länder (v. a. Südtirol, wo amtliche Gebäude/Straßen fehlen). OSM ist ein heutiger Stand; für 2018 nur mit Vorsicht (Gebäude seit 2018 kaum Neubauten, Pisten weitgehend gleich).
