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
Alle CC BY. Für 1990 gibt es kein Inventar (GI 1 = 1969). Für Südtirol 2025 fehlt ein Inventar (Gruppe 1 fragen oder aus Sentinel-2 ableiten).

## suedtirol_realnutzung/
- **Suedtirol_Realnutzungskarte_AOI.zip** (Shapefile, EPSG:25832): Realnutzungskarte Südtirol (WFS p_bz-LandUse:RealLandUseMap-Polygons), 22.914 Flächen, CC0. Erstellt aus Luftbildern um 2000.
- Im Gebiet 1.319 km²: Wald 402, Grasland 319, Lockermaterial 216, Fels 177, Ackerland 76, Gletscher 36, Dauerkulturen 35 km², Siedlung/Verkehr ca. 20 km².
- Zweck: Prüfung 2000 in Südtirol. Pisten sind keine eigene Klasse (stecken im Grasland).

## invekos/
- **INVEKOS_Schlaege_2018_AOI.geojson** (57 MB, WGS84): INVEKOS Schläge Österreich 2018 (AMA, OGC-API gis.lfrz.gv.at, Collection invekos_schlaege_2018_polygon), 44.468 Schläge im Rechteck, 27.456 im Gebiet = 818 km². CC BY 4.0, „© Agrarmarkt Austria“.
- Nutzung im Gebiet: Almfutterfläche 721 km², Mähwiesen/-weiden 61 km², Hutweide 20 km², einmähdige Wiese 9 km², Bergmähder 4 km².
- 5 Schläge doppelt (Überlappung beim seitenweisen Abruf), beim Aufbereiten entfernen.
- Zweck: Grünland Nordtirol 2018. Gleiche Quelle hat auch 2015–2026 (z. B. invekos_schlaege_2025_2_polygon).
