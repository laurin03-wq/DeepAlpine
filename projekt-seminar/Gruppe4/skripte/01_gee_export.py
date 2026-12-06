#!/usr/bin/env python3
"""
01_gee_export.py  -  Gruppe 4 Landnutzung (DeepAlpine), AP 4.2 Datenbeschaffung

Exportiert alle Google-Earth-Engine-Daten der Gruppe 4 in einem Lauf:

  * Landsat 5 / 8 / 9 (Collection 2, Level 2), 30 m, 6 Baender + Wolkenmaske
    Stichjahre 1990, 2000, 2010 (L5), 2018 (L8), 2025 (L8 + L9)
  * Sentinel-2 L2A (S2_SR_HARMONIZED), 10 m, 10 Baender + Wolkenmaske (Cloud Score+)
    Stichjahre 2018, 2025
  * je Stichjahr ein Sommerbild (Stichtag 1. August) und ein Winterbild (1. Maerz)
  * CORINE Land Cover 1990, 2000, 2006, 2012, 2018 (auf 10-m- und 30-m-Raster)
  * Copernicus DEM GLO-30 (auf 10-m- und 30-m-Raster)
  * GHSL Built-up Surface 1990, 2000, 2010, 2020, 2025 (natives 100-m-Raster)

Szenenauswahl laut Plan: je Stichtag der Aufnahmetag, der am naechsten am
Stichtag liegt, hoechstens 20 Tage entfernt, mit unter 20 % Wolken im Gebiet und
fast voller Abdeckung. Gibt es keinen, wird bei Landsat dasselbe Datum im
Nachbarjahr (-1, +1) versucht; Sentinel-2 Winter 2018 faellt auf 1. Maerz 2019
zurueck. Alle Kacheln eines Aufnahmetages werden zu einem Bild zusammengesetzt.

Alle Raster liegen in ETRS89 / UTM 32N (EPSG:25832) auf einem gemeinsamen
Gitter: Der Ursprung ist auf 300 m gerundet, damit die 10-m-, 30-m- und
100-m-Pixel genau ineinander passen.

Ausgabe: GeoTIFFs im Google-Drive-Ordner "G4_GEE_Export" (danach auf den
Uni-Rechner nach /mnt/data1/G4_Landnutzung/01_roh/ kopieren) und lokal die Datei
szenen_auswahl.csv fuer das Datenprotokoll.

Werte: Reflexion x 10000 als int16, Band "wolke" 1 = Wolke/Schatten, 0 = frei;
-9999 = keine Daten.

Benutzung:
  pip install earthengine-api
  earthengine authenticate            # einmalig, im Browser anmelden
  python 01_gee_export.py --project <GEE-Projekt-ID> --dry-run   # nur Szenen waehlen
  python 01_gee_export.py --project <GEE-Projekt-ID>             # Exporte starten
  Fortschritt: https://code.earthengine.google.com/tasks
"""

import argparse
import csv
import json
import math
import os
import sys
from datetime import date, timedelta

import ee

# ------------------------------------------------------------------ Einstellungen
HIER = os.path.dirname(os.path.abspath(__file__))
GEBIET_NAME = "G4_Gebiet_Puffer1km_WGS84.geojson"
# Gebietsdatei: zuerst neben dem Skript, sonst im Projektordner Daten/Untersuchungsgebiet
GEBIET_GEOJSON = next(
    (p for p in [os.path.join(HIER, GEBIET_NAME),
                 os.path.join(HIER, "..", "..", "Daten", "Untersuchungsgebiet", GEBIET_NAME)]
     if os.path.exists(p)),
    os.path.join(HIER, GEBIET_NAME),
)
DRIVE_ORDNER = "G4_GEE_Export"
CRS = "EPSG:25832"
GITTER_RASTER = 300          # Ursprung auf 300 m runden (Vielfaches von 10, 30, 100)
NODATA = -9999

