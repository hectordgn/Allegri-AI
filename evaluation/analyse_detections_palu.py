"""Essais de post-traitement du détecteur paludisme sur les détections brutes exportées par
palu_predictions_kaggle.ipynb (detections_brutes.json.gz).

Pour chaque modèle et chaque façon de prédire, on essaie une grille de réglages :
  - seuil de confiance des globules rouges, seuil des parasites (tous stades confondus) ;
  - fusion des parasites qui se recouvrent (une même cellule classée anneau ET trophozoïte compte deux fois) ;
  - suppression du globule rouge qui recouvre un parasite (cellule infectée comptée deux fois).
Les réglages sont choisis sur la VALIDATION (plus petite erreur de parasitémie) ; le test ne sert qu'à mesurer.

Usage : python analyse_detections_palu.py detections_brutes.json.gz dossier_sortie
"""
import gzip
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RBC, PARASITES, DIFFICILE = 0, (2, 3, 4, 5), 6


def iou_matrix(a, b):
    """IoU entre deux listes de boîtes xyxy (tableaux n×4 et m×4)."""
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)))
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    aa = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1]); ab = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])
    return inter / (aa[:, None] + ab[None, :] - inter + 1e-9)


def nms_agnostique(boxes, scores, seuil):
    ordre, garde = np.argsort(-scores), []
    while len(ordre):
        i = ordre[0]; garde.append(i)
        if len(ordre) == 1:
            break
        iou = iou_matrix(boxes[i:i + 1], boxes[ordre[1:]])[0]
        ordre = ordre[1:][iou < seuil]
    return np.array(garde, dtype=int)


def post_traiter(dets, t_rbc, t_par, fusion_parasites, retirer_globule_infecte):
    d = np.array(dets, dtype=float).reshape(-1, 6)
    cls, conf, xy = d[:, 0].astype(int), d[:, 1], d[:, 2:]
    rbc = xy[(cls == RBC) & (conf >= t_rbc)]
    mpar = np.isin(cls, PARASITES) & (conf >= t_par)
    par, par_conf = xy[mpar], conf[mpar]
    if fusion_parasites and len(par):
        k = nms_agnostique(par, par_conf, 0.5)
        par = par[k]
    if retirer_globule_infecte and len(par) and len(rbc):
        rbc = rbc[iou_matrix(rbc, par).max(1) < 0.5]
    return rbc, par


def parasitemie(n_rbc, n_par):
    return n_par / (n_par + n_rbc) if (n_par + n_rbc) else np.nan


def evaluer(dets_par_image, verite, split, reglage):
    lignes, tp, fp, fn = [], 0, 0, 0
    for cle, v in verite.items():
        if v["split"] != split:
            continue
        g = np.array(v["boites"], dtype=float).reshape(-1, 5)
        g_rbc, g_par = (g[:, 0] == RBC).sum(), np.isin(g[:, 0], PARASITES).sum()
        g_par_xy = g[np.isin(g[:, 0], PARASITES), 1:]
        g_ign_xy = g[g[:, 0] == DIFFICILE, 1:]
        rbc, par = post_traiter(dets_par_image.get(cle, []), *reglage)
        # appariement parasites prédits / annotés (IoU ≥ 0,5) ; une prédiction sur une cellule « difficile » est ignorée
        if len(par):
            iou = iou_matrix(par, g_par_xy) if len(g_par_xy) else np.zeros((len(par), 0))
            vrai = iou.max(1) >= 0.5 if iou.shape[1] else np.zeros(len(par), bool)
            ign = (iou_matrix(par, g_ign_xy).max(1) >= 0.5) if len(g_ign_xy) else np.zeros(len(par), bool)
            tp_i = int(vrai.sum()); fp_i = int((~vrai & ~ign).sum())
            trouves = int((iou.max(0) >= 0.5).sum()) if iou.shape[1] else 0
        else:
            tp_i, fp_i, trouves = 0, 0, 0
        tp += tp_i; fp += fp_i; fn += int(g_par) - trouves
        lignes.append(dict(image=cle, globules_vrais=int(g_rbc), globules_predits=len(rbc), parasites_vrais=int(g_par),
                           parasites_predits=len(par), faux_parasites=fp_i,
                           parasitemie_vraie=parasitemie(g_rbc, g_par), parasitemie_predite=parasitemie(len(rbc), len(par))))
    t = pd.DataFrame(lignes)
    ok = t.dropna(subset=["parasitemie_vraie", "parasitemie_predite"])
    inf = t.parasites_vrais > 0
    return t, dict(
        images=len(t),
        erreur_parasitemie_pts=100 * float((ok.parasitemie_predite - ok.parasitemie_vraie).abs().mean()),
        biais_parasitemie_pts=100 * float((ok.parasitemie_predite - ok.parasitemie_vraie).mean()),
        correlation=float(ok[["parasitemie_vraie", "parasitemie_predite"]].corr().iloc[0, 1]) if len(ok) > 2 else np.nan,
        infectees_detectees=f"{int((t.parasites_predits[inf] > 0).sum())}/{int(inf.sum())}",
        saines_dites_saines=f"{int((t.parasites_predits[~inf] == 0).sum())}/{int((~inf).sum())}",
        faux_parasites_par_image=float(t.faux_parasites.mean()),
        rappel_parasites=tp_rate(tp, fn), precision_parasites=tp / (tp + fp) if tp + fp else np.nan,
        globules_predits_sur_vrais=float(t.globules_predits.sum() / max(1, t.globules_vrais.sum())),
        parasites_predits_sur_vrais=float(t.parasites_predits.sum() / max(1, t.parasites_vrais.sum())))


def tp_rate(tp, fn):
    return tp / (tp + fn) if tp + fn else np.nan


def main(chemin, sortie):
    sortie = Path(sortie); sortie.mkdir(parents=True, exist_ok=True)
    d = json.load(gzip.open(chemin, "rt", encoding="utf-8"))
    verite, resultats = d["verite"], []
    grille = list(itertools.product(np.round(np.arange(0.15, 0.71, 0.05), 2), np.round(np.arange(0.1, 0.81, 0.05), 2),
                                    (False, True), (False, True)))
    for nom, dets in d["detections"].items():
        if nom.endswith("sahi1024"):           # référence : réglages d'origine (0,25 partout, aucun post-traitement)
            for split in ("val", "test"):
                resultats.append(dict(variante=nom, reglage="origine (0,25)", split=split,
                                      **evaluer(dets, verite, split, (0.25, 0.25, False, False))[1]))
            continue
        val = []
        for reglage in grille:
            val.append((evaluer(dets, verite, "val", reglage)[1]["erreur_parasitemie_pts"], reglage))
        meilleur = min(val, key=lambda x: x[0])[1]
        for etiquette, reglage in (("origine (0,25)", (0.25, 0.25, False, False)), ("choisi sur validation", meilleur)):
            for split in ("val", "test"):
                t, m = evaluer(dets, verite, split, reglage)
                resultats.append(dict(variante=nom, reglage=etiquette, seuil_globules=reglage[0], seuil_parasites=reglage[1],
                                      fusion_parasites=reglage[2], retirer_globule_infecte=reglage[3], split=split, **m))
                if etiquette != "origine (0,25)" and split == "test":
                    t.to_csv(sortie / f"test_par_image_{nom.replace('|', '_')}.csv", index=False)
    r = pd.DataFrame(resultats)
    r.to_csv(sortie / "essais_post_traitement.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(r[r.split == "test"].round(3).to_string(index=False))
    return r


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
