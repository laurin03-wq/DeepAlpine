"""04_labels_raster.py – Label-Raster je Stichjahr (Gruppe 4 Landnutzung, AP 4.2.3)

Erzeugt aus den Labeldaten in "Land-San Daten" je Stichjahr ein Label-Raster mit
den fünf Klassen aus dem Antrag plus Klasse 6 (Entscheidung 12.12.2026, Abweichung
vom Antrag), deckungsgleich zu den Satellitenbildern:

    0 = ignorieren (keine verlässliche Angabe)   1 = Skipiste und Planierfläche
    2 = Siedlung und Verkehr                     3 = Grünland (inkl. Almen, alpine Rasen)
    4 = Wald und Gebüsch                         5 = Sonstiges (Fels, Schutt, Gletscher, Wasser)
    6 = Acker und Sonderkulturen (Acker, Obst, Wein)

Vorgehen: Alles wird zuerst auf ein 10-m-Gitter gemalt, das am Landsat-Gitter
ausgerichtet ist (Ursprung 605010/5235870). Daraus entstehen
  * Landsat 30 m (2262 x 2649): Mehrheit der 3x3 Teilpixel; Mischpixel
    (häufigste Klasse < 5 von 9) werden 0.
  * Sentinel-2 10 m (6784 x 7944, Ursprung 605020/5235860): Ausschnitt um
    ein Pixel versetzt (nur 2018 und 2025).
Ebenen werden in fester Reihenfolge übereinander gemalt (spätere gewinnen):
Grundlage (CORINE bzw. WorldCover) -> OSM-Flächen -> amtliche Landnutzung ->
Gletscher -> Pisten -> Gebäude/Straßen. Band 2 jeder Ausgabe sagt, welche Quelle
das Pixel gesetzt hat (Codes in QUELLEN).

Aufruf:  python 04_labels_raster.py --daten "Land-San Daten" \
             --gebiet G4_Gemeinden_25832.shp --aus "Land-San Daten/labels"
Optional: CORINE_1990/2000/2012/2018.tif (GEE-Export) in "<daten>/corine/";
fehlen sie, bleiben 1990/2000/2010 ohne flächige Grundlage (nur Teil-Labels).
"""
import argparse, json, zipfile
from pathlib import Path

import numpy as np
import geopandas as gpd
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import reproject

CRS = "EPSG:25832"
X0, Y0, NX, NY = 605010, 5235870, 2262 * 3, 2649 * 3          # 10-m-Gitter (Landsat x3)
FEIN = from_origin(X0, Y0, 10, 10)
LANDSAT = dict(transform=from_origin(605010, 5235870, 30, 30), width=2262, height=2649)
S2 = dict(transform=from_origin(605020, 5235860, 10, 10), width=6784, height=7944)
JAHRE = [1990, 2000, 2010, 2018, 2025]
QUELLEN = {0: "keine", 1: "ESA WorldCover 2021", 2: "OSM Flächen", 3: "tiris Landnutzung 2025",
           4: "INVEKOS 2018", 5: "Realnutzungskarte Südtirol (~2000)", 6: "Gletscherinventar",
           7: "Pisten (OSM / Skipistenplan / Realnutzung Lifte)", 8: "Gebäude und Straßen",
           9: "WSF Evolution", 10: "CORINE"}

# ---------------------------------------------------------------- Klassenzuordnung
WORLDCOVER = {10: 4, 20: 4, 30: 3, 40: 6, 50: 2, 60: 5, 70: 5, 80: 5, 90: 3}   # 100 Moos/Flechten -> 0
CORINE = {**{c: 2 for c in (111, 112, 121, 122, 123, 124, 131, 132, 133, 141)},  # 142 Sport/Freizeit (meist Skigebiete, je Version anders erfasst) -> 0
          **{c: 6 for c in (221, 222, 223, 244)},  # Obst/Wein; Acker 211-213, 241, 242 -> 0 (s. u.)
          231: 3, 243: 3, 311: 4, 312: 4, 313: 4, 321: 3, 322: 4, 324: 4,
          331: 5, 332: 5, 335: 5, 411: 3, 412: 3, 511: 5, 512: 5}               # 333 spärl. Veg., 999 keine Daten -> 0