STICHTAGE = {"sommer": (8, 1), "winter": (3, 1)}   # (Monat, Tag)
FENSTER_TAGE = 20            # hoechstens 20 Tage vom Stichtag
MAX_WOLKEN = 0.20            # unter 20 % Wolken im Gebiet
MIN_ABDECKUNG = 0.95         # mind. 95 % des Gebiets mit Daten
STAT_MASSSTAB = 200          # Massstab (m) fuer die schnelle Wolkenstatistik

LANDSAT_JAHRE = [1990, 2000, 2010, 2018, 2025]
S2_JAHRE = [2018, 2025]
CORINE_JAHRE = [1990, 2000, 2006, 2012, 2018]
GHSL_JAHRE = [1990, 2000, 2010, 2020, 2025]

LANDSAT_NAMEN = ["blue", "green", "red", "nir", "swir1", "swir2"]
L5_BAENDER = ["SR_B1", "SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B7"]
L89_BAENDER = ["SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B6", "SR_B7"]
S2_BAENDER = ["B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B11", "B12"]
CS_SCHWELLE = 0.60           # Cloud Score+: cs_cdf < 0.60 gilt als Wolke


# ------------------------------------------------------------------ Gebiet und Gitter
def lade_gebiet(pfad):
    with open(pfad, encoding="utf-8") as f:
        gj = json.load(f)
    geom = gj["features"][0]["geometry"] if gj["type"] == "FeatureCollection" else gj
    return ee.Geometry(geom, "EPSG:4326", False)


def gitter(gebiet):
    """Rechteck in EPSG:25832, Aussenkanten auf GITTER_RASTER gerundet."""
    ring = gebiet.bounds(1, CRS).coordinates().get(0).getInfo()
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    r = GITTER_RASTER
    x0, x1 = math.floor(min(xs) / r) * r, math.ceil(max(xs) / r) * r
    y0, y1 = math.floor(min(ys) / r) * r, math.ceil(max(ys) / r) * r
    region = ee.Geometry.Rectangle([x0, y0, x1, y1], CRS, False)
    return region, x0, y1


def transform(px, x0, y_oben):
    return [px, 0, x0, 0, -px, y_oben]


# ------------------------------------------------------------------ Landsat
def landsat_sammlung(jahr):
    """Passende Landsat-Sammlung(en), auf gemeinsame Bandnamen gebracht."""
    def vorbereiten(baender):
        def f(img):
            qa = img.select("QA_PIXEL")
            gueltig = qa.bitwiseAnd(1).eq(0)                        # Bit 0: Fuellwert
            wolke = qa.bitwiseAnd(0b11110).neq(0)                   # Bits 1-4: Wolke, Zirrus, Schatten
            sr = (img.select(baender, LANDSAT_NAMEN)
                  .multiply(0.0000275).add(-0.2).multiply(10000).round())
            return (sr.addBands(wolke.rename("wolke"))
                    .updateMask(gueltig).toInt16()
                    .copyProperties(img, ["system:time_start"]))
        return f

    l5 = ee.ImageCollection("LANDSAT/LT05/C02/T1_L2").map(vorbereiten(L5_BAENDER))
    l8 = ee.ImageCollection("LANDSAT/LC08/C02/T1_L2").map(vorbereiten(L89_BAENDER))
    l9 = ee.ImageCollection("LANDSAT/LC09/C02/T1_L2").map(vorbereiten(L89_BAENDER))
    if jahr <= 2011:
        return l5, "Landsat 5"
    if jahr < 2022:
        return l8, "Landsat 8"
    return l8.merge(l9), "Landsat 8+9"


# ------------------------------------------------------------------ Sentinel-2
def s2_sammlung():
    cs = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")

    def f(img):
        wolke = img.select("cs_cdf").lt(CS_SCHWELLE).rename("wolke")
        gueltig = img.select("B4").mask().And(img.select("cs_cdf").mask())
        sr = img.select(S2_BAENDER).resample("bilinear")
        return (sr.addBands(wolke).updateMask(gueltig).toInt16()
                .copyProperties(img, ["system:time_start"]))

    return (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
            .linkCollection(cs, ["cs_cdf"]).map(f))


