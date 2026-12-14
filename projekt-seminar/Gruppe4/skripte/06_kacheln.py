"""06_kacheln.py – Trainingskacheln aus Satellitenbildern und Label-Rastern (Gruppe 4, AP 4.3)

Je Stichjahr werden Sommer- und Winterbild zu einem Stapel verbunden
(Landsat 6+6 = 12 Kanäle, Sentinel-2 10+10 = 20 Kanäle) und zusammen mit dem
Label (Skript 04) in Kacheln geschnitten:

  * Kacheln liegen immer ganz in einem 5-km-Block (labels/Bloecke_5km_Vorschlag.geojson),
    damit Training und Validierung keine Flächen teilen.
  * Landsat 64 x 64 px (1,92 km), Sentinel-2 128 x 128 px (1,28 km). In Trainingsblöcken
    überlappen sich die Kacheln um die Hälfte (mehr Trainingsbeispiele), in Validierungs-
    blöcken nicht (jedes Pixel zählt nur einmal).
  * Landsat 1990/2000/2010: die angeglichenen Bilder aus Skript 05.
  * Pixel ohne Bilddaten bekommen Label 0; Kacheln mit mehr als 50 % Label 0 entfallen.

Ausgabe in --aus:
  <sensor>/<jahr>_b<zeile>_<spalte>_<i>.npz   x: int16 (Kanäle, H, W), Reflexion x 10000
                                               y: uint8 (H, W), Klassen 0-6
  index.csv            eine Zeile je Kachel: datei, sensor, jahr, block, split, Anteile k0..k6
                       (bei --sensor bleiben die Zeilen des anderen Sensors erhalten)
  normierung_<sensor>.json   Mittel/Std je Kanal aus den Trainingskacheln 2025

Aufruf (Uni-Rechner, Pfade anpassen):
  python 06_kacheln.py --daten /mnt/data1/G4_Landnutzung/01_roh --aus /mnt/data1/G4_Landnutzung/03_kacheln
  (--daten enthält landsat/, landsat_angeglichen/, sentinel2/, labels/)
  Test an wenigen Blöcken: --nur-bloecke 5
  Mit Gelände (Skript 09 vorher): --gelaende, dann in einen eigenen Ordner schreiben
  (z. B. 03_kacheln_gelaende), damit die bisherigen Kacheln erhalten bleiben.
  Die Gelände-Kanäle (Höhe in m, Neigung in 0,1°) stehen am Ende des Stapels.
"""
import argparse, json, math
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.windows import Window

SENSOREN = {
    "landsat": dict(jahre=[1990, 2000, 2010, 2018, 2025], kachel=64, label="landsat30m"),
    "s2": dict(jahre=[2018, 2025], kachel=128, label="s2_10m"),
}
MAX_ANTEIL_0 = 0.5


def bildpfad(daten, sensor, jahr, saison):
    d = Path(daten)
    if sensor == "s2":
        return d / "sentinel2" / f"S2_{jahr}_{saison}.tif"
    if jahr <= 2010:
        return d / "landsat_angeglichen" / f"Landsat_{jahr}_{saison}_angeglichen.tif"
    return d / "landsat" / f"Landsat_{jahr}_{saison}.tif"


