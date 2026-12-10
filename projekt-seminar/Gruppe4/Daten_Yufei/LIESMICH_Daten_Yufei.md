# Daten von Yufei (Tab „2 Daten“ im Arbeitsplatz Gruppe 4)

Heruntergeladen und geprüft am 10.12.2026 (Laurin). Ablage: `~/Downloads/Land-San Daten/Yufei/`.
Zuschnitt: Rechteck um das Untersuchungsgebiet (10,388–11,255° O, 46,553–47,254° N); genauer Zuschnitt auf das Gebiet und Umprojektion nach EPSG:25832 folgen bei der Label-Erstellung.

| Datei | Quelle | Inhalt | Stand | KBS | Lizenz | Bewertung |
|---|---|---|---|---|---|---|
| Tirol_Landnutzung_2025_AOI.geojson (176 MB) | Land Tirol, tiris (LISA-basiert), Feature Service „Landnutzung“ | 100.973 Polygone, 40 Klassen (Almen, Hochwald, Grünland, Schianlage, Siedlungstypen, Gletscher …), Maßstab 1:1.000 bzw. 1:5.000 | 01.10.2025 | WGS84 (CRS84) | CC BY 4.0, „Datenquelle: Land Tirol – data.tirol.gv.at“ | **Sehr gut** als Label-Basis Nordtirol 2025. Deckt 1.425 km² im Gebiet ab; Fels/Schutt ist nicht kartiert (= Sonstiges). 12 Objekte ohne Geometrie, 1.220 mit kleinen Geometriefehlern (beim Rastern mit buffer(0) reparieren). „Schianlage“ (93 km²) ist die Skigebietszone, nicht nur die präparierte Piste. |
| Tirol_Gebaeude_2026_AOI.geojson (53 MB) | Land Tirol, tiris, „Gebäude“ (aus Laserscan/Oberflächenmodell) | 85.087 Gebäudeumrisse mit Höhe | je Gebäude 2001–2025 (meist 2005–2010) | WGS84 | CC BY 4.0 | **Gut** als Ergänzung zu OSM-Gebäuden. Feld STAND = Aufnahmejahr, nicht Baujahr. |
| Tirol_Verkehrswege_2025_AOI.geojson (61 MB) | Land Tirol, tiris (GIP-basiert), „Verkehrswege“ | 36.569 Linien (Ortsstraßen, Landesstraßen, Forst- und Wirtschaftswege, Bahn, Rad-/Wanderwege) | 06.10.2025 | WGS84 | CC BY 4.0 | **Gut** für Klasse Siedlung und Verkehr. Linien → beim Rastern Breite je Typ annehmen; Rad-/Wanderwege und Singletrails weglassen. |
| Suedtirol_Skipistenplan_2026_AOI_25832.geojson (1 MB) | Provinz Bozen, Skipistenplan (WFS p_bz-TerritorialPlans:SkiPlan-SkiRuns) | 15 Pistenzonen, davon 10 im Gebiet (u. a. Schnals 170 ha, Schöneben 116 ha, Watles 77 ha) | Planstand 27.11.2026 | EPSG:25832 | CC0 | **Brauchbar** für Pisten Südtirol 2025. Achtung: Planungszonen, nicht unbedingt gebaute Pisten. |
| WSFevolution_v1_10_46.tif (3 MB) | DLR, World Settlement Footprint Evolution v1 (Kachel 10–12° O, 46–48° N) | Pixelwert = Jahr der ersten Bebauung 1985–2015, 0 = unbebaut | 1985–2015 | EPSG:4326, ca. 30 m | CC BY 4.0 (DLR) | **Gut** als Vergleich/Validierung Siedlung 1990, 2000, 2010. |

Nicht heruntergeladen: CORINE 1990–2018 (liegt schon aus Google Earth Engine vor).
Noch nicht in Yufeis Liste: INVEKOS, Realnutzungskarte Südtirol, Gletscher (G1), Orthofotos (WMS).
