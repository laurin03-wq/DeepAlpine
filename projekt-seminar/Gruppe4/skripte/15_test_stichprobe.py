"""15_test_stichprobe.py – Stichprobe für den unabhängigen Test an Orthofotos (Gruppe 4, AP 4.3.2)

Antrag AP 4.3.2: „Kontrolle von etwa 300 zufälligen Punkten je Stichjahr auf Orthofotos, für
1990 und 2000 vor allem in Südtirol“. Die Punkte sind vom Training, von der Modellauswahl und
von den Labels unabhängig: Die Referenz kommt allein aus der Ansprache am Orthofoto.

Zwei Schritte:

  ziehen   (läuft überall, braucht nur Label-Raster, Gebiet und Blöcke)
    * Grundgesamtheit: alle Landsat-Zellen (30 m) im Untersuchungsgebiet.
    * Schichten = Region (Nordtirol / Südtirol) x Klasse des Labels 2025 (0–6). Südtirol sind die
      Gemeinden, deren Label 2000 überwiegend aus der Realnutzungskarte Südtirol stammt
      (Quelle 5 in Band 2). Optional (--veraenderung, Ausgabe von Skript 13): zusätzliche
      Schichten „Ausbau“ und „Nutzungsaufgabe“ laut Karte; sie gehen vor der Label-Klasse,
      weil Veränderung selten ist und sonst kaum Punkte bekommt.
    * Aufteilung je Region (--n-nord, --n-sued, Standard je 150): jede Schicht mindestens --min
      Punkte (Standard 15), der Rest nach Flächenanteil. Punkte mindestens --abstand m auseinander.
    * Feste Punkte für alle Stichjahre (Panel): Dieselben Stellen werden für 1990 … 2025
      angesprochen. So lassen sich auch die Übergänge (AP 4.4) prüfen.
    * Die Nummern sind zufällig gemischt, damit man beim Ansprechen die Schicht nicht errät.
    Ausgabe in --aus:
      Test_Punkte.geojson     Punkte (Zellmitte, EPSG:25832): nr, region, schicht, zeile, spalte,
                              block, split (training/validierung des Blocks)
      Test_Schichten.csv      je Schicht: Zellen in der Grundgesamtheit, Fläche km², Punkte
      Test_Referenz_vorlage.csv   je Punkt und Stichjahr eine Zeile zum Ausfüllen (ohne Schicht)

  chips    (braucht Zugang zu den Orthofoto-WMS: Uni-Rechner)
    * Je Punkt und Stichjahr wird der passende Orthofoto-Jahrgang gesucht (Tirol: tiris-Dienst
      „orthofoto“ mit Flugjahr je Ort, Südtirol: Geoportal-WMS, siehe Skript 11). Der erste
      Jahrgang der Vorzugsliste mit Bilddaten in der Zelle und Flugjahr höchstens --max-abstand
      (Standard 4) Jahre vom Stichjahr wird genommen.
      1990 gibt es nur in Südtirol ein Orthofoto (1989/90); Nordtirol 1990 bleibt leer.
    * Ausschnitt 300 x 300 m (Standard), die 30-m-Zelle rot umrandet. Alle Stichjahre eines
      Punktes nebeneinander in punkte/<nr>.png. Bereits vorhandene Bilder werden übersprungen
      (Neustart nach Abbruch möglich).
    * Füllt quelle, layer, flugjahr, abstand_jahre und datenanteil in der Vorlage aus.

Aufruf:
  python 15_test_stichprobe.py ziehen --labels <labels> --gebiet projekt-seminar/Daten/Untersuchungsgebiet/G4_Gemeinden_25832.shp \
      --aus <test> [--veraenderung <05_karten>/veraenderung_<modell>/Veraenderung_landsat.tif]
  python 15_test_stichprobe.py chips --aus <test> [--nur 1 2 3]
  (<labels> enthält Label_2000_landsat30m.tif, Label_2025_landsat30m.tif, Bloecke_5km_Vorschlag.geojson)

  kontrolle  (nach dem Ansprechen; Test_Referenz.csv = ausgefüllte Vorlage)
    Schreibt Test_Kontrolle.csv: alle Ansprachen mit sicher = 0 und zufällig --anteil (10 %) der
    sicheren, ohne die angesprochene Klasse (blind). Die Gruppe füllt klasse_kontrolle aus;
    Skript 16 übernimmt sie und berechnet die Übereinstimmung.
  python 15_test_stichprobe.py kontrolle --aus <test>

Danach: Skript 16.
"""
import argparse, importlib.util, json
from pathlib import Path

