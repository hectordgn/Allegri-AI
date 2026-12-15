"""Pré-annotation automatique des photos Gram de l'hôpital (format CVAT « YOLO 1.1 »).

Pour chaque photo :
  1. le modèle YOLO actuel (bestGramm.pt) tourne sur l'image agrandie (x1,5 par défaut),
     en tuiles de 1024 px ; on garde les boîtes de confiance >= 0,2, sauf celles posées
     sur un objet très sombre (débris : luminosité Lab < 75) ;
  2. on ajoute des boîtes trouvées par la couleur : petits objets roses compacts sur les
     lames Gram- (sauf E. coli, dont le fond rose rend cette étape inutilisable), petits
     objets violet foncé sur les lames Gram+ ; les grandes zones violettes (leucocytes)
     sont exclues ;
  3. chaque boîte reçoit la classe morphologique du dossier de la lame.

C'est une PRÉ-annotation : une partie des boîtes est fausse et des bactéries manquent.
Elle doit être corrigée à la main (idéalement validée par un biologiste) avant de servir
de vérité terrain.

Usage :
    python preannoter.py --captures CAPTURES --poids bestGramm.pt --sortie preannotations
Les photos doivent être rangées dans CAPTURES/<espèce>/<image>.bmp (le nom du dossier
donne la classe). Sortie : un dossier à zipper puis importer dans CVAT
(Actions > Upload annotations > YOLO 1.1), des aperçus et deux CSV.
"""
import argparse
import math
import shutil
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import torch
import torchvision
from PIL import Image, ImageDraw
from ultralytics import YOLO

CLASSES = ["cocci_gram+_amas", "cocci_gram+_chainettes", "bacille_gram+", "bacille_gram-", "cocci_gram-", "levure"]
G2C = {}
for g in ["staphylococcus", "micrococcus", "kocuria"]: G2C[g] = 0
for g in ["streptococcus", "enterococcus", "granulicatella", "abiotrophia", "gemella", "parvimonas"]: G2C[g] = 1
for g in ["bacillus", "corynebacterium", "listeria", "lactobacillus", "propionibacterium", "cutibacterium", "eggerthella"]: G2C[g] = 2
for g in ["acinetobacter", "brucella", "bacteroides", "citrobacter", "clostridium", "cardiobacterium", "dialister",
          "enterobacter", "escherichia", "fusobacterium", "klebsiella", "pseudomonas", "salmonella", "serratia"]: G2C[g] = 3
G2C["veillonella"] = 4
for g in ["candida", "cryptococcus", "trichosporon"]: G2C[g] = 5
EXTS = {".bmp", ".png", ".jpg", ".jpeg", ".tif", ".tiff"}


def genre(dossier):
    return dossier.replace("\xa0", " ").strip().lower().split()[0].rstrip(".")


def detecter(model, img_rgb, echelle, tuile=1024, recouvrement=0.2, conf=0.05):
    """YOLO en tuiles sur l'image agrandie ; boîtes renvoyées dans les coordonnées d'origine."""
    H0, W0 = img_rgb.shape[:2]
    im = cv2.resize(img_rgb, (round(W0 * echelle), round(H0 * echelle)), interpolation=cv2.INTER_CUBIC)
    H, W = im.shape[:2]
    pas = int(tuile * (1 - recouvrement))
    xs = list(range(0, max(W - tuile, 0) + 1, pas)) or [0]
    ys = list(range(0, max(H - tuile, 0) + 1, pas)) or [0]
    if xs[-1] + tuile < W: xs.append(W - tuile)
    if ys[-1] + tuile < H: ys.append(H - tuile)
    boites, scores, cls = [], [], []
    for y in ys:
        for x in xs:
            t = im[y:y + tuile, x:x + tuile]
            r = model.predict(t[:, :, ::-1].copy(), conf=conf, imgsz=tuile, verbose=False)[0]
            if len(r.boxes):
                b = r.boxes.xyxy.cpu().numpy() + np.array([x, y, x, y])
                boites.append(b); scores.append(r.boxes.conf.cpu().numpy()); cls.append(r.boxes.cls.cpu().numpy())
    if not boites:
        return np.zeros((0, 4)), np.zeros(0)
    b = torch.tensor(np.concatenate(boites), dtype=torch.float32)
    s = torch.tensor(np.concatenate(scores), dtype=torch.float32)
    c = torch.tensor(np.concatenate(cls), dtype=torch.int64)
    k = torchvision.ops.batched_nms(b, s, c, 0.5)
    return b[k].numpy() / echelle, s[k].numpy()


def lum_objet(lab, b):
    x1, y1, x2, y2 = b
    p = lab[y1:y2, x1:x2, 0].ravel().astype(float)
    if len(p) < 4: return None
    return np.sort(p)[:max(4, int(0.3 * len(p)))].mean()


def cartes(bgr):
    lab = cv2.cvtColor(cv2.GaussianBlur(bgr, (3, 3), 0), cv2.COLOR_BGR2LAB).astype(float)
    L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    hue, ch = np.degrees(np.arctan2(b, a)), np.hypot(a, b)
    Lbg = cv2.medianBlur(cv2.resize(L.astype(np.uint8), None, fx=0.25, fy=0.25), 15)
    Lbg = cv2.resize(Lbg, (L.shape[1], L.shape[0])).astype(float)
    return L, hue, ch, Lbg


