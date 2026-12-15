"""11_orthofoto_chips.py – Orthofoto-Ausschnitte zur Prüfung der Pisten-Rekonstruktion (Gruppe 4)

Prüft Variante A (Pisten-Jahr aus Lift-Baujahren, Skript 10) an einer Stichprobe:
Für jede Piste werden Ausschnitte aus amtlichen Orthofotos geladen, auf denen man sieht,
ob die Piste vor bzw. nach dem rekonstruierten Jahr schon da war.

Quellen (öffentliche WMS, ohne Anmeldung):
  * Tirol: Land Tirol, tiris, Dienst „orthofoto“ (OGD, CC BY 4.0). Die Layer sind
    Flugperioden (z. B. Image_1999_2004). Das tatsächliche Flugjahr am Ort der Piste wird
    aus dem passenden Flugjahr-Layer (ArcGIS-REST-Abfrage) an mehreren Punkten der Piste gelesen.
  * Südtirol: Geoportal Südtirol (Autonome Provinz Bozen), WMS „mapproxy“, Orthofotos mit
    festen Jahrgängen 1982/85 (SW), 1989/90, 1992/97 (SW), 1999, 2003 (SW), 2006, 2008, 2011,
    2014, 2015, 2017, 2020, 2023.

Auswahl der Jahrgänge je Piste (Feld „gruppe“ der Stichprobe). Hat der gewählte Jahrgang auf
weniger als --min-daten der Pistenfläche Bilddaten (Lücke im Mosaik), wird der nächste in
derselben Richtung genommen und der übersprungene in jahrgaenge.csv vermerkt.
  * „neu nach 1990“: der letzte Jahrgang, der ganz vor „jahr“ liegt, und der erste,
    der ganz ab „jahr“ liegt.
  * „schon 1990“: der jüngste Jahrgang bis 1990 (Tirol 1970–1982, Südtirol 1989/90) und
    zusätzlich der älteste nach 1990. Der älteste überhaupt (Tirol 1940) sagt über 1990
    nichts aus; der zweite Jahrgang hilft, wenn das Bild bis 1990 fehlt oder vor dem Liftbau liegt.

Ausschnitt: Pistenfläche (Linien als 30 m breites Band wie in Skript 04/10) plus 150 m
Rand, etwa 1 m/Pixel (längste Seite höchstens --max-pixel, sonst gröber), im Gitter
ETRS89/UTM 32N (Tirol: EPSG:3044, mathematisch gleich EPSG:25832). Der Pistenumriss ist als
dünne Linie eingezeichnet.

Ausgabe in --aus:
  chips/<nr>_<jahrgang>.png     ein Bild je Piste und Jahrgang (<jahrgang> = Flugjahr(e))
  vergleich/<nr>.png            alle Jahrgänge einer Piste nebeneinander (zum Ansehen)
  jahrgaenge.csv                gewählte Jahrgänge je Piste: Layer, Flugjahre, Datenanteil
  Stichprobe_Ergebnis_vorlage.csv   Vorlage zum Ausfüllen nach dem Ansehen
  Nachprüfung einzelner Pisten: --zusatz NR:LAYER [...] -> chips/, vergleich/<nr>_zusatz_<jahrgang>.png,
                                jahrgaenge_zusatz.csv

Aufruf:
  python 11_orthofoto_chips.py --stichprobe projekt-seminar/Gruppe4/pisten/Stichprobe_Orthofotos_2026-12-15.geojson \
      --aus <ordner> [--nur 1 2 3]
"""
import argparse, io, re, time
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import requests
from PIL import Image, ImageDraw
from shapely.geometry import box

TIROL_WMS = "https://gis.tirol.gv.at/arcgis/services/Service_Public/orthofoto/MapServer/WMSServer"
TIROL_REST = "https://gis.tirol.gv.at/arcgis/rest/services/Service_Public/orthofoto/MapServer"
BZ_WMS = "https://geoservices.buergernetz.bz.it/mapproxy/wms"

