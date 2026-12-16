"""16_test_auswertung.py – Auswertung des unabhängigen Tests an Orthofoto-Punkten (Gruppe 4, AP 4.3.2)

Vergleicht Karten (Skript 08, Skript 13 oder zum Vergleich die Labels aus Skript 04) mit der
Referenz, die an den Orthofoto-Punkten aus Skript 15 angesprochen wurde.

Schätzung (Stehman 2014: geschichtete Stichprobe, Schichten ≠ Kartenklassen):
  * Jeder Punkt der Schicht h hat das Gewicht N_h / n_h (N_h = Zellen der Schicht, n_h = Punkte
    der Schicht mit gültiger Referenz im jeweiligen Jahr). Die Fehlermatrix wird mit diesen
    Gewichten in Flächenanteile umgerechnet. Daraus: Gesamtgenauigkeit (OA), Nutzer- und
    Herstellergenauigkeit (UA = Precision, PA = Recall), F1 und IoU je Klasse, Macro-F1 über
    die Klassen 1–6, die in Karte oder Referenz vorkommen.
  * Flächen je Klasse laut Referenz (fehlerbereinigt) und laut Karte, in km².
  * 95-%-Konfidenzintervalle durch Bootstrap innerhalb der Schichten (--bootstrap, Standard 1000).
  * Gebiete: gesamt, Nordtirol, Südtirol und „Validierungsblöcke“ (nur Punkte in den 32
    Validierungsblöcken, d. h. Flächen, die das Modell im Training nie gesehen hat). Ein Gebiet
    wird nur ausgewertet, wenn mindestens 95 % seiner Fläche in Schichten mit gültigen Punkten
    liegt. 1990 gibt es nur Südtirol (kein Orthofoto in Nordtirol).
  * Referenz „alle“ und „nur sicher“ (Punkte mit sicher = 0 weggelassen, als Empfindlichkeits-
    prüfung). Klasse 9 bzw. leer = nicht beurteilbar, zählt nicht.
  * Kartenwert je Punkt: häufigste Klasse > 0 in der 30-m-Zelle (Sentinel-2: 3 x 3 Pixel);
    0, wenn die Karte dort keine Klasse hat (zählt als Fehler).
  * Veränderung zwischen zwei Stichjahren (--paare): je Punkt Kategorie stabil / Ausbau
    (Grünland, Wald, Sonstiges oder Acker -> Piste oder Siedlung) / Zuwachsen (Grünland -> Wald)
    / andere Änderung, in Karte und Referenz; UA/PA/F1 je Kategorie, Fläche mit KI.

Eingaben:
  --test   Ordner aus Skript 15 (Test_Punkte.geojson, Test_Schichten.csv)
  --referenz  ausgefüllte Tabelle (Standard: <test>/Test_Referenz.csv). Endgültige Klasse ist
              klasse_kontrolle, wenn ausgefüllt, sonst klasse. Alle Dateien <test>/Test_Kontrolle*.csv
              (Skript 15 kontrolle, auch je Person aufgeteilt, auch aus Excel mit Semikolon)
              werden gelesen und ihre klasse_kontrolle übernommen.
  --karte NAME=MUSTER   beliebig oft; im Muster steht {jahr} für das Stichjahr, z. B.
              lauf3=/mnt/data1/G4_Landnutzung/05_karten/veraenderung_landsat_lauf3_hist/Karte_final_landsat_{jahr}.tif

Ausgabe in --aus:
  kennzahlen_test.csv     lang: karte, jahr, gebiet, referenz, n, abdeckung, kennzahl, klasse, wert, ki_unten, ki_oben
  flaechen_test.csv       km² je Klasse: Karte und Referenz (mit KI)
  konfusion/<karte>_<jahr>_<gebiet>.csv   Punktzahlen (Zeilen Karte, Spalten Referenz) und darunter Flächenanteile in %
  veraenderung_test.csv   Kennzahlen und Flächen der Veränderungskategorien je Paar
  referenz_qualitaet.csv  je Stichjahr: beurteilbar, unsicher, Mischzellen, Flugjahr-Abstand, Übereinstimmung der Kontrolle
  kontrolle_konfusion.csv Ansprache vs. Kontrolle (Punktzahlen)
  Zusammenfassung_Test.md Tabellen OA / Macro-F1 / F1 je Klasse (gesamt bzw. Südtirol, Referenz alle)

Aufruf:
  python 16_test_auswertung.py --test <test> --aus <test>/auswertung \
      --karte lauf3=<...>/Karte_final_landsat_{jahr}.tif --karte lauf1=<...>/Karte_final_landsat_{jahr}.tif \
      --karte s2=<...>/Karte_s2_{jahr}.tif --karte label=<labels>/Label_{jahr}_landsat30m.tif
"""
import argparse, warnings
from pathlib import Path