TIRIS = {  # Feld KLASSE; nicht genannte Klassen malen nichts (Almen: reichen bis in Fels;
           # Schianlage: ganze Skigebietszone; Alpine Biotope; Forstwege)
    "Hochwald": 4, "Auwaldgebiete": 4, "Forstliche Strauchflächen (Wald)": 4, "Wald": 4,
    "Grünland": 3, "Kulturlandschaft": 3, "Landwirtschaftliche Freihalteflächen": 3,
    "Feuchtgebiete": 3, "Moore": 3, "Sport und Erholung: Golfplatz": 3,
    "Ackerland": 6, "Spezialkulturen": 6, "Gewässer fließend": 5, "Gewässer stehend": 5,
    "Gletscher, Eisfläche": 5, "Aktiver Blockgletscher": 5,
    "Örtliches Strassennetz": 2, "Land- und Bundesstraßen": 2, "Schnellstraße": 2, "Autobahn": 2,
    "Bahnlinie Hochrangig": 2, "Bahnlinie Lokal": 2, "Privatstrasse": 2,
    "Sport und Erholung: Sportanlage": 2, "Anlagen: Grünanlagen": 2,
    "Anlagen: Erholung, Freizeit": 2, "Anlagen: Camping": 2}
REALNUTZUNG = {  # Feld CODE (erste 3 Stellen)
    111: 2, 112: 2, 113: 2, 120: 2, 131: 2, 132: 2, 133: 1, 141: 2, 142: 2, 143: 2,
    151: 2, 152: 2, 153: 2, 161: 2, 163: 2, 220: 6, 314: 4, 315: 4,
    316: 4, 323: 3, 324: 3, 410: 5, 420: 5, 430: 5, 510: 3, 521: 5, 522: 5}   # 162 nicht klassif. -> 0
# Historisches "Ackerland" (Realnutzung 210, CORINE 211-213/241/242) ist heute zu 50-77 % Wiese
# (Abgleich mit Label 2025) -> unklar, daher 0. Dauerkulturen/Obst sind stabil (72-86 % Klasse 6).
OSM_LANDUSE = {"forest": 4, "meadow": 3, "grass": 3, "village_green": 3, "orchard": 6,
               "vineyard": 6, "farmland": 6, "reservoir": 5, "basin": 5, "residential": 2,
               "industrial": 2, "commercial": 2, "retail": 2, "farmyard": 2, "cemetery": 2,
               "construction": 2, "railway": 2, "quarry": 2, "landfill": 2, "brownfield": 2,
               "education": 2, "religious": 2, "garages": 2, "depot": 2, "military": 2,
               "recreation_ground": 2, "allotments": 2, "greenhouse_horticulture": 2}
OSM_NATURAL = {"wood": 4, "scrub": 4, "grassland": 3, "wetland": 3, "bare_rock": 5, "scree": 5,
               "shingle": 5, "glacier": 5, "water": 5, "sand": 5, "mud": 5, "blockfield": 5}
INVEKOS_WALD = ("LSE HECKE", "LSE FELDGEHÖLZ")
INVEKOS_NICHTS = ("LSE RAIN", "GLÖZ")  # Raine, Böschungen, Gräben -> nicht malen
INVEKOS_GRUEN = ("WIESE", "WEIDE", "MÄHDER", "GRÜNLAND", "EGART", "KLEEGRAS", "LUZERNE")
# Straßenbreiten in m (mindestens 10 m, damit Linien im 10-m-Gitter nicht zerfallen)
OSM_STRASSE = {"motorway": 25, "trunk": 15, "primary": 12, "secondary": 10, "tertiary": 10,
               "motorway_link": 10, "trunk_link": 10, "primary_link": 10, "secondary_link": 10,
               "tertiary_link": 10, "unclassified": 10, "residential": 10, "living_street": 10,
               "service": 10, "pedestrian": 10}
