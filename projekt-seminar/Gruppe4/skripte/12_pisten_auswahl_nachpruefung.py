"""12_pisten_auswahl_nachpruefung.py – riskante Pisten für die gezielte Orthofoto-Nachprüfung (Gruppe 4)

Hintergrund: Die Orthofoto-Stichprobe (Pisten_Orthofoto_Stichprobe_G4_2026-12-15.md) ergab
3 von 18 prüfbaren Pisten mit falschem Jahr (17 %). Die Fehler lagen bei Waldschneisen und bei
Pisten mit unsicherer Zuordnung. Entscheidung Laurin 15.12.2026: Variante A behalten und genau
diese Pisten gezielt an Orthofotos nachprüfen (Skript 11), Abweichungen als Korrektur in
Skript 10 eintragen.

Auswahl (alle Pisten aus Pisten_Jahre.gpkg von Skript 10, ohne die schon geprüften):
  * „Waldschneise“: Im Ring 0–90 m um die Piste sind mindestens 50 % der Pixel in der
    Landsat-Karte 2025 (Skript 08) Wald. Schneisen sind zu schmal für die Landsat-Karten,
    ihr Baujahr kann nur das Orthofoto zeigen (Beispiel Hochoetz Balbach: 2020 statt 1998).
  * „unsicher neu“: Jahr nach 1990 und Liftbaujahr nur angenommen (lift_sicher = 0) oder
    Zuordnung nicht über eine Bergstation (Methode „Netz“ oder „nächster Lift“).
  * Pistenfläche mindestens --min-flaeche m² (Linien als 30-m-Band).

Ausgabe: GeoJSON (EPSG:4326) im Format der Stichprobe für Skript 11, Nummern ab --start-nr,
zusätzlich die Felder kriterium und wald_umgebung_2025.

Aufruf:
  python 12_pisten_auswahl_nachpruefung.py --pisten <aus_10>/Pisten_Jahre.gpkg \
      --karte <karten>/Karte_landsat_2025.tif \
      --geprueft projekt-seminar/Gruppe4/pisten/Stichprobe_Orthofotos_2026-12-15.geojson \
      --aus projekt-seminar/Gruppe4/pisten/Nachpruefung_Pisten_2026-12-15.geojson
"""
import argparse

import numpy as np
import geopandas as gpd
import rasterio
from rasterio.features import rasterize

WALD = 4
LINIE_BREITE = 30
SUEDTIROL = {"Schnalstal", "Pfelders Ski Resort", "Schöneben - Belpiano", "Watles - Vatles"}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--pisten", required=True); a.add_argument("--karte", required=True)
    a.add_argument("--geprueft", nargs="*", default=[], help="GeoJSON(s) mit schon geprüften Pisten (osm_id)")
    a.add_argument("--aus", required=True)
    a.add_argument("--min-flaeche", type=float, default=2000)
    a.add_argument("--wald-anteil", type=float, default=0.5)
    a.add_argument("--ring", type=float, default=90)
    a.add_argument("--start-nr", type=int, default=101)
    a = a.parse_args()

    g = gpd.read_file(a.pisten).reset_index(drop=True)
    poly = g.geom_type.str.contains("Polygon")
    geom = g.geometry.where(poly, g.geometry.buffer(LINIE_BREITE / 2, cap_style="flat"))
    g["flaeche_m2"] = geom.area.round()

    with rasterio.open(a.karte) as r:
        karte, tr, sh = r.read(1), r.transform, r.shape
        geom_k = geom.to_crs(r.crs)
    ring = geom_k.buffer(a.ring).difference(geom_k)
    rid = rasterize([(gm, i + 1) for i, gm in enumerate(ring) if not gm.is_empty],
                    out_shape=sh, transform=tr, fill=0, dtype="int32").ravel()
    n = np.bincount(rid, minlength=len(g) + 1)[1:]
    w = np.bincount(rid, weights=(karte.ravel() == WALD), minlength=len(g) + 1)[1:]
    g["wald_umgebung_2025"] = (w / np.maximum(n, 1)).round(2)

    geprueft = set()
    for p in a.geprueft:
        geprueft |= set(gpd.read_file(p).osm_id)
    frei = ~g.osm_id.isin(geprueft) & (g.methode != "Orthofoto")
    schneise = g.wald_umgebung_2025 >= a.wald_anteil
    unsicher = ((g.lift_sicher == 0) | (g.methode != "Zugang")) & (g.jahr > 1990)
    m = frei & (schneise | unsicher) & (g.flaeche_m2 >= a.min_flaeche)

    t = g[m].copy()
    t["kriterium"] = np.select([schneise[m] & unsicher[m], schneise[m]],
                               ["Waldschneise + unsicher neu", "Waldschneise"], "unsicher neu")
    t["gruppe"] = np.where(t.jahr <= 1990, "schon 1990", "neu nach 1990")
    t["land"] = np.where(t.skigebiet.isin(SUEDTIROL), "Südtirol", "Tirol")
    t = t.sort_values(["skigebiet", "jahr", "osm_id"]).reset_index(drop=True)
    t["nr"] = np.arange(a.start_nr, a.start_nr + len(t))
    t = t[["nr", "gruppe", "kriterium", "osm_id", "name", "skigebiet", "land", "jahr", "lift", "methode",
           "lift_sicher", "flaeche_m2", "wald_umgebung_2025", "geometry"]]
    t.to_crs(4326).to_file(a.aus, driver="GeoJSON")
    print(f"{len(t)} Pisten, {t.flaeche_m2.sum() / 1e6:.2f} km²")
    print(t.kriterium.value_counts().to_string()); print(t.gruppe.value_counts().to_string())


if __name__ == "__main__":
    main()
