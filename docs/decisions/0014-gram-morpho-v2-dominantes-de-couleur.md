# ADR-0014 : Gram morpho v2 : entraîner avec des dominantes de couleur, sans rotation de teinte

- **Statut** : Proposée (notebook prêt et testé à vide, entraînement à lancer)
- **Date** : 2026-12-16
- **Liée à** : ADR-0004, ADR-0009, ADR-0010, ADR-0012

## Contexte
- **Sur nos 18 photos**, le modèle Gram morphologique passe de 9 à 16 bonnes lames quand on recolore les photos vers les couleurs de figshare (ADR-0010).
- **Pour le paludisme**, l'entraînement avec des couleurs variées a nettement amélioré le résultat sur un test de couleur différente (ADR-0012).
- **Au Gram, la couleur porte l'information** (violet pour Gram+, rose pour Gram−). On ne peut donc pas faire tourner la teinte au hasard comme pour le paludisme.

## Options envisagées
1. Garder la recoloration au moment de la prédiction seulement (ADR-0010).
2. **Entraîner avec des « autres caméras »** : dominante de couleur sur les axes a et b du Lab (balance des blancs), luminosité, contraste et saturation tirés au hasard, mais sans rotation de teinte.
3. Séparer les deux colorants (Macenko, Vahadane) : plus complexe, à garder pour plus tard.

## Décision proposée
`entrainement/train_morpho_v2_kaggle.ipynb` :
- **Copies de couleur** : 35 % des tuiles d'entraînement avec bactéries reçoivent une copie avec une autre dominante de couleur (a ± 5, b ± 6), une saturation de ×0,6 à ×1,25, et une luminosité et un contraste modifiés.
- **Calcul** : *GPU T4 x2*, avec un seul GPU utilisé par défaut (`DEUX_GPU = True` pour les deux), et une vérification du GPU dès le début. L'entraînement s'arrête de lui-même au bout de 9 h en gardant le meilleur modèle, pour que l'évaluation finisse avant la limite de 12 h de Kaggle.
- **Patience portée à 25**, et les deux poids sont gardés : `best_morpho.pt` et `last_morpho.pt` (ADR-0009).

## Preuves
Aucune pour l'instant. Le notebook a été testé à vide sur des données factices.

## Conséquences
- **Comparaison à faire** sur nos 18 photos, entre la morpho v1 (époque 32) et la morpho v2, avec et sans recoloration.
- **Risque** : une dominante trop forte pourrait rapprocher le rose du violet, et donc nuire à la séparation Gram+ / Gram−. C'est pour cela que les bornes ont été gardées modestes.
