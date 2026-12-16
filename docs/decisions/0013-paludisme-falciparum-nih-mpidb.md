# ADR-0013 : Paludisme : ajouter des données *P. falciparum* (NIH) et tester sur MP-IDB

- **Statut** : Proposée (notebook prêt et testé à vide, entraînement à lancer)
- **Date** : 2026-12-16
- **Liée à** : ADR-0007, ADR-0011, ADR-0012

## Contexte
- **BBBC041 ne contient que du *P. vivax*.** En France, le paludisme d'importation est surtout à *P. falciparum*, dont le sang périphérique montre presque uniquement des anneaux.
- **Test externe :**
  - **MP-IDB** : base publique du CHUV de Lausanne, 4 espèces, licence MIT, 2592 × 1944 px. Sa partie *falciparum* compte 104 images et 1 297 parasites annotés, dont 1 230 anneaux.
  - Les modèles v1 et v2 y ont été testés à une échelle de 0,55. Cette échelle a été choisie sans regarder les parasites annotés : c'est celle à laquelle la v2 reconnaît le plus de globules rouges.

## Preuves (MP-IDB *falciparum*)
À refaire avec `evaluation/evaluation_palu_kaggle.ipynb` (section 7).

`resultats_ameliorations/palu/mpidb_falciparum_v1_v2.csv`, seuil de 0,25 sur les parasites :

| Modèle | Images avec au moins un parasite détecté | Parasites retrouvés | Détections justes |
|---|---|---|---|
| v1, images d'origine | 30/104 | 51/1 297 (4 %) | 66 % |
| v2, images d'origine | 14/104 | 7/1 297 (0,5 %) | 31 % |
| **v2, couleur normalisée** | **86/104** | **412/1 297 (32 %)** | **70 %** |

- **Sur les images d'origine, la v2 voit les globules mais pas les parasites** : 596 des 1 297 parasites tombent dans une boîte « globule rouge sain », et 654 dans aucune boîte.
- **La normalisation de couleur au moment de la prédiction** change tout sur ce laboratoire inconnu, contrairement au test BBBC041 (ADR-0012).
- **Limites :**
  - MP-IDB ne contient aucune image saine, donc on ne peut pas y mesurer les fausses alertes ;
  - une partie des parasites non retrouvés peut venir de la différence d'espèce, une autre de la couleur.

## Options envisagées
1. Garder BBBC041 seul et normaliser la couleur : 32 % des parasites *falciparum* retrouvés, c'est insuffisant.
2. **Ajouter un jeu *falciparum* annoté en boîtes** :
   - **NIH-NLM ThinBloodSmearsPf** : Chittagong, Bangladesh, 965 photos de 193 patients, dont 45 non infectés ([Kassim et al. 2021](https://doi.org/10.1109/jbhi.2020.3034863)) ;
   - avec les **boîtes COCO de MIRA** ([Wilm et al. 2025](https://doi.org/10.59275/j.melba.2025-46d9), [Zenodo](https://doi.org/10.5281/zenodo.17514694)), sous licence Apache-2.0. Mention obligatoire : « Courtesy of the U.S. National Library of Medicine » ;
   - les classes sont : sain, infecté, leucocyte, ambigu. Il y a 7 947 cellules infectées et 19 592 ambiguës ;
   - les photos font 5312 × 2988 px, et un globule y mesure environ 125 px de large.
3. Annoter nous-mêmes des frottis de l'hôpital : à faire plus tard, pour le test.

## Décision proposée
`entrainement/train_palu_v3_kaggle.ipynb` :
- **Entraînement sur deux sources** : BBBC041 (*vivax*) et NIH (*falciparum*).
- **4 classes** : globule sain, globule infecté (tous stades), leucocyte, incertain.
- **Mise à l'échelle** : les photos NIH sont redimensionnées pour que leurs globules aient la même taille que ceux de BBBC041.
- **Découpage NIH par patient** (70/15/15), stratifié selon que le patient est infecté ou non.
- **Couleur** : normalisée vers une référence calculée sur les deux sources, plus des copies aux couleurs variées.
- **Évaluation sur trois jeux jamais vus :**
  - le test BBBC041 ;
  - les patients NIH de test, dont des **patients non infectés**, pour enfin mesurer les fausses alertes ;
  - MP-IDB (4 espèces), sur images normalisées et brutes.
- **Seuils** : toutes les détections sont exportées, et les seuils sont choisis sur la validation, hors de Kaggle.
- **Calcul** : *GPU T4 x2*, un seul GPU utilisé par défaut (`DEUX_GPU = True` pour les deux), environ 8 h. L'entraînement s'arrête de lui-même au bout de 9 h en gardant le meilleur modèle.

## Conséquences
- On perd le stade parasitaire (anneau, trophozoïte, etc.), mais on garde ce qui compte pour la parasitémie : infecté ou non.
- La structure de l'archive NIH n'est pas documentée. Le patient est déduit du dossier de chaque photo ; si ça échoue, le notebook regroupe les photos par date de prise de vue, ce qui empêche toute fuite entre entraînement et test.
- **Ce modèle ne dira pas l'espèce.** Distinguer *falciparum* d'une autre espèce reste à traiter.
- **Il faudra toujours des frottis de l'hôpital** pour la validation finale.
