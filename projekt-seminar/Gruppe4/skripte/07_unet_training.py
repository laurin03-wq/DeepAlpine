"""07_unet_training.py – U-Net für die Landnutzungsklassen (Gruppe 4, AP 4.3)

Trainiert je Sensor ein U-Net auf den Kacheln aus Skript 06 und wertet es aus.

  * Training: Kacheln des Trainingsjahrs (Standard 2025) aus den Trainingsblöcken, optional
    mit --zusatz-jahre weitere Jahre (Landsat 1990/2000/2010 mit CORINE-Labels), damit das
    Modell auch TM/ETM+-Bilder sieht (ohne sie unterschätzt es 1990 den Wald, siehe AP 4.4).
  * Auswahl des besten Modells: Macro-F1 auf den Validierungsblöcken 2025.
  * Prüfung am Ende: 2025 Validierung, 2018 Validierungsblöcke (Prüfjahr, räumlich und
    zeitlich unabhängig), 2018 alle Blöcke, bei Landsat zusätzlich 1990/2000/2010
    (nur grobe CORINE-Labels, also nur als Hinweis).
  * Klassen 1-6, Klasse 0 wird ignoriert (ignore_index=0). Seltene Klassen (Pisten,
    Acker/Sonderkulturen) bekommen höhere Gewichte (1/Wurzel des Anteils).
  * Kennzahlen je Klasse: Precision, Recall, F1, IoU; dazu Gesamtgenauigkeit und Macro-F1.

Aufruf (Uni-Rechner mit GPU):
  python 07_unet_training.py --kacheln /mnt/data1/G4_Landnutzung/03_kacheln --sensor s2 \
      --aus /mnt/data1/G4_Landnutzung/04_modelle/s2_lauf1
  python 07_unet_training.py --kacheln ... --sensor landsat --aus .../landsat_lauf1
Schnelltest (CPU): --epochen 2 --max-kacheln 200

Ausgabe in --aus: modell_bestes.pt, verlauf.csv, kennzahlen.csv (je Prüfsatz und Klasse),
konfusion_<prüfsatz>.csv, einstellungen.json
"""
import argparse, json, time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

KLASSEN = ["Piste/Planierung", "Siedlung/Verkehr", "Grünland", "Wald/Gebüsch", "Sonstiges",
           "Acker/Sonderkulturen"]          # Labelwerte 1..6
N_AUS = 7                                    # Ausgabekanäle 0..6 (0 wird nie gelernt)


# ---------------------------------------------------------------- Daten
class Kacheln(Dataset):
    def __init__(self, wurzel, tabelle, norm, augment=False, helligkeit=0.0):
        self.wurzel, self.dateien = Path(wurzel), tabelle.datei.tolist()
        self.n_spektral = len([k for k in norm.get("kanaele", norm["mittel"]) if k not in ("hoehe", "neigung")])
        self.m = np.array(norm["mittel"], "float32")[:, None, None]
        self.s = np.array(norm["std"], "float32")[:, None, None]
        self.augment, self.helligkeit = augment, helligkeit

    def __len__(self):
        return len(self.dateien)

    def __getitem__(self, i):
        d = np.load(self.wurzel / self.dateien[i])
        x, y = d["x"].astype("float32"), d["y"].astype("int64")
        if self.augment:
            if self.helligkeit:  # Helligkeit je Kanal leicht verändern (robuster gegen Sensorunterschiede)
                f = np.ones((x.shape[0], 1, 1), "float32")   # nur Spektralkanäle, nicht das Gelände
                f[:self.n_spektral] = np.random.uniform(1 - self.helligkeit, 1 + self.helligkeit, (self.n_spektral, 1, 1))
                x = x * f
            k = np.random.randint(4)
            x, y = np.rot90(x, k, (1, 2)), np.rot90(y, k)
            if np.random.rand() < 0.5:
                x, y = x[:, :, ::-1], y[:, ::-1]
        x = (x - self.m) / self.s
        return torch.from_numpy(np.ascontiguousarray(x)), torch.from_numpy(np.ascontiguousarray(y))


# ---------------------------------------------------------------- Modell
def block(ein, aus):
    return nn.Sequential(nn.Conv2d(ein, aus, 3, padding=1, bias=False), nn.BatchNorm2d(aus), nn.ReLU(inplace=True),
                         nn.Conv2d(aus, aus, 3, padding=1, bias=False), nn.BatchNorm2d(aus), nn.ReLU(inplace=True))