import numpy as np
import pandas as pd

HIER = Path(__file__).resolve().parent
STICHJAHRE = [1990, 2000, 2010, 2018, 2025]
KLASSEN = {0: "ohne Label", 1: "Piste/Planierung", 2: "Siedlung/Verkehr", 3: "Grünland",
           4: "Wald/Gebüsch", 5: "Sonstiges", 6: "Acker/Sonderkulturen"}
BZ = "p_bz-Orthoimagery:Aerial-"
# Vorzugsreihenfolge der Orthofoto-Jahrgänge je Stichjahr (nächstes Flugjahr zuerst)
JAHRGAENGE = {
    1990: {"Südtirol": [BZ + "1989-1990-RGB"], "Tirol": []},
    2000: {"Südtirol": [BZ + "1999-RGB", BZ + "2003-BW"], "Tirol": ["Image_1999_2004"]},
    2010: {"Südtirol": [BZ + "2011-AgEA-RGB", BZ + "2008-AgEA-RGB", BZ + "2006-RGB"],
           "Tirol": ["Image_2009_2012", "Image_2004_2009", "Image_2013_2015"]},
    2018: {"Südtirol": [BZ + "2017-RGB", BZ + "2020-RGB", BZ + "2015-RGB"],
           "Tirol": ["Image_2016_2018", "Image_2019_2021", "Image_2013_2015"]},
    2025: {"Südtirol": [BZ + "2023-RGB", BZ + "2020-RGB"],
           "Tirol": ["Image_Aktuell_RGB", "Image_2022", "Image_2019_2021"]},
}
VORLAGE_SPALTEN = ["nr", "jahr", "quelle", "layer", "flugjahr", "abstand_jahre", "datenanteil",
                   "klasse", "sicher", "misch", "bemerkung", "interpret", "klasse_kontrolle", "kontrolle_von"]


# ---------------------------------------------------------------- ziehen
def regionen(gebiet, label2000, transform, shape):
    """Raster: 0 außerhalb, 1 Nordtirol, 2 Südtirol (Gemeinde mit > 50 % Quelle 5 im Label 2000)."""
    import geopandas as gpd
    from rasterio.features import rasterize
    g = gpd.read_file(gebiet).to_crs("EPSG:25832")
    ids = rasterize([(geom, i + 1) for i, geom in enumerate(g.geometry)], out_shape=shape,
                    transform=transform, fill=0, dtype="int32")
    reg = np.zeros(shape, "uint8")
    for i in range(len(g)):
        m = ids == i + 1
        if m.any():
            reg[m] = 2 if (label2000[m] == 5).mean() > 0.5 else 1
    return reg


def aufteilen(groessen, n, mindest):
    """Punkte je Schicht: mindestens `mindest` (höchstens so viele wie Zellen), Rest nach Fläche."""
    g = pd.Series(groessen, dtype=float)
    basis = np.minimum(g, mindest)
    rest = max(n - basis.sum(), 0)
    anteil = rest * g / g.sum()
    n_h = basis + np.floor(anteil)
    # größte Reste bekommen die übrigen Punkte
    fehlt = int(n - n_h.sum())
    for k in (anteil - np.floor(anteil)).sort_values(ascending=False).index[:max(fehlt, 0)]:
        n_h[k] += 1
    return np.minimum(n_h, g).astype(int)