import numpy as np
import pandas as pd

KLASSEN = {1: "Piste/Planierung", 2: "Siedlung/Verkehr", 3: "Grünland", 4: "Wald/Gebüsch",
           5: "Sonstiges", 6: "Acker/Sonderkulturen"}
K = 7                                            # Klassen 0..6 (0 = Karte ohne Klasse)
VKAT = ["stabil", "Ausbau", "Zuwachsen", "andere Änderung"]
ZELLE_KM2 = 0.0009                               # 30 m x 30 m
MIN_ABDECKUNG = 0.95
warnings.filterwarnings("ignore", "All-NaN slice", RuntimeWarning)


# ---------------------------------------------------------------- Einlesen
def kartenwerte(muster, jahr, x, y):
    """Häufigste Klasse > 0 in der 30-m-Zelle um jeden Punkt; None, wenn die Datei fehlt."""
    import rasterio
    from rasterio.windows import from_bounds
    pfad = Path(muster.format(jahr=jahr))
    if not pfad.exists():
        return None
    werte = np.zeros(len(x), "int64")
    with rasterio.open(pfad) as s:
        for i, (xi, yi) in enumerate(zip(x, y)):
            w = from_bounds(xi - 15, yi - 15, xi + 15, yi + 15, s.transform).round_offsets().round_lengths()
            v = s.read(1, window=w, boundless=True, fill_value=0).ravel()
            v = v[(v > 0) & (v < K)]
            werte[i] = np.bincount(v).argmax() if v.size else 0
    return werte


def referenz_lesen(pfad, kontrolle=None):
    r = pd.read_csv(pfad, dtype=str, keep_default_na=False)
    if kontrolle:     # Kontrolle der Gruppe (Skript 15 kontrolle), auch auf mehrere Dateien verteilt
        # sep=None: auch mit Excel (Semikolon) gespeicherte Dateien lesen
        k = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False, sep=None, engine="python",
                                   encoding="utf-8-sig") for f in kontrolle])
        k["nr"], k["jahr"] = k.nr.str.strip(), k.jahr.str.strip()
        k = k[k.klasse_kontrolle.str.strip() != ""].drop_duplicates(["nr", "jahr"], keep="last")
        k = k.set_index(["nr", "jahr"])
        idx = pd.MultiIndex.from_arrays([r.nr, r.jahr])
        treffer = idx.isin(k.index)
        for s in ("klasse_kontrolle", "kontrolle_von"):
            if s not in r:
                r[s] = ""
            r.loc[treffer, s] = k.loc[idx[treffer], s].values
        print(f"Kontrolle übernommen: {int(treffer.sum())} Ansprachen")
    for s in ("klasse", "klasse_kontrolle", "sicher", "misch", "abstand_jahre"):
        if s not in r:
            r[s] = ""
    num = lambda s: pd.to_numeric(r[s].str.strip(), errors="coerce")
    r["nr"], r["jahr"] = num("nr").astype(int), num("jahr").astype(int)
    r["k_ansprache"], r["k_kontrolle"] = num("klasse"), num("klasse_kontrolle")
    r["ref"] = r.k_kontrolle.where(r.k_kontrolle.notna(), r.k_ansprache)
    r["gueltig"] = r.ref.isin(KLASSEN.keys())
    r["sicher_"] = num("sicher").fillna(1).astype(int)       # leer = sicher
    r["misch_"] = num("misch").fillna(0).astype(int)
    r["abstand_"] = num("abstand_jahre")
    return r


# ---------------------------------------------------------------- Schätzung
def gewichte(schicht, gueltig, N):
    """Gewicht N_h / n_h je gültigem Punkt, 0 sonst."""
    w = np.zeros(len(schicht))
    for h in np.unique(schicht[gueltig]):
        m = gueltig & (schicht == h)
        w[m] = N[h] / m.sum()
    return w


def anteile(karte, ref, w, k=K):
    P = np.zeros((k, k))
    np.add.at(P, (karte, ref), w)
    return P / w.sum() if w.sum() > 0 else P


