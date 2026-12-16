# ADR-0010 : Recolorer nos photos vers les couleurs de figshare

- **Statut** : Expérimentale (à confirmer sur de nouvelles photos)
- **Date** : 2026-12-15
- **Liée à** : ADR-0004, ADR-0005

## Contexte
- **Couleurs différentes** : les images figshare ont un fond presque blanc et neutre (luminosité Lab moyenne de 247). Les nôtres sont plus sombres (197) et tirent sur le violet.
- **Teinte des bactéries détectées** :
  - sur *E. coli* 0020 : −61, comme les streptocoques (−61) et *Listeria* (−64) ;
  - sur *E. coli* 0019, bien classé : −44, plus magenta.
- Un Gram− peut donc avoir la couleur d'un Gram+ sur nos photos.

## Options envisagées
1. **Recolorer avant l'analyse** :
   - normalisation de Reinhard : on aligne la moyenne et l'écart-type de chaque canal Lab sur ceux de figshare ;
   - ou une méthode qui sépare les deux colorants (Macenko, Vahadane).
2. Entraîner un modèle insensible à la couleur (augmentations de teinte plus fortes, autres jeux de données).
3. Mieux régler la prise de vue : balance des blancs sur un champ vide, exposition fixe.

## Décision
- **Reinhard testé**, avec une seule configuration, sans réglage.
- Gardé comme **option expérimentale**, pas encore activé par défaut.

## Preuves
À refaire, sur un PC de l'équipe, avec `evaluation/evaluation_gram_photos_hopital.ipynb` (chiffres agrégés dans `evaluation/rapports/`).

`resultats_ameliorations/eval_nouveau_modele/comparaison_ancien_nouveau_v2.csv` et `par_lame_seuil025_v2.csv`.

| Modèle (seuil 0,25) | 18 photos | Hors *Klebsiella* (15) |
|---|---|---|
| Ancien ×1,5 | 13 | 10 |
| Nouveau (epoch 32), photos d'origine | 9 | 9 |
| **Nouveau (epoch 32), photos recolorées** | **16** | **13** |

- Selon le seuil (0,15 à 0,35), on obtient 15 ou 16 lames sur 18.
- Sur *E. coli* 0020, les bacilles deviennent roses et sont classés Gram− avec une confiance de 0,65 à 0,81.

## Réserves
- Les 3 *Klebsiella* « justes » reposent encore sur un débris sombre.
- **La recoloration pousse vers le Gram−** : *Listeria* et *Corynebacterium* 0014 (bacilles Gram+) deviennent fausses. La correction dépend du contenu de chaque photo.
- On a testé une seule méthode, mais **sur les mêmes 18 photos**, sans test indépendant.

## Conséquences
- Ajouter la recoloration en option dans `tester_images.py` et `preannoter.py`.
- La valider sur de **nouvelles photos** avant de l'activer par défaut.
- Essayer ensuite une méthode qui sépare les deux colorants.
