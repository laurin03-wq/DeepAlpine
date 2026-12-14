"""09_gelaende.py – Höhe und Hangneigung auf den Satellitengittern (Gruppe 4, AP 4.3)

Zusatzkanäle für das U-Net, vor allem für die Pisten: Planierte Pisten sind glatte,
gleichmäßig geneigte Flächen in bestimmten Höhenlagen. Im Sommerbild sehen sie wie
Wiese oder Schutt aus, im Gelände unterscheiden sie sich eher.

Quelle: Copernicus DEM GLO-30 (30 m, frei, © DLR/Airbus, bereitgestellt über die
ESA/Copernicus-Programme) aus dem offenen AWS-Bucket copernicus-dem-30m. Es werden
die 1°-Kacheln geladen, die das Gitter abdecken (für G4: N46/N47 × E010/E011).
Alternativ kann mit --dem eine vorhandene DEM-Datei (z. B. DEM_GLO30.tif aus dem
GEE-Export) angegeben werden.

Vorgehen: Mosaik -> bilinear auf das Landsat-Gitter (30 m) und das Sentinel-2-Gitter
(10 m) der Label-Raster -> Hangneigung in Grad aus dem umprojizierten DEM
(zentrale Differenzen, am Rand einseitig).

Ausgabe in <daten>/gelaende/:
  Gelaende_landsat30m.tif, Gelaende_s2_10m.tif
    int16, Band 1 Höhe in m, Band 2 Hangneigung in 0,1° (also 0-900)

Aufruf:
  python 09_gelaende.py --daten /mnt/data1/G4_Landnutzung/01_roh
  (Gittervorlagen: <daten>/labels/Label_2025_landsat30m.tif und Label_2025_s2_10m.tif)
"""
import argparse, urllib.request
from pathlib import Path

import numpy as np
import rasterio
from rasterio.merge import merge
from rasterio.warp import reproject, Resampling, transform_bounds

URL = ("https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM/"
       "Copernicus_DSM_COG_10_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM.tif")
GITTER = {"landsat30m": "Label_2025_landsat30m.tif", "s2_10m": "Label_2025_s2_10m.tif"}


def lade_kacheln(bounds_wgs, ziel):
    """Lädt die GLO-30-Kacheln (1°), die die Fläche abdecken, nach ziel/ (falls noch nicht da)."""
    w, s, e, n = bounds_wgs
    dateien = []
    for lat in range(int(np.floor(s)), int(np.floor(n)) + 1):
        for lon in range(int(np.floor(w)), int(np.floor(e)) + 1):
            url = URL.format(ns="N" if lat >= 0 else "S", lat=abs(lat), ew="E" if lon >= 0 else "W", lon=abs(lon))
            pfad = ziel / Path(url).name
            if not pfad.exists():
                print(f"lade {pfad.name} ...", flush=True)
                urllib.request.urlretrieve(url, pfad)
            dateien.append(pfad)
    return dateien


def neigung(hoehe, pixel):
    gy, gx = np.gradient(hoehe.astype("float64"), pixel)
    return np.degrees(np.arctan(np.hypot(gx, gy)))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--daten", required=True)
    a.add_argument("--dem", default=None, help="vorhandene DEM-Datei statt Download")
    a = a.parse_args()
    D = Path(a.daten); aus = D / "gelaende"; roh = aus / "_glo30_kacheln"
    roh.mkdir(parents=True, exist_ok=True)

    vorlagen = {k: rasterio.open(D / "labels" / v) for k, v in GITTER.items()}
    if a.dem:
        quellen = [rasterio.open(a.dem)]
    else:
        v = vorlagen["landsat30m"]
        b = transform_bounds(v.crs, "EPSG:4326", *v.bounds, densify_pts=21)
        quellen = [rasterio.open(p) for p in lade_kacheln(b, roh)]
    mosaik, trafo = merge(quellen)
    quell_crs, nodata = quellen[0].crs, quellen[0].nodata

    for name, v in vorlagen.items():
        h = np.full((v.height, v.width), np.nan, "float32")
        reproject(mosaik[0], h, src_transform=trafo, src_crs=quell_crs, src_nodata=nodata,
                  dst_transform=v.transform, dst_crs=v.crs, dst_nodata=np.nan, resampling=Resampling.bilinear)
        luecken = np.isnan(h)
        if luecken.any():
            print(f"  Warnung {name}: {luecken.mean():.2%} ohne Höhe (auf 0 gesetzt)")
        h = np.nan_to_num(h, nan=0.0)
        n = neigung(h, v.transform.a)
        pfad = aus / f"Gelaende_{name}.tif"
        with rasterio.open(pfad, "w", driver="GTiff", dtype="int16", count=2, crs=v.crs, transform=v.transform,
                           width=v.width, height=v.height, compress="deflate", tiled=True) as d:
            d.write(np.round(h).astype("int16"), 1); d.write(np.round(n * 10).astype("int16"), 2)
            d.set_band_description(1, "Hoehe m"); d.set_band_description(2, "Hangneigung 0.1 Grad")
            d.update_tags(QUELLE="Copernicus DEM GLO-30" if not a.dem else str(a.dem),
                          SKRIPT="09_gelaende.py", RESAMPLING="bilinear")
        print(f"{pfad.name}: Höhe {np.nanmin(h):.0f}-{np.nanmax(h):.0f} m, Neigung Median {np.median(n):.1f}°",
              flush=True)


if __name__ == "__main__":
    main()
