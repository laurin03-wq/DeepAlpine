"""14_siedlung_maske.py – Maske „Siedlung/Verkehr möglich“ je Stichjahr aus GHSL und Straßen (Gruppe 4, AP 4.4)

Hintergrund: Das Landsat-U-Net zeigt etwa doppelt so viel Siedlung/Verkehr wie die Labels
(Veraenderung_AP44_G4_2026-12-16.md, Abschnitt 5). Entscheidung Laurin 16.12.2026: Siedlung
aus dem Modell zählt nur, wo GHSL im selben Jahr Bebauung zeigt oder eine Straße liegt.
Skript 13 liest die Maske mit --siedlung-maske.

Quellen:
  * GHSL Built-up Surface (JRC, R2023A) als 100-m-Raster aus dem GEE-Export (GHSL_<jahr>.tif,
    bebaute Fläche in m² je Zelle). Epoche je Stichjahr: 1990, 2000, 2010, 2020 (für 2018), 2025.
    Eine Zelle gilt als bebaut ab --min-bebaut m² (Standard 100 m² = 1 %).
  * Straßen und Bahnen von heute wie in Skript 04: OSM (highway/railway, ohne Tunnel) und
    tiris-Verkehrswege, mit denselben Breiten. Für alle Stichjahre gleich (das Straßennetz
    hat sich seit 1990 kaum verändert; neue Straßen werden so für frühe Jahre zugelassen,
    aber nur, wo das Modell dort auch Siedlung/Verkehr sieht).

Ausgabe: Siedlung_Maske_<gitter>.tif, uint8, ein Band je Stichjahr (Beschreibung = Jahr),
  1 = Siedlung/Verkehr möglich, 0 = nicht.

Aufruf:
  python 14_siedlung_maske.py --ghsl <ordner mit GHSL_<jahr>.tif> \
      --osm-verkehr <weitere_Daten>/osm/OSM_Verkehr_2026-12-12_WGS84.geojson \
      --tiris-verkehr <Yufei>/Tirol_Verkehrswege_2025_AOI.geojson \
      --vorlage <labels>/Label_2025_landsat30m.tif --aus <ordner>
"""
import argparse
from pathlib import Path

import numpy as np
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from rasterio.warp import reproject, Resampling

EPOCHE = {1990: 1990, 2000: 2000, 2010: 2010, 2018: 2020, 2025: 2025}
OSM_STRASSE = {"motorway": 25, "trunk": 15, "primary": 12, "secondary": 10, "tertiary": 10,
               "motorway_link": 10, "trunk_link": 10, "primary_link": 10, "secondary_link": 10,
               "tertiary_link": 10, "unclassified": 10, "residential": 10, "living_street": 10,
               "service": 10, "pedestrian": 10}
TIRIS_STRASSE = [("Autobahn", 25), ("Schnellstraße", 15), ("Landesstraße B", 12),
                 ("Landesstraße L", 10), ("Örtliches Straßennetz", 10), ("Privatstraße", 10),
                 ("Bahnlinie", 10)]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--ghsl", required=True); a.add_argument("--osm-verkehr", required=True)
    a.add_argument("--tiris-verkehr", required=True); a.add_argument("--vorlage", required=True)
    a.add_argument("--aus", required=True)
    a.add_argument("--min-bebaut", type=float, default=100, help="m² bebaute Fläche je 100-m-Zelle")
    a = a.parse_args()
    aus = Path(a.aus); aus.mkdir(parents=True, exist_ok=True)
    v = rasterio.open(a.vorlage)
    shape, tr, crs = (v.height, v.width), v.transform, v.crs

    # Straßen (heute), wie Skript 04
    s = gpd.read_file(a.osm_verkehr).to_crs(crs)
    s = s[s.get("tunnel").isna() | (s.get("tunnel") == "building_passage")] if "tunnel" in s else s
    s["breite"] = s["highway"].map(OSM_STRASSE) if "highway" in s else np.nan
    if "railway" in s:
        s.loc[s.railway.isin(["rail", "narrow_gauge", "funicular"]), "breite"] = 10
    s = s[s.breite.notna()]
    t = gpd.read_file(a.tiris_verkehr).to_crs(crs)
    o = t.OBJEKTBEZEICHNUNG.fillna("")
    t["breite"] = np.nan
    for name, b in TIRIS_STRASSE:
        t.loc[o.str.startswith(name) & t.breite.isna(), "breite"] = b
    t = t[t.breite.notna() & ~o.str.contains("Tunnel")]
    geoms = [g.buffer(b / 2, cap_style="flat") for g, b in zip(list(s.geometry) + list(t.geometry),
                                                                 list(s.breite) + list(t.breite))]
    strasse = rasterize(geoms, out_shape=shape, transform=tr, fill=0, dtype="uint8", all_touched=False) > 0
    print(f"Straßen: {len(s)} OSM + {len(t)} tiris, {strasse.mean():.2%} der Pixel")

    baender, namen = [], []
    for jahr, ep in EPOCHE.items():
        with rasterio.open(Path(a.ghsl) / f"GHSL_{ep}.tif") as g:
            bebaut = np.zeros(shape, "float32")
            reproject(g.read(1).astype("float32"), bebaut, src_transform=g.transform, src_crs=g.crs,
                      dst_transform=tr, dst_crs=crs, resampling=Resampling.nearest)
        m = (bebaut >= a.min_bebaut) | strasse
        baender.append(m.astype("uint8")); namen.append(str(jahr))
        print(f"{jahr} (GHSL {ep}): bebaut {np.mean(bebaut >= a.min_bebaut):.2%}, Maske {m.mean():.2%}")
    pfad = aus / f"Siedlung_Maske_{Path(a.vorlage).stem.split('_')[-1]}.tif"
    with rasterio.open(pfad, "w", driver="GTiff", dtype="uint8", count=len(baender), crs=crs, transform=tr,
                       width=shape[1], height=shape[0], compress="deflate", tiled=True) as d:
        for i, (b, n) in enumerate(zip(baender, namen), 1):
            d.write(b, i); d.set_band_description(i, n)
        d.update_tags(SKRIPT="14_siedlung_maske.py", MIN_BEBAUT_M2=str(a.min_bebaut),
                      GHSL_EPOCHEN=";".join(f"{k}={v}" for k, v in EPOCHE.items()))
    print(pfad)


if __name__ == "__main__":
    main()
