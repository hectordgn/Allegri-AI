# ADR-0012 : Paludisme v2 : entraîner avec des couleurs variées et une couleur normalisée

- **Statut** : Acceptée
- **Date** : 2026-12-16
- **Liée à** : ADR-0007, ADR-0010, ADR-0013

## Contexte
- **Le modèle v1 (ADR-0007) s'effondre sur le test officiel de BBBC041** :
  - mAP50 de 0,80 en validation, mais de 0,37 en test ;
  - la v1 relancée sur Colab donne le même résultat (0,378), donc ce n'est pas un accident de Kaggle.
- **Le défaut principal** : 81 % des anneaux du test sont classés comme globules rouges sains (matrice de confusion), et la parasitémie est sous-estimée de moitié.
- **La cause** : les images de test n'ont pas la même couleur que celles d'entraînement. Elles sont plus grises et plus sombres (luminosité Lab de 67 contre 81), avec une saturation environ deux fois plus faible. C'est le même problème que pour le Gram (ADR-0010).

## Options envisagées
1. Recolorer seulement au moment de la prédiction (comme ADR-0010), sans réentraîner.
2. **Réentraîner avec des couleurs variées** pour rendre le modèle moins sensible à la coloration et à la caméra.
3. Annoter des images du test : impossible sans fausser le test.

## Décision
`entrainement/train_palu_v2_kaggle.ipynb` :
- **Couleur normalisée (Reinhard)** vers une référence calculée sur les seules images d'entraînement. Elle est enregistrée dans `reference_couleur.json`.
- **Copies aux couleurs variées** : 35 % des tuiles d'entraînement reçoivent une copie avec une saturation, une teinte, un contraste et une luminosité tirés au hasard. Les variations vont dans les deux sens, et leurs bornes n'ont pas été réglées sur les chiffres du test.
- Les copies des stades rares reçoivent chacune une couleur différente.
- Les augmentations de couleur d'Ultralytics sont remises à leurs valeurs par défaut.
- 60 epochs avec une patience de 20.

## Preuves
Exécutions Kaggle avec leurs sorties : [`executions/2026-12-16_train_palu_v2_kaggle.ipynb`](../../executions/2026-12-16_train_palu_v2_kaggle.ipynb) et [`executions/2026-12-16_palu_detections_brutes_kaggle.ipynb`](../../executions/2026-12-16_palu_detections_brutes_kaggle.ipynb).

À refaire avec `evaluation/evaluation_palu_kaggle.ipynb` (données publiques), dont le rapport va dans `evaluation/rapports/`.

`resultats_ameliorations/palu/` : `comparaison_test_v2.csv`, `test_parasitemie_v1.csv`, `test_parasitemie_v2_brut.csv`, `test_par_classe_v1.csv`, `test_par_classe_v2_brut.csv`.

Test officiel BBBC041 (120 images), images d'origine, SAHI avec un seuil de 0,25 :

| | v1 | v2 |
|---|---|---|
| Images infectées détectées | 91/115 | 110/115 |
| Anneaux retrouvés (rappel) | 23 % | 48 % |
| Parasitémie moyenne (annotée : 5,7 %) | 3,0 % | 5,6 % |
| Erreur moyenne de parasitémie | 3,4 points | 2,5 points |
| Corrélation prédite / annotée | 0,30 | 0,61 |
| Images avec plus de 5 points d'erreur | 27 | 17 |
| mAP50 des tuiles | 0,37 | 0,39 |

- **Entraînement de la v2** : 53 epochs en 3 h 03 (arrêt anticipé), meilleure epoch 33, mAP50 de validation 0,78.
- **Normaliser aussi les images de test** n'apporte pas de gain net sur ce test : corrélation 0,48 contre 0,61, mais erreur médiane 1,5 point contre 1,8. Le gain vient surtout de l'entraînement.
- **Pourquoi le mAP bouge peu** : il fait la moyenne de classes très rares au test (11 schizontes, 12 gamétocytes), dont le score varie beaucoup d'un entraînement à l'autre. Il compte aussi comme erreurs les confusions entre stades, qui ne changent pas la parasitémie.

### Seuils et post-traitements choisis sur la validation (2026-12-16)
`resultats_ameliorations/palu/essais_post_traitement_v1_v2.csv` (détections brutes exportées sur Kaggle).
- **Les détections brutes redonnent exactement les chiffres des notebooks d'entraînement** : v2 à 110/115 avec une corrélation de 0,61, v1 à 91/115 avec 0,30.
- **Choisir les seuils et les post-traitements sur la validation n'aide pas** :
  - pour la v2 sur l'image entière, l'erreur de parasitémie passe de 2,9 à 2,7 points, mais la corrélation reste autour de 0,56 et les fausses alertes ne baissent pas (3 images saines sur 5 restent bien classées) ;
  - le réglage d'origine (tuiles SAHI, seuil de 0,25) reste le meilleur.
- **Pourquoi** : la validation a les couleurs de l'entraînement, pas celles du test. Des seuils réglés sur elle ne se transposent pas.
- **Conséquence** : pour régler les seuils, il faudra des images du domaine visé, donc des frottis de l'hôpital.
- **Image entière ou tuiles** : faire tourner le modèle sur l'image entière, avec ou sans augmentation au moment du test (TTA), est moins bon que les tuiles SAHI (89 à 97 images infectées détectées sur 115, contre 110).

## Réserves
- **La v2 détecte trop de parasites** :
  - 416 détectés pour 303 annotés ;
  - 3 des 5 images saines du test ont au moins un faux parasite ;
  - elle compte aussi trop de globules rouges (7 151 pour 5 614). La parasitémie moyenne est donc juste en partie parce que les deux erreurs s'annulent.
- **On ne peut pas mesurer correctement les fausses alertes** : le test ne contient que 5 images saines.
- **Une seule v2 entraînée** : la hausse du rappel des anneaux (22–23 % sur les deux v1, 48 % pour la v2) dépasse cependant largement les écarts entre entraînements.
- **On reste sur *P. vivax*** : voir ADR-0013.

## Conséquences
- La v2 remplace la v1 comme modèle paludisme de référence.
- Choisir les seuils sur la validation n'a rien apporté (voir plus haut). Le calcul est refait par `evaluation/evaluation_palu_kaggle.ipynb` (section 6).
- Sur des images d'un autre laboratoire, normaliser la couleur au moment de la prédiction (voir ADR-0013, MP-IDB).
