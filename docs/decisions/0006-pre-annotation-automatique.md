# ADR-0006 : Pré-annoter automatiquement, avec validation humaine obligatoire

- **Statut** : Acceptée (correction dans CVAT à faire)
- **Date** : 2026-12-15
- **Liée à** : ADR-0001, ADR-0005

## Contexte
Sans boîtes sur nos photos, on ne peut pas mesurer la détection (mAP), ni affiner un modèle sur nos images. Annoter à la main de zéro est long.

## Options envisagées
1. Tout annoter à la main dans CVAT.
2. **Proposer des boîtes automatiquement**, puis les corriger à la main.

## Décision
`preannoter.py` produit des boîtes au format CVAT « YOLO 1.1 » :
- **Boîtes de l'ancien modèle** : image agrandie ×1,5, confiance ≥ 0,2. On **retire celles posées sur des objets très sombres** (luminosité Lab < 75, des débris).
- **Boîtes trouvées par la couleur** :
  - petits objets roses et compacts sur les lames Gram−, **sauf *E. coli***, dont le fond rose donne surtout de fausses détections ;
  - petits objets violet foncé sur les lames Gram+ ;
  - les grandes zones violettes (leucocytes) sont exclues.
- **Classe** : celle du dossier de la lame.
- **Correction humaine obligatoire**, idéalement validée par un biologiste, avant toute utilisation comme vérité terrain.

## Preuves
- **v1** : 206 boîtes, celles du modèle seulement. **v2** : 657 boîtes.
- Vérification à l'œil sur des vignettes, sans mesure :
  - streptocoques, *Listeria*, *Corynebacterium* : la plupart des boîtes sont justes ;
  - *Klebsiella* : environ la moitié des ajouts sont justes ;
  - *Bacteroides* et staphylocoques : peu de boîtes.

## Conséquences
- Corriger dans CVAT : il suffit d'annoter une seule des 3 photos *Klebsiella* (même champ) et de recopier ses boîtes sur les deux autres.
- Après correction, on pourra calculer un mAP sur nos photos, avec un vrai jeu de test.
