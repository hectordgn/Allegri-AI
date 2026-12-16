# Journal des décisions (ADR)

Ce dossier explique **pourquoi** le projet ALLEGRI a pris chaque orientation technique, et ce qui a été écarté.
Il complète le README, qui dit *quoi* et *comment*.
Chaque fichier traite d'une décision : contexte, options envisagées, décision, preuves (chiffres et fichiers),
conséquences et statut.

**Règles :**
- On n'efface pas une décision dépassée. On la passe en « Remplacée par ADR-xxxx » et on en écrit une nouvelle.
- Les chiffres viennent de fichiers de résultats dont le chemin est cité.
- Aucune image de patient, seulement des chiffres agrégés.
- Pour une nouvelle décision, copier `_modele.md` sous le numéro suivant.

**Statuts :**
- *Acceptée* : appliquée dans le code.
- *Proposée* : à valider.
- *Expérimentale* : testée, pas encore adoptée.
- *Remplacée* : abandonnée au profit d'une autre décision.

| N° | Décision | Statut |
|---|---|---|
| [0001](0001-evaluer-par-lame-en-classe-morphologique.md) | Évaluer par lame entière, en classe morphologique | Acceptée |
| [0002](0002-decoupage-par-image-d-origine.md) | Corriger la fuite de données : découpage par image d'origine | Acceptée |
| [0003](0003-agrandissement-x1-5-a-l-inference.md) | Agrandir les photos ×1,5 avant l'inférence (ancien modèle) | Acceptée |
| [0004](0004-reentrainement-6-classes-morphologiques.md) | Réentraîner en 6 classes morphologiques (YOLO11s, figshare) | Acceptée |
| [0005](0005-photos-hopital-test-seulement.md) | Photos de l'hôpital : test seulement, jamais en ligne | Acceptée |
| [0006](0006-pre-annotation-automatique.md) | Pré-annoter automatiquement, avec validation humaine obligatoire | Acceptée |
| [0007](0007-paludisme-globules-rouges-et-parasitemie.md) | Paludisme : garder tous les globules rouges, mesurer la parasitémie | Acceptée |
| [0008](0008-calcul-kaggle-commit-deux-gpu.md) | Calcul : Kaggle en mode Commit, deux GPU avec repli automatique | Acceptée |
| [0009](0009-choix-des-poids-et-arret-anticipe.md) | Choix des poids : l'arrêt anticipé sur le mAP50-95 est à revoir | Proposée |
| [0010](0010-recoloration-vers-figshare.md) | Recolorer nos photos vers les couleurs de figshare | Expérimentale |
| [0011](0011-autres-jeux-d-entrainement.md) | Élargir l'entraînement à d'autres jeux publics | Proposée |
| [0012](0012-paludisme-v2-couleurs-variees.md) | Paludisme v2 : entraîner avec des couleurs variées et une couleur normalisée | Acceptée |
| [0013](0013-paludisme-falciparum-nih-mpidb.md) | Paludisme : ajouter des données *P. falciparum* (NIH) et tester sur MP-IDB | Proposée |
| [0014](0014-gram-morpho-v2-dominantes-de-couleur.md) | Gram morpho v2 : entraîner avec des dominantes de couleur, sans rotation de teinte | Proposée |
