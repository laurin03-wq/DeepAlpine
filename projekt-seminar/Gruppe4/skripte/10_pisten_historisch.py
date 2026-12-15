"""10_pisten_historisch.py – Pistenflächen je Stichjahr aus Lift-Baujahren (Gruppe 4, AP 4.3/4.4)

Das U-Net erkennt Pisten nicht zuverlässig (siehe Pisten_Gelaende_G4_2026-12-14.md und
Gelaende_Karten_G4_2026-12-15.md). Entscheidung Laurin 15.12.2026: Pisten für die Stichjahre
aus den heutigen OSM-Pisten rekonstruieren. Eine Piste gilt ab dem Jahr als vorhanden, in dem
erstmals ein Lift ihren Startpunkt erschloss. Danach folgt eine Stichprobe an Orthofotos.

Vorgehen:
  1. Lifte (OSM) mit dem ersten Baujahr auf ihrer Trasse, inklusive Vorgängeranlagen
     (Tabelle --lifte, recherchiert aus lift-world.info und den Chroniken der Bergbahnen).
     Die Bergstation ist das höhere Ende der Liftlinie (Höhenmodell aus Skript 09).
  2. Für jede heutige OSM-Piste (piste:type=downhill) wird ihr höchster Punkt bestimmt.
     Jahr der Piste = frühestes Baujahr der Lifte, deren Bergstation höchstens --radius m
     davon entfernt ist ("Zugang"). Beginnt die Piste dagegen an einer anderen Piste (Abzweig,
     höchstens 50 m), übernimmt sie deren Jahr ("Netz", wiederholt bis nichts mehr dazukommt).
     Nur wenn beides fehlt, zählt der nächstgelegene Lift ("nächster Lift").
  3. Rasterung wie in Skript 04: Pistenflächen als Fläche, Pistenlinien als 30 m breites Band.

Ausgabe in --aus:
  Pisten_Jahre.gpkg              jede Piste mit Jahr, Lift, Methode, Entfernung
  Pisten_Jahr_{landsat30m,s2_10m}.tif
        uint16, Band 1 Jahr der Pistenfläche, Band 2 Jahr der Pistenlinie (0 = keine Piste).
        Eine Piste ist im Stichjahr S vorhanden, wenn 0 < Jahr <= S.
  Pisten_Flaeche_je_Stichjahr.csv   km² je Stichjahr und Skigebiet (10-m-Gitter, im Gebiet)

Aufruf:
  python 10_pisten_historisch.py --daten /mnt/data1/G4_Landnutzung/01_roh \
      --osm OSM_Pisten_Lifte_Skigebiete_2026-11-15.geojson \
      --lifte projekt-seminar/Gruppe4/pisten/Lifte_Baujahre_G4_2026-12-15.csv \
      --gebiet projekt-seminar/Daten/Untersuchungsgebiet/G4_Gemeinden_25832.shp --aus <ordner>
      [--korrekturen projekt-seminar/Gruppe4/pisten/Pisten_Korrekturen_Orthofoto.csv]
  (<daten>/gelaende/Gelaende_s2_10m.tif aus Skript 09, <daten>/labels/ als Gittervorlagen)
  Korrekturen (ab 15.12.2026): an Orthofotos abgelesene Pistenjahre ersetzen die Zuordnung
  (Methode "Orthofoto") und werden über Abzweige an anschließende Pisten weitergegeben.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from shapely.geometry import Point

STICHJAHRE = [1990, 2000, 2010, 2018, 2025]
LINIE_BREITE = 30
NETZ_ABSTAND = 50   # m: Startpunkt einer Piste liegt an einer anderen Piste (Abzweig)
GITTER = {"landsat30m": "Label_2025_landsat30m.tif", "s2_10m": "Label_2025_s2_10m.tif"}


def hoehe_an(dem, punkte):
    xy = [(p.x, p.y) for p in punkte]
    return np.array([v[0] for v in dem.sample(xy)], dtype=float)


def stuetzpunkte(geom):
    if geom.geom_type == "Polygon":
        return list(geom.exterior.coords)
    if geom.geom_type == "MultiPolygon":
        return [c for g in geom.geoms for c in g.exterior.coords]
    if geom.geom_type == "MultiLineString":
        return [c for g in geom.geoms for c in g.coords]
    return list(geom.coords)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--daten", required=True); a.add_argument("--osm", required=True)
    a.add_argument("--lifte", required=True); a.add_argument("--gebiet", required=True)
    a.add_argument("--aus", required=True); a.add_argument("--radius", type=float, default=300)
    a.add_argument("--korrekturen", default=None,
                   help="CSV osm_id,jahr,quelle,bemerkung: an Orthofotos geprüfte Pistenjahre (Skript 11); "
                        "sie ersetzen die Zuordnung und werden über das Pistennetz weitergegeben")
    a = a.parse_args()
    D, aus = Path(a.daten), Path(a.aus); aus.mkdir(parents=True, exist_ok=True)
    dem = rasterio.open(D / "gelaende" / "Gelaende_s2_10m.tif")
    crs = dem.crs
    gebiet = gpd.read_file(a.gebiet).to_crs(crs).union_all()

    osm = gpd.read_file(a.osm).to_crs(crs)
    osm["osm_id"] = osm["id"]
    tab = pd.read_csv(a.lifte)
    lifte = osm.merge(tab[tab.fuer_pisten == 1], on="osm_id")
    lifte = lifte[lifte.geom_type.isin(["LineString", "MultiLineString"])].copy()
    # Bergstation = höheres Ende
    enden = [(Point(stuetzpunkte(g)[0]), Point(stuetzpunkte(g)[-1])) for g in lifte.geometry]
    h0, h1 = hoehe_an(dem, [e[0] for e in enden]), hoehe_an(dem, [e[1] for e in enden])
    lifte["berg"] = [e[1] if b >= a_ else e[0] for e, a_, b in zip(enden, h0, h1)]
    berg = gpd.GeoDataFrame(lifte[["osm_id", "name_y", "skigebiet", "erstes_jahr", "sicher"]].rename(
        columns={"name_y": "lift"}), geometry=lifte["berg"].values, crs=crs)

    pisten = osm[(osm["piste:type"] == "downhill") & osm.intersects(gebiet)].copy()
    pisten = pisten[pisten.geom_type.isin(["LineString", "MultiLineString", "Polygon", "MultiPolygon"])]
    pisten = pisten.reset_index(drop=True)
    tops = []
    for g in pisten.geometry:
        pts = [Point(c[:2]) for c in stuetzpunkte(g)]
        tops.append(pts[int(np.argmax(hoehe_an(dem, pts)))])
    # a) Zugang: Bergstation eines Lifts nahe am Startpunkt der Piste
    info = {}
    for i, top in enumerate(tops):
        nah = berg[berg.distance(top) <= a.radius]
        if len(nah):
            w = nah.loc[nah.erstes_jahr.idxmin()]
            info[i] = dict(jahr=int(w.erstes_jahr), lift=w.lift, skigebiet=w.skigebiet, lift_sicher=int(w.sicher),
                           methode="Zugang", entfernung_m=round(float(top.distance(w.geometry))))
    # Korrekturen aus der Orthofoto-Prüfung: fest, gehen vor Zugang und Netz
    fest = set()
    if a.korrekturen:
        kor = pd.read_csv(a.korrekturen).drop_duplicates("osm_id", keep="last").set_index("osm_id")
        for i, oid in enumerate(pisten.osm_id):
            if oid in kor.index:
                alt = info.get(i, {})
                info[i] = dict(jahr=int(kor.at[oid, "jahr"]), lift=alt.get("lift"), skigebiet=alt.get("skigebiet"),
                               lift_sicher=1, methode="Orthofoto", entfernung_m=0)
                fest.add(i)
        print(f"Korrekturen angewendet: {len(fest)} von {len(kor)}")
    # b) Netz: Piste beginnt an einer anderen Piste (Abzweig) -> Jahr dieser Piste (wiederholt)
    sindex = pisten.sindex
    for _ in range(20):
        neu = 0
        for i, top in enumerate(tops):
            kand = [j for j in sindex.query(top.buffer(NETZ_ABSTAND)) if j != i and j in info
                    and pisten.geometry[j].distance(top) <= NETZ_ABSTAND]
            if not kand or i in fest:
                continue
            j = min(kand, key=lambda k: info[k]["jahr"])
            if i not in info or (info[i]["methode"] == "Netz" and info[j]["jahr"] < info[i]["jahr"]):
                info[i] = dict(info[j], methode="Netz", entfernung_m=0); neu += 1
        if not neu:
            break
    # c) sonst: nächstgelegener Lift
    for i, top in enumerate(tops):
        if i not in info:
            w = berg.loc[lifte.distance(top).idxmin()]
            info[i] = dict(jahr=int(w.erstes_jahr), lift=w.lift, skigebiet=w.skigebiet, lift_sicher=int(w.sicher),
                           methode="nächster Lift", entfernung_m=round(float(top.distance(w.geometry))))
    # Korrigierte Pisten ohne Zugang-Lift: Skigebiet (nur Zuordnung, nicht Jahr) vom Netz-Nachbarn oder nächsten Lift
    for i in fest:
        if info[i]["skigebiet"] is None or pd.isna(info[i]["skigebiet"]):
            top = tops[i]
            kand = [j for j in sindex.query(top.buffer(NETZ_ABSTAND)) if j != i and j not in fest
                    and info[j]["skigebiet"] is not None and pisten.geometry[j].distance(top) <= NETZ_ABSTAND]
            if kand:
                info[i]["skigebiet"], info[i]["lift"] = info[kand[0]]["skigebiet"], info[kand[0]]["lift"]
            else:
                w = berg.loc[lifte.distance(top).idxmin()]
                info[i]["skigebiet"], info[i]["lift"] = w.skigebiet, w.lift
    zeilen = [dict(osm_id=p.osm_id, name=p.get("name") or p.get("piste:name"),
                   flaeche=p.geometry.geom_type.endswith("Polygon"), **info[i], geometry=p.geometry)
              for i, p in pisten.iterrows()]
    pj = gpd.GeoDataFrame(zeilen, crs=crs)
    pj.to_file(aus / "Pisten_Jahre.gpkg")
    print(f"{len(pj)} Pisten, Methode: {pj.methode.value_counts().to_dict()}")

    for name, vorlage in GITTER.items():
        v = rasterio.open(D / "labels" / vorlage)
        baender = []
        for flaeche in (True, False):
            t = pj[pj.flaeche == flaeche].sort_values("jahr", ascending=False)  # frühestes Jahr gewinnt
            geoms = t.geometry if flaeche else t.geometry.buffer(LINIE_BREITE / 2, cap_style="flat")
            r = rasterize(list(zip(geoms, t.jahr)), out_shape=(v.height, v.width), transform=v.transform,
                          fill=0, dtype="uint16") if len(t) else np.zeros((v.height, v.width), "uint16")
            baender.append(r)
        with rasterio.open(aus / f"Pisten_Jahr_{name}.tif", "w", driver="GTiff", dtype="uint16", count=2,
                           crs=v.crs, transform=v.transform, width=v.width, height=v.height,
                           compress="deflate", tiled=True) as dst:
            dst.write(baender[0], 1); dst.write(baender[1], 2)
            dst.set_band_description(1, "Jahr Pistenflaeche"); dst.set_band_description(2, "Jahr Pistenlinie 30 m")
            dst.update_tags(SKRIPT="10_pisten_historisch.py", REGEL="Piste vorhanden im Stichjahr S, wenn 0 < Jahr <= S")
        if name == "s2_10m":
            im = rasterize([gebiet], out_shape=(v.height, v.width), transform=v.transform, fill=0, dtype="uint8") > 0
            sg = np.zeros((v.height, v.width), "uint8")
            gebiete = sorted(pj.skigebiet.fillna("").unique())
            for i, g_ in enumerate(gebiete, 1):  # Skigebiet je Pixel (über Pisten)
                t = pj[pj.skigebiet.fillna("") == g_]
                geoms = [g if f else g.buffer(LINIE_BREITE / 2, cap_style="flat") for g, f in zip(t.geometry, t.flaeche)]
                sg[(rasterize(geoms, out_shape=sg.shape, transform=v.transform, fill=0, dtype="uint8") > 0) & (sg == 0)] = i
            jahr = np.where(baender[0] > 0, baender[0], 9999)
            jahr = np.minimum(jahr, np.where(baender[1] > 0, baender[1], 9999))
            out = []
            for s in STICHJAHRE:
                m = (jahr <= s) & im
                for i, g_ in enumerate(gebiete, 1):
                    out.append({"Stichjahr": s, "Skigebiet": g_ or "ohne Zuordnung",
                                "km2": round((m & (sg == i)).sum() * 100 / 1e6, 3)})
                out.append({"Stichjahr": s, "Skigebiet": "GESAMT", "km2": round(m.sum() * 100 / 1e6, 2)})
            df = pd.DataFrame(out)
            df.to_csv(aus / "Pisten_Flaeche_je_Stichjahr.csv", index=False)
            print(df[df.Skigebiet == "GESAMT"].to_string(index=False))


if __name__ == "__main__":
    main()
