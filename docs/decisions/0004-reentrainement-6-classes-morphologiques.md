# ADR-0004 : Réentraîner en 6 classes morphologiques (YOLO11s, figshare)

- **Statut** : Acceptée (premier entraînement fait le 2026-12-15)
- **Date** : décembre 2026 (consignée le 2026-12-15)
- **Liée à** : ADR-0002, ADR-0008, ADR-0009, ADR-0010

## Contexte
- **Jeu figshare** : *An annotated dataset of gram stains from positive blood cultures*, DOI 10.6084/m9.figshare.26004610, CC BY 4.0. Il compte 505 images et 7 528 annotations. L'espèce est déduite du nom de fichier, pour 57 espèces.
- Distinguer 57 espèces au Gram n'a pas de sens biologique, et nos espèces absentes ne seraient jamais reconnues.
- **Contraintes** : pas de GPU en local, une cible Raspberry Pi 5.

## Options envisagées
1. Garder 57 espèces : écarté (invisible au microscope, voir ADR-0002).
2. 4 catégories (cocci et bacilles, chacun Gram+ ou Gram−) : simple, mais on perd la distinction entre amas et chaînettes, utile au clinicien.
3. **6 classes morphologiques**, avec une classe déduite du genre de chaque image.

## Décision
- **Classes** : cocci Gram+ en amas, cocci Gram+ en chaînettes, bacille Gram+, bacille Gram−, cocci Gram−, levure.
- **Cas particuliers de rattachement** : *Gemella* et *Parvimonas* vont en chaînettes (choix de l'équipe), et *Abiotrophia* en cocci Gram+ en chaînettes.
- **Modèle** : YOLO11s (léger, en vue du Raspberry Pi).
- **Tuiles** : 1024 px à pleine résolution, avec un chevauchement de 256 px. On garde 15 % de tuiles vides comme fond, et 30 % de tuiles sont dupliquées avec un flou.
- **Augmentations** : couleur (h 0,03, s 0,6, v 0,4), rotations jusqu'à 180°, retournements, échelle ±0,5.
- **Entraînement** : 80 epochs avec une patience de 20, lots de 8. Notebook : `entrainement/train_morpho_kaggle.ipynb`.

## Preuves
Exécution Kaggle avec ses sorties : [`executions/2026-12-15_train_morpho_kaggle.ipynb`](../../executions/2026-12-15_train_morpho_kaggle.ipynb).

Fichiers dans `allegri_resultats.zip` (`metrics.json`, `test_map_par_classe.csv`, `test_par_lame.csv`, `train/results.csv`).
- **Déroulé** : arrêt anticipé à l'epoch 32 ; le fichier `best_morpho.pt` correspond à l'epoch 12 (voir ADR-0009).
- **Sur les tuiles de test figshare** : mAP50 de 0,685 et mAP50-95 de 0,481. Par classe, le mAP50 vaut 0,80 pour les bacilles Gram−, 0,74 pour les bacilles Gram+, 0,72 pour les chaînettes, 0,71 pour les cocci Gram−, 0,62 pour les amas et 0,54 pour les levures.
- **Sur les lames de test figshare : 71 sur 93.** Détail par classe : bacilles Gram− 28/29, bacilles Gram+ 13/17, chaînettes 16/23, amas 5/8, levures 9/14, cocci Gram− 0/2.
- **Sur nos 18 photos** (`resultats_ameliorations/eval_nouveau_modele/comparaison_ancien_nouveau_v2.csv`) :
  - epoch 12 : 6 à 8 lames correctes ;
  - epoch 32 : 9 à l'échelle d'origine, 8 à ×1,5 ;
  - ancien modèle à ×1,5 : 13, dont 3 *Klebsiella* trompeuses.

## Conséquences
- **Le modèle a bien appris sur figshare, mais il se transfère mal à nos photos.** Sur les vignettes, il trouve bien les bactéries ; l'erreur porte sur la couleur. Par exemple, les bacilles d'*E. coli* 0020 sont violet-bleu, de la même teinte que les streptocoques (−61), et sont classés Gram+ ou chaînettes.
- Il faut rapprocher nos photos du jeu d'entraînement (ADR-0010) et ajouter d'autres données (ADR-0011, ADR-0006).
