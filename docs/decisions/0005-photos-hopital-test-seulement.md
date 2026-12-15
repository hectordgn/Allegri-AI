# ADR-0005 : Photos de l'hôpital : test seulement, jamais en ligne

- **Statut** : Acceptée (à revoir quand nous aurons plus de photos)
- **Date** : décembre 2026 (consignée le 2026-12-15)
- **Liée à** : ADR-0006, ADR-0010

## Contexte
- Les photos de lames du CH de Saint-Denis sont des **données de santé**.
- Elles forment aussi notre seul jeu de test indépendant.

## Options envisagées
1. Les mettre dans l'entraînement dès maintenant : on perdrait tout test indépendant, et elles devraient partir sur Kaggle ou Colab.
2. **Les garder pour le test, en local**, et n'entraîner que sur des données publiques.

## Décision
- Les photos (`CAPTURES/`), les images annotées et les détections brutes restent **en local**. On ne les envoie **jamais sur Kaggle, Colab ou GitHub**.
- Pour les analyses de décembre 2026, des copies ont été traitées dans l'espace de travail cloud de l'assistant IA utilisé par l'équipe. Aucune n'a été publiée.
- Le `.gitignore` exclut :
  - `CAPTURES/`, les images (`.bmp`, `.jpg`, `.tif`), les archives et les poids ;
  - les sorties des scripts : `resultats*/`, `eval_*/`, `preannotations*/`, `rawdets*.json`.
- **Vérifier `git status` avant chaque commit.**

## Conséquences
- Le test est petit (16 champs). Il faut d'autres photos pour conclure.
- Quand on aura assez de lames, on pourra **affiner le modèle sur une partie d'entre elles**, en local ou sur un calcul validé avec l'hôpital, et **tester sur les autres**, en séparant par lame ou par patient. Cela demandera une nouvelle ADR, et l'accord de l'hôpital sur le lieu de calcul.