class UNet(nn.Module):
    """Klassisches U-Net (Ronneberger et al. 2015) mit 4 Ebenen, BatchNorm und Dropout unten."""
    def __init__(self, kanaele, klassen=N_AUS, basis=32):
        super().__init__()
        f = [basis * 2 ** i for i in range(5)]
        self.runter = nn.ModuleList([block(kanaele, f[0])] + [block(f[i], f[i + 1]) for i in range(4)])
        self.pool, self.drop = nn.MaxPool2d(2), nn.Dropout2d(0.2)
        self.hoch = nn.ModuleList([nn.ConvTranspose2d(f[i + 1], f[i], 2, stride=2) for i in reversed(range(4))])
        self.dec = nn.ModuleList([block(f[i] * 2, f[i]) for i in reversed(range(4))])
        self.kopf = nn.Conv2d(f[0], klassen, 1)

    def forward(self, x):
        skips = []
        for i, b in enumerate(self.runter):
            x = b(x if i == 0 else self.pool(x))
            skips.append(x)
        x = self.drop(skips.pop())
        for h, d in zip(self.hoch, self.dec):
            x = d(torch.cat([h(x), skips.pop()], 1))
        return self.kopf(x)


# ---------------------------------------------------------------- Kennzahlen
def konfusion(pred, y):
    m = y > 0
    return torch.bincount((y[m] - 1) * 6 + (pred[m] - 1).clamp(0, 5), minlength=36).reshape(6, 6).cpu().numpy()


def kennzahlen(cm):
    tp = np.diag(cm).astype(float)
    p, r = tp / np.maximum(cm.sum(0), 1), tp / np.maximum(cm.sum(1), 1)
    f1 = 2 * p * r / np.maximum(p + r, 1e-9)
    iou = tp / np.maximum(cm.sum(0) + cm.sum(1) - tp, 1)
    da = cm.sum(1) > 0
    return dict(precision=p, recall=r, f1=f1, iou=iou, pixel=cm.sum(1),
                oa=tp.sum() / max(cm.sum(), 1), macro_f1=f1[da].mean() if da.any() else 0.0,
                miou=iou[da].mean() if da.any() else 0.0)


@torch.no_grad()
def auswerten(modell, lader, geraet):
    modell.eval()
    cm = np.zeros((6, 6), int)
    for x, y in lader:
        logits = modell(x.to(geraet))
        logits[:, 0] = -1e9                     # Klasse 0 nie vorhersagen
        cm += konfusion(logits.argmax(1), y.to(geraet))
    return cm


