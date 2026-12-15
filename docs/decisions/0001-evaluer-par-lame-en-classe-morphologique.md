# ADR-0001 : Évaluer par lame entière, en classe morphologique

- **Statut** : Acceptée
- **Date** : décembre 2026 (consignée le 2026-12-15)
- **Liée à** : ADR-0003, ADR-0004, ADR-0006

## Contexte
- Nos données de test sont **18 photos** prises à l'hôpital (caméra MikroCam sur l'oculaire, 2592×1944 px), rangées dans **9 dossiers d'espèces**. On connaît l'espèce de chaque lame (par la culture), mais **aucune bactérie n'est encadrée**.
- L'ancien modèle (`bestGramm.pt`) prédit 57 espèces. Sur nos photos, **l'espèce n'est jamais correcte et le genre ne l'est que sur 0 à 2 photos sur 18**.
- Trois de nos espèces (*S. pneumoniae*, *S. haemolyticus*, *B. fragilis*) ne font même pas partie de ses 57 classes.
- Une coloration de Gram montre une forme et une couleur, pas une espèce.

## Options envisagées
1. **Score par espèce ou par genre** : presque toujours nul, donc ça n'apprend rien. Écarté.
2. **mAP par boîte** : impossible sans boîtes annotées sur nos photos.
3. **Classe morphologique de la lame entière**, obtenue par un vote des détections : c'est ce que le biologiste lit au Gram.

## Décision
Le critère principal est **la bonne classe morphologique de la lame**, parmi 6 : cocci Gram+ en amas, cocci Gram+ en chaînettes, bacille Gram+, bacille Gram−, cocci Gram−, levure. La classe d'une détection de l'ancien modèle se déduit du genre. Chaque lame est classée par la **somme des confiances des détections ≥ 0,25**, et la classe qui a la somme la plus élevée l'emporte. Le genre est noté à titre indicatif.

## Preuves
- `resultats_ameliorations/inference_tests.csv` : 72 combinaisons (échelle × couleur × vote × seuil).
- Les 3 photos de *Klebsiella* (0002, 0003, 0004) montrent **le même champ** (corrélation entre images ≥ 0,998). Le jeu compte donc 16 champs indépendants, pas 18 : on donne les deux décomptes.

## Conséquences
- C'est une mesure grossière : sur 16 champs, un écart de 1 à 3 lames entre deux modèles reste dans le bruit.
- Une bonne réponse peut avoir une mauvaise raison. Sur *Klebsiella*, le vote est parfois juste grâce à des débris sombres. Il faut donc **toujours vérifier à l'œil sur des vignettes**.
- Pour mesurer vraiment la détection, il faut des boîtes sur nos photos (ADR-0006).
