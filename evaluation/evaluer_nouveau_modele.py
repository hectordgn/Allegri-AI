"""Compare le nouveau modèle (6 classes morphologiques, notebook Kaggle) à l'ancien (57 espèces)
sur les photos de l'hôpital rangées par espèce (CAPTURES/<espèce>/<image>).

Usage :
  python evaluer_nouveau_modele.py --zip allegri_resultats.zip --captures CAPTURES \
         --ancien-rawdets rawdets.json --sortie eval_nouveau --echelles 1.0,1.5
"""
import argparse, json, os, time, zipfile
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
import torch, torchvision
from ultralytics import YOLO

CLASSES = ["cocci_gram+_amas", "cocci_gram+_chainettes", "bacille_gram+", "bacille_gram-", "cocci_gram-", "levure"]
G2C = {}
for g in ["staphylococcus", "micrococcus", "kocuria"]: G2C[g] = 0
for g in ["streptococcus", "enterococcus", "granulicatella", "abiotrophia", "gemella", "parvimonas"]: G2C[g] = 1
for g in ["bacillus", "corynebacterium", "listeria", "lactobacillus", "propionibacterium", "cutibacterium", "eggerthella"]: G2C[g] = 2
for g in ["acinetobacter", "brucella", "bacteroides", "citrobacter", "citrobater", "clostridium", "cardiobacterium",
          "dialister", "enterobacter", "escherichia", "fusobacterium", "klebsiella", "pseudomonas", "salmonella", "serratia"]: G2C[g] = 3
G2C["veillonella"] = 4
for g in ["candida", "canidia", "cryptococcus", "trichosporon"]: G2C[g] = 5
COLORS = [(230, 97, 1), (94, 60, 153), (0, 114, 178), (0, 158, 115), (204, 121, 167), (86, 180, 233)]
PATCH, OVL = 1024, 0.2


def genus(name):
    n = name.replace("\xa0", " ").replace("_", " ").strip().lower()
    return "klebsiella" if n.startswith("carbapenem") else n.split()[0].rstrip(".")


def classe(name):
    """Classe morphologique d'une détection : nom de classe direct (nouveau modèle) ou via le genre (ancien)."""
    return CLASSES.index(name) if name in CLASSES else G2C[genus(name)]


def tiles(w, h):
    stride = int(PATCH * (1 - OVL))
    xs = list(range(0, max(w - PATCH, 0) + 1, stride)) or [0]
    ys = list(range(0, max(h - PATCH, 0) + 1, stride)) or [0]
    if xs[-1] + PATCH < w: xs.append(w - PATCH)
    if ys[-1] + PATCH < h: ys.append(h - PATCH)
    return [(x, y) for y in ys for x in xs]


def inferer(model, path, s):
    a = np.asarray(Image.open(path).convert("RGB"))
    if s != 1.0:
        a = np.asarray(Image.fromarray(a).resize((round(a.shape[1] * s), round(a.shape[0] * s)), Image.BILINEAR))
    H, W = a.shape[:2]
    B, S, C = [], [], []
    for (x, y) in tiles(W, H):
        r = model.predict(a[y:y + PATCH, x:x + PATCH][:, :, ::-1].copy(), imgsz=PATCH, conf=0.05, iou=0.5,
                          max_det=300, verbose=False)[0]
        if len(r.boxes):
            B.append(r.boxes.xyxy.cpu().numpy() + np.array([x, y, x, y])); S.append(r.boxes.conf.cpu().numpy())
            C.append(r.boxes.cls.cpu().numpy())
    if not B:
        return []
    B = torch.tensor(np.concatenate(B), dtype=torch.float32); S = torch.tensor(np.concatenate(S), dtype=torch.float32)
    C = torch.tensor(np.concatenate(C), dtype=torch.int64)
    keep = torchvision.ops.batched_nms(B, S, C, 0.5).tolist()
    return [[model.names[int(C[i])], float(S[i])] + [float(v / s) for v in B[i].tolist()] for i in keep]


