"""05_landsat_angleichen.py – Landsat 5/7 (TM/ETM+) an Landsat 8/9 (OLI) angleichen

Das Landsat-Modell lernt auf OLI-Bildern (2018, 2025) und wird auf die TM/ETM+-
Bilder 1990, 2000 und 2010 angewendet. Dieses Skript rechnet die alten Bilder
je Stichjahr, Jahreszeit und Band linear auf OLI um:

    OLI ≈ a · TM + b

Warum nicht die festen Koeffizienten nach Roy et al. (2016)? Unsere Bilder sind
Collection-2-Oberflächenreflexion; dafür rät Google von Roy ab, und auf unseren
stabilen Flächen verschlechtert Roy Rot und SWIR (Wald-SWIR danach +13 bis +25 %).
Die Roy-Werte werden zum Vergleich trotzdem mit ausgewertet.

Vorgehen (relative Normierung mit stabilen Flächen):
  1. Stabile Pixel: in den Label-Rastern (Skript 04) im alten Jahr, 2018 und 2025
     dieselbe Klasse (2 bis 6), nicht aus einem Gletscherinventar, in allen drei
     Bildern gültig; im Winter zusätzlich schneefrei (NDSI < 0,2) in allen drei.
  2. Referenz = Mittel aus OLI 2018 und OLI 2025 (gleiche Jahreszeit).
  3. a und b je Band aus den Perzentilen 2..98 von TM gegen Referenz
     (Quantil-Abgleich, robust gegen Rauschen und Fehlpixel).
  3b. Schnee: L5-TM ist über Schnee im Sichtbaren/NIR gesättigt, die Zuordnung aus
     schneefreien Pixeln passt dort nicht. Für Schneepixel (NDSI > 0,4) gibt es eine
     eigene Quantil-Zuordnung aus allen Schneepixeln (TM gegen OLI, nicht paarweise,
     da die Schneedecke je Jahr anders liegt). Zwischen NDSI 0,2 und 0,4 wird gemischt.
  4. Kontrolle: Median je Klasse und Band nach der Angleichung gegen die
     Referenz, im Vergleich zur natürlichen Schwankung OLI 2018 gegen 2025.

Aufruf:  python 05_landsat_angleichen.py --landsat "Land-San Daten/landsat" \
             --labels "Land-San Daten/labels" --aus "Land-San Daten/landsat_angeglichen"
Ausgabe: Landsat_{1990,2000,2010}_{sommer,winter}_angeglichen.tif (int16, ×10000,
0 = keine Daten), Angleichung_Koeffizienten.csv, Angleichung_Pruefung.csv
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

BAENDER = ["blue", "green", "red", "nir", "swir1", "swir2"]
ROY_A = np.array([0.8474, 0.8483, 0.9047, 0.8462, 0.8937, 0.9071])          # Roy et al. 2016, Tab. 2 (OLS)
ROY_B = np.array([0.0003, 0.0088, 0.0061, 0.0412, 0.0254, 0.0172]) * 10000
KLASSEN = {2: "Siedlung", 3: "Grünland", 4: "Wald", 5: "Sonstiges", 6: "Acker/Sonderk."}
ALTE_JAHRE, NEUE_JAHRE = [1990, 2000, 2010], [2018, 2025]
P = np.linspace(0.5, 99.5, 199)


def ndsi(x):
    return (x[1] - x[4]) / np.maximum(x[1] + x[4], 1)


def zuordnung(x, qa, qr):
    """Quantil-Zuordnung; außerhalb der Perzentile linear mit der Randsteigung."""
    # gleiche TM-Werte (z. B. gesättigte Pixel) -> Mittel der zugehörigen OLI-Perzentile
    qa, inv = np.unique(np.round(qa, 3), return_inverse=True)
    qr = np.bincount(inv, qr) / np.bincount(inv)
    if len(qa) < 7:
        return np.interp(x, qa, qr), qa
    y = np.interp(x, qa, qr)
    lo, hi = x < qa[0], x > qa[-1]
    y[lo] = qr[0] + (x[lo] - qa[0]) * (qr[5] - qr[0]) / max(qa[5] - qa[0], 1e-3)
    y[hi] = qr[-1] + (x[hi] - qa[-1]) * (qr[-1] - qr[-6]) / max(qa[-1] - qa[-6], 1e-3)
    return y, qa


def lies(pfad):
    with rasterio.open(pfad) as s:
        return s.read().astype("float32"), s.profile


def stabil(alt, refs, lab_alt, lab_neu, winter):
    m = (lab_alt[0] >= 2) & (lab_alt[1] != 6)
    for l in lab_neu:
        m &= (l[0] == lab_alt[0]) & (l[1] != 6)
    for x in [alt] + refs:
        m &= (x > 0).all(0) & (x < 10000).all(0)
        if winter:
            m &= (x[1] - x[4]) / np.maximum(x[1] + x[4], 1) < 0.2
    return m


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--landsat", required=True); a.add_argument("--labels", required=True)
    a.add_argument("--aus", required=True)
    a = a.parse_args()
    L, LB, aus = Path(a.landsat), Path(a.labels), Path(a.aus)
    aus.mkdir(parents=True, exist_ok=True)
    lab = {j: rasterio.open(LB / f"Label_{j}_landsat30m.tif").read() for j in ALTE_JAHRE + NEUE_JAHRE}
    koeff, pruef = [], []

    for saison in ("sommer", "winter"):
        refs = [lies(L / f"Landsat_{j}_{saison}.tif")[0] for j in NEUE_JAHRE]
        for jahr in ALTE_JAHRE:
            alt, prof = lies(L / f"Landsat_{jahr}_{saison}.tif")
            m = stabil(alt, refs, lab[jahr], [lab[j] for j in NEUE_JAHRE], saison == "winter")
            ref = (refs[0] + refs[1]) / 2
            neu = np.zeros_like(alt)
            gueltig = (alt != 0).any(0)
            w_schnee = np.clip((ndsi(alt) - 0.2) / 0.2, 0, 1)
            schnee_alt = gueltig & (ndsi(alt) > 0.4)
            schnee_ref = [(r != 0).any(0) & (ndsi(r) > 0.4) for r in refs]
            for b in range(6):
                qa, qr = np.percentile(alt[b][m], P), np.percentile(ref[b][m], P)
                y, qa = zuordnung(alt[b], qa, qr)
                # Schnee: eigene Zuordnung aus allen Schneepixeln, Übergang NDSI 0,2..0,4
                sa = np.percentile(alt[b][schnee_alt], P)
                sr = np.percentile(np.concatenate([r[b][s_] for r, s_ in zip(refs, schnee_ref)]), P)
                ys, _ = zuordnung(alt[b], sa, sr)
                y = (1 - w_schnee) * y + w_schnee * ys
                neu[b] = np.where(gueltig, np.clip(y, 1, 32767), 0)
                for pz, va, vr in zip(P[::10], qa[::10], qr[::10]):
                    koeff.append({"Stichjahr": jahr, "Jahreszeit": saison, "Band": BAENDER[b],
                                  "Perzentil": round(pz, 1), "TM": round(va), "OLI": round(vr),
                                  "stabile Pixel": int(m.sum())})
            prof.update(dtype="int16", nodata=0, compress="deflate", tiled=True)
            with rasterio.open(aus / f"Landsat_{jahr}_{saison}_angeglichen.tif", "w", **prof) as d:
                d.write(np.round(neu).astype("int16"))
                d.descriptions = tuple(BAENDER)
                d.update_tags(ANGLEICHUNG=f"linear je Band auf OLI-Mittel 2018/2025, stabile Flächen, "
                                          f"Skript 05_landsat_angleichen.py")
            # Kontrolle je Klasse
            for k, name in KLASSEN.items():
                mk = m & (lab[jahr][0] == k)
                if mk.sum() < 500:
                    continue
                for b in range(6):
                    r = np.median(ref[b][mk])
                    zeile = {"Stichjahr": jahr, "Jahreszeit": saison, "Klasse": name, "Band": BAENDER[b],
                             "Pixel": int(mk.sum())}
                    for titel, w in (("roh", alt[b][mk]), ("Roy", ROY_A[b] * alt[b][mk] + ROY_B[b]),
                                     ("angeglichen", neu[b][mk])):
                        zeile[f"Abw. {titel} (%)"] = round(100 * (np.median(w) - r) / r, 1)
                    zeile["2018 vs 2025 (%)"] = round(100 * (np.median(refs[0][b][mk]) - np.median(refs[1][b][mk])) / r, 1)
                    pruef.append(zeile)
            for b in range(6):  # Kontrolle Schnee
                r = np.median(np.concatenate([x[b][s_] for x, s_ in zip(refs, schnee_ref)]))
                pruef.append({"Stichjahr": jahr, "Jahreszeit": saison, "Klasse": "Schnee (NDSI>0,4)",
                              "Band": BAENDER[b], "Pixel": int(schnee_alt.sum()),
                              "Abw. roh (%)": round(100 * (np.median(alt[b][schnee_alt]) - r) / r, 1),
                              "Abw. Roy (%)": round(100 * (np.median(ROY_A[b] * alt[b][schnee_alt] + ROY_B[b]) - r) / r, 1),
                              "Abw. angeglichen (%)": round(100 * (np.median(neu[b][schnee_alt]) - r) / r, 1),
                              "2018 vs 2025 (%)": round(100 * (np.median(refs[0][b][schnee_ref[0]]) - np.median(refs[1][b][schnee_ref[1]])) / r, 1)})
            print(f"{jahr} {saison}: {m.sum()} stabile Pixel, {schnee_alt.sum()} Schneepixel", flush=True)

    pd.DataFrame(koeff).to_csv(aus / "Angleichung_Koeffizienten.csv", index=False)
    df = pd.DataFrame(pruef)
    df.to_csv(aus / "Angleichung_Pruefung.csv", index=False)
    s = df.groupby(["Jahreszeit"])[[c for c in df.columns if c.startswith("Abw") or c.startswith("2018")]]
    print("\nMittlere absolute Abweichung vom OLI-Mittel je Klasse und Band (%):")
    print(s.apply(lambda g: g.abs().mean()).round(1).to_string())


if __name__ == "__main__":
    main()