TIRIS_STRASSE = [("Autobahn", 25), ("Schnellstraße", 15), ("Landesstraße B", 12),
                 ("Landesstraße L", 10), ("Örtliches Straßennetz", 10), ("Privatstraße", 10),
                 ("Bahnlinie", 10)]
PISTE_LINIE_BREITE = 30  # OSM-Pistenlinien -> 30 m breites Band


# ---------------------------------------------------------------- Hilfsfunktionen
def lies(pfad, spalten=None, maske=None):
    g = gpd.read_file(pfad, columns=spalten, bbox=None)
    g = g[g.geometry.notna() & ~g.geometry.is_empty].to_crs(CRS)
    g["geometry"] = g.geometry.make_valid()
    if maske is not None:
        g = g[g.intersects(maske)]
    return g


def male(lab, qu, geoms, klasse, quelle, nur=None, breite=None):
    """Malt Geometrien (Klasse fest oder je Objekt) ins 10-m-Gitter."""
    if isinstance(geoms, gpd.GeoSeries):
        geoms = list(zip(geoms, [klasse] * len(geoms)))
    if breite is not None:
        geoms = [(g.buffer(b / 2, cap_style="flat"), k) for (g, k), b in zip(geoms, breite)]
    geoms = [(g, int(k)) for g, k in geoms if g is not None and not g.is_empty and k]
    if not geoms:
        return 0
    neu = rasterize(geoms, out_shape=(NY, NX), transform=FEIN, fill=0, dtype="uint8")
    ok = neu > 0
    if nur is not None:
        ok &= np.isin(lab, nur)
    lab[ok], qu[ok] = neu[ok], quelle
    return int(ok.sum())


def raster_auf_gitter(pfad, resampling=Resampling.nearest):
    ziel = np.zeros((NY, NX), "float32")
    with rasterio.open(pfad) as src:
        reproject(rasterio.band(src, 1), ziel, dst_transform=FEIN, dst_crs=CRS,
                  resampling=resampling, src_nodata=None)
    return ziel


def male_raster(lab, qu, werte, tabelle, quelle):
    neu = np.zeros_like(lab)
    for code, k in tabelle.items():
        neu[werte == code] = k
    ok = neu > 0
    lab[ok], qu[ok] = neu[ok], quelle


def gletscher(daten, jahr, maske):
    g = Path(daten, "weitere_Daten/gletscher")
    st = lies(g / "Suedtirol_Gletscherinventar_1997-2023_AOI_25832.geojson", ["YEAR_RIL"], maske)
    st_jahr = {1990: 1997, 2000: 1997, 2010: 2005, 2018: 2017, 2025: 2023}[jahr]
    teile = [st[st.YEAR_RIL == st_jahr].geometry]
    gruppen = ("Oetztaler_Alpen", "Stubaier_Alpen")
    if jahr in (1990, 2000, 2010):  # GI 2 (1997) bzw. GI 3 (2006)
        z = g / ("GI_2.zip" if jahr < 2010 else "GI_3_2026.zip")
        pre = "" if jahr < 2010 else "GI_3_2025/"
        teile += [lies(f"/vsizip/{z}/{pre}{n}.shp", [], maske).geometry for n in gruppen]
    elif jahr == 2018:  # Ötztal 2017 + Alpen-Inventar 2015 (füllt Stubai)
        teile += [lies(f"/vsizip/{g}/Oetztaler_Alpen_GI5.zip/Oetztaler_Alpen_GI5/"
                       "Oetztaler_Alpen_GI5_pangaea.shp", [], maske).geometry,
                  lies(f"/vsizip/{g}/c3s_gi_rgi11_s2_2015_v2.zip/c3s_gi_rgi11_s2_2015_v2/"
                       "c3s_gi_rgi11_s2_2015_v2.shp", [], maske).geometry.force_2d()]
    else:  # GI 5 (2023)
        teile += [lies(f"/vsizip/{g}/GI5_vector_files.zip/{n}_GI5_proc2.geojson", [], maske).geometry
                  for n in gruppen]
    return gpd.GeoSeries(pd.concat(teile, ignore_index=True), crs=CRS)


