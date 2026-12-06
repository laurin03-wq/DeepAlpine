# Datenprüfung Gruppe 4 (AP 4.2)

Stand 23.11.2026 · Doc: https://claude.ai/artifact/VWPFFmUgSbtbfGkdMG27Du

## Ergebnis

Ja, alle Datensätze aus AP 4.2 gibt es kostenlos und für die genannten Stichjahre. Drei Punkte weichen von dem ab, was der Antrag annimmt:

1. Die Realnutzungskarte Südtirol ist alt. Laut Metadaten 2005 aus Schwarz-Weiß-Luftbildern erstellt, keine Fortführung geplant. Sie zeigt etwa den Stand um 2000 und eignet sich nicht als Trainingslabel für 2020/2025. Für Südtirol greift der im Antrag genannte Ersatz CORINE 2018, ergänzt durch OSM.
2. Landsat 9 liefert erst ab 31.10.2021 Daten. Für 2020 gibt es nur Landsat 8, für 2025 Landsat 8 und 9. Folie 4 der Präsentation nennt für 2020 „Landsat 8/9".
3. Historische Orthofotos für Nordtirol bleiben unklar. Der WMS „Orthofoto Tirol" enthält laut Land Tirol historische Bilder, welche Jahre, ließ sich nicht abrufen (deckt sich mit dem Risiko im Antrag). Südtirol hat Orthofotos für alle fünf Stichjahre.

Nicht geprüft: Anzahl wolkenarmer Sommerszenen je Stichjahr (Archivabfragen waren gesperrt), erster Schritt in AP 4.2.

## Datensätze

| Datensatz | Im Antrag | Tatsächlich verfügbar | Bewertung |
| --- | --- | --- | --- |
| Landsat 5 TM | 1990, 2000, 2010 | GEE Collection 2 L2, 30 m, 16.03.1984 bis 05.05.2012 | passt |
| Landsat 8/9 | 2020 und 2025, Training | Landsat 9 erst ab 31.10.2021; 2020 nur Landsat 8 | passt mit Hinweis |
| Sentinel-2 | 2020 und 2025 | GEE L2A ab 28.03.2017, 10/20/60 m, alle 5 Tage | passt |
| Google Earth Engine | Auswahl wolkenarmer Szenen | nichtkommerziell kostenlos; seit 27.04.2026 Kontingent: Community 150 EECU-h/Monat, Contributor 1.000 (Abrechnungskonto ohne Kosten) | passt mit Hinweis |
| OpenStreetMap | Pisten, Lifte, Gebäude, Straßen | nur heutiger Stand (ODbL); Export 15.11.: 326 Pistenflächen, 469 Lifte, Pisten meist Linien | passt mit Hinweis |
| INVEKOS | Nordtirol | Schläge 2015 bis 2025, CC BY 4.0 „© Agrarmarkt Austria"; Almen enthalten (Almfutterfläche, Hutweide) | passt |
| Realnutzungskarte Südtirol | Südtirol, ersatzweise CORINE 2018 | Polygone 1:10.000, CC0, WFS (Shape/GeoJSON); erstellt 2005, keine Fortführung | eingeschränkt |
| CORINE Land Cover | 2018 Ersatz, 2000 bis 2018 Vergleich | GEE: 1990, 2000, 2006, 2012, 2018; 100 m, Mindestfläche 25 ha | passt |
| Copernicus DEM | Hochlagen | GLO-30, 30 m; neue GEE-ID COPERNICUS/DEM/GLO30_2024_1 (alte veraltet) | passt mit Hinweis |
| Orthofotos Südtirol | 1989/90, 1992/97, 1999 | je 1 m; 1989/90 CC BY 4.0, 1992/97 (S/W) und 1999 (Farbe) CC0; dazu 2003 bis 2025; nur WMS/WMTS | passt |
| Orthofotos Nordtirol | Risiko frühe Jahre | aktuell 20 cm frei; WMS mit historischen Orthofotos, Jahre unklar; alte Luftbilder nur auf Bestellung | offen |
| GHSL | Vergleich Siedlung | 1975 bis 2030 in 5-Jahres-Schritten, 100 m; 2025 hochgerechnet | passt |
| WSF Evolution | Vergleich Siedlung | 1985 bis 2015 jährlich, 30 m, CC BY 4.0 (DLR) | passt mit Hinweis |

## Was daraus für AP 4.2 folgt

Am Antrag muss nichts geändert werden.

- [ ] In GEE je Stichjahr Sommerszenen (Juni bis September, < 30 % Wolken) zählen; sonst Nachbarjahre dazunehmen (z. B. 1989 bis 1991)
- [ ] 2010 mit Landsat 5 (Landsat 7 seit 2003 mit Streifenlücken)
- [ ] Realnutzungskarte Südtirol als Vergleich für 2000; Labels Südtirol 2020/2025 aus CORINE 2018 + OSM
- [ ] OSM-Labels gegen 2020-Bilder prüfen; Breite für Linien-Pisten annehmen
- [ ] WMS „Orthofoto Tirol" in QGIS öffnen, historische Jahre fürs Ötztal notieren
- [ ] GEE-Cloud-Projekt nichtkommerziell registrieren (jährlich bestätigen)
- [ ] Copernicus DEM über COPERNICUS/DEM/GLO30_2024_1
- [ ] Namensnennung: Agrarmarkt Austria, Autonome Provinz Bozen (Orthofoto 1989/90), DLR, OSM-Mitwirkende, Copernicus

Präsentation Folie 4: unter 2020 „Sentinel-2 + Landsat 8" statt „Landsat 8/9".

Idee (Claude): Der WFS-Dienst der Provinz Bozen listet ISPRA-Bodenversiegelung (2006, 2012, 2015 bis 2024) als aktuellere Siedlungsreferenz für Südtirol; Inhalt ungeprüft.

## Quellen

Siehe Doc (Abschnitt Quellen); u. a. Earth-Engine-Katalog, Geokatalog Provinz Bozen, Land Tirol (tiris), source.coop INVEKOS, EuroCrops, AMA, DLR.
