"""17_vergleich_ausschnitte.py – Vergleichsbilder Satellitenbild / Label / Karte (Gruppe 4, Prüfung AP 4.3/4.4)

Zum Anschauen, ob die Klassifizierung passt. Ändert nichts an Modell, Karten oder Training,
liest nur und schreibt PNGs und eine CSV.

Je Ausschnitt (Standard 3 × 3 km) entsteht ein Bild mit zwei Zeilen (erstes und letztes
Stichjahr, Standard 1990 und 2025) und vier Spalten:
  1. Landsat-Sommerbild in Echtfarben (für beide Jahre gleich gestreckt)
  2. Label des Stichjahrs (Skript 04; 1990 aus CORINE, 2025 aus WorldCover/OSM/tiris)
  3. Endkarte des Stichjahrs (Karte_final aus Skript 13)
  4. oben: Sicherheit des Modells in % (Band 2 der Rohkarte aus Skript 08, falls --rohkarten)
     unten: Veränderungskarte (Ausbau Piste, Ausbau Siedlung, Nutzungsaufgabe) aus Skript 13
Im Titel stehen Übereinstimmung Karte/Label im Ausschnitt und die Mitte in UTM 32N und WGS84,
damit man die Stelle in QGIS, auf tiris oder in Google Maps wiederfindet.

Ausschnitte:
  * feste Orte (ORTE unten): Sölden, Obergurgl/Hochgurgl, Längenfeld, Gepatschferner,
  * automatisch je Prüffrage die Ausschnitte mit den meisten betroffenen Pixeln:
      Gruenland_zu_Wald      Grünland 1990 → Wald 2025 (Nutzungsaufgabe laut Karte)
      Wald_zu_Gruenland      Wald 1990 → Grünland 2025 (Gegenrichtung, eher Fehler)
      Sonstiges_zu_Gruenland Sonstiges 1990 → Grünland 2025 (Gletschervorfeld oder Fehler?)
      Siedlung_zu_viel       Karte 2025 Siedlung/Verkehr, Label 2025 etwas anderes
      Acker_unklar           Karte und Label 2025 uneinig bei Acker/Sonderkulturen
      Wald_Gruenland_2025    Karte und Label 2025 vertauschen Wald und Grünland
  Ausgabe zusätzlich Ausschnitte.csv (Nr., Grund, Mitte, Übereinstimmung) als Klickliste.

Aufruf (Uni-Rechner, im Repo-Ordner, Umgebung wie für Skript 08/13):
  python projekt-seminar/Gruppe4/skripte/17_vergleich_ausschnitte.py \
      --daten /mnt/data1/G4_Landnutzung/01_roh \
      --karten /mnt/data1/G4_Landnutzung/05_karten/veraenderung_landsat_lauf3_hist_ghsl \
      --rohkarten /mnt/data1/G4_Landnutzung/05_karten/landsat_lauf3_hist_ohne_pisten \
      --aus /mnt/data1/G4_Landnutzung/07_pruefung/ausschnitte
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from pyproj import Transformer

KLASSEN = {1: "Piste/Planierung", 2: "Siedlung/Verkehr", 3: "Grünland", 4: "Wald/Gebüsch",
           5: "Sonstiges", 6: "Acker/Sonderkulturen"}
FARBEN = {0: (255, 255, 255), 1: (180, 40, 200), 2: (220, 30, 30), 3: (170, 220, 110),
          4: (30, 110, 40), 5: (160, 160, 160), 6: (235, 160, 40)}
PISTE, SIEDLUNG, GRUEN, WALD, SONST, ACKER = 1, 2, 3, 4, 5, 6

# feste Orte (WGS84 Breite, Länge) – typische Stellen für die Prüffragen
ORTE = [
    ("Soelden", "Siedlung, Talboden, Pisten", 46.9686, 11.0075),
    ("Obergurgl_Hochgurgl", "Pisten, Grünland/Sonstiges an der Waldgrenze", 46.8680, 11.0270),
    ("Laengenfeld", "Talboden: Grünland, Wald, Siedlung", 47.0730, 10.9690),
    ("Gepatschferner", "Gletscherrückgang: Sonstiges → Grünland?", 46.8700, 10.7600),
]


def kmap():
    return ListedColormap([np.array(FARBEN[k]) / 255 for k in range(7)]), BoundaryNorm(np.arange(-0.5, 7.5), 7)


def lies(pfad, fenster, band=1):
    with rasterio.open(pfad) as r:
        return r.read(band, window=fenster)


def rgb(pfad, fenster):
    with rasterio.open(pfad) as r:
        x = r.read([3, 2, 1], window=fenster).astype("float32")   # red, green, blue (Skript 01)
    return np.moveaxis(np.maximum(x, 0), 0, -1)


def strecken(bilder):
    werte = np.concatenate([b[b.sum(-1) > 0].ravel() for b in bilder] or [np.zeros(1)])
    lo, hi = (np.percentile(werte, [2, 98]) if werte.size > 10 else (0, 1))
    return [np.clip((b - lo) / max(hi - lo, 1), 0, 1) for b in bilder]


def bildpfad(daten, jahr):   # wie Skript 06
    d = Path(daten)
    if jahr <= 2010:
        return d / "landsat_angeglichen" / f"Landsat_{jahr}_sommer_angeglichen.tif"
    return d / "landsat" / f"Landsat_{jahr}_sommer.tif"


def hotspots(maske, groesse, anzahl, belegt):
    """Mitten der Fenster (Zeile, Spalte) mit den meisten True-Pixeln, ohne Überlappung."""
    h, w = maske.shape
    ny, nx = h // groesse, w // groesse
    z = maske[:ny * groesse, :nx * groesse].reshape(ny, groesse, nx, groesse).sum((1, 3)).astype(float)
    for (r, c) in belegt:
        z[max(0, r // groesse - 1):r // groesse + 2, max(0, c // groesse - 1):c // groesse + 2] = -1
    aus = []
    for _ in range(anzahl):
        i = np.unravel_index(np.argmax(z), z.shape)
        if z[i] <= 0:
            break
        aus.append((i[0] * groesse + groesse // 2, i[1] * groesse + groesse // 2, int(z[i])))
        z[max(0, i[0] - 1):i[0] + 2, max(0, i[1] - 1):i[1] + 2] = -1
    return aus


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--daten", required=True, help="01_roh mit landsat/, landsat_angeglichen/, labels/")
    a.add_argument("--karten", required=True, help="Ordner aus Skript 13 (Karte_final_*, Veraenderung_*)")
    a.add_argument("--rohkarten", default=None, help="Ordner aus Skript 08 (Karte_<sensor>_<jahr>.tif, Band 2 Sicherheit)")
    a.add_argument("--aus", required=True)
    a.add_argument("--sensor", default="landsat")
    a.add_argument("--jahre", type=int, nargs=2, default=[1990, 2025])
    a.add_argument("--groesse-km", type=float, default=3.0)
    a.add_argument("--je-frage", type=int, default=2, help="automatische Ausschnitte je Prüffrage")
    a = a.parse_args()
    D, K, aus = Path(a.daten), Path(a.karten), Path(a.aus)
    aus.mkdir(parents=True, exist_ok=True)
    j0, j1 = a.jahre

    with rasterio.open(K / f"Karte_final_{a.sensor}_{j1}.tif") as r:
        T, crs, shape = r.transform, r.crs, r.shape
        k1 = r.read(1)
    k0 = lies(K / f"Karte_final_{a.sensor}_{j0}.tif", None)
    lab1 = lies(D / "labels" / f"Label_{j1}_landsat30m.tif", None)
    with rasterio.open(D / "labels" / f"Label_{j1}_landsat30m.tif") as r:
        assert r.transform == T and r.shape == shape, "Label und Karte haben nicht dasselbe Gitter"
    px = int(round(a.groesse_km * 1000 / abs(T.a)))

    zu_utm = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
    zu_wgs = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    liste = []
    for name, grund, lat, lon in ORTE:
        x, y = zu_utm.transform(lon, lat)
        r_, c_ = rasterio.transform.rowcol(T, x, y)
        if 0 <= r_ < shape[0] and 0 <= c_ < shape[1]:
            liste.append((name, grund, r_, c_))
    gueltig1 = (k1 > 0) & (lab1 > 0)
    fragen = [
        ("Gruenland_zu_Wald", "Grünland → Wald (Nutzungsaufgabe)", (k0 == GRUEN) & (k1 == WALD)),
        ("Wald_zu_Gruenland", "Wald → Grünland (Gegenrichtung)", (k0 == WALD) & (k1 == GRUEN)),
        ("Sonstiges_zu_Gruenland", "Sonstiges → Grünland", (k0 == SONST) & (k1 == GRUEN)),
        ("Siedlung_zu_viel", f"Karte {j1} Siedlung, Label nicht", gueltig1 & (k1 == SIEDLUNG) & (lab1 != SIEDLUNG)),
        ("Acker_unklar", f"Acker: Karte und Label {j1} uneinig", gueltig1 & ((k1 == ACKER) != (lab1 == ACKER))),
        ("Wald_Gruenland_2025", f"Wald/Grünland {j1} vertauscht",
         gueltig1 & (((k1 == WALD) & (lab1 == GRUEN)) | ((k1 == GRUEN) & (lab1 == WALD)))),
    ]
    belegt = [(r_, c_) for _, _, r_, c_ in liste]
    for kurz, grund, m in fragen:
        for i, (r_, c_, n) in enumerate(hotspots(m, px, a.je_frage, belegt), 1):
            liste.append((f"{kurz}_{i}", f"{grund} ({n * abs(T.a * T.e) / 1e4:.0f} ha im Ausschnitt)", r_, c_))
            belegt.append((r_, c_))

    cm, norm = kmap()
    ver_cm = ListedColormap(["#e6e6e6", "#b428c8", "#dc1e1e", "#1478e6"])
    zeilen = []
    for nr, (name, grund, r_, c_) in enumerate(liste, 1):
        r0 = int(np.clip(r_ - px // 2, 0, shape[0] - px)); c0 = int(np.clip(c_ - px // 2, 0, shape[1] - px))
        f = rasterio.windows.Window(c0, r0, px, px)
        x, y = rasterio.transform.xy(T, r0 + px // 2, c0 + px // 2)
        lon, lat = zu_wgs.transform(x, y)
        fig, ax = plt.subplots(2, 4, figsize=(16, 9.4))
        sat = strecken([rgb(bildpfad(D, j), f) for j in (j0, j1)])
        ue = {}
        for z, (j, s) in enumerate(zip((j0, j1), sat)):
            lab = lies(D / "labels" / f"Label_{j}_landsat30m.tif", f)
            kar = lies(K / f"Karte_final_{a.sensor}_{j}.tif", f)
            g = (lab > 0) & (kar > 0)
            ue[j] = (lab[g] == kar[g]).mean() if g.any() else np.nan
            ax[z, 0].imshow(s); ax[z, 0].set_title(f"Landsat Sommer {j}")
            ax[z, 1].imshow(lab, cmap=cm, norm=norm, interpolation="nearest"); ax[z, 1].set_title(f"Label {j}")
            ax[z, 2].imshow(kar, cmap=cm, norm=norm, interpolation="nearest")
            ax[z, 2].set_title(f"Karte {j} (Übereinstimmung {ue[j]:.0%})" if g.any() else f"Karte {j}")
        if a.rohkarten and (Path(a.rohkarten) / f"Karte_{a.sensor}_{j0}.tif").exists():
            si = lies(Path(a.rohkarten) / f"Karte_{a.sensor}_{j0}.tif", f, band=2).astype(float)
            si[si == 0] = np.nan
            im = ax[0, 3].imshow(si, cmap="magma", vmin=30, vmax=100, interpolation="nearest")
            ax[0, 3].set_title(f"Sicherheit Modell {j0} (%)")
            fig.colorbar(im, ax=ax[0, 3], fraction=0.046, pad=0.02)
        else:
            ax[0, 3].set_visible(False)
        with rasterio.open(K / f"Veraenderung_{a.sensor}.tif") as r:
            zr, art, auf = r.read([1, 2, 3], window=f)
        v = np.zeros(zr.shape, "uint8")
        v[auf > 0] = 3; v[(zr > 0) & (art == SIEDLUNG)] = 2; v[(zr > 0) & (art == PISTE)] = 1
        ax[1, 3].imshow(v, cmap=ver_cm, vmin=0, vmax=3, interpolation="nearest")
        ax[1, 3].set_title(f"Veränderung {j0}–{j1}")
        for b in ax.ravel():
            b.set_xticks([]); b.set_yticks([])
        handles = [Patch(color=np.array(FARBEN[k]) / 255, label=n) for k, n in KLASSEN.items()]
        handles += [Patch(color=c, label=l) for c, l in [("#b428c8", "Ausbau Piste"), ("#dc1e1e", "Ausbau Siedlung"),
                                                         ("#1478e6", "Grünland → Wald")]]
        fig.legend(handles=handles, loc="lower center", ncol=9, fontsize=9, frameon=False)
        fig.suptitle(f"{nr:02d} {name}: {grund}\nMitte UTM 32N {x:.0f} / {y:.0f} · WGS84 {lat:.5f}, {lon:.5f} · "
                     f"{a.groesse_km:g} × {a.groesse_km:g} km", fontsize=11)
        fig.tight_layout(rect=(0, 0.05, 1, 0.93)); fig.subplots_adjust(hspace=0.16)
        datei = f"{nr:02d}_{name}.png"
        fig.savefig(aus / datei, dpi=110); plt.close(fig)
        zeilen.append({"Nr": nr, "Ausschnitt": name, "Grund": grund, "Datei": datei,
                       "UTM32_x": round(x), "UTM32_y": round(y), "Breite": round(lat, 5), "Laenge": round(lon, 5),
                       f"Uebereinstimmung_{j0}": round(float(ue[j0]), 3), f"Uebereinstimmung_{j1}": round(float(ue[j1]), 3),
                       "Google_Maps": f"https://www.google.com/maps/@{lat:.5f},{lon:.5f},2500m/data=!3m1!1e3",
                       "Mein_Urteil": ""})
        print(f"{datei}: Übereinstimmung {j0} {ue[j0]:.0%}, {j1} {ue[j1]:.0%}", flush=True)
    pd.DataFrame(zeilen).to_csv(aus / "Ausschnitte.csv", index=False)
    print(f"{len(zeilen)} Bilder und Ausschnitte.csv in {aus}")


if __name__ == "__main__":
    main()