def ziehen(a):
    import geopandas as gpd
    import rasterio
    from shapely.geometry import Point

    L = Path(a.labels)
    with rasterio.open(L / "Label_2025_landsat30m.tif") as s:
        lab25, tr, crs, shape = s.read(1), s.transform, s.crs, s.shape
    with rasterio.open(L / "Label_2000_landsat30m.tif") as s:
        assert s.transform == tr and s.shape == shape
        quelle00 = s.read(2)
    reg = regionen(a.gebiet, quelle00, tr, shape)
    schicht = np.where(reg > 0, lab25.astype("int16"), -1)          # -1 = außerhalb
    namen = {k: KLASSEN[k] for k in range(7)}
    if a.veraenderung:
        with rasterio.open(a.veraenderung) as s:
            assert s.transform == tr and s.shape == shape, "Veränderungskarte nicht im Landsat-Gitter"
            v = s.read()
        schicht[(reg > 0) & (v[2] > 0)] = 8                         # Nutzungsaufgabe (Band 3)
        schicht[(reg > 0) & (v[0] > 0)] = 7                         # Ausbau (Band 1) geht vor
        namen.update({7: "Ausbau laut Karte", 8: "Nutzungsaufgabe laut Karte"})

    rng = np.random.default_rng(a.seed)
    punkte, tabelle = [], []
    for r, rname, n_reg in ((1, "Nordtirol", a.n_nord), (2, "Südtirol", a.n_sued)):
        groessen = {k: int(((reg == r) & (schicht == k)).sum()) for k in namen}
        groessen = {k: v for k, v in groessen.items() if v > 0}
        n_h = aufteilen(groessen, n_reg, a.min)
        for k, n in n_h.items():
            zeilen, spalten = np.nonzero((reg == r) & (schicht == k))
            reihenfolge = rng.permutation(len(zeilen))
            genommen = 0
            for i in reihenfolge:
                if genommen == n:
                    break
                x = tr.c + (spalten[i] + 0.5) * tr.a; y = tr.f + (zeilen[i] + 0.5) * tr.e
                if punkte and min((x - p["x"]) ** 2 + (y - p["y"]) ** 2 for p in punkte) < a.abstand ** 2:
                    continue
                punkte.append(dict(x=x, y=y, region=rname, schicht=f"{rname} | {namen[k]}",
                                   schicht_code=int(k), zeile=int(zeilen[i]), spalte=int(spalten[i])))
                genommen += 1
            if genommen < n:
                print(f"Warnung: {rname} {namen[k]}: nur {genommen} von {n} Punkten (Abstand)")
            tabelle.append({"schicht": f"{rname} | {namen[k]}", "region": rname, "schicht_code": int(k),
                            "zellen": groessen[k], "flaeche_km2": round(groessen[k] * abs(tr.a * tr.e) / 1e6, 3),
                            "punkte": genommen})

    df = pd.DataFrame(punkte).sample(frac=1, random_state=a.seed).reset_index(drop=True)
    df.insert(0, "nr", np.arange(1, len(df) + 1))
    gdf = gpd.GeoDataFrame(df, geometry=[Point(x, y) for x, y in zip(df.x, df.y)], crs=crs)
    bl = gpd.read_file(a.bloecke or L / "Bloecke_5km_Vorschlag.geojson").to_crs(crs)
    j = gpd.sjoin(gdf, bl[["zeile", "spalte", "split", "geometry"]].rename(
        columns={"zeile": "b_zeile", "spalte": "b_spalte"}), how="left", predicate="within")
    j = j[~j.index.duplicated()]
    gdf["block"] = [f"{int(z):02d}_{int(s):02d}" if pd.notna(z) else "" for z, s in zip(j.b_zeile, j.b_spalte)]
    gdf["split"] = j.split.fillna("außerhalb der Blöcke").values

    aus = Path(a.aus); aus.mkdir(parents=True, exist_ok=True)
    gdf.drop(columns=["x", "y"]).to_file(aus / "Test_Punkte.geojson", driver="GeoJSON")
    pd.DataFrame(tabelle).to_csv(aus / "Test_Schichten.csv", index=False)
    vorlage = pd.DataFrame([{"nr": nr, "jahr": jahr} for nr in gdf.nr for jahr in STICHJAHRE],
                           columns=VORLAGE_SPALTEN)
    vorlage.to_csv(aus / "Test_Referenz_vorlage.csv", index=False)
    (aus / "Test_Einstellungen.json").write_text(json.dumps(vars(a), indent=1, ensure_ascii=False))
    print(pd.DataFrame(tabelle).to_string(index=False))
    print(f"{len(gdf)} Punkte, davon in Validierungsblöcken: {(gdf.split == 'validierung').sum()}")


