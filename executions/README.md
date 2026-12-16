# Notebooks exécutés

Les notebooks de `entrainement/` et `evaluation/` sont les **sources** : ils sont versionnés sans leurs sorties.
Ce dossier contient leurs **copies exécutées sur Kaggle**, avec toutes les sorties (logs d'entraînement, tableaux de
résultats). C'est la preuve qu'ils ont tourné et de ce qu'ils ont produit.

**Pour en ajouter**
1. Sur Kaggle, lancer `evaluation/recuperer_notebooks_executes_kaggle.ipynb`, avec en entrée les notebooks à archiver
   (*+ Add Input*), sans GPU.
2. Télécharger `notebooks_executes.zip` et copier ici les `.ipynb`, renommés `AAAA-MM-JJ_<notebook source>.ipynb`.
3. Compléter le tableau ci-dessous (date, notebook source, identifiant Kaggle, résultat principal).

Ces copies ne contiennent que des données publiques (figshare, BBBC041, NIH, MP-IDB) : **jamais de photos de l'hôpital**.

| Date | Copie exécutée | Notebook source | Version Kaggle | Résultat principal |
|---|---|---|---|---|
| 2026-12-15 | [`2026-12-15_train_morpho_kaggle.ipynb`](2026-12-15_train_morpho_kaggle.ipynb) | `entrainement/train_morpho_kaggle.ipynb` (Gram morpho v1) | [notebook5d150d4ebc](https://www.kaggle.com/code/hectordgn/notebook5d150d4ebc) | 2 h 35 ; tuiles de test mAP50 0,685 ; 71/93 lames de test figshare bien classées |
| 2026-12-15 | [`2026-12-15_train_palu_kaggle.ipynb`](2026-12-15_train_palu_kaggle.ipynb) | `entrainement/train_palu_kaggle.ipynb` (paludisme v1) | [notebook9983f2fdee](https://www.kaggle.com/code/hectordgn/notebook9983f2fdee) | 2 h 49, 50 epochs ; test BBBC041 mAP50 0,370, parasitémie corrélée à 0,30 |
| 2026-12-16 | [`2026-12-16_train_palu_v2_kaggle.ipynb`](2026-12-16_train_palu_v2_kaggle.ipynb) | `entrainement/train_palu_v2_kaggle.ipynb` (paludisme v2, version d'avant l'ajout du contrôle du GPU) | [notebook0ac804a1f6](https://www.kaggle.com/code/hectordgn/notebook0ac804a1f6) | 3 h 23, 53 epochs ; 110/115 images infectées détectées, corrélation 0,61 |
| 2026-12-16 | [`2026-12-16_palu_detections_brutes_kaggle.ipynb`](2026-12-16_palu_detections_brutes_kaggle.ipynb) | première version de `evaluation/evaluation_palu_kaggle.ipynb` (détections brutes seulement) | [notebook353c3dc7b6](https://www.kaggle.com/code/hectordgn/notebook353c3dc7b6) | 9 min ; détections v1 et v2 sur 181 images de validation et 120 de test |

Les liens Kaggle ne s'ouvrent pour les autres que si la version est rendue publique (*Share → Public*).