# Tirol: WMS-Layer -> ID des Flugjahr-Layers (REST)
TIROL = {"Image_1940": 41, "Image_1949_1954": 37, "Image_1970_1982": 33, "Image_1999_2004": 29,
         "Image_2004_2009": 25, "Image_2009_2012": 21, "Image_2013_2015": 17, "Image_2016_2018": 13,
         "Image_2019_2021": 9, "Image_2022": 45, "Image_Aktuell_RGB": 1}
# Südtirol: WMS-Layer -> (erstes, letztes Flugjahr)
SUEDTIROL = {"p_bz-Orthoimagery:Aerial-1982-1985-BW": (1982, 1985),
             "p_bz-Orthoimagery:Aerial-1989-1990-RGB": (1989, 1990),
             "p_bz-Orthoimagery:Aerial-1992-1997-BW": (1992, 1997),
             "p_bz-Orthoimagery:Aerial-1999-RGB": (1999, 1999),
             "p_bz-Orthoimagery:Aerial-2003-BW": (2003, 2003),
             "p_bz-Orthoimagery:Aerial-2006-RGB": (2006, 2006),
             "p_bz-Orthoimagery:Aerial-2008-AgEA-RGB": (2008, 2008),
             "p_bz-Orthoimagery:Aerial-2011-AgEA-RGB": (2011, 2011),
             "p_bz-Orthoimagery:Aerial-2014-RGB": (2014, 2014),
             "p_bz-Orthoimagery:Aerial-2015-RGB": (2015, 2015),
             "p_bz-Orthoimagery:Aerial-2017-RGB": (2017, 2017),
             "p_bz-Orthoimagery:Aerial-2020-RGB": (2020, 2020),
             "p_bz-Orthoimagery:Aerial-2023-RGB": (2023, 2023)}
CRS_METRISCH = "EPSG:25832"
KACHEL = 2000          # größte Bildseite je WMS-Anfrage (Südtirol erlaubt 2000, Tirol 6000)
S = requests.Session(); S.headers["User-Agent"] = "Projektseminar-Orthofotopruefung/1.0"


def hole(url, params, versuche=5):
    for i in range(versuche):
        try:
            r = S.get(url, params=params, timeout=120)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if i == versuche - 1:
                raise
            time.sleep(10 * (i + 1))


def flugjahre_tirol(layer_id, punkte_wgs):
    """Flugjahre des Tirol-Layers an den Punkten (Liste von (lon, lat)); leer = keine Abdeckung."""
    jahre = set()
    for lon, lat in punkte_wgs:
        d = hole(f"{TIROL_REST}/{layer_id}/query", {
            "geometry": f"{lon},{lat}", "geometryType": "esriGeometryPoint", "inSR": 4326,
            "spatialRel": "esriSpatialRelIntersects", "outFields": "Flugjahr", "returnGeometry": "false",
            "f": "json"}).json()
        for f in d.get("features", []):
            jahre |= {int(j) for j in re.findall(r"(?:19|20)\d\d", str(f["attributes"].get("Flugjahr")))}
    return jahre


def kandidaten(geom_wgs):
    """Alle Jahrgänge, die an der Piste liegen könnten: Liste von dict(layer, von, bis, quelle).
    Beide Dienste kommen in Frage, unabhängig vom Feld „land“ der Stichprobe: Pisten an der
    Grenze (z. B. Schnals/Hintereisferner) liegen teils auf der anderen Seite, und die Mosaike
    reichen über die Grenze hinaus. Ob ein Jahrgang die Piste wirklich abdeckt, prüft main()
    an einer Vorschau. Tirol: nur Layer mit Flugjahr an mindestens einem Prüfpunkt."""
    linie = geom_wgs.exterior if geom_wgs.geom_type == "Polygon" else geom_wgs
    punkte = [linie.interpolate(f, normalized=True).coords[0] for f in (0, 0.25, 0.5, 0.75, 1)]
    k = []
    for layer, lid in TIROL.items():
        try:
            j = flugjahre_tirol(lid, punkte)
        except requests.RequestException as e:
            print(f"   Warnung: Flugjahr {layer} nicht abfragbar ({e}); Layer übersprungen", flush=True)
            continue
        if j:
            k.append(dict(layer=layer, von=min(j), bis=max(j), quelle="Tirol"))
    return k + [dict(layer=l, von=v, bis=b, quelle="Südtirol") for l, (v, b) in SUEDTIROL.items()]


