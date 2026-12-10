// Gruppe 4 Landnutzung (DeepAlpine) - Landsat, Sentinel-2 und Zusatzdaten
// In den Earth-Engine-Code-Editor kopieren (code.earthengine.google.com),
// auf "Run" klicken, dann im Reiter "Tasks" jeden Export mit "Run" starten.
// Je Stichjahr und Saison: wolkenfreier Median aller Aufnahmen
// 20 Tage vor bis 20 Tage nach dem Stichtag (Sommer 1. August, Winter 1. Maerz).
// Landsat nimmt zusaetzlich dasselbe Fenster im Jahr davor und danach dazu,
// weil es nur alle 16 Tage ueberfliegt. Die Console zeigt je Bild die
// Zahl der Aufnahmen und den Anteil des Gebiets mit Daten ("Abdeckung").

// ---------- Was exportiert werden soll (true = ja)
var exportLandsat = true;
var exportS2 = false;          // Sentinel-2 ist schon fertig (1.12.2026)
var exportZusatz = false;      // CORINE, Hoehenmodell, GHSL (schon fertig, 05.12.2026)

var gebiet = ee.Geometry.Rectangle([10.388, 46.553, 11.255, 47.254]); // Gebiet + 1 km Puffer

var stichtage = {sommer: '-08-01', winter: '-03-01'};
var landsatJahre = [2000, 2018];   // alle: [1990, 2000, 2010, 2018, 2025]
var jahreszeiten = ['sommer'];    // beide: ['sommer', 'winter']
var s2Jahre = [2018, 2025];

// ---------- Landsat (30 m): blue, green, red, nir, swir1, swir2
var namen = ['blue', 'green', 'red', 'nir', 'swir1', 'swir2'];
var altBaender = ['SR_B1', 'SR_B2', 'SR_B3', 'SR_B4', 'SR_B5', 'SR_B7', 'QA_PIXEL'];   // L5, L7
var neuBaender = ['SR_B2', 'SR_B3', 'SR_B4', 'SR_B5', 'SR_B6', 'SR_B7', 'QA_PIXEL'];   // L8, L9

function landsat(jahr) {
  if (jahr < 2012) {
    var col = ee.ImageCollection('LANDSAT/LT05/C02/T1_L2').select(altBaender, namen.concat('QA_PIXEL'));
    if (jahr <= 2002) {   // Landsat 7 nur vor dem Scanner-Defekt (Mai 2003)
      col = col.merge(ee.ImageCollection('LANDSAT/LE07/C02/T1_L2').select(altBaender, namen.concat('QA_PIXEL')));
    }
    return col;
  }
  return ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
    .merge(ee.ImageCollection('LANDSAT/LC09/C02/T1_L2'))
    .select(neuBaender, namen.concat('QA_PIXEL'));
}

function landsatOhneMaske(img) {
  return img.select(namen).multiply(0.0000275).add(-0.2);
}
function landsatMaske(img) {
  var klar = img.select('QA_PIXEL').bitwiseAnd(30).eq(0);   // keine Wolke, kein Schatten
  return landsatOhneMaske(img).updateMask(klar);
}

// ---------- Sentinel-2 (10 m): 10 Baender, Wolken mit Cloud Score+
var s2Baender = ['B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B8A', 'B11', 'B12'];
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .linkCollection(ee.ImageCollection('GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED'), ['cs_cdf']);

function s2OhneMaske(img) {
  return img.select(s2Baender).divide(10000);
}
function s2Maske(img) {
  return s2OhneMaske(img).updateMask(img.select('cs_cdf').gte(0.6));
}

// ---------- Aufnahmen im Fenster um den Stichtag (optional auch Nachbarjahre)
function fenster(sammlung, jahr, saison, nachbarjahre) {
  var auswahl = ee.ImageCollection([]);
  for (var j = jahr - nachbarjahre; j <= jahr + nachbarjahre; j++) {
    var tag = ee.Date(j + stichtage[saison]);
    auswahl = auswahl.merge(sammlung.filterDate(tag.advance(-20, 'day'), tag.advance(21, 'day')));
  }
  return auswahl.filterBounds(gebiet);
}

function exportiere(bild, name, aufloesung) {
  Export.image.toDrive({
    image: bild, description: name, folder: 'G4_GEE_Export',
    region: gebiet, scale: aufloesung, crs: 'EPSG:25832', maxPixels: 1e10
  });
}

// Lueckenfueller: 20-%-Perzentil ohne Wolkenmaske. Wolken sind hell, deshalb
// nimmt das niedrige Perzentil die wolkenfreien Aufnahmen (der Median nahm 2000
// und 2018 im Sommer Wolken mit).
function luecken(auswahl, ohneMaske) {
  var baender = ohneMaske(ee.Image(auswahl.first())).bandNames();
  return auswahl.map(ohneMaske).reduce(ee.Reducer.percentile([20])).rename(baender);
}

// Gletscher und Firn werden oft faelschlich als Wolke markiert. Pixel, die in
// keiner Aufnahme "wolkenfrei" sind, fuellen wir deshalb mit dem Median ohne Maske.
function satellitenbild(sammlung, maske, ohneMaske, name, jahr, saison, aufloesung, nachbarjahre) {
  var auswahl = fenster(sammlung, jahr, saison, nachbarjahre);
  var bild = auswahl.map(maske).median()
    .unmask(luecken(auswahl, ohneMaske)).clip(gebiet);
  var abdeckung = bild.select(0).mask().reduceRegion({
    reducer: ee.Reducer.mean(), geometry: gebiet, scale: 300, maxPixels: 1e9
  }).values().get(0);
  print(name + ' ' + jahr + ' ' + saison, 'Aufnahmen:', auswahl.size(), 'Abdeckung:', abdeckung);
  exportiere(bild.multiply(10000).toInt16(), name + '_' + jahr + '_' + saison, aufloesung);
  return bild;
}

// ---------- Exporte
jahreszeiten.forEach(function (saison) {
  if (exportLandsat) {
    landsatJahre.forEach(function (jahr) {
      satellitenbild(landsat(jahr), landsatMaske, landsatOhneMaske, 'Landsat', jahr, saison, 30, 1);
    });
  }
  if (exportS2) {
    s2Jahre.forEach(function (jahr) {
      satellitenbild(s2, s2Maske, s2OhneMaske, 'S2', jahr, saison, 10, 0);
    });
  }
});

if (exportZusatz) {
  [1990, 2000, 2006, 2012, 2018].forEach(function (jahr) {
    exportiere(ee.Image('COPERNICUS/CORINE/V20/100m/' + jahr).select('landcover').toInt16(),
               'CORINE_' + jahr, 100);
  });
  exportiere(ee.ImageCollection('COPERNICUS/DEM/GLO30_2024_1').select('DEM')
               .filterBounds(gebiet).mosaic().toInt16(), 'DEM_GLO30', 30);
  [1990, 2000, 2010, 2020, 2025].forEach(function (jahr) {
    exportiere(ee.Image('JRC/GHSL/P2023A/GHS_BUILT_S/' + jahr).select('built_surface').toInt16(),
               'GHSL_' + jahr, 100);
  });
}

// Vorschau: Landsat Sommer 2000
Map.centerObject(gebiet, 9);
Map.addLayer(fenster(landsat(2000), 2000, 'sommer', 1).map(landsatMaske).median().clip(gebiet),
             {bands: ['red', 'green', 'blue'], min: 0, max: 0.3}, 'Landsat Sommer 2000');