def noter(dets_by_img, t=0.25):
    rows = []
    for rel, dets in dets_by_img.items():
        c_true = G2C[genus(rel.split("/")[0])]
        score = np.zeros(6)
        n = 0
        for name, conf, *_ in dets:
            if conf >= t:
                score[classe(name)] += conf; n += 1
        c_pred = int(score.argmax()) if score.sum() > 0 else -1
        rows.append(dict(image=rel, vrai=CLASSES[c_true], predit=CLASSES[c_pred] if c_pred >= 0 else "aucune",
                         n_det=n, correct=c_pred == c_true))
    return pd.DataFrame(rows).set_index("image")


def dessiner(path, dets, out, t=0.25, largeur=1000):
    im = Image.open(path).convert("RGB"); d = ImageDraw.Draw(im)
    for name, conf, x1, y1, x2, y2 in dets:
        if conf >= t:
            d.rectangle([x1, y1, x2, y2], outline=COLORS[classe(name)], width=6)
    im.thumbnail((largeur, largeur)); im.save(out, quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip"); ap.add_argument("--poids")
    ap.add_argument("--captures", required=True)
    ap.add_argument("--ancien-rawdets", required=True)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--echelles", default="1.0,1.5")
    a = ap.parse_args()
    out = Path(a.sortie); out.mkdir(parents=True, exist_ok=True)
    poids = a.poids
    if a.zip:
        z = zipfile.ZipFile(a.zip)
        z.extractall(out / "kaggle")
        poids = str(next((out / "kaggle").rglob("best_morpho.pt")))
        m = next((out / "kaggle").rglob("metrics.json"), None)
        if m: print("Métriques Kaggle :", json.load(open(m)))
    model = YOLO(poids)
    print("Classes du nouveau modèle :", list(model.names.values()))
    assert set(model.names.values()) <= set(CLASSES), "classes inattendues"
    capt = Path(a.captures)
    imgs = sorted(p for p in capt.rglob("*") if p.suffix.lower() in {".bmp", ".jpg", ".png", ".tif"})
    ancien = json.load(open(a.ancien_rawdets))
    raw_new, t0 = {}, time.time()
    for s in [float(x) for x in a.echelles.split(",")]:
        key = f"scale={s}"; raw_new[key] = {}
        for p in imgs:
            rel = f"{p.parent.name}/{p.name}"
            raw_new[key][rel] = inferer(model, p, s)
            print(f"{key} {rel}: {len(raw_new[key][rel])} détections ({time.time() - t0:.0f} s)", flush=True)
    json.dump(raw_new, open(out / "rawdets_nouveau.json", "w"))
    lignes, par_lame = [], []
    for s in [float(x) for x in a.echelles.split(",")]:
        for nom, dets in [("ancien (57 espèces)", ancien.get(f"scale={s}|color=none|tta=0")), ("nouveau (6 classes)", raw_new[f"scale={s}"])]:
            if not dets:
                continue
            dets = {k: v for k, v in dets.items() if k in raw_new[f"scale={s}"]}
            df = noter(dets)
            lignes.append(dict(modele=nom, echelle=s, lames_bien_classees=int(df.correct.sum()), n_lames=len(df),
                               sans_detection=int((df.n_det == 0).sum())))
            par_lame.append(df.add_prefix(f"{nom.split()[0]} x{s} : "))
    comp = pd.DataFrame(lignes)
    comp.to_csv(out / "comparaison.csv", index=False)
    pd.concat(par_lame, axis=1).to_csv(out / "par_lame.csv")
    print(comp.to_string(index=False))
    s_best = max(float(x) for x in a.echelles.split(","))
    (out / "images").mkdir(exist_ok=True)
    for p in imgs:
        rel = f"{p.parent.name}/{p.name}"
        dessiner(p, raw_new[f"scale={s_best}"][rel], out / "images" / f"{p.parent.name}__{p.stem}_nouveau.jpg")
    print("FINI")


if __name__ == "__main__":
    main()
