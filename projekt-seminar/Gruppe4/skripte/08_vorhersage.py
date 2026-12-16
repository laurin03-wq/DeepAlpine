"""08_vorhersage.py – Landnutzungskarten für ganze Bilder mit dem trainierten U-Net (Gruppe 4, AP 4.3/4.4)

Wendet ein Modell aus Skript 07 auf das ganze Untersuchungsgebiet je Stichjahr an.

  * Eingabe wie beim Training (Skript 06): Sommer- und Winterbild gestapelt, Landsat
    1990/2000/2010 aus landsat_angeglichen/, negative Reflexion -> 0, Normierung aus dem
    Modell (also genau die Werte des Trainings).
  * Das Bild wird in überlappenden Fenstern vorhergesagt. Von jedem Fenster wird nur die
    Mitte übernommen (Rand --rand Pixel wird verworfen), damit keine Kanten an den
    Fenstergrenzen entstehen. Am Bildrand wird gespiegelt aufgefüllt.
  * Klasse 0 wird nie vorhergesagt; Pixel ohne Bilddaten (alle Kanäle 0) werden 0.
  * --ohne-klassen 1: auch Pisten werden nie vorhergesagt, es gilt die beste übrige Klasse.
    So entstehen die Karten für AP 4.4, in die Skript 13 die Pisten aus Skript 10 einsetzt
    (das U-Net erkennt Pisten nicht zuverlässig).
  * Wurde das Modell mit Gelände-Kanälen trainiert (06 --gelaende), werden Höhe und
    Hangneigung aus <daten>/gelaende/ (Skript 09) automatisch angehängt.
  * Optional --gebiet: alles außerhalb des Untersuchungsgebiets wird 0, und die Flächen-
    bilanz bezieht sich nur auf das Gebiet.

Ausgabe in --aus:
  Karte_<sensor>_<jahr>.tif   uint8, Band 1 Klasse 0-6 (Farbtabelle wie die Labels),
                              Band 2 Sicherheit in % (höchste Klassenwahrscheinlichkeit)
  Flaechen_<sensor>.csv       Fläche je Stichjahr und Klasse in km² und %, mittlere Sicherheit
  Abgleich_<sensor>.csv       Übereinstimmung Karte vs. Label je Jahr und Klasse (nur Hinweis:
                              enthält auch die Trainingsflächen)

Aufruf (Uni-Rechner):
  python 08_vorhersage.py --modell /mnt/data1/G4_Landnutzung/04_modelle/s2_lauf1/modell_bestes.pt \
      --daten /mnt/data1/G4_Landnutzung/01_roh --aus /mnt/data1/G4_Landnutzung/05_karten/s2_lauf1 \
      --gebiet projekt-seminar/Daten/Untersuchungsgebiet/G4_Gemeinden_25832.shp [--jahre 2018 2025]
"""
import argparse, importlib.util, json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import torch

HIER = Path(__file__).resolve().parent


def lade_modul(name, datei):
    spec = importlib.util.spec_from_file_location(name, HIER / datei)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


training = lade_modul("training", "07_unet_training.py")
kacheln = lade_modul("kacheln", "06_kacheln.py")

KLASSEN = ["Piste/Planierung", "Siedlung/Verkehr", "Grünland", "Wald/Gebüsch", "Sonstiges",
           "Acker/Sonderkulturen"]
FARBEN = {0: (255, 255, 255, 255), 1: (180, 40, 200, 255), 2: (220, 30, 30, 255),
          3: (170, 220, 110, 255), 4: (30, 110, 40, 255), 5: (160, 160, 160, 255),
          6: (235, 160, 40, 255)}