# ------------------------------------------------------------------ Szenenauswahl
def tagesstatistik(sammlung, gebiet, stichtag):
    """Je Aufnahmetag im Fenster: Wolkenanteil und Abdeckung im Gebiet."""
    start = ee.Date(str(stichtag - timedelta(days=FENSTER_TAGE)))
    ende = ee.Date(str(stichtag + timedelta(days=FENSTER_TAGE + 1)))
    col = sammlung.filterBounds(gebiet).filterDate(start, ende)
    tage = col.aggregate_array("system:time_start").map(
        lambda t: ee.Date(t).format("YYYY-MM-dd")).distinct()
    gesamt = ee.Image.constant(1).reduceRegion(
        ee.Reducer.count(), gebiet, STAT_MASSSTAB, maxPixels=1e9).get("constant")

    def je_tag(tag):
        d = ee.Date.parse("YYYY-MM-dd", tag)
        bild = col.filterDate(d, d.advance(1, "day")).mosaic().select("wolke")
        s = bild.reduceRegion(
            ee.Reducer.mean().combine(ee.Reducer.count(), sharedInputs=True),
            gebiet, STAT_MASSSTAB, maxPixels=1e9, tileScale=4)
        return ee.Feature(None, {
            "tag": tag,
            "wolken": s.get("wolke_mean"),
            "abdeckung": ee.Number(s.get("wolke_count")).divide(gesamt),
        })

    return ee.FeatureCollection(tage.map(je_tag)).getInfo()["features"]


def waehle_tag(sammlung, gebiet, stichtag):
    """Bester Tag (naechster am Stichtag, der die Regeln erfuellt) oder None."""
    kandidaten = []
    for f in tagesstatistik(sammlung, gebiet, stichtag):
        p = f["properties"]
        if p.get("wolken") is None:
            continue
        tag = date.fromisoformat(p["tag"])
        if p["wolken"] < MAX_WOLKEN and p["abdeckung"] >= MIN_ABDECKUNG:
            kandidaten.append((abs((tag - stichtag).days), tag, p["wolken"], p["abdeckung"]))
    if not kandidaten:
        return None
    kandidaten.sort()
    _, tag, wolken, abdeckung = kandidaten[0]
    return tag, wolken, abdeckung


def stichtag(jahr, saison):
    m, t = STICHTAGE[saison]
    return date(jahr, m, t)


# ------------------------------------------------------------------ Export
def exportiere(bild, name, px, region, x0, y_oben, starten):
    if not starten:
        return
    task = ee.batch.Export.image.toDrive(
        image=bild, description=name, folder=DRIVE_ORDNER, fileNamePrefix=name,
        region=region, crs=CRS, crsTransform=transform(px, x0, y_oben),
        maxPixels=1e10, fileFormat="GeoTIFF")
    task.start()
    print(f"    Export gestartet: {name}")


def tagesbild(sammlung, gebiet, tag):
    d = ee.Date(str(tag))
    return (sammlung.filterBounds(gebiet).filterDate(d, d.advance(1, "day"))
            .mosaic().unmask(NODATA).toInt16())


