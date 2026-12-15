# ADR-0009 : Choix des poids : l'arrêt anticipé sur le mAP50-95 est à revoir

- **Statut** : Proposée
- **Date** : 2026-12-15
- **Liée à** : ADR-0004

## Contexte
- Ultralytics 8.3.235 choisit le « meilleur » modèle (`best.pt`) et déclenche l'arrêt anticipé **sur le seul mAP50-95**.
- Lors du premier entraînement Gram, le mAP50-95 de validation a atteint un pic isolé à l'epoch 12 (0,452), alors que la perte de validation y était anormalement basse.
- Le mAP50 a continué de monter, jusqu'à 0,829 à l'epoch 26, mais le mAP50-95 n'a plus dépassé 0,452. L'entraînement s'est donc arrêté à l'epoch 32 (patience de 20), sur 80 prévues.

## Options envisagées
1. Garder `best.pt` (epoch 12) tel quel.
2. Prendre `last.pt` (epoch 32) : il fait mieux sur nos photos (9 lames contre 6 à l'échelle d'origine). Mais **choisir les poids d'après nos 18 photos revient à régler le modèle sur le jeu de test**.
3. **Pour les prochains entraînements**, rendre la sélection plus stable :
   - une patience plus longue (40) ou pas d'arrêt anticipé ;
   - le choix sur la moyenne de plusieurs epochs, ou sur un critère qui inclut le mAP50 ;
   - une décision prise **sur la validation figshare**, jamais sur nos photos.

## Décision proposée
Option 3 au prochain entraînement. D'ici là, on donne les résultats des deux poids et on signale le biais.

## Preuves
`allegri_resultats.zip`, fichier `train/results.csv`.
