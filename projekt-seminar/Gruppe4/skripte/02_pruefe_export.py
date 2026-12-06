#!/usr/bin/env python3
"""
02_pruefe_export.py  -  Gruppe 4 Landnutzung (DeepAlpine), AP 4.2

Prueft die GeoTIFFs aus dem Earth-Engine-Export (Ordner G4_GEE_Export),
nachdem sie heruntergeladen bzw. auf den Uni-Rechner kopiert wurden.

Je Datei: Projektion, Pixelgroesse, Groesse, Baender, Datentyp, Wertebereich
je Band und Anteil Pixel ohne Daten. Bei Landsat/Sentinel-2 zaehlt ein Pixel
als "ohne Daten", wenn alle Baender 0 sind (Earth Engine schreibt maskierte
Pixel, z. B. Wolken, als 0, ohne NoData-Kennung in der Datei).
Zusaetzlich: Anteil "zu heller" Pixel (Blau > 0,3), meist Schnee oder
uebrig gebliebene Wolken, und Anteil unplausibler Werte (< 0 oder > 1).

Benutzung:
  pip install rasterio numpy
  python 02_pruefe_export.py /pfad/zu/G4_GEE_Export/*.tif
  python 02_pruefe_export.py --csv pruefung.csv /pfad/zu/G4_GEE_Export/*.tif
"""
import argparse
import csv
import os

import numpy as np
import rasterio
from rasterio.windows import Window

BLOCK = 1024  # Zeilen je Leseblock, damit auch 1-GB-Dateien in den Speicher passen


def pruefe(pfad):
    name = os.path.basename(pfad)
    satellit = name.startswith(("Landsat", "S2", "L_"))
    with rasterio.open(pfad) as r:
        info = {
            "datei": name,
            "epsg": r.crs.to_epsg() if r.crs else None,
            "pixel_m": r.res[0],
            "breite": r.width,
            "hoehe": r.height,
            "baender": r.count,
            "typ": r.dtypes[0],
            "ursprung_x": round(r.bounds.left),
            "ursprung_y": round(r.bounds.top),
        }
        mins = np.full(r.count, np.inf)
        maxs = np.full(r.count, -np.inf)
        leer = hell = unplausibel = gesamt = gueltig = 0
        for y in range(0, r.height, BLOCK):
            h = min(BLOCK, r.height - y)
            a = r.read(window=Window(0, y, r.width, h)).astype(np.int32)
            gesamt += a.shape[1] * a.shape[2]
            if satellit:
                ok = np.any(a != 0, axis=0)
                leer += (~ok).sum()
                gueltig += ok.sum()
                if ok.any():
                    v = a[:, ok]
                    mins = np.minimum(mins, v.min(axis=1))
                    maxs = np.maximum(maxs, v.max(axis=1))
                    hell += (v[0] > 3000).sum()                    # Band 1 = Blau
                    unplausibel += ((v < 0) | (v > 10000)).any(axis=0).sum()
            else:
                mins = np.minimum(mins, a.reshape(r.count, -1).min(axis=1))
                maxs = np.maximum(maxs, a.reshape(r.count, -1).max(axis=1))
        info["min"] = " ".join(str(int(m)) for m in mins if np.isfinite(m))
        info["max"] = " ".join(str(int(m)) for m in maxs if np.isfinite(m))
        if satellit:
            info["ohne_daten_%"] = round(100 * leer / gesamt, 1)
            info["hell_%"] = round(100 * hell / max(gueltig, 1), 1)
            info["unplausibel_%"] = round(100 * unplausibel / max(gueltig, 1), 2)
    return info


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dateien", nargs="+")
    ap.add_argument("--csv", help="Ergebnis zusaetzlich als CSV speichern")
    args = ap.parse_args()

    zeilen = []
    for p in sorted(args.dateien):
        i = pruefe(p)
        zeilen.append(i)
        print(", ".join(f"{k}={v}" for k, v in i.items()))
    if args.csv:
        felder = sorted({k for z in zeilen for k in z}, key=lambda k: list(zeilen[-1]).index(k)
                        if k in zeilen[-1] else 99)
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=felder)
            w.writeheader()
            w.writerows(zeilen)
        print("CSV geschrieben:", args.csv)


if __name__ == "__main__":
    main()