def reihen(gruppe, jahr, kand):
    """Je Rolle die Jahrgänge in Vorzugsreihenfolge ('vor', 'ab' bzw. 'bis 1990', 'nach 1990').
    Der erste mit Bilddaten am Ort wird genommen (siehe main)."""
    if gruppe == "neu nach 1990":
        return {"vor": sorted([k for k in kand if k["bis"] < jahr], key=lambda k: -k["bis"]),
                "ab": sorted([k for k in kand if k["von"] >= jahr], key=lambda k: k["von"])}
    return {"bis 1990": sorted([k for k in kand if k["bis"] <= 1990], key=lambda k: -k["bis"]),
            "nach 1990": sorted([k for k in kand if k["von"] > 1990], key=lambda k: k["von"])}


def wms_bild(quelle, layer, bbox, breite, hoehe):
    """Bild (RGB) für bbox (xmin, ymin, xmax, ymax in EPSG:25832), in Kacheln bis KACHEL px."""
    url, crs = (TIROL_WMS, "EPSG:3044") if quelle == "Tirol" else (BZ_WMS, CRS_METRISCH)
    x0, y0, x1, y1 = bbox
    px = (x1 - x0) / breite
    bild = Image.new("RGB", (breite, hoehe), (255, 255, 255))
    for oy in range(0, hoehe, KACHEL):
        for ox in range(0, breite, KACHEL):
            w, h = min(KACHEL, breite - ox), min(KACHEL, hoehe - oy)
            kb = (x0 + ox * px, y1 - (oy + h) * px, x0 + (ox + w) * px, y1 - oy * px)
            if crs == "EPSG:3044":       # WMS 1.3.0: Achsenreihenfolge laut EPSG ist Nord, Ost
                kb = (kb[1], kb[0], kb[3], kb[2])
            r = hole(url, {"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": layer,
                           "STYLES": "", "CRS": crs, "BBOX": ",".join(f"{v:.2f}" for v in kb),
                           "WIDTH": w, "HEIGHT": h, "FORMAT": "image/jpeg", "TRANSPARENT": "FALSE",
                           "BGCOLOR": "0xFFFFFF"})
            if not r.headers.get("Content-Type", "").startswith("image"):
                raise RuntimeError(f"{layer}: keine Bildantwort ({r.text[:200]})")
            bild.paste(Image.open(io.BytesIO(r.content)).convert("RGB"), (ox, oy))
    return bild


def datenanteil(bild, flaeche, bbox, px):
    """Anteil der Pistenpixel mit Bilddaten (nicht reinweiß und nicht reinschwarz)."""
    maske = Image.new("L", bild.size, 0); d = ImageDraw.Draw(maske)
    x0, _, _, y1 = bbox
    for p in (flaeche.geoms if flaeche.geom_type == "MultiPolygon" else [flaeche]):
        d.polygon([((x - x0) / px, (y1 - y) / px) for x, y in p.exterior.coords], fill=1)
    m = np.asarray(maske, bool)
    a = np.asarray(bild).astype(int)
    leer = (a.min(2) >= 250) | (a.max(2) <= 5)
    return 1 - leer[m].mean() if m.any() else 0.0


def umriss(bild, flaeche, bbox, px, farbe=(255, 40, 40)):
    d = ImageDraw.Draw(bild)
    x0, _, _, y1 = bbox
    teile = flaeche.geoms if flaeche.geom_type == "MultiPolygon" else [flaeche]
    for p in teile:
        for ring in [p.exterior, *p.interiors]:
            d.line([((x - x0) / px, (y1 - y) / px) for x, y in ring.coords], fill=farbe, width=2)
    return bild


