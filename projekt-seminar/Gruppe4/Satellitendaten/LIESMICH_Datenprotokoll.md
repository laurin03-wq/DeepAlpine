# Satellitenbilder Gruppe 4 (Stand 10.12.2026)

Quelle: Google Earth Engine, Skript `G4_Satellitenbilder_GEE.js` (Gruppe4/skripte).
Alle Dateien: EPSG:25832, GeoTIFF int16, Reflexion x 10000, Wert 0 = keine Daten (nicht als NoData markiert).
Gebiet: Rechteck 10.388–11.255 E, 46.553–47.254 N (Untersuchungsgebiet + 1 km Puffer).
Bild je Stichjahr: wolkenfreier Median ±20 Tage um 1. August (sommer) bzw. 1. März (winter);
Landsat zusätzlich dasselbe Fenster im Jahr davor und danach; Restlücken mit dem 20-%-Perzentil ohne Wolkenmaske gefüllt.

## landsat/  (30 m, 2262 x 2649 Pixel, Ursprung 605010 / 5235870)
Bänder: blue, green, red, nir, swir1, swir2
1990, 2000, 2010 = Landsat 5 (2000 zusätzlich Landsat 7); 2018 = Landsat 8; 2025 = Landsat 8 + 9
Export 06.12.2026, Sommer 2000 und 2018 neu am 10.12.2026.

## sentinel2/  (10 m, 6784 x 7944 Pixel, Ursprung 605020 / 5235860)
Bänder: B2, B3, B4, B5, B6, B7, B8, B8A, B11, B12; Wolken mit Cloud Score+ (cs_cdf >= 0,6)
Export 01.12.2026.

## Prüfung (Claude, 10.12.2026)
- Lücken im Gebiet: höchstens 0,7 % (Winter 2018/2025), sonst unter 0,1 %.
- Wolkenreste in Sommerbildern: unter 2 % der Pixel.
- Bekannt: Landsat-5-Winterbilder über Schnee übersteuert (Wert 16022 in blue/green/red/nir);
  Landsat-8/9-Winterbilder ca. 6 % leicht negative Werte -> beim Kacheln auf 0 klemmen.
- Landsat- und Sentinel-2-Gitter liegen 10 m versetzt; beide Datensätze werden getrennt trainiert.

## _alt/
Ersetzte Fassungen (Lücken bzw. Wolken), nicht verwenden.
