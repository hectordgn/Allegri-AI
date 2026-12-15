"""Détections brutes d'un modèle YOLO ALLEGRI sur nos photos, à plusieurs échelles (et couleurs).

Les photos sont rangées dans CAPTURES/<espèce>/<image>. Chaque image est agrandie ou réduite, découpée en tuiles de
1024 px (20 % de chevauchement), puis les détections (confiance >= 0,05) sont fusionnées (NMS) et ramenées aux
coordonnées d'origine. Le résultat est écrit au fur et à mesure dans un JSON {"scale=S|color=C|tta=T": {"espèce/image": [...]}},
utilisé par evaluer_nouveau_modele.py (--ancien-rawdets).

Réglages par variables d'environnement (PowerShell) :
  $env:ALLEGRI_CAPTURES = "CAPTURES"        # dossier des photos
  $env:ALLEGRI_WEIGHTS  = "bestGramm.pt"    # poids du modèle
  $env:ALLEGRI_RAWDETS  = "rawdets.json"    # fichier de sortie (complété s'il existe déjà)
  $env:ALLEGRI_SCALES   = "1.0,1.5"         # échelles (défaut 1.0,0.75,0.5)
  $env:ALLEGRI_COLORS   = "none"            # none et/ou grayworld (défaut les deux)
  $env:ALLEGRI_TTA      = "1"               # optionnel : augmentation au moment du test
  python evaluation/infer_variants.py
"""
import os, json, time, math
from pathlib import Path
import numpy as np
from PIL import Image
import torch, torchvision
from ultralytics import YOLO

CAPT = Path(os.environ["ALLEGRI_CAPTURES"])
WEIGHTS = os.environ["ALLEGRI_WEIGHTS"]
OUTJ = Path(os.environ["ALLEGRI_RAWDETS"])
SCALES = [float(s) for s in os.environ.get("ALLEGRI_SCALES", "1.0,0.75,0.5").split(",")]
COLORS = os.environ.get("ALLEGRI_COLORS", "none,grayworld").split(",")
TTA = os.environ.get("ALLEGRI_TTA") == "1"
PATCH, OVL = 1024, 0.2
torch.set_num_threads(os.cpu_count())

model = YOLO(WEIGHTS)
names = model.names

def grayworld(a):
    a = a.astype(np.float32)
    means = a.reshape(-1, 3).mean(0)
    a *= means.mean() / means
    return np.clip(a, 0, 255).astype(np.uint8)

def tiles(w, h):
    stride = int(PATCH * (1 - OVL))
    xs = list(range(0, max(w - PATCH, 0) + 1, stride)) or [0]
    ys = list(range(0, max(h - PATCH, 0) + 1, stride)) or [0]
    if xs[-1] + PATCH < w: xs.append(w - PATCH)
    if ys[-1] + PATCH < h: ys.append(h - PATCH)
    return [(x, y) for y in ys for x in xs]

done = json.load(open(OUTJ)) if OUTJ.exists() else {}
imgs = sorted(p for p in CAPT.rglob("*") if p.suffix.lower() in {".bmp", ".jpg", ".png", ".tif"})
t0 = time.time()
for color in COLORS:
    for s in SCALES:
        key = f"scale={s}|color={color}|tta={int(TTA)}"
        done.setdefault(key, {})
        for p in imgs:
            rel = f"{p.parent.name}/{p.name}"
            if rel in done[key]:
                continue
            a = np.asarray(Image.open(p).convert("RGB"))
            if color == "grayworld":
                a = grayworld(a)
            if s != 1.0:
                a = np.asarray(Image.fromarray(a).resize((round(a.shape[1] * s), round(a.shape[0] * s)), Image.BILINEAR))
            H, W = a.shape[:2]
            boxes, scores, clss = [], [], []
            for (x, y) in tiles(W, H):
                t = a[y:y + PATCH, x:x + PATCH]
                r = model.predict(t[:, :, ::-1].copy(), imgsz=PATCH, conf=0.05, iou=0.5, augment=TTA,
                                  max_det=300, verbose=False)[0]
                if len(r.boxes):
                    b = r.boxes.xyxy.cpu().numpy() + np.array([x, y, x, y])
                    boxes.append(b); scores.append(r.boxes.conf.cpu().numpy()); clss.append(r.boxes.cls.cpu().numpy())
            dets = []
            if boxes:
                B = torch.tensor(np.concatenate(boxes), dtype=torch.float32)
                S = torch.tensor(np.concatenate(scores), dtype=torch.float32)
                C = torch.tensor(np.concatenate(clss), dtype=torch.int64)
                keep = torchvision.ops.batched_nms(B, S, C, 0.5)
                for i in keep.tolist():
                    dets.append([names[int(C[i])], float(S[i])] + [float(v / s) for v in B[i].tolist()])
            done[key][rel] = dets
            json.dump(done, open(OUTJ, "w"))
            print(f"{key} {rel}: {len(dets)} détections ({time.time() - t0:.0f} s)", flush=True)
print("FINI", time.time() - t0)
