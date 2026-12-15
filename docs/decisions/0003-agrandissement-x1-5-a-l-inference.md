# ADR-0003 : Agrandir les photos ×1,5 avant l'inférence (ancien modèle)

- **Statut** : Acceptée pour l'ancien modèle ; sans effet sur le nouveau
- **Date** : décembre 2026 (consignée le 2026-12-15)
- **Liée à** : ADR-0001, ADR-0004

## Contexte
Sur nos photos, les bactéries sont plus petites en pixels que dans le jeu figshare. Notre grossissement effectif est plus faible.

## Options envisagées
1. Ne rien changer.
2. Tester plusieurs facteurs (×0,5 à ×2) et une correction de couleur (*gray-world*), sans réentraîner.

## Décision
`tester_images.py` agrandit chaque image **×1,5 par défaut** (`--echelle`) avant l'analyse par tuiles.

## Preuves
Ancien modèle, lames dont la classe morphologique est correcte sur 18 (seuil 0,25), d'après `resultats_ameliorations/inference_tests.csv` et `effet_echelle.png` :

| ×0,5 | ×0,75 | ×1 | ×1,25 | ×1,5 | ×2 |
|---|---|---|---|---|---|
| 5 | 5 | 7 | 9 | **13** | 12 |

- De ×1 à ×1,5, on gagne 6 lames et on n'en perd aucune, quels que soient la méthode de vote et le seuil.
- Vérification à l'œil : les 3 *Klebsiella* « justes » à ×1,5 le sont à cause de débris sombres, et les bâtonnets roses restent ratés. Le gain réel est plutôt de 6 à 10 lames.
- La correction *gray-world* n'apporte rien pour la classe morphologique.

## Conséquences
- C'est utile pour l'ancien modèle seulement. Le nouveau modèle (ADR-0004), entraîné avec des variations d'échelle, ne gagne rien à ×1,5 : 9 lames à ×1, 8 à ×1,5.
- La vraie solution est d'aligner le grossissement à la prise de vue (objectif ×100 à immersion, même réglage à chaque fois).