def fenster(src, geom):
    """Pixelfenster ganz innerhalb des Blocks (nach innen gerundet)."""
    x0, y0, x1, y1 = geom.bounds
    t = src.transform
    c0 = math.ceil((x0 - t.c) / t.a - 1e-6); c1 = math.floor((x1 - t.c) / t.a + 1e-6)
    r0 = math.ceil((t.f - y1) / -t.e - 1e-6); r1 = math.floor((t.f - y0) / -t.e + 1e-6)
    c0, r0 = max(c0, 0), max(r0, 0)
    c1, r1 = min(c1, src.width), min(r1, src.height)
    return Window(c0, r0, c1 - c0, r1 - r0)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--daten", required=True); a.add_argument("--aus", required=True)
    a.add_argument("--bloecke", default=None, help="Standard: <daten>/labels/Bloecke_5km_Vorschlag.geojson")
    a.add_argument("--sensor", choices=["landsat", "s2", "beide"], default="beide")
    a.add_argument("--nur-bloecke", type=int, default=0, help="nur die ersten N Blöcke (Test)")
    a.add_argument("--gelaende", action="store_true",
                   help="Höhe und Hangneigung (Skript 09, <daten>/gelaende/) als 2 Zusatzkanäle anhängen")
    a = a.parse_args()
    D, aus = Path(a.daten), Path(a.aus)
    bl = gpd.read_file(a.bloecke or D / "labels" / "Bloecke_5km_Vorschlag.geojson")
    if a.nur_bloecke:
        bl = pd.concat([bl[bl.split == "training"].head(a.nur_bloecke - a.nur_bloecke // 3),
                        bl[bl.split == "validierung"].head(a.nur_bloecke // 3)])
    sensoren = ["landsat", "s2"] if a.sensor == "beide" else [a.sensor]
    zeilen = []
    for sensor in sensoren:
        cfg = SENSOREN[sensor]; T = cfg["kachel"]
        (aus / sensor).mkdir(parents=True, exist_ok=True)
        summe = summe2 = None; n_px = 0
        for jahr in cfg["jahre"]:
            quellen = [rasterio.open(bildpfad(D, sensor, jahr, s)) for s in ("sommer", "winter")]
            lab_src = rasterio.open(D / "labels" / f"Label_{jahr}_{cfg['label']}.tif")
            if a.gelaende:
                quellen.append(rasterio.open(D / "gelaende" / f"Gelaende_{cfg['label']}.tif"))
            n_spektral = sum(q.count for q in quellen[:2])
            assert all(q.transform == lab_src.transform and q.shape == lab_src.shape for q in quellen), \
                f"Gitter von Bild und Label passen nicht ({sensor} {jahr})"
            n_jahr = 0
            for _, b in bl.iterrows():
                w = fenster(lab_src, b.geometry)
                x = np.concatenate([q.read(window=w) for q in quellen]).astype("int16")
                y = lab_src.read(1, window=w)
                x = np.maximum(x, 0)                         # negative Reflexion (OLI Winter) -> 0
                y[(x[:n_spektral] == 0).all(0)] = 0          # keine Bilddaten -> ignorieren
                schritt = T // 2 if b.split == "training" else T
                for i, (r, c) in enumerate((r, c) for r in range(0, y.shape[0] - T + 1, schritt)
                                           for c in range(0, y.shape[1] - T + 1, schritt)):
                    yk, xk = y[r:r + T, c:c + T], x[:, r:r + T, c:c + T]
                    anteile = np.bincount(yk.ravel(), minlength=7) / yk.size
                    if anteile[0] > MAX_ANTEIL_0:
                        continue
                    name = f"{jahr}_b{b.zeile:02d}_{b.spalte:02d}_{i}.npz"
                    np.savez_compressed(aus / sensor / name, x=xk, y=yk)
                    zeilen.append({"datei": f"{sensor}/{name}", "sensor": sensor, "jahr": jahr,
                                   "block": f"{b.zeile:02d}_{b.spalte:02d}", "split": b.split,
                                   **{f"k{k}": round(float(anteile[k]), 4) for k in range(7)}})
                    n_jahr += 1
                    if jahr == 2025 and b.split == "training" and r % T == 0 and c % T == 0:
                        ok = (xk[:n_spektral] != 0).any(0)
                        v = xk[:, ok].astype("float64")
                        summe = v.sum(1) if summe is None else summe + v.sum(1)
                        summe2 = (v ** 2).sum(1) if summe2 is None else summe2 + (v ** 2).sum(1)
                        n_px += ok.sum()
            print(f"{sensor} {jahr}: {n_jahr} Kacheln", flush=True)
        mittel = summe / n_px
        std = np.sqrt(summe2 / n_px - mittel ** 2)
        (aus / f"normierung_{sensor}.json").write_text(json.dumps(
            {"mittel": mittel.round(2).tolist(), "std": std.round(2).tolist(), "pixel": int(n_px),
             "kanaele": [f"{s}_{k}" for s in ("sommer", "winter") for k in
                         (["blue", "green", "red", "nir", "swir1", "swir2"] if sensor == "landsat" else
                          ["B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B11", "B12"])]
                         + (["hoehe", "neigung"] if a.gelaende else [])}, indent=1))
    df = pd.DataFrame(zeilen)
    if (aus / "index.csv").exists():                 # Zeilen der anderen Sensoren behalten
        alt = pd.read_csv(aus / "index.csv")
        df = pd.concat([df, alt[~alt.sensor.isin(sensoren)]], ignore_index=True)
    df.to_csv(aus / "index.csv", index=False)
    print(df.groupby(["sensor", "jahr", "split"]).size().to_string())


if __name__ == "__main__":
    main()