# ---------------------------------------------------------------- chips
def lade_11():
    spec = importlib.util.spec_from_file_location("orthofoto11", HIER / "11_orthofoto_chips.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def zellanteil(bild, zelle_px):
    """Anteil der Pixel mit Bilddaten in der Zelle (nicht reinweiß, nicht reinschwarz)."""
    x0, y0, x1, y1 = zelle_px
    a = np.asarray(bild)[y0:y1, x0:x1].astype(int)
    leer = (a.min(2) >= 250) | (a.max(2) <= 5)
    return 1 - leer.mean() if a.size else 0.0


def chips(a):
    import geopandas as gpd
    import requests
    from PIL import Image, ImageDraw, ImageFont
    o = lade_11()
    aus = Path(a.aus); (aus / "punkte").mkdir(exist_ok=True)
    pkt = gpd.read_file(aus / "Test_Punkte.geojson").to_crs("EPSG:25832")
    pkt_wgs = pkt.to_crs(4326)
    vorlage = pd.read_csv(aus / "Test_Referenz_vorlage.csv", dtype=str, keep_default_na=False)
    try:
        schrift = ImageFont.load_default(size=18)
    except TypeError:
        schrift = ImageFont.load_default()
    halb, px = a.ausschnitt / 2, a.ausschnitt / a.pixel
    z0 = int(round((halb - 15) / px)); z1 = int(round((halb + 15) / px))   # 30-m-Zelle im Bild

    for (_, p), pw in zip(pkt.iterrows(), pkt_wgs.geometry):
        if a.nur and p.nr not in a.nur:
            continue
        ziel = aus / "punkte" / f"{p.nr:03d}.png"
        if ziel.exists() and not a.neu:
            continue
        x, y = p.geometry.x, p.geometry.y
        bbox = (x - halb, y - halb, x + halb, y + halb)
        eigen = "Südtirol" if p.region == "Südtirol" else "Tirol"
        andere = "Tirol" if eigen == "Südtirol" else "Südtirol"
        tafeln = []
        for jahr in STICHJAHRE:
            treffer = None
            # Grenznähe: Mosaike reichen über die Grenze, deshalb auch der andere Dienst. Nicht 1990:
            # Dort zählt nur Südtirol, sonst kämen einzelne grenznahe Nordtiroler Punkte hinzu und
            # die Schätzung für Nordtirol wäre verzerrt.
            for quelle in ((eigen,) if jahr == 1990 else (eigen, andere)):
                for layer in JAHRGAENGE[jahr][quelle]:
                    if quelle == "Tirol":
                        try:
                            fj = o.flugjahre_tirol(o.TIROL[layer], [(pw.x, pw.y)])
                        except requests.RequestException as e:
                            print(f"  {p.nr} {jahr} {layer}: Flugjahr nicht abfragbar ({e})", flush=True)
                            continue
                        if not fj:
                            continue
                        flugjahr = "-".join(str(j) for j in sorted({min(fj), max(fj)}))
                    else:
                        v, b = o.SUEDTIROL[layer]
                        flugjahr = str(v) if v == b else f"{v}-{b}"
                    jahre_l = [int(j) for j in flugjahr.split("-")]
                    if min(abs(j - jahr) for j in jahre_l) > a.max_abstand:
                        continue                     # Flugjahr zu weit vom Stichjahr
                    try:
                        bild = o.wms_bild(quelle, layer, bbox, a.pixel, a.pixel)
                    except (requests.RequestException, RuntimeError) as e:
                        print(f"  {p.nr} {jahr} {layer}: kein Bild ({e})", flush=True)
                        continue
                    anteil = zellanteil(bild, (z0, z0, z1, z1))
                    if anteil >= a.min_daten:
                        treffer = dict(quelle=quelle, layer=layer, flugjahr=flugjahr, bild=bild, anteil=anteil)
                        break
                if treffer:
                    break
            sel = (vorlage.nr == str(p.nr)) & (vorlage.jahr == str(jahr))
            if treffer:
                jahre = [int(j) for j in treffer["flugjahr"].split("-")]
                abstand = min(jahre, key=lambda j: abs(j - jahr)) - jahr
                vorlage.loc[sel, ["quelle", "layer", "flugjahr", "abstand_jahre", "datenanteil"]] = \
                    [treffer["quelle"], treffer["layer"], treffer["flugjahr"], str(abstand), f"{treffer['anteil']:.2f}"]
                alt = sel & (vorlage.bemerkung == "kein Orthofoto")       # früherer Lauf ohne Bild
                vorlage.loc[alt, ["klasse", "bemerkung"]] = ["", ""]
                b = treffer["bild"]; d = ImageDraw.Draw(b)
                d.rectangle([z0, z0, z1, z1], outline=(255, 0, 0), width=2)
                titel = f"{jahr}: Flug {treffer['flugjahr']} ({treffer['quelle']})"
            else:
                vorlage.loc[sel, ["quelle", "layer", "flugjahr", "abstand_jahre", "datenanteil"]] = ["", "", "", "", "0"]
                vorlage.loc[sel, "klasse"] = "9"
                vorlage.loc[sel, "bemerkung"] = "kein Orthofoto"
                b = Image.new("RGB", (a.pixel, a.pixel), (200, 200, 200))
                titel = f"{jahr}: kein Orthofoto"
            tafeln.append((titel, b))
        breite = len(tafeln) * (a.pixel + 8)
        streifen = Image.new("RGB", (breite, a.pixel + 34), (255, 255, 255))
        d = ImageDraw.Draw(streifen)
        for i, (t, b) in enumerate(tafeln):
            streifen.paste(b, (i * (a.pixel + 8), 34))
            t = t.replace("ü", "ue")              # Standardschrift hat keine Umlaute
            d.text((i * (a.pixel + 8) + 4, 6), f"Nr. {p.nr}  {t}", fill=(0, 0, 0), font=schrift)
        streifen.save(ziel, optimize=True)
        vorlage.to_csv(aus / "Test_Referenz_vorlage.csv", index=False)
        print(f"{p.nr:3d} {p.region:9s} " + " | ".join(t.split(": ", 1)[1] for t, _ in tafeln), flush=True)
    vorlage.to_csv(aus / "Test_Referenz_vorlage.csv", index=False)


# ---------------------------------------------------------------- kontrolle
def kontrolle(a):
    """Liste für die Kontrolle durch die Gruppe: alle unsicheren Ansprachen plus ein zufälliger
    Anteil der sicheren. Die Liste enthält die Klasse der Ansprache nicht (blinde Kontrolle)."""
    aus = Path(a.aus)
    r = pd.read_csv(aus / "Test_Referenz.csv", dtype=str, keep_default_na=False)
    beurteilbar = r.klasse.str.strip().isin([str(k) for k in range(1, 7)])
    unsicher = beurteilbar & (r.sicher.str.strip() == "0")
    sicher = beurteilbar & ~unsicher
    zufall = r[sicher].sample(frac=a.anteil, random_state=a.seed).index
    wahl = r.loc[unsicher | r.index.isin(zufall), ["nr", "jahr"]].copy()
    wahl["grund"] = np.where(unsicher[wahl.index], "unsicher", "Zufall")
    wahl["bild"] = [f"punkte/{int(n):03d}.png" for n in wahl.nr]
    for s in ("klasse_kontrolle", "sicher_kontrolle", "kontrolle_von", "bemerkung_kontrolle"):
        wahl[s] = ""
    wahl.sort_values(["nr", "jahr"]).to_csv(aus / "Test_Kontrolle.csv", index=False)
    print(f"{len(wahl)} Ansprachen zur Kontrolle: {int(unsicher.sum())} unsicher, {len(zufall)} zufällig")


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = a.add_subparsers(dest="schritt", required=True)
    z = sub.add_parser("ziehen")
    z.add_argument("--labels", required=True); z.add_argument("--gebiet", required=True)
    z.add_argument("--aus", required=True); z.add_argument("--bloecke", default=None)
    z.add_argument("--veraenderung", default=None, help="Veraenderung_landsat.tif aus Skript 13 (optional)")
    z.add_argument("--n-nord", type=int, default=150); z.add_argument("--n-sued", type=int, default=150)
    z.add_argument("--min", type=int, default=15, help="Mindestzahl Punkte je Schicht")
    z.add_argument("--abstand", type=float, default=250.0, help="Mindestabstand der Punkte in m")
    z.add_argument("--seed", type=int, default=2026)
    c = sub.add_parser("chips")
    c.add_argument("--aus", required=True)
    c.add_argument("--ausschnitt", type=float, default=300.0, help="Seitenlänge des Ausschnitts in m")
    c.add_argument("--pixel", type=int, default=400, help="Bildgröße je Stichjahr in Pixel")
    c.add_argument("--min-daten", type=float, default=0.8, help="Mindestanteil der Zelle mit Bilddaten")
    c.add_argument("--max-abstand", type=int, default=4, help="größter Abstand Flugjahr – Stichjahr in Jahren")
    c.add_argument("--nur", type=int, nargs="*", default=None)
    c.add_argument("--neu", action="store_true", help="vorhandene Bilder neu laden")
    k = sub.add_parser("kontrolle")
    k.add_argument("--aus", required=True)
    k.add_argument("--anteil", type=float, default=0.1, help="Anteil der sicheren Ansprachen (Zufall)")
    k.add_argument("--seed", type=int, default=7)
    a = a.parse_args()
    {"ziehen": ziehen, "chips": chips, "kontrolle": kontrolle}[a.schritt](a)


if __name__ == "__main__":
    main()