def kennzahlen(P, klassen):
    """OA, Macro-F1 und je Klasse UA/PA/F1/IoU aus der Anteilsmatrix P (Zeilen Karte, Spalten Referenz)."""
    d = np.diag(P); zs, ss = P.sum(1), P.sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ua, pa = d / zs, d / ss
        f1 = 2 * d / (zs + ss)
        iou = d / (zs + ss - d)
    out = {("OA", ""): d.sum(), ("Macro-F1", ""): np.nanmean(np.where(np.isnan(f1[klassen]), 0, f1[klassen]))}
    for k in klassen:
        out.update({("UA", k): ua[k], ("PA", k): pa[k], ("F1", k): f1[k], ("IoU", k): iou[k],
                    ("Fläche Karte %", k): zs[k] * 100, ("Fläche Referenz %", k): ss[k] * 100})
    out[("Karte ohne Klasse %", "")] = zs[0] * 100
    return out


def bootstrap(karte, ref, schicht, w_all, maske, n_boot, rng, fn):
    """Bootstrap innerhalb der Schichten (alle gültigen Punkte der Schicht, auch außerhalb des
    Gebiets, damit bei Teilgebieten auch deren Größe schwankt); fn(P) -> dict.
    Gibt dict (Kennzahl -> (unten, oben)) zurück."""
    gruppen = [np.nonzero((schicht == h) & (w_all > 0))[0] for h in np.unique(schicht[w_all > 0])]
    w = w_all * maske
    sammel = {}
    for _ in range(n_boot):
        idx = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in gruppen])
        if w[idx].sum() == 0:
            continue
        for key, v in fn(anteile(karte[idx], ref[idx], w[idx], fn.k)).items():
            sammel.setdefault(key, []).append(v)
    return {key: (np.nanpercentile(v, 2.5), np.nanpercentile(v, 97.5)) for key, v in sammel.items()}


def gebiete(pkt, N_region, gueltig_schichten, schichten):
    """Gebiete als (name, Maske der Punkte, Abdeckung)."""
    out = []
    for name, regs, maske in (("gesamt", ["Nordtirol", "Südtirol"], np.ones(len(pkt), bool)),
                              ("Nordtirol", ["Nordtirol"], (pkt.region == "Nordtirol").values),
                              ("Südtirol", ["Südtirol"], (pkt.region == "Südtirol").values),
                              ("Validierungsblöcke", ["Nordtirol", "Südtirol"], (pkt.split == "validierung").values)):
        s = schichten[schichten.region.isin(regs)]
        abdeckung = s[s.schicht.isin(gueltig_schichten)].zellen.sum() / s.zellen.sum()
        out.append((name, maske, abdeckung))
    return out


def vkat(a, b):
    k = np.full(len(a), 3)
    k[a == b] = 0
    k[np.isin(a, [3, 4, 5, 6]) & np.isin(b, [1, 2])] = 1
    k[(a == 3) & (b == 4)] = 2
    return k


