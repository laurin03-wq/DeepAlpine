"""13_veraenderung.py – Landnutzungswandel seit 1990: Übergangsmatrizen, Ausbau, Nutzungsaufgabe (Gruppe 4, AP 4.4)

Grundlage:
  * Landnutzungskarten je Stichjahr aus Skript 08, gerechnet mit --ohne-klassen 1. Das U-Net
    erkennt Pisten nicht zuverlässig, deshalb sagt es dort die beste übrige Klasse voraus.
  * Pisten je Stichjahr aus Skript 10 (Lift-Baujahre, an Orthofotos geprüft und korrigiert):
    Pisten_Jahr_<gitter>.tif, Band 1 Pistenfläche, Band 2 Pistenlinie (30-m-Band).

Schritte (AP 4.4.1 und 4.4.2 des Antrags):
  0. Optional --siedlung-maske (Skript 14, Entscheidung Laurin 16.12.2026): Siedlung/Verkehr aus
     dem Modell zählt nur, wo GHSL im selben Jahr Bebauung zeigt oder eine Straße liegt. Sonst
     gilt die Klasse des zeitlich nächsten Stichjahrs ohne Siedlung (sonst Grünland).
     Das Modell zeigt ohne Maske etwa doppelt so viel Siedlung wie die Labels.
  1. Pisten einsetzen: Ein Pixel ist im Stichjahr S Piste (Klasse 1), wenn dort eine Piste mit
     0 < Jahr <= S liegt und die Karte Grünland, Wald oder Sonstiges zeigt. Siedlung/Verkehr und
     Acker bleiben, ebenso Pixel ohne Daten.
  2. Regel gegen Klassifikationsfehler (Antrag AP 4.4.2): Einmal bebaute oder planierte Flächen
     bleiben bebaut oder planiert (Piste bleibt Piste, Siedlung/Verkehr bleibt Siedlung/Verkehr).
     Damit einzelne Fehlpixel nicht bis 2025 fortgeschrieben werden, zählt Siedlung/Verkehr in
     einem Stichjahr nur, wenn sie in einem späteren Stichjahr wieder vorkommt (Bestätigung);
     sonst gilt die Klasse des Folgejahrs. Das letzte Stichjahr gilt ohne Bestätigung.
  3. Übergangsmatrizen (km²) für jeden Zeitraum zwischen zwei Stichjahren und für 1990 -> 2025.
  4. Karten:
     * Ausbau: Pixel, das 1990 Grünland, Wald, Sonstiges oder Acker war und später Piste oder
       Siedlung/Verkehr ist. Band 1 = Zeitraum, in dem es dazu wurde (1 = 1990–2000,
       2 = 2000–2010, 3 = 2010–2018, 4 = 2018–2025), Band 2 = Art (1 Piste, 2 Siedlung/Verkehr).
     * Nutzungsaufgabe (Verbuschung, Zuwachsen): 1990 Grünland, 2025 Wald/Gebüsch, und von einem
       Stichjahr an ohne Unterbrechung Wald bis 2025. Band 3 = Zeitraum, ab dessen Ende das
       Pixel durchgehend Wald ist (gleiche Kodierung wie Band 1).
  5. Hinweis auf Klassifikationsfehler (Karten aus 08, vor den Regeln): „Flackern“ = Klasse wechselt und kehrt im nächsten
     Stichjahr zurück (A -> B -> A). Der Anteil je Klasse zeigt, wie viel scheinbare Veränderung
     aus Fehlern einzelner Jahre stammen kann (Risiko AP 4.4).

Ausgabe in --aus:
  Karte_final_<sensor>_<jahr>.tif     Klasse 0–6 nach Schritt 1 und 2
  Veraenderung_<sensor>.tif           Band 1 Ausbau-Zeitraum, Band 2 Ausbau-Art, Band 3 Aufgabe-Zeitraum
  Flaechen_final_<sensor>.csv         km² und % je Stichjahr und Klasse
  Uebergaenge_<sensor>.csv            km² je Zeitraum, von Klasse, nach Klasse (lang)
  Uebergangsmatrix_<sensor>_1990_2025.csv   Matrix 1990 -> 2025 in km²
  Ausbau_Aufgabe_<sensor>.csv         km² und km²/Jahr je Zeitraum
  Flackern_<sensor>.csv               Anteil flackernder Pixel je Klasse
  Regeln_<sensor>.csv                 Pixel, die Schritt 1 und 2 geändert haben, je Stichjahr
  Siedlung_Maske_<sensor>.csv         nur mit --siedlung-maske: Siedlung im Modell und außerhalb der Maske

Aufruf:
  python 13_veraenderung.py --karten <05_karten>/landsat_ohne_pisten --sensor landsat \
      --pisten <pisten>/Pisten_Jahr_landsat30m.tif --aus <05_karten>/veraenderung_landsat
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

KLASSEN = {1: "Piste/Planierung", 2: "Siedlung/Verkehr", 3: "Grünland", 4: "Wald/Gebüsch",
           5: "Sonstiges", 6: "Acker/Sonderkulturen"}
PISTE, SIEDLUNG, GRUEN, WALD = 1, 2, 3, 4
ERSETZBAR = (3, 4, 5)          # Klassen, die eine Piste ersetzen darf
VORHER_NATUR = (3, 4, 5, 6)    # Ausgangsklassen für „Ausbau“


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--karten", required=True, help="Ordner mit Karte_<sensor>_<jahr>.tif aus Skript 08")
    a.add_argument("--sensor", default="landsat")
    a.add_argument("--pisten", required=True, help="Pisten_Jahr_<gitter>.tif aus Skript 10")
    a.add_argument("--aus", required=True)
    a.add_argument("--jahre", type=int, nargs="*", default=[1990, 2000, 2010, 2018, 2025])
    a.add_argument("--siedlung-maske", default=None,
                   help="Siedlung_Maske_<gitter>.tif aus Skript 14 (ein Band je Stichjahr): Siedlung/Verkehr "
                        "aus dem Modell zählt nur, wo die Maske 1 ist")
    a = a.parse_args()
    aus = Path(a.aus); aus.mkdir(parents=True, exist_ok=True)
    J = sorted(a.jahre)

    K, prof, farben = {}, None, None
    for j in J:
        with rasterio.open(Path(a.karten) / f"Karte_{a.sensor}_{j}.tif") as r:
            K[j] = r.read(1)
            if prof is None:
                prof, px_km2 = r.profile, abs(r.transform.a * r.transform.e) / 1e6
                try:
                    farben = r.colormap(1)
                except ValueError:
                    farben = None
    with rasterio.open(a.pisten) as r:
        assert r.transform == prof["transform"] and r.shape == K[J[0]].shape, "Pisten-Raster passt nicht zum Kartengitter"
        b = r.read()
    pj = np.where(b[0] > 0, b[0], 9999)
    pj = np.minimum(pj, np.where(b[1] > 0, b[1], 9999))

    gueltig = np.logical_and.reduce([K[j] > 0 for j in J])   # in allen Jahren Daten
    maske_zeilen = []
    if a.siedlung_maske:   # Schritt 0: Siedlung nur, wo GHSL Bebauung zeigt oder eine Straße liegt
        with rasterio.open(a.siedlung_maske) as r:
            assert r.transform == prof["transform"], "Siedlungsmaske passt nicht zum Kartengitter"
            band = {int(d): i + 1 for i, d in enumerate(r.descriptions)}
            M = {j: r.read(band[j]) > 0 for j in J}
        weg = {j: (K[j] == SIEDLUNG) & ~M[j] for j in J}
        neu = {}
        for j in J:   # Ersatz: Klasse im zeitlich nächsten Stichjahr ohne Siedlung, sonst Grünland
            ersatz = np.full(K[j].shape, GRUEN, "uint8"); offen = weg[j].copy()
            for x in sorted(J, key=lambda x: (abs(x - j), x)):
                if x == j:
                    continue
                ok = offen & (K[x] != SIEDLUNG) & (K[x] > 0)
                ersatz[ok] = K[x][ok]; offen &= ~ok
            neu[j] = np.where(weg[j], ersatz, K[j])
            maske_zeilen.append({"Stichjahr": j, "Siedlung_Modell_km2": round(((K[j] == SIEDLUNG) & gueltig).sum() * px_km2, 2),
                                 "Siedlung_ausserhalb_Maske_km2": round((weg[j] & gueltig).sum() * px_km2, 2)})
        K = neu
        pd.DataFrame(maske_zeilen).to_csv(aus / f"Siedlung_Maske_{a.sensor}.csv", index=False)
        print(pd.DataFrame(maske_zeilen).to_string(index=False)); print()
    # Siedlung/Verkehr gilt in einem Stichjahr nur, wenn sie in einem späteren Stichjahr wieder
    # vorkommt (Bestätigung; das letzte Stichjahr gilt unverändert). Ohne diese Bestätigung würde
    # die Regel „bleibt bebaut“ jeden Fehlpixel einzelner Jahre bis 2025 fortschreiben.
    spaeter = {J[-1]: np.ones_like(gueltig)}
    for i in range(len(J) - 1):
        spaeter[J[i]] = np.logical_or.reduce([K[x] == SIEDLUNG for x in J[i + 1:]])
    F, regeln = {}, []
    vorher_bebaut = np.zeros(gueltig.shape, "uint8")       # 0, PISTE oder SIEDLUNG
    for i, j in enumerate(J):
        k = K[j].copy()
        unbest = (k == SIEDLUNG) & ~spaeter[j]             # nur im letzten Jahr nie
        k[unbest] = K[J[i + 1]][unbest] if i + 1 < len(J) else k[unbest]   # Klasse des Folgejahrs
        p = (pj <= j) & np.isin(k, ERSETZBAR)
        k[p] = PISTE
        b = (vorher_bebaut > 0) & np.isin(k, (3, 4, 5, 6))
        k[b] = vorher_bebaut[b]
        vorher_bebaut = np.where(np.isin(k, (PISTE, SIEDLUNG)), k, vorher_bebaut)
        k[~gueltig] = 0
        F[j] = k
        regeln.append({"Stichjahr": j, "Piste_eingesetzt_km2": round((p & gueltig).sum() * px_km2, 3),
                       "Siedlung_unbestaetigt_km2": round((unbest & gueltig).sum() * px_km2, 3),
                       "bebaut_beibehalten_km2": round((b & gueltig).sum() * px_km2, 3)})
        p_ = dict(prof, count=1, dtype="uint8", nodata=None, compress="deflate", tiled=True)
        with rasterio.open(aus / f"Karte_final_{a.sensor}_{j}.tif", "w", **p_) as d:
            d.write(k, 1); d.set_band_description(1, "Klasse 0-6 (Pisten aus Skript 10, Regel AP 4.4.2)")
            if farben:
                d.write_colormap(1, farben)
    pd.DataFrame(regeln).to_csv(aus / f"Regeln_{a.sensor}.csv", index=False)

    # Flächen
    n_gueltig = gueltig.sum()
    zeilen = []
    for j in J:
        for c, name in KLASSEN.items():
            n = (F[j] == c).sum()
            zeilen.append({"Stichjahr": j, "Klasse": name, "km2": round(n * px_km2, 2),
                           "Anteil_%": round(100 * n / n_gueltig, 2)})
    fl = pd.DataFrame(zeilen)
    fl.to_csv(aus / f"Flaechen_final_{a.sensor}.csv", index=False)

    # Übergänge
    def matrix(j0, j1):
        code = F[j0][gueltig].astype("int32") * 10 + F[j1][gueltig]
        z = np.bincount(code, minlength=77)
        return pd.DataFrame([[z[v * 10 + n] * px_km2 for n in KLASSEN] for v in KLASSEN],
                            index=[KLASSEN[v] for v in KLASSEN], columns=[KLASSEN[n] for n in KLASSEN])
    zeitraeume = list(zip(J[:-1], J[1:])) + [(J[0], J[-1])]
    lang = []
    for j0, j1 in zeitraeume:
        m = matrix(j0, j1)
        for v in m.index:
            for n in m.columns:
                lang.append({"Zeitraum": f"{j0}-{j1}", "von": v, "nach": n, "km2": round(m.at[v, n], 3)})
    pd.DataFrame(lang).to_csv(aus / f"Uebergaenge_{a.sensor}.csv", index=False)
    m = matrix(J[0], J[-1]).round(2)
    m["Summe"] = m.sum(axis=1).round(2)
    m.loc["Summe"] = m.sum(axis=0).round(2)
    m.to_csv(aus / f"Uebergangsmatrix_{a.sensor}_{J[0]}_{J[-1]}.csv", index_label=f"{J[0]} \\ {J[-1]}")

    # Ausbau und Nutzungsaufgabe
    start = F[J[0]]
    ausbau_zr = np.zeros(start.shape, "uint8"); ausbau_art = np.zeros_like(ausbau_zr)
    natur = np.isin(start, VORHER_NATUR) & gueltig
    for i, (j0, j1) in enumerate(zip(J[:-1], J[1:]), 1):
        neu = natur & (ausbau_zr == 0) & np.isin(F[j1], (PISTE, SIEDLUNG))
        ausbau_zr[neu] = i; ausbau_art[neu] = F[j1][neu]
    wald_ab = np.zeros(start.shape, "uint8")       # Zeitraum, ab dessen Ende durchgehend Wald
    dauer = np.ones(start.shape, bool)
    for i in range(len(J) - 1, 0, -1):            # rückwärts: Wald in J[i] und allen späteren
        dauer &= (F[J[i]] == WALD)
        wald_ab[dauer] = i
    aufgabe = np.where((start == GRUEN) & gueltig & (F[J[-1]] == WALD), wald_ab, 0).astype("uint8")
    p_ = dict(prof, count=3, dtype="uint8", nodata=None, compress="deflate", tiled=True)
    with rasterio.open(aus / f"Veraenderung_{a.sensor}.tif", "w", **p_) as d:
        d.write(ausbau_zr, 1); d.write(ausbau_art, 2); d.write(aufgabe, 3)
        for i, t in enumerate(["Ausbau Zeitraum (1=1990-2000 ... 4=2018-2025)", "Ausbau Art (1 Piste, 2 Siedlung/Verkehr)",
                               "Nutzungsaufgabe Gruenland->Wald, Zeitraum"], 1):
            d.set_band_description(i, t)
        d.update_tags(SKRIPT="13_veraenderung.py", ZEITRAEUME=";".join(f"{i}={x}-{y}" for i, (x, y) in enumerate(zip(J[:-1], J[1:]), 1)))
    zeilen = []
    for i, (j0, j1) in enumerate(zip(J[:-1], J[1:]), 1):
        jahre = j1 - j0
        r = {"Zeitraum": f"{j0}-{j1}",
             "Ausbau_Piste_km2": ((ausbau_zr == i) & (ausbau_art == PISTE)).sum() * px_km2,
             "Ausbau_Siedlung_Verkehr_km2": ((ausbau_zr == i) & (ausbau_art == SIEDLUNG)).sum() * px_km2,
             "Aufgabe_Gruenland_zu_Wald_km2": (aufgabe == i).sum() * px_km2}
        for k_ in list(r)[1:]:
            r[k_.replace("_km2", "_km2_je_Jahr")] = r[k_] / jahre
        zeilen.append(r)
    ab = pd.DataFrame(zeilen)
    summe = ab.drop(columns="Zeitraum").sum(); summe["Zeitraum"] = f"{J[0]}-{J[-1]}"
    for k_ in [c for c in ab.columns if c.endswith("_je_Jahr")]:
        summe[k_] = summe[k_.replace("_je_Jahr", "")] / (J[-1] - J[0])
    ab = pd.concat([ab, summe.to_frame().T], ignore_index=True)
    ab.round(3).to_csv(aus / f"Ausbau_Aufgabe_{a.sensor}.csv", index=False)

    # Flackern A -> B -> A, auf den Karten aus Skript 08 (vor den Regeln)
    zeilen = []
    for c, name in KLASSEN.items():
        n_flack, n_c = 0, 0
        for j0, j1, j2 in zip(J[:-2], J[1:-1], J[2:]):
            war = gueltig & (K[j0] == c)
            n_c += war.sum(); n_flack += (war & (K[j1] != c) & (K[j2] == c)).sum()
        zeilen.append({"Klasse": name, "Pixel_Jahre": int(n_c), "flackernd": int(n_flack),
                       "Anteil_%": round(100 * n_flack / max(n_c, 1), 2)})
    pd.DataFrame(zeilen).to_csv(aus / f"Flackern_{a.sensor}.csv", index=False)

    print(fl.pivot(index="Klasse", columns="Stichjahr", values="km2").to_string())
    print(); print(ab.round(2).to_string(index=False))
    print(); print(pd.DataFrame(regeln).to_string(index=False))
    print(); print(pd.read_csv(aus / f"Flackern_{a.sensor}.csv").to_string(index=False))
    print(); print(m.to_string())


if __name__ == "__main__":
    main()