# ---------------------------------------------------------------- ein Stichjahr
def label_jahr(jahr, daten, aoi, cache):
    D, Y, W = Path(daten), Path(daten, "Yufei"), Path(daten, "weitere_Daten")
    lab = np.zeros((NY, NX), "uint8")
    qu = np.zeros((NY, NX), "uint8")
    log = []

    # 1) flächige Grundlage
    corine = {1990: 1990, 2000: 2000, 2010: 2012, 2018: 2018}.get(jahr)
    cpfad = D / "corine" / f"CORINE_{corine}.tif"
    if jahr in (2018, 2025):
        male_raster(lab, qu, cache["worldcover"], WORLDCOVER, 1); log.append("WorldCover 2021")
    elif corine and cpfad.exists():
        male_raster(lab, qu, raster_auf_gitter(cpfad), CORINE, 10); log.append(f"CORINE {corine}")

    # 2) OSM-Flächen (heutiger Stand) – nur 2018 und 2025
    if jahr in (2018, 2025):
        o = cache["osm_flaechen"]
        k = o.landuse.map(OSM_LANDUSE).fillna(o.natural.map(OSM_NATURAL)).fillna(0)
        k[o.amenity == "parking"] = 2
        male(lab, qu, list(zip(o.geometry, k)), None, 2); log.append("OSM Flächen")

    # 3) amtliche Landnutzung
    if jahr == 2025:
        t = cache["tiris"]
        male(lab, qu, list(zip(t.geometry, t.KLASSE.map(TIRIS).fillna(0))), None, 3)
        log.append("tiris Landnutzung 2025")
    if jahr == 2018:
        iv = lies(W / "invekos/INVEKOS_Schlaege_2018_AOI.geojson", ["id", "snar_bezeichnung"], aoi)
        iv = iv.drop_duplicates("id")
        iv = iv[iv.snar_bezeichnung != "ALMFUTTERFLÄCHE"]  # wie tiris-Almen: reicht bis in Fels
        b = iv.snar_bezeichnung.fillna("")
        k = np.where(b.str.startswith(INVEKOS_WALD), 4,
                     np.where(b.str.contains("|".join(INVEKOS_GRUEN)), 3, 6))  # Rest = Ackerkulturen
        k[b.str.startswith(INVEKOS_NICHTS).values] = 0
        male(lab, qu, list(zip(iv.geometry, k)), None, 4); log.append("INVEKOS 2018")
    if jahr == 2000:
        r = lies(f"/vsizip/{W}/suedtirol_realnutzung/Suedtirol_Realnutzungskarte_AOI.zip/"
                 "RealLandUseMap-PolygonsPolygon.shp", ["CODE"], aoi)
        k = (r.CODE // 100).astype(int).map(REALNUTZUNG).fillna(0)
        male(lab, qu, list(zip(r.geometry, k)), None, 5); log.append("Realnutzungskarte Südtirol")
        qu[(qu == 5) & (lab == 1)] = 7  # Lifte/Seilbahnen als Piste

    # 4) Gletscher des Stichjahrs (bzw. nächstes Inventar) -> Sonstiges
    male(lab, qu, gletscher(daten, jahr, aoi), 5, 6); log.append("Gletscher")

    # 5) Pisten (heutiger Stand) – 2018 und 2025
    if jahr in (2018, 2025):
        p = cache["pisten"]
        fl = p[p.geom_type.str.contains("Polygon")].geometry
        li = p[p.geom_type.str.contains("Line")].geometry
        male(lab, qu, fl, 1, 7, nur=[0, 3, 4, 5])
        male(lab, qu, list(zip(li, [1] * len(li))), None, 7, nur=[0, 3, 5],
             breite=[PISTE_LINIE_BREITE] * len(li))
        sk = lies(Y / "Suedtirol_Skipistenplan_2026_AOI_25832.geojson", [], aoi).geometry
        male(lab, qu, sk, 1, 7, nur=[0, 3, 5]); log.append("Pisten OSM + Skipistenplan")

    # 6) Siedlung und Verkehr
    if jahr in (2018, 2025):
        geb = cache["tiris_geb"]
        if jahr == 2018:
            geb = geb[pd.to_datetime(geb.STAND, unit="ms").dt.year <= 2018]  # STAND = Aufnahmejahr
        male(lab, qu, geb.geometry, 2, 8)
        if jahr == 2025:
            male(lab, qu, cache["osm_geb"].geometry, 2, 8)
        s = cache["osm_str"]
        male(lab, qu, list(zip(s.geometry, [2] * len(s))), None, 8, breite=s.breite.tolist())
        t = cache["tiris_str"]
        male(lab, qu, list(zip(t.geometry, [2] * len(t))), None, 8, breite=t.breite.tolist())
        log.append("Gebäude (tiris" + (" bis 2018" if jahr == 2018 else " + OSM") + ") + Straßen")
    if jahr <= 2018:  # WSF: Bebauung bis zum Stichjahr (WSF endet 2015)
        wsf = cache["wsf"]
        ok = (wsf >= 1985) & (wsf <= min(jahr, 2015))
        lab[ok], qu[ok] = 2, 9; log.append(f"WSF bis {min(jahr, 2015)}")

    lab[~cache["aoi_maske"]] = 0
    qu[lab == 0] = 0
    return lab, qu, log


# ---------------------------------------------------------------- Ausgabe
def zu_landsat(lab):
    b = lab.reshape(NY // 3, 3, NX // 3, 3).transpose(0, 2, 1, 3).reshape(NY // 3, NX // 3, 9)
    zaehl = np.stack([(b == k).sum(-1) for k in range(1, 7)], -1)
    k = zaehl.argmax(-1).astype("uint8") + 1
    k[zaehl.max(-1) < 5] = 0
    return k


def schreibe(pfad, lab, qu, gitter):
    prof = dict(driver="GTiff", dtype="uint8", count=2, crs=CRS, nodata=None,
                compress="deflate", tiled=True, **gitter)
    with rasterio.open(pfad, "w", **prof) as dst:
        dst.write(lab, 1); dst.write(qu, 2)
        dst.set_band_description(1, "Klasse 0-6"); dst.set_band_description(2, "Quelle")
        dst.update_tags(KLASSEN="0 ignorieren,1 Piste/Planierung,2 Siedlung/Verkehr,"
                        "3 Gruenland,4 Wald/Gebuesch,5 Sonstiges,6 Acker/Sonderkulturen",
                        QUELLEN=json.dumps(QUELLEN, ensure_ascii=False))
        dst.write_colormap(1, {0: (255, 255, 255, 255), 1: (180, 40, 200, 255),
                               2: (220, 30, 30, 255), 3: (170, 220, 110, 255),
                               4: (30, 110, 40, 255), 5: (160, 160, 160, 255),
                               6: (235, 160, 40, 255)})


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--daten", required=True); a.add_argument("--gebiet", required=True)
    a.add_argument("--aus", required=True); a.add_argument("--jahre", nargs="*", type=int, default=JAHRE)
    a = a.parse_args()
    D, Y, W = Path(a.daten), Path(a.daten, "Yufei"), Path(a.daten, "weitere_Daten")
    aus = Path(a.aus); aus.mkdir(parents=True, exist_ok=True)

    aoi_g = gpd.read_file(a.gebiet).to_crs(CRS)
    aoi = aoi_g.union_all()
    cache = {"aoi_maske": rasterize([aoi], out_shape=(NY, NX), transform=FEIN, fill=0, dtype="uint8") > 0}
    print("lade Daten ...", flush=True)
    wc = raster_auf_gitter(W / "worldcover/ESA_WorldCover_10m_2021_v200_N45E009_Map.tif")
    cache["worldcover"] = wc.astype("uint8")
    cache["wsf"] = raster_auf_gitter(Y / "WSFevolution_v1_10_46.tif")
    cache["osm_flaechen"] = lies(W / "osm/OSM_Flaechen_Landuse_Natural_2026-12-12_WGS84.geojson",
                                 ["landuse", "natural", "amenity"], aoi)
    cache["osm_flaechen"] = cache["osm_flaechen"][cache["osm_flaechen"].geom_type.str.contains("Polygon")]
    cache["pisten"] = lies(W / "osm/OSM_Pisten_Lifte_Skigebiete_2026-11-15_WGS84.geojson",
                           ["piste:type"], aoi)
    cache["pisten"] = cache["pisten"][cache["pisten"]["piste:type"] == "downhill"]
    cache["tiris"] = lies(Y / "Tirol_Landnutzung_2025_AOI.geojson", ["KLASSE"], aoi)
    cache["tiris_geb"] = lies(Y / "Tirol_Gebaeude_2026_AOI.geojson", ["STAND"], aoi)
    cache["osm_geb"] = lies(W / "osm/OSM_Gebaeude_2026-12-12_WGS84.geojson", [], aoi)
    s = lies(W / "osm/OSM_Verkehr_2026-12-12_WGS84.geojson", ["highway", "railway", "tunnel"], aoi)
    s = s[s.tunnel.isna() | (s.tunnel == "building_passage")]
    s["breite"] = s.highway.map(OSM_STRASSE)
    s.loc[s.railway.isin(["rail", "narrow_gauge", "funicular"]), "breite"] = 10
    cache["osm_str"] = s[s.breite.notna()]
    t = lies(Y / "Tirol_Verkehrswege_2025_AOI.geojson", ["OBJEKTBEZEICHNUNG"], aoi)
    o = t.OBJEKTBEZEICHNUNG.fillna("")
    t["breite"] = np.nan
    for name, b in TIRIS_STRASSE:
        t.loc[o.str.startswith(name) & t.breite.isna(), "breite"] = b
    t = t[t.breite.notna() & ~o.str.contains("Tunnel")]
    cache["tiris_str"] = t

    zeilen = []
    for jahr in a.jahre:
        print(f"Stichjahr {jahr} ...", flush=True)
        lab, qu, log = label_jahr(jahr, a.daten, aoi, cache)
        ls, ls_q = zu_landsat(lab), qu[1::3, 1::3]
        schreibe(aus / f"Label_{jahr}_landsat30m.tif", ls, ls_q, LANDSAT)
        m = cache["aoi_maske"]
        ausgaben = [("Landsat 30 m", ls, m[1::3, 1::3])]
        if jahr in (2018, 2025):
            s2, s2_q = lab[1:1 + 7944, 1:1 + 6784], qu[1:1 + 7944, 1:1 + 6784]
            schreibe(aus / f"Label_{jahr}_s2_10m.tif", s2, s2_q, S2)
            ausgaben.append(("Sentinel-2 10 m", s2, m[1:1 + 7944, 1:1 + 6784]))
        for name, arr, im_gebiet in ausgaben:  # Anteile bezogen auf das Untersuchungsgebiet
            arr, n = arr[im_gebiet], im_gebiet.sum()
            zeilen.append({"Stichjahr": jahr, "Gitter": name, "Ebenen": " | ".join(log), "Fläche Gebiet (km²)": round(n * (900 if "Landsat" in name else 100) / 1e6, 1),
                           **{f"Anteil {k} (%)": round(100 * (arr == k).sum() / n, 2) for k in range(7)}})
    df = pd.DataFrame(zeilen)
    df.to_csv(aus / "Label_Klassenanteile.csv", index=False)
    print(df.drop(columns="Ebenen").to_string())


if __name__ == "__main__":
    main()