# ---------------------------------------------------------------- Hauptteil
def main():
    a = argparse.ArgumentParser()
    a.add_argument("--test", required=True); a.add_argument("--aus", required=True)
    a.add_argument("--referenz", default=None)
    a.add_argument("--karte", action="append", required=True, metavar="NAME=MUSTER")
    a.add_argument("--jahre", type=int, nargs="*", default=[1990, 2000, 2010, 2018, 2025])
    a.add_argument("--paare", nargs="*", default=["1990:2025", "2000:2025", "1990:2000", "2000:2010",
                                                    "2010:2018", "2018:2025"])
    a.add_argument("--bootstrap", type=int, default=1000); a.add_argument("--seed", type=int, default=1)
    a = a.parse_args()
    import geopandas as gpd
    T, aus = Path(a.test), Path(a.aus)
    (aus / "konfusion").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(a.seed)

    pkt = gpd.read_file(T / "Test_Punkte.geojson").to_crs("EPSG:25832").sort_values("nr").reset_index(drop=True)
    schichten = pd.read_csv(T / "Test_Schichten.csv")
    N = dict(zip(schichten.schicht, schichten.zellen))
    ref = referenz_lesen(a.referenz or T / "Test_Referenz.csv", sorted(T.glob("Test_Kontrolle*.csv")))
    x, y = pkt.geometry.x.values, pkt.geometry.y.values
    schicht = pkt.schicht.values
    karten = dict(k.split("=", 1) for k in a.karte)

    # Referenz je Jahr als Arrays in Punktreihenfolge
    R = {}
    for j in a.jahre:
        r = ref[ref.jahr == j].set_index("nr").reindex(pkt.nr)
        gueltig = r.gueltig.fillna(False).values.astype(bool)
        R[j] = dict(ref=np.where(gueltig, r.ref.fillna(0), 0).astype(int), gueltig=gueltig,
                    sicher=(r.sicher_.fillna(1) == 1).values)

    # Qualität der Referenz
    q = []
    for j in a.jahre:
        r = ref[ref.jahr == j]
        beide = r.k_ansprache.isin(KLASSEN.keys()) & r.k_kontrolle.isin(KLASSEN.keys())
        q.append({"jahr": j, "punkte": len(r), "beurteilbar": int(r.gueltig.sum()),
                  "nicht beurteilbar": int((~r.gueltig).sum()),
                  "unsicher %": round(100 * (r.sicher_[r.gueltig] == 0).mean(), 1) if r.gueltig.any() else np.nan,
                  "Mischzelle %": round(100 * (r.misch_[r.gueltig] == 1).mean(), 1) if r.gueltig.any() else np.nan,
                  "Flugjahr-Abstand Median": r.abstand_.abs().median(),
                  "Flugjahr-Abstand max": r.abstand_.abs().max(),
                  "kontrolliert": int(beide.sum()),
                  "Kontrolle gleich %": round(100 * (r.k_ansprache[beide] == r.k_kontrolle[beide]).mean(), 1)
                  if beide.any() else np.nan})
    pd.DataFrame(q).to_csv(aus / "referenz_qualitaet.csv", index=False)
    beide = ref.k_ansprache.isin(KLASSEN.keys()) & ref.k_kontrolle.isin(KLASSEN.keys())
    pd.crosstab(ref.k_ansprache[beide].astype(int).rename("Ansprache"),
                ref.k_kontrolle[beide].astype(int).rename("Kontrolle")).to_csv(aus / "kontrolle_konfusion.csv")

    zeilen, flaechen, vzeilen = [], [], []
    werte = {}
    for name, muster in karten.items():
        for j in a.jahre:
            kw = kartenwerte(muster, j, x, y)
            if kw is None:
                print(f"{name} {j}: keine Karte ({muster.format(jahr=j)})"); continue
            werte[(name, j)] = kw
            for variante in ("alle", "nur sicher"):
                g = R[j]["gueltig"] & (R[j]["sicher"] if variante == "nur sicher" else True)
                w_all = gewichte(schicht, g, N)
                for gname, maske, abd in gebiete(pkt, None, set(schicht[g]), schichten):
                    if abd < MIN_ABDECKUNG or not (g & maske).any():
                        continue
                    w = w_all * maske
                    klassen = sorted(k for k in KLASSEN if ((kw == k) | (R[j]["ref"] == k))[w > 0].any())
                    fn = lambda P, kl=klassen: kennzahlen(P, kl); fn.k = K
                    P = anteile(kw, R[j]["ref"], w)
                    pkt_w = fn(P)
                    ki = bootstrap(kw, R[j]["ref"], schicht, w_all, maske, a.bootstrap, rng, fn) if a.bootstrap else {}
                    n = int((w > 0).sum())
                    flaeche_km2 = w.sum() * ZELLE_KM2
                    for (kz, kl), v in pkt_w.items():
                        lo, hi = ki.get((kz, kl), (np.nan, np.nan))
                        zeilen.append({"karte": name, "jahr": j, "gebiet": gname, "referenz": variante, "n": n,
                                       "abdeckung": round(abd, 3), "kennzahl": kz,
                                       "klasse": KLASSEN.get(kl, ""), "wert": v, "ki_unten": lo, "ki_oben": hi})
                        if kz.startswith("Fläche") and variante == "alle":
                            flaechen.append({"karte": name, "jahr": j, "gebiet": gname, "klasse": KLASSEN[kl],
                                             "quelle": "Karte" if "Karte" in kz else "Referenz",
                                             "km2": v / 100 * flaeche_km2, "ki_unten_km2": lo / 100 * flaeche_km2,
                                             "ki_oben_km2": hi / 100 * flaeche_km2})
                    if variante == "alle":
                        m = w > 0
                        anz = pd.crosstab(pd.Series(kw[m], name="Karte"), pd.Series(R[j]["ref"][m], name="Referenz"))
                        pct = pd.DataFrame(P * 100, index=range(K), columns=range(K)).round(2)
                        pct = pct.loc[(pct.sum(axis=1) > 0), (pct.sum(axis=0) > 0)]
                        with open(aus / "konfusion" / f"{name}_{j}_{gname}.csv", "w") as f:
                            f.write("Punktzahlen (Zeilen Karte, Spalten Referenz; 0 = Karte ohne Klasse)\n")
                            anz.to_csv(f)
                            f.write("\nFlächenanteile in % (gewichtet)\n")
                            pct.to_csv(f)
            print(f"{name} {j}: ausgewertet", flush=True)

        # Veränderung
        for paar in a.paare:
            j1, j2 = (int(v) for v in paar.split(":"))
            if (name, j1) not in werte or (name, j2) not in werte:
                continue
            g = R[j1]["gueltig"] & R[j2]["gueltig"]
            w_all = gewichte(schicht, g, N)
            kk, rk = vkat(werte[(name, j1)], werte[(name, j2)]), vkat(R[j1]["ref"], R[j2]["ref"])
            for gname, maske, abd in gebiete(pkt, None, set(schicht[g]), schichten):
                if abd < MIN_ABDECKUNG or not (g & maske).any():
                    continue
                w = w_all * maske
                def fn(P):
                    d, zs, ss = np.diag(P), P.sum(1), P.sum(0)
                    with np.errstate(invalid="ignore", divide="ignore"):
                        o = {("OA", ""): d.sum()}
                        for i, kat in enumerate(VKAT):
                            o.update({("UA", kat): d[i] / zs[i], ("PA", kat): d[i] / ss[i],
                                      ("F1", kat): 2 * d[i] / (zs[i] + ss[i]),
                                      ("Fläche Karte km²", kat): zs[i] * w.sum() * ZELLE_KM2,
                                      ("Fläche Referenz km²", kat): ss[i] * w.sum() * ZELLE_KM2,
                                      ("Punkte Referenz", kat): float(((rk == i) & (w > 0)).sum())})
                    return o
                fn.k = len(VKAT)
                P = anteile(kk, rk, w, len(VKAT))
                ki = bootstrap(kk, rk, schicht, w_all, maske, a.bootstrap, rng, fn) if a.bootstrap else {}
                for (kz, kat), v in fn(P).items():
                    lo, hi = ki.get((kz, kat), (np.nan, np.nan))
                    if kz == "Punkte Referenz":
                        lo = hi = np.nan
                    vzeilen.append({"karte": name, "von": j1, "bis": j2, "gebiet": gname, "n": int((w > 0).sum()),
                                    "kennzahl": kz, "kategorie": kat, "wert": v, "ki_unten": lo, "ki_oben": hi})

    kz = pd.DataFrame(zeilen)
    kz.to_csv(aus / "kennzahlen_test.csv", index=False, float_format="%.4f")
    pd.DataFrame(flaechen).to_csv(aus / "flaechen_test.csv", index=False, float_format="%.3f")
    pd.DataFrame(vzeilen).to_csv(aus / "veraenderung_test.csv", index=False, float_format="%.4f")
    zusammenfassung(kz, pd.DataFrame(q), aus)