@torch.no_grad()
def vorhersage(modell, x, mittel, std, fenster, rand, batch, geraet, ohne=()):
    """x: (C, H, W) float32 Reflexion. Gibt Klasse (H, W) uint8 und Sicherheit (H, W) uint8 zurück.
    ohne: Klassen, die nie vorhergesagt werden (zusätzlich zu 0); es gilt die beste übrige Klasse."""
    C, H, W = x.shape
    innen = fenster - 2 * rand
    ny, nx = -(-H // innen), -(-W // innen)
    pad_u, pad_r = ny * innen - H + rand, nx * innen - W + rand
    xn = (x - mittel[:, None, None]) / std[:, None, None]
    xp = np.pad(xn, ((0, 0), (rand, pad_u), (rand, pad_r)), mode="reflect")
    klasse = np.zeros((ny * innen, nx * innen), "uint8")
    sicher = np.zeros_like(klasse)
    pos = [(i, j) for i in range(ny) for j in range(nx)]
    for s in range(0, len(pos), batch):
        teil = pos[s:s + batch]
        xb = np.stack([xp[:, i * innen:i * innen + fenster, j * innen:j * innen + fenster] for i, j in teil])
        logits = modell(torch.from_numpy(xb).to(geraet))
        logits[:, 0] = -1e9
        for k_ in ohne:
            logits[:, k_] = -1e9
        p = torch.softmax(logits, 1)[:, :, rand:rand + innen, rand:rand + innen]
        pmax, k = p.max(1)
        k, pmax = k.cpu().numpy().astype("uint8"), (pmax.cpu().numpy() * 100).round().astype("uint8")
        for (i, j), kk, pp in zip(teil, k, pmax):
            klasse[i * innen:(i + 1) * innen, j * innen:(j + 1) * innen] = kk
            sicher[i * innen:(i + 1) * innen, j * innen:(j + 1) * innen] = pp
    return klasse[:H, :W], sicher[:H, :W]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--modell", required=True); a.add_argument("--daten", required=True)
    a.add_argument("--aus", required=True); a.add_argument("--gebiet", default=None)
    a.add_argument("--jahre", nargs="*", type=int, default=None)
    a.add_argument("--fenster", type=int, default=None, help="Standard: Landsat 256, S2 512 (Vielfaches von 16)")
    a.add_argument("--rand", type=int, default=None, help="verworfener Rand je Fenster, Standard Fenster/8")
    a.add_argument("--batch", type=int, default=4)
    a.add_argument("--ohne-klassen", type=int, nargs="*", default=[],
                   help="Klassen, die nie vorhergesagt werden, z. B. 1 (Pisten kommen für AP 4.4 aus Skript 10)")
    a = a.parse_args()

    geraet = "cuda" if torch.cuda.is_available() else "cpu"
    ck = torch.load(a.modell, map_location=geraet, weights_only=False)
    einst, norm = ck["einstellungen"], ck["normierung"]
    sensor = einst["sensor"]
    cfg = kacheln.SENSOREN[sensor]
    jahre = a.jahre or cfg["jahre"]
    fenster = a.fenster or (256 if sensor == "landsat" else 512)
    rand = a.rand if a.rand is not None else fenster // 8
    assert fenster % 16 == 0 and 0 <= rand < fenster // 2, "Fenster muss Vielfaches von 16 sein, Rand < Fenster/2"

    modell = training.UNet(einst["kanaele"], basis=einst["basis"]).to(geraet)
    modell.load_state_dict(ck["modell"]); modell.eval()
    mittel = np.array(norm["mittel"], "float32"); std = np.array(norm["std"], "float32")
    D, aus = Path(a.daten), Path(a.aus); aus.mkdir(parents=True, exist_ok=True)
    print(f"Modell {a.modell} (Epoche {ck.get('epoche', '?')}), Sensor {sensor}, Gerät {geraet}, "
          f"Fenster {fenster}, Rand {rand}", flush=True)

    flaechen, abgleich = [], []
    gebiet = None
    for jahr in jahre:
        t0 = time.time()
        quellen = [rasterio.open(kacheln.bildpfad(D, sensor, jahr, s)) for s in ("sommer", "winter")]
        prof = quellen[0].profile
        n_spektral = sum(q.count for q in quellen)
        if "hoehe" in norm.get("kanaele", []):   # Modell mit Gelände-Kanälen (Skript 09)
            quellen.append(rasterio.open(D / "gelaende" / f"Gelaende_{cfg['label']}.tif"))
        x = np.concatenate([q.read() for q in quellen]).astype("float32")
        assert x.shape[0] == einst["kanaele"], f"{x.shape[0]} Kanäle im Bild, Modell erwartet {einst['kanaele']}"
        leer = (x[:n_spektral] == 0).all(0)
        x = np.maximum(x, 0)
        klasse, sicher = vorhersage(modell, x, mittel, std, fenster, rand, a.batch, geraet, a.ohne_klassen)
        if gebiet is None:
            gebiet = np.ones(leer.shape, bool)
            if a.gebiet:
                import geopandas as gpd
                from rasterio.features import rasterize
                g = gpd.read_file(a.gebiet).to_crs(prof["crs"])
                gebiet = rasterize([g.union_all()], out_shape=leer.shape, transform=prof["transform"],
                                   fill=0, dtype="uint8") > 0
        aus_ = leer | ~gebiet
        klasse[aus_] = 0; sicher[aus_] = 0

        pfad = aus / f"Karte_{sensor}_{jahr}.tif"
        with rasterio.open(pfad, "w", driver="GTiff", dtype="uint8", count=2, nodata=None,
                           crs=prof["crs"], transform=prof["transform"], width=prof["width"],
                           height=prof["height"], compress="deflate", tiled=True) as d:
            d.write(klasse, 1); d.write(sicher, 2)
            d.set_band_description(1, "Klasse 0-6"); d.set_band_description(2, "Sicherheit %")
            d.write_colormap(1, FARBEN)
            d.update_tags(KLASSEN="0 keine Daten/außerhalb,1 Piste/Planierung,2 Siedlung/Verkehr,"
                          "3 Gruenland,4 Wald/Gebuesch,5 Sonstiges,6 Acker/Sonderkulturen",
                          MODELL=str(a.modell), EPOCHE=str(ck.get("epoche", "")),
                          SKRIPT="08_vorhersage.py")

        px_km2 = abs(prof["transform"].a * prof["transform"].e) / 1e6
        gueltig = klasse > 0
        for k, name in enumerate(KLASSEN, 1):
            mk = klasse == k
            flaechen.append({"Stichjahr": jahr, "Klasse": name, "km2": round(mk.sum() * px_km2, 2),
                             "Anteil_%": round(100 * mk.sum() / max(gueltig.sum(), 1), 2),
                             "Sicherheit_%": round(float(sicher[mk].mean()), 1) if mk.any() else None})
        flaechen.append({"Stichjahr": jahr, "Klasse": "ohne Daten im Gebiet",
                         "km2": round((leer & gebiet).sum() * px_km2, 2), "Anteil_%": None, "Sicherheit_%": None})

        lab_pfad = D / "labels" / f"Label_{jahr}_{cfg['label']}.tif"
        if lab_pfad.exists():
            lab = rasterio.open(lab_pfad).read(1)
            m = (lab > 0) & gueltig
            cm = np.bincount((lab[m].astype(int) - 1) * 6 + klasse[m] - 1, minlength=36).reshape(6, 6)
            kz = training.kennzahlen(cm)
            for k, name in enumerate(KLASSEN):
                abgleich.append({"Stichjahr": jahr, "Klasse": name, "Label_Pixel": int(kz["pixel"][k]),
                                 "precision": round(kz["precision"][k], 3), "recall": round(kz["recall"][k], 3),
                                 "f1": round(kz["f1"][k], 3)})
            abgleich.append({"Stichjahr": jahr, "Klasse": "GESAMT (f1 = Macro-F1)", "Label_Pixel": int(cm.sum()),
                             "precision": None, "recall": round(kz["oa"], 3), "f1": round(kz["macro_f1"], 3)})
            hinweis = f", Abgleich mit Label: OA {kz['oa']:.3f}, Macro-F1 {kz['macro_f1']:.3f}"
        else:
            hinweis = ""
        print(f"{sensor} {jahr}: {pfad.name} ({time.time() - t0:.0f} s){hinweis}", flush=True)

    pd.DataFrame(flaechen).to_csv(aus / f"Flaechen_{sensor}.csv", index=False)
    if abgleich:
        pd.DataFrame(abgleich).to_csv(aus / f"Abgleich_{sensor}.csv", index=False)
    tab = pd.DataFrame([f for f in flaechen if f["Anteil_%"] is not None]).pivot(
        index="Klasse", columns="Stichjahr", values="Anteil_%").reindex(KLASSEN)
    print("\nAnteile in % der Fläche mit Daten:\n" + tab.to_string())


if __name__ == "__main__":
    main()