def satellitenbilder(gebiet, region, x0, y_oben, starten, protokoll):
    s2 = s2_sammlung()
    auftraege = [("L", j, *landsat_sammlung(j), 30) for j in LANDSAT_JAHRE]
    auftraege += [("S2", j, s2, "Sentinel-2", 10) for j in S2_JAHRE]

    for kurz, jahr, sammlung, sensor, px in auftraege:
        for saison in STICHTAGE:
            soll = stichtag(jahr, saison)
            versuche = [(soll, "")]
            if kurz == "L":
                versuche += [(stichtag(jahr - 1, saison), "Nachbarjahr -1"),
                             (stichtag(jahr + 1, saison), "Nachbarjahr +1")]
            elif jahr == 2018 and saison == "winter":
                versuche.append((date(2019, 3, 1), "Ersatz 1.3.2019"))

            treffer = None
            for st, notiz in versuche:
                sam = sammlung if kurz == "S2" else landsat_sammlung(st.year)[0]
                print(f"  {sensor} {jahr} {saison}: suche um {st} ...")
                ergebnis = waehle_tag(sam, gebiet, st)
                if ergebnis:
                    treffer = (sam, st, notiz, *ergebnis)
                    break

            if not treffer:
                print(f"  !! {sensor} {jahr} {saison}: keine passende Szene gefunden")
                protokoll.append([sensor, jahr, saison, "", "", "", "", "keine Szene"])
                continue

            sam, st, notiz, tag, wolken, abdeckung = treffer
            name = f"{kurz}_{jahr}_{saison}_{tag:%Y%m%d}"
            print(f"    gewaehlt {tag} ({(tag - st).days:+d} Tage), "
                  f"Wolken {wolken:.1%}, Abdeckung {abdeckung:.1%} {notiz}")
            protokoll.append([sensor, jahr, saison, str(st), str(tag),
                              f"{wolken:.3f}", f"{abdeckung:.3f}", notiz, name])
            exportiere(tagesbild(sam, gebiet, tag), name, px, region, x0, y_oben, starten)


def hilfsdaten(region, x0, y_oben, starten):
    print("  CORINE, DEM, GHSL ...")
    for j in CORINE_JAHRE:
        clc = ee.Image(f"COPERNICUS/CORINE/V20/100m/{j}").select("landcover")
        clc = clc.unmask(0).toInt16()            # 0 = keine CORINE-Daten
        for px in (10, 30):
            exportiere(clc, f"CORINE_{j}_{px}m", px, region, x0, y_oben, starten)

    dem = (ee.ImageCollection("COPERNICUS/DEM/GLO30_2024_1").select("DEM")
           .filterBounds(region).mosaic()
           .setDefaultProjection("EPSG:4326", None, 30)
           .resample("bilinear").round().toInt16())
    for px in (10, 30):
        exportiere(dem, f"DEM_GLO30_{px}m", px, region, x0, y_oben, starten)

    for j in GHSL_JAHRE:
        ghsl = ee.Image(f"JRC/GHSL/P2023A/GHS_BUILT_S/{j}").select("built_surface").toInt16()
        exportiere(ghsl, f"GHSL_BUILT_S_{j}_100m", 100, region, x0, y_oben, starten)


# ------------------------------------------------------------------ Hauptprogramm
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True, help="Google-Cloud-Projekt-ID fuer Earth Engine")
    ap.add_argument("--gebiet", default=GEBIET_GEOJSON, help="GeoJSON des Gebiets (WGS84)")
    ap.add_argument("--dry-run", action="store_true",
                    help="nur Szenen waehlen und Protokoll schreiben, nichts exportieren")
    ap.add_argument("--nur", choices=["bilder", "hilfsdaten"],
                    help="nur Satellitenbilder oder nur CORINE/DEM/GHSL")
    ap.add_argument("--protokoll", default="szenen_auswahl.csv")
    args = ap.parse_args()

    ee.Initialize(project=args.project)
    gebiet = lade_gebiet(args.gebiet)
    region, x0, y_oben = gitter(gebiet)
    print(f"Gitter EPSG:25832, Ursprung oben links ({x0}, {y_oben})")
    starten = not args.dry_run

    protokoll = []
    if args.nur in (None, "bilder"):
        satellitenbilder(gebiet, region, x0, y_oben, starten, protokoll)
        with open(args.protokoll, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["sensor", "stichjahr", "saison", "stichtag", "aufnahmetag",
                        "wolkenanteil", "abdeckung", "notiz", "dateiname"])
            w.writerows(protokoll)
        print(f"Protokoll geschrieben: {args.protokoll}")
    if args.nur in (None, "hilfsdaten"):
        hilfsdaten(region, x0, y_oben, starten)

    print("Fertig." + ("" if starten else " (Probelauf, nichts exportiert)"))


if __name__ == "__main__":
    sys.exit(main())