def zusammenfassung(kz, q, aus):
    f = lambda r: f"{r.wert:.2f} ({r.ki_unten:.2f}–{r.ki_oben:.2f})" if pd.notna(r.ki_unten) else f"{r.wert:.2f}"
    teile = ["# Unabhängiger Test an Orthofoto-Punkten – Zusammenfassung\n",
             "Werte mit 95-%-Konfidenzintervall (Bootstrap). Referenz: alle beurteilbaren Punkte. "
             "1990 nur Südtirol.\n", "## Referenz\n", q.to_markdown(index=False), ""]
    if kz.empty:
        return (aus / "Zusammenfassung_Test.md").write_text("\n".join(teile + ["Keine Karte ausgewertet."]))
    a = kz[(kz.referenz == "alle")]
    for gebiet in ("gesamt", "Südtirol", "Validierungsblöcke"):
        t = a[a.gebiet == gebiet]
        if t.empty:
            continue
        teile += [f"## Gebiet: {gebiet}\n"]
        zeilen = []
        for (karte, jahr), g in t.groupby(["karte", "jahr"]):
            z = {"Karte": karte, "Jahr": jahr, "n": int(g.n.iloc[0])}
            for _, r in g[g.kennzahl.isin(["OA", "Macro-F1"])].iterrows():
                z[r.kennzahl] = f(r)
            for _, r in g[g.kennzahl == "F1"].iterrows():
                z[f"F1 {r.klasse}"] = f"{r.wert:.2f}"
            zeilen.append(z)
        teile += [pd.DataFrame(zeilen).to_markdown(index=False), ""]
    (aus / "Zusammenfassung_Test.md").write_text("\n".join(teile))


if __name__ == "__main__":
    main()
