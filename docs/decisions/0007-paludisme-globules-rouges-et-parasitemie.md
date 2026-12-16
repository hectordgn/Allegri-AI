# ADR-0007 : Paludisme : garder tous les globules rouges et mesurer la parasitémie

- **Statut** : Acceptée (résultats : test BBBC041 décevant, corrigé par ADR-0012)
- **Date** : décembre 2026 (consignée le 2026-12-15)
- **Liée à** : ADR-0002, ADR-0008

## Contexte
- Dans `mala.ipynb`, une grande partie des annotations de globules rouges a été supprimée, alors que ces cellules restent visibles sur les images.
- Le modèle a donc appris à **ne pas** les détecter (rappel = 0), ce qui rend la parasitémie impossible à calculer.
- **Données** : BBBC041 (*P. vivax*, coloration Giemsa, CC BY-NC-SA 3.0).

## Options envisagées
1. Garder le modèle existant : il ne permet aucun calcul de parasitémie.
2. **Réentraîner avec toutes les cellules**, en compensant la rareté des stades parasitaires autrement qu'en supprimant des annotations.

## Décision
`entrainement/train_palu_kaggle.ipynb` (et sa version Colab) :
- **7 classes** : globule rouge, leucocyte, anneau, trophozoïte, schizonte, gamétocyte, « difficile ».
- **Découpage officiel** : `training.json` est réparti 85/15 entre entraînement et validation, et `test.json` sert de test.
- Les tuiles qui contiennent un stade rare (anneau, schizonte, gamétocyte) sont **dupliquées deux fois**.
- **Modèle** : YOLO11s, 50 epochs avec une patience de 15.
- **Mesures** :
  - mAP, précision et rappel par classe ;
  - **parasitémie par image**, soit parasites / (parasites + globules rouges), avec l'erreur moyenne, la corrélation et le diagnostic « infecté / non infecté ».

## Preuves
D'après les logs Kaggle :
- **Images** : 1 027 en entraînement, 181 en validation, 120 en test. Cela donne 4 108 tuiles d'entraînement, plus 2 334 copies.
- **Déséquilibre** : les globules rouges représentent environ 97 % des objets.
- **Le test ne ressemble pas à l'entraînement** : les anneaux font environ 56 % des parasites du test, contre 16 % en entraînement.
- **Le test contient très peu de certaines classes** : 0 leucocyte, 11 schizontes et 12 gamétocytes.
- **Après une epoch** : mAP50 de validation de 0,475.

## Conséquences
- Le score de test sera sans doute plus bas que celui de validation : c'est le jeu de données qui veut ça.
- Il reste à chercher des données *P. falciparum*, l'espèce majoritaire en France, et des frottis de l'hôpital.

## Résultat (2026-12-16)
Exécution Kaggle avec ses sorties : [`executions/2026-12-15_train_palu_kaggle.ipynb`](../../executions/2026-12-15_train_palu_kaggle.ipynb).

- **Test BBBC041** : mAP50 de 0,37 (contre 0,80 en validation) ; la v1 relancée sur Colab donne 0,378.
- **Parasitémie** : moyenne de 3,0 % prédite pour 5,7 % annotée, corrélation de 0,30, et 91/115 images infectées détectées.
- **Cause** : les images de test sont plus grises et moins saturées, et 81 % des anneaux y sont pris pour des globules sains.
- **Suite** : voir ADR-0012.