def ausschnitt(geom_m, rand, aufloesung, max_pixel):
    """Pistenfläche, bbox, m/Pixel, Breite, Höhe für eine Piste (EPSG:25832)."""
    flaeche = geom_m if geom_m.geom_type in ("Polygon", "MultiPolygon") else geom_m.buffer(15, cap_style="flat")
    x0, y0, x1, y1 = flaeche.buffer(rand).bounds
    px = max(aufloesung, max(x1 - x0, y1 - y0) / max_pixel)
    breite, hoehe = int(np.ceil((x1 - x0) / px)), int(np.ceil((y1 - y0) / px))
    return flaeche, (x0, y1 - hoehe * px, x0 + breite * px, y1), px, breite, hoehe


def zusatz(a, st):
    """Nachprüfung: einzelne Jahrgänge für einzelne Pisten (Option --zusatz NR:LAYER)."""
    aus = Path(a.aus); zeilen = []
    for z in a.zusatz:
        nr, layer = z.split(":", 1); nr = int(nr)
        p = st[st.nr == nr].iloc[0]
        flaeche, bbox, px, breite, hoehe = ausschnitt(st[st.nr == nr].to_crs(CRS_METRISCH).geometry.iloc[0],
                                                      a.rand, a.aufloesung, a.max_pixel)
        if layer in TIROL:
            linie = p.geometry.exterior if p.geometry.geom_type == "Polygon" else p.geometry
            j = flugjahre_tirol(TIROL[layer], [linie.interpolate(f, normalized=True).coords[0] for f in (0, 0.5, 1)])
            von, bis, quelle = (min(j), max(j), "Tirol") if j else (0, 0, "Tirol")
        else:
            (von, bis), quelle = SUEDTIROL[layer], "Südtirol"
        jg = str(von) if von == bis else f"{von}-{bis}"
        bild = wms_bild(quelle, layer, bbox, breite, hoehe)
        anteil = datenanteil(bild, flaeche, bbox, px)
        umriss(bild, flaeche, bbox, px).save(aus / "chips" / f"{nr:02d}_{jg}.png", optimize=True)
        f = min(1.0, 1400 / max(breite, hoehe))
        bild.resize((max(1, int(breite * f)), max(1, int(hoehe * f))), Image.LANCZOS) \
            .save(aus / "vergleich" / f"{nr:02d}_zusatz_{jg}.png", optimize=True)
        zeilen.append({"nr": nr, "rolle": "zusatz", "jahrgang": jg, "quelle": quelle, "layer": layer,
                       "datenanteil_piste": round(anteil, 3), "m_pro_pixel": round(px, 2)})
        print(f"{nr:2d} zusatz {jg:10s} {layer:40s} Daten {anteil:.0%}", flush=True)
    pfad = aus / "jahrgaenge_zusatz.csv"
    alt = pd.read_csv(pfad) if pfad.exists() else pd.DataFrame()
    pd.concat([alt, pd.DataFrame(zeilen)]).drop_duplicates(["nr", "layer"], keep="last").to_csv(pfad, index=False)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--stichprobe", required=True); a.add_argument("--aus", required=True)
    a.add_argument("--rand", type=float, default=150.0); a.add_argument("--aufloesung", type=float, default=1.0)
    a.add_argument("--max-pixel", type=int, default=4000, help="längste Bildseite; größere Ausschnitte werden gröber")
    a.add_argument("--min-daten", type=float, default=0.8, help="Mindestanteil der Pistenfläche mit Bilddaten")
    a.add_argument("--zusatz", nargs="*", default=[], metavar="NR:LAYER",
                   help="zusätzlicher Jahrgang für eine Piste (Nachprüfung), z. B. 7:Image_2016_2018; "
                        "die Ausgabe geht zusätzlich in jahrgaenge_zusatz.csv")
    a.add_argument("--nur", type=int, nargs="*", default=None, help="nur diese nr (Test)")
    a = a.parse_args()
    aus = Path(a.aus); (aus / "chips").mkdir(parents=True, exist_ok=True); (aus / "vergleich").mkdir(exist_ok=True)

    st = gpd.read_file(a.stichprobe).to_crs(4326)
    if a.zusatz:
        return zusatz(a, st)
    if a.nur:
        st = st[st.nr.isin(a.nur)]
    st_m = st.to_crs(CRS_METRISCH)
    zeilen = []
    for (_, p), geom_m in zip(st.iterrows(), st_m.geometry):
        flaeche, bbox, px, breite, hoehe = ausschnitt(geom_m, a.rand, a.aufloesung, a.max_pixel)
        x0, y0, x1, y1 = bbox
        wahl, uebersprungen = [], []
        for rolle, reihe in reihen(p.gruppe, int(p.jahr), kandidaten(p.geometry)).items():
            for k in reihe:   # erster Jahrgang mit Bilddaten an der Piste (kleine Vorschau genügt)
                vb = max(1, int(300 * breite / max(breite, hoehe))); vh = max(1, int(300 * hoehe / max(breite, hoehe)))
                if datenanteil(wms_bild(k["quelle"], k["layer"], bbox, vb, vh), flaeche, bbox, (x1 - x0) / vb) >= a.min_daten:
                    wahl.append(dict(k, rolle=rolle)); break
                uebersprungen.append(f"{rolle}: {k['layer']}")
            else:
                print(f"{p.nr:2d}: kein Jahrgang mit Daten für '{rolle}'", flush=True)
        bilder = []
        for k in wahl:
            jg = str(k["von"]) if k["von"] == k["bis"] else f"{k['von']}-{k['bis']}"
            bild = wms_bild(k["quelle"], k["layer"], bbox, breite, hoehe)
            anteil = datenanteil(bild, flaeche, bbox, px)
            umriss(bild, flaeche, bbox, px).save(aus / "chips" / f"{p.nr:02d}_{jg}.png", optimize=True)
            bilder.append((f"{k['rolle']}: {jg}", bild))
            zeilen.append({"nr": p.nr, "gruppe": p.gruppe, "land": p.land, "skigebiet": p.skigebiet,
                           "name": p["name"], "jahr": int(p.jahr), "lift_sicher": int(p.lift_sicher),
                           "rolle": k["rolle"], "jahrgang": jg, "quelle": k["quelle"], "layer": k["layer"],
                           "datenanteil_piste": round(anteil, 3), "m_pro_pixel": round(px, 2),
                           "breite_px": breite, "hoehe_px": hoehe,
                           "ohne_daten_uebersprungen": "; ".join(u for u in uebersprungen if u.startswith(k["rolle"]))})
            print(f"{p.nr:2d} {(p.skigebiet if isinstance(p.skigebiet, str) else '-')[:22]:22s} {p.jahr} {k['rolle']:10s} {jg:10s} {k['layer']:40s} "
                  f"Daten {anteil:.0%}  {breite}x{hoehe} px à {px:.2f} m", flush=True)
        if bilder:   # Vergleichsbild: alle Jahrgänge nebeneinander, längste Seite je Bild 1400 px
            f = min(1.0, 1400 / max(breite, hoehe))
            kl = [(t, b.resize((max(1, int(breite * f)), max(1, int(hoehe * f))), Image.LANCZOS)) for t, b in bilder]
            w, h = kl[0][1].size
            v = Image.new("RGB", (len(kl) * (w + 10), h + 30), (255, 255, 255))
            d = ImageDraw.Draw(v)
            for i, (t, b) in enumerate(kl):
                v.paste(b, (i * (w + 10), 30)); d.text((i * (w + 10) + 5, 8), f"Nr. {p.nr} {t}", fill=(0, 0, 0))
            v.save(aus / "vergleich" / f"{p.nr:02d}.png", optimize=True)
    df = pd.DataFrame(zeilen)
    df.to_csv(aus / "jahrgaenge.csv", index=False)
    vorlage = df[["nr", "jahrgang", "rolle", "gruppe", "land", "jahr", "lift_sicher"]].copy()
    vorlage["piste_sichtbar"] = ""; vorlage["bemerkung"] = ""
    vorlage.to_csv(aus / "Stichprobe_Ergebnis_vorlage.csv", index=False)


if __name__ == "__main__":
    main()