# ---------------------------------------------------------------- Ablauf
def main():
    a = argparse.ArgumentParser()
    a.add_argument("--kacheln", required=True); a.add_argument("--sensor", choices=["landsat", "s2"], required=True)
    a.add_argument("--aus", required=True)
    a.add_argument("--train-jahr", type=int, default=2025)
    a.add_argument("--zusatz-jahre", type=int, nargs="*", default=[],
                   help="weitere Jahre, deren Trainingsblöcke mittrainiert werden (z. B. 1990 2000 2010 mit "
                        "CORINE-Labels gegen die Verschiebung TM/ETM+ -> OLI); Auswahl weiter nach --train-jahr")
    a.add_argument("--epochen", type=int, default=60); a.add_argument("--batch", type=int, default=16)
    a.add_argument("--lr", type=float, default=1e-3); a.add_argument("--basis", type=int, default=32)
    a.add_argument("--helligkeit", type=float, default=None, help="Standard: 0,1 bei Landsat, 0 bei S2")
    a.add_argument("--geduld", type=int, default=15, help="Abbruch, wenn Macro-F1 so viele Epochen nicht steigt (frühestens ab der Hälfte der Epochen)")
    a.add_argument("--workers", type=int, default=4); a.add_argument("--seed", type=int, default=42)
    a.add_argument("--max-kacheln", type=int, default=0, help="nur für Schnelltests")
    a.add_argument("--gewicht-exponent", type=float, default=0.5,
                   help="Klassengewicht = 1/Anteil^Exponent (0,5 = Wurzel; 1 = seltene Klassen wie Pisten stärker)")
    a = a.parse_args()
    torch.manual_seed(a.seed); np.random.seed(a.seed)
    K, aus = Path(a.kacheln), Path(a.aus); aus.mkdir(parents=True, exist_ok=True)
    geraet = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    hell = a.helligkeit if a.helligkeit is not None else (0.1 if a.sensor == "landsat" else 0.0)

    idx = pd.read_csv(K / "index.csv"); idx = idx[idx.sensor == a.sensor]
    norm = json.loads((K / f"normierung_{a.sensor}.json").read_text())
    train = idx[idx.jahr.isin([a.train_jahr] + a.zusatz_jahre) & (idx.split == "training")]
    val = idx[(idx.jahr == a.train_jahr) & (idx.split == "validierung")]
    if a.max_kacheln:
        train, val = train.sample(min(a.max_kacheln, len(train)), random_state=a.seed), val.head(a.max_kacheln // 4)

    anteil = train[[f"k{k}" for k in range(1, 7)]].mean().values
    gew = 1 / np.maximum(anteil, 1e-4) ** a.gewicht_exponent; gew = gew / gew.mean()
    gewichte = torch.tensor([0.0] + gew.tolist(), dtype=torch.float32, device=geraet)
    einst = dict(vars(a), geraet=geraet, helligkeit=hell, kanaele=len(norm["mittel"]),
                 n_train=len(train), n_val=len(val), klassengewichte=dict(zip(KLASSEN, gew.round(2).tolist())))
    (aus / "einstellungen.json").write_text(json.dumps(einst, indent=1, ensure_ascii=False))
    print(json.dumps(einst, ensure_ascii=False), flush=True)

    lade = lambda t, aug, misch: DataLoader(Kacheln(K, t, norm, aug, hell if aug else 0), batch_size=a.batch,
                                            shuffle=misch, num_workers=a.workers, pin_memory=geraet == "cuda")
    tl, vl = lade(train, True, True), lade(val, False, False)
    modell = UNet(len(norm["mittel"]), basis=a.basis).to(geraet)
    opt = torch.optim.AdamW(modell.parameters(), lr=a.lr, weight_decay=1e-4)
    plan = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=a.epochen * len(tl))
    verlust = nn.CrossEntropyLoss(weight=gewichte, ignore_index=0)

    verlauf, bestes, ohne = [], -1, 0
    for ep in range(1, a.epochen + 1):
        modell.train(); t0, summe, n = time.time(), 0.0, 0
        for x, y in tl:
            x, y = x.to(geraet), y.to(geraet)
            if (y > 0).sum() == 0:
                continue
            opt.zero_grad(); l = verlust(modell(x), y); l.backward(); opt.step(); plan.step()
            summe += l.item() * len(x); n += len(x)
        k = kennzahlen(auswerten(modell, vl, geraet))
        verlauf.append({"epoche": ep, "verlust": summe / max(n, 1), "val_oa": k["oa"], "val_macro_f1": k["macro_f1"],
                        "val_miou": k["miou"], **{f"val_f1_{i + 1}": k["f1"][i] for i in range(6)},
                        "sekunden": time.time() - t0})
        print(f"Epoche {ep:3d}  Verlust {summe / max(n, 1):.3f}  Val OA {k['oa']:.3f}  Macro-F1 {k['macro_f1']:.3f}"
              f"  F1 je Klasse {np.round(k['f1'], 2).tolist()}  ({time.time() - t0:.0f} s)", flush=True)
        pd.DataFrame(verlauf).to_csv(aus / "verlauf.csv", index=False)
        if k["macro_f1"] > bestes:
            bestes, ohne = k["macro_f1"], 0
            torch.save({"modell": modell.state_dict(), "einstellungen": einst, "normierung": norm,
                        "epoche": ep}, aus / "modell_bestes.pt")
        else:
            ohne += 1
            # erst abbrechen, wenn die Lernrate (OneCycle) schon deutlich gesunken ist, also ab der
            # Hälfte der Epochen; vorher kann das Modell seltene Klassen wie Pisten noch nicht gelernt haben
            if ohne >= a.geduld and ep >= a.epochen // 2:
                print(f"Abbruch nach {ep} Epochen (Macro-F1 seit {a.geduld} Epochen nicht besser)"); break

    # ---------- Prüfung mit dem besten Modell
    modell.load_state_dict(torch.load(aus / "modell_bestes.pt", map_location=geraet)["modell"])
    saetze = {f"{a.train_jahr} Validierung": val,
              "2018 Validierungsblöcke": idx[(idx.jahr == 2018) & (idx.split == "validierung")],
              "2018 alle Blöcke": idx[idx.jahr == 2018]}
    if a.sensor == "landsat":
        saetze.update({f"{j} Validierungsblöcke (CORINE-Labels)": idx[(idx.jahr == j) & (idx.split == "validierung")]
                       for j in (1990, 2000, 2010)})
    zeilen = []
    for name, t in saetze.items():
        if a.train_jahr == 2018 and name.startswith("2018") or len(t) == 0:
            continue
        if a.max_kacheln:
            t = t.head(a.max_kacheln // 4)
        cm = auswerten(modell, lade(t, False, False), geraet)
        k = kennzahlen(cm)
        pd.DataFrame(cm, index=[f"Label {c}" for c in KLASSEN], columns=[f"Vorhersage {c}" for c in KLASSEN]) \
            .to_csv(aus / f"konfusion_{name.split()[0]}_{'_'.join(name.split()[1:])}.csv")
        for i, c in enumerate(KLASSEN):
            zeilen.append({"Prüfsatz": name, "Klasse": c, "Pixel": int(k["pixel"][i]),
                           **{m: round(float(k[m][i]), 3) for m in ("precision", "recall", "f1", "iou")}})
        zeilen.append({"Prüfsatz": name, "Klasse": "GESAMT (f1 = Macro-F1, iou = mIoU)", "Pixel": int(cm.sum()),
                       "f1": round(float(k["macro_f1"]), 3), "iou": round(float(k["miou"]), 3),
                       "oa": round(float(k["oa"]), 3)})
        print(f"{name:40s} OA {k['oa']:.3f}  Macro-F1 {k['macro_f1']:.3f}  mIoU {k['miou']:.3f}")
    pd.DataFrame(zeilen).to_csv(aus / "kennzahlen.csv", index=False)


if __name__ == "__main__":
    main()