def composantes(m, amin, amax, smax, remplissage, W, H):
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(m, 8)
    return [(max(0, x - 3), max(0, y - 3), min(W, x + w + 3), min(H, y + h + 3)) for x, y, w, h, a in st[1:]
            if amin <= a <= amax and max(w, h) <= smax and a / (w * h) >= remplissage]


def candidats_roses(bgr):
    L, hue, ch, Lbg = cartes(bgr)
    big = ((hue > -100) & (hue < -55) & (ch > 18) & (L < 185)).astype(np.uint8)
    big = cv2.morphologyEx(big, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    nb, lb, sb, _ = cv2.connectedComponentsWithStats(big, 8)
    bigmask = cv2.dilate(np.isin(lb, np.where(sb[1:, 4] > 6000)[0] + 1).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    m = (hue > -52) & (hue < 15) & (ch > 18) & (L > 90) & (L < Lbg - 20) & ~bigmask
    return composantes(m, 40, 700, 55, 0.45, L.shape[1], L.shape[0])


def candidats_violets(bgr):
    L, hue, ch, Lbg = cartes(bgr)
    m = (hue > -120) & (hue < -60) & (ch > 35) & (L > 75) & (L < Lbg - 50)
    return composantes(m, 40, 3000, 120, 0.3, L.shape[1], L.shape[0])


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy; u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 0


def doublon(c, autres):
    cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
    return any(iou(c, m) > 0.2 or (m[0] <= cx <= m[2] and m[1] <= cy <= m[3]) for m in autres)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--captures", required=True, type=Path)
    ap.add_argument("--poids", required=True, type=Path)
    ap.add_argument("--sortie", default=Path("preannotations"), type=Path)
    ap.add_argument("--echelle", default=1.5, type=float)
    ap.add_argument("--conf", default=0.2, type=float)
    args = ap.parse_args()

    model = YOLO(str(args.poids))
    out = args.sortie
    if out.exists(): shutil.rmtree(out)
    (out / "cvat" / "obj_train_data").mkdir(parents=True); (out / "apercus").mkdir()
    images = sorted(p for p in args.captures.rglob("*") if p.suffix.lower() in EXTS)
    details, resume, noms = [], [], []
    for p in images:
        dossier = p.parent.name
        if genre(dossier) not in G2C:
            print(f"ignorée (genre inconnu) : {p}"); continue
        cls = G2C[genre(dossier)]
        bgr = cv2.imread(str(p)); H, W = bgr.shape[:2]
        lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
        bx, sc = detecter(model, cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), args.echelle)
        modele, debris = [], []
        for b, s in zip(bx, sc):
            if s < args.conf: continue
            bb = (int(max(0, b[0])), int(max(0, b[1])), int(min(W, b[2])), int(min(H, b[3])))
            l = lum_objet(lab, bb)
            (debris if l is None or l < 75 else modele).append(bb)
        if genre(dossier) == "escherichia":
            coul, src = [], None
        elif cls in (3, 4):
            coul, src = candidats_roses(bgr), "couleur_rose"
        else:
            coul, src = candidats_violets(bgr), "couleur_violette"
        ajouts = []
        for c in coul:
            if not doublon(c, modele + ajouts): ajouts.append(c)
        lignes = []
        for source, bxs in [("modele", modele), (src, ajouts)]:
            for x1, y1, x2, y2 in bxs:
                lignes.append(f"{cls} {(x1 + x2) / 2 / W:.6f} {(y1 + y2) / 2 / H:.6f} {(x2 - x1) / W:.6f} {(y2 - y1) / H:.6f}")
                details.append(dict(image=p.name, dossier=dossier, classe=CLASSES[cls], source=source, x1=x1, y1=y1, x2=x2, y2=y2))
        (out / "cvat" / "obj_train_data" / f"{p.stem}.txt").write_text("\n".join(lignes) + ("\n" if lignes else ""))
        noms.append(f"data/obj_train_data/{p.name}")
        im = Image.open(p).convert("RGB"); d = ImageDraw.Draw(im)
        for b in debris: d.rectangle(b, outline=(220, 0, 0), width=3)
        for b in modele: d.rectangle(b, outline=(255, 140, 0), width=4)
        for b in ajouts: d.rectangle(b, outline=(0, 170, 0), width=3)
        im.save(out / "apercus" / f"{p.stem}_{dossier.split(' (')[0].replace(' ', '_')}.jpg", quality=88)
        resume.append(dict(image=p.name, dossier=dossier, classe=CLASSES[cls], boites_modele=len(modele),
                           debris_retires=len(debris), ajouts_couleur=len(ajouts), total=len(modele) + len(ajouts)))
        print(f"{p.name:12s} {dossier:40s} modèle {len(modele):3d}  couleur {len(ajouts):3d}  débris retirés {len(debris)}")
    (out / "cvat" / "obj.names").write_text("\n".join(CLASSES) + "\n")
    (out / "cvat" / "obj.data").write_text(f"classes = {len(CLASSES)}\ntrain = data/train.txt\nnames = data/obj.names\nbackup = backup/\n")
    (out / "cvat" / "train.txt").write_text("\n".join(noms) + "\n")
    pd.DataFrame(details).to_csv(out / "details_boites.csv", index=False, sep=";")
    pd.DataFrame(resume).to_csv(out / "resume_par_image.csv", index=False, sep=";")
    shutil.make_archive(str(out / "import_cvat"), "zip", out / "cvat")
    print(f"\nFini : {out / 'import_cvat.zip'} (à importer dans CVAT au format YOLO 1.1), aperçus dans {out / 'apercus'}")


if __name__ == "__main__":
    main()
