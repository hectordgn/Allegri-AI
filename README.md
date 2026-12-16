# ALLEGRI : IA pour la lecture des colorations de Gram et des frottis sanguins

ALLEGRI est un outil d'aide à la lecture des lames de microscopie pour les laboratoires hospitaliers :

- **Coloration de Gram** (hémocultures positives) : détection et identification des bactéries et levures ;
- **Frottis sanguin** : détection des globules rouges et des stades parasitaires du paludisme.

Projet PI² de l'ESILV, mené avec le Centre Hospitalier de Saint-Denis. Ce dépôt est un fork de
[BouchentoufOthman/Allegri-AI](https://github.com/BouchentoufOthman/Allegri-AI), repris par l'équipe 2026-2027.

---

## Architecture du système

| Composant | Description |
|---|---|
| Acquisition | Caméra MikroCam SF 5.0 MP + lentille AmScope RU050 fixées sur l'oculaire du microscope, pilotées par un Raspberry Pi 5 |
| Application | Interface web/mobile : capture ou import d'image, affichage des résultats |
| IA | Modèles de détection YOLO11 (ce dépôt) |

> Les temps d'inférence n'ont été mesurés que sur PC (GPU RTX 5070 et CPU Ryzen 5).
> L'exécution directe sur le Raspberry Pi 5, sans GPU CUDA, reste à évaluer.

---

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `imagekernel.ipynb` | *(équipe 2025-2026)* Gram : tuiles 1024 px, conversion YOLO, entraînement et évaluation de YOLO11l (57 espèces) |
| `mala.ipynb` | *(équipe 2025-2026)* Paludisme : analyse du jeu de données, tuiles, entraînement de YOLO11l (5 classes) |
| `entrainement/train_morpho_kaggle.ipynb` | Gram : réentraînement sur **6 classes morphologiques**, découpage par image d'origine, prévu pour Kaggle |
| `entrainement/train_palu_kaggle.ipynb` | Paludisme : réentraînement sur BBBC041 avec tous les globules rouges, calcul de la parasitémie |
| `entrainement/train_palu_colab.ipynb` | Même entraînement paludisme pour Google Colab, avec sauvegarde sur Drive et reprise automatique |
| `entrainement/train_palu_v2_kaggle.ipynb` | Paludisme v2 : couleur normalisée et copies aux couleurs variées (ADR-0012) |
| `entrainement/train_palu_v3_kaggle.ipynb` | Paludisme v3 : *P. vivax* (BBBC041) + *P. falciparum* (NIH), test externe MP-IDB (ADR-0013) |
| `entrainement/train_morpho_v2_kaggle.ipynb` | Gram morpho v2 : copies avec d'autres dominantes de couleur (ADR-0014) |
| `tester_images.py` | Test d'un modèle sur un dossier d'images, avec agrandissement (`--echelle`) et score automatique |
| `preannoter.py` | Pré-annotation automatique de nos photos pour CVAT (à corriger à la main) |
| `evaluation/infer_variants.py` | Détections brutes d'un modèle sur nos photos, à plusieurs échelles |
| `evaluation/evaluer_nouveau_modele.py` | Comparaison d'un modèle réentraîné avec l'ancien, lame par lame |
| `evaluation/analyse_detections_palu.py` | Paludisme : choix des seuils sur la validation et post-traitements, à partir des détections brutes |
| `evaluation/evaluation_palu_kaggle.ipynb` | **Preuve paludisme** : refait tous les tests de v1 et v2 (BBBC041, seuils, MP-IDB *falciparum*) sur Kaggle, rapport Markdown |
| `evaluation/evaluation_gram_photos_hopital.ipynb` | **Preuve Gram** : refait les tests sur nos 18 photos, en local, sans publier d'image |
| `evaluation/evaluation_palu_v3_kaggle.ipynb` | Paludisme v3 : refait l'évaluation d'un run d'entraînement v3 sans réentraîner (si le run s'est arrêté pendant l'évaluation) |
| `evaluation/rapports/` | Rapports produits par ces deux notebooks (chiffres agrégés seulement) |
| `evaluation/recuperer_notebooks_executes_kaggle.ipynb` | Récupère sur Kaggle les notebooks **exécutés** (avec leurs sorties) |
| `executions/` | Copies exécutées des notebooks Kaggle : la preuve qu'ils ont tourné, avec leurs sorties |
| `requirements.txt` | Dépendances Python |
| `.gitignore` | Exclut l'environnement virtuel, les poids, les images patients et les sorties des scripts |
| `docs/decisions/` | **Journal des décisions (ADR)** : pourquoi chaque choix technique a été fait, avec ses preuves |

Les notebooks de l'équipe 2025-2026 ont été exécutés sur sa machine. Les données et les fichiers intermédiaires
(`dataset_index.csv`, `annotations.json`, dossiers de tuiles) ne sont pas versionnés.
Les nouveaux notebooks téléchargent eux-mêmes les données publiques.

---

## Modèles

Les poids ne sont pas versionnés (fichiers lourds) : **[lien Drive à ajouter]**

| Fichier | Tâche | Architecture | Classes | Entraînement |
|---|---|---|---|---|
| `bestGramm.pt` | Gram | YOLO11l | 57 espèces | Ultralytics 8.3.235, tuiles 1024 px, mars 2026 |
| `bestPalu.pt` | Paludisme | YOLO11l | globule rouge, trophozoïte, anneau, schizonte, gamétocyte | Ultralytics 8.3.235, tuiles 1024 px, mars 2026 |
| `best_morpho.pt` | Gram | YOLO11s | 6 classes morphologiques | `train_morpho_kaggle.ipynb`, décembre 2026 : test figshare 71/93 lames ; nos photos 9/18 (voir ADR-0004 et ADR-0010) |
| `best_palu.pt` (v1) | Paludisme | YOLO11s | 7 classes (dont globules rouges et leucocytes) | `train_palu_kaggle.ipynb`, décembre 2026 : parasitémie corrélée à 0,30 sur le test BBBC041 |
| `best_palu.pt` (v2) | Paludisme | YOLO11s | 7 classes | `train_palu_v2_kaggle.ipynb`, décembre 2026 : corrélation 0,61, 110/115 images infectées détectées (ADR-0012) |

## Données d'entraînement

- **Gram** : *An annotated dataset of gram stains from positive blood cultures*
  (figshare, DOI [10.6084/m9.figshare.26004610](https://doi.org/10.6084/m9.figshare.26004610), CC BY 4.0) :
  505 images, 7 528 annotations, jusqu'à 57 espèces. L'espèce est déduite du préfixe du nom de fichier.
- **Paludisme** : [BBBC041](https://bbbc.broadinstitute.org/BBBC041) (*Plasmodium vivax*, coloration Giemsa, CC BY-NC-SA 3.0).
- **Paludisme *falciparum*** (v3) : NIH-NLM ThinBloodSmearsPf (Chittagong, 965 photos, 193 patients ;
  « Courtesy of the U.S. National Library of Medicine »), avec les boîtes COCO de Wilm et al.
  (DOI [10.5281/zenodo.17514694](https://doi.org/10.5281/zenodo.17514694), Apache-2.0).
- **Test externe paludisme** : MP-IDB (CHUV de Lausanne, 4 espèces, licence MIT,
  DOI [10.1007/978-3-030-13835-6_7](https://doi.org/10.1007/978-3-030-13835-6_7)).

---

## Installation

Python 3.10 à 3.12.

```bash
git clone https://github.com/hectordgn/Allegri-AI.git
cd Allegri-AI
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Si PowerShell refuse d'activer l'environnement : `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (une seule fois).

---

## Tester les modèles sur des images

Placer les poids à la racine du dépôt, puis ranger les images par espèce attendue
(le nom du sous-dossier sert de vérité terrain) :

```
CAPTURES/
├── Escherichia coli/
│   ├── 0018.bmp
│   └── 0019.bmp
└── Streptococcus pyogenes/
    └── 0021.bmp
```

```bash
python tester_images.py --modele yolo --poids bestGramm.pt --images ./CAPTURES --sortie resultats_yolo
```

Chaque image est d'abord **agrandie ×1,5** (sur nos photos, les bactéries sont plus petites en pixels que dans le
jeu d'entraînement : voir [Résultats](#effet-de-lagrandissement-décembre-2026)), puis analysée par tuiles de 1024 px (SAHI),
comme à l'entraînement. Le script produit :

- une image annotée par image testée ;
- `resultats.csv` : nombre de détections, les 3 espèces les plus probables pour l'image entière, et la comparaison
  avec l'espèce attendue (genre correct, Gram et forme corrects) ;
- un score global affiché dans le terminal.

| Option | Description |
|---|---|
| `--modele yolo` | Modèle à tester |
| `--poids` | Chemin du fichier `.pt` |
| `--images` | Dossier d'images (`.jpg`, `.png`, `.bmp`, `.tif`), sous-dossiers acceptés |
| `--echelle` | Facteur d'agrandissement avant analyse (défaut 1,5 ; `1` pour l'image d'origine) |
| `--conf` | Seuil de confiance (défaut 0,25) |
| `--sortie` | Dossier de sortie (défaut `resultats_test`) |
| `--verite` | CSV `fichier;attendu`, si les images ne sont pas rangées par espèce |

Pour le paludisme, utiliser `--poids bestPalu.pt --echelle 1` sur des images de frottis sanguins.

---

## Résultats et limites connues

**Scores publiés par l'équipe précédente** (jeu de test interne) : mAP50 = 0,93–0,95 (Gram) et 0,73 (paludisme).

**Limites identifiées** (détail dans le rapport d'avancement de décembre 2026) :

- **Gram : fuite de données.** Les tuiles, qui se chevauchent de 256 px, sont réparties au hasard entre
  entraînement et test : des tuiles d'une même image se retrouvent des deux côtés. Le score de test est donc surestimé.
  Exemple : le modèle « distingue » *K. pneumoniae* sensible et résistante aux carbapénèmes, ce qui est invisible au microscope.
- **Gram : étiquettes par image.** L'espèce est attribuée à toutes les bactéries d'une image à partir du nom de fichier.
- **Gram : espèces absentes.** *S. pneumoniae*, *S. haemolyticus* et *B. fragilis*, présents dans nos photos, ne font pas
  partie des 57 classes.
- **Paludisme : globules rouges.** Une partie de leurs annotations a été supprimée alors que les cellules restent
  visibles : le modèle ne les détecte plus (rappel = 0), ce qui empêche le calcul de la parasitémie.
- **Paludisme : espèce.** Le jeu d'entraînement porte sur *P. vivax*, alors que *P. falciparum* est majoritaire en France.
  Sur MP-IDB (*falciparum*, Lausanne), la v2 ne retrouve que 0,5 % des parasites sur images d'origine, et 32 % une fois
  la couleur normalisée (ADR-0013).

**Premier test sur nos images** (18 photos prises à l'hôpital avec notre montage, 9 espèces, image d'origine) :

| Critère | Résultat |
|---|---|
| Espèce correcte | 0/18 |
| Genre correct | 2/18 |
| Lames de cocci Gram+ classées « cocci Gram+ » | 8/8 |
| Bacilles Gram− pâles (*Klebsiella*, *Bacteroides*) | quasiment non détectés |

### Effet de l'agrandissement (décembre 2026)

Sans réentraîner, on a fait tourner `bestGramm.pt` sur les 18 photos à plusieurs échelles. Le critère est la
**bonne classe morphologique de la lame** (6 classes : cocci Gram+ en amas, cocci Gram+ en chaînettes, bacilles Gram+,
bacilles Gram−, cocci Gram−, levures), obtenue par un vote des détections pondéré par leur confiance (seuil 0,25) :

| Agrandissement | ×0,5 | ×0,75 | ×1 | ×1,25 | ×1,5 | ×2 |
|---|---|---|---|---|---|---|
| Lames correctes (sur 18) | 5 | 5 | 7 | 9 | **13** | 12 |

- De ×1 à ×1,5, on gagne 6 lames et on n'en perd aucune ; le résultat tient pour les autres méthodes de vote et seuils testés.
- **À relativiser** : sur les 3 photos de *Klebsiella*, la « bonne » réponse vient de débris sombres, et les bâtonnets roses
  restent non détectés. Le gain réel est plutôt d'environ 6 à 10 lames correctes.
- Le genre reste presque toujours faux (0 à 2 lames sur 18). Une correction des couleurs (*gray-world*) n'apporte rien.
- Les 3 photos de *Klebsiella* (0002 à 0004) montrent **le même champ** : le jeu de test compte en fait 16 champs indépendants.

---

## Réentraînement

### Gram : `entrainement/train_morpho_kaggle.ipynb`

Ce qui change par rapport à `imagekernel.ipynb` :

- **6 classes morphologiques** au lieu de 57 espèces : c'est ce qu'une coloration de Gram permet réellement de voir,
  et cela couvre les espèces absentes du jeu d'entraînement (classe déduite du genre).
- **Découpage 70/15/15 par image d'origine**, stratifié par espèce : plus de fuite de données entre entraînement et test.
- Tuiles de 1024 px à pleine résolution, 15 % de tuiles vides gardées comme fond, 30 % de tuiles dupliquées avec un flou
  (mise au point imparfaite).
- Augmentations de couleur (colorations différentes d'un labo à l'autre), de rotation et d'échelle (grossissements différents).
- YOLO11s (plus léger, en vue du Raspberry Pi), 80 epochs avec arrêt anticipé.
- Évaluation sur le test : mAP par classe, puis classe de chaque lame entière (inférence par tuiles), dans `test_par_lame.csv`.

**Lancer sur Kaggle** : compte vérifié par téléphone (pour avoir GPU et Internet), *Settings → Accelerator → GPU T4*,
*Internet on*, puis *Run all* (environ 6 h sur un T4). Récupérer `allegri_resultats.zip` dans l'onglet *Output*
(`best_morpho.pt`, `metrics.json`, scores du test).

Avec *GPU T4 x2*, remplacer `device=device` par `device=[0, 1]` **dans l'appel `.train(...)` seulement**
(gain d'environ ×1,5 à ×1,8). En cas d'erreur « DDP », revenir à `device=device`.

### Paludisme : `entrainement/train_palu_kaggle.ipynb`

- BBBC041 (2,3 Go, téléchargé par le notebook), **toutes les annotations de globules rouges conservées**.
- 7 classes : globule rouge, leucocyte, anneau, trophozoïte, schizonte, gamétocyte, « difficile ».
- Découpage officiel du jeu (fichier de test séparé) ; tuiles contenant des stades rares (anneau, schizonte, gamétocyte)
  dupliquées à l'entraînement.
- **Utilise automatiquement tous les GPU** (*GPU T4 x2* sur Kaggle) ; si le multi-GPU plante ou reste bloqué
  (aucune epoch terminée en 40 min), le notebook bascule seul sur un GPU et reprend à la dernière epoch terminée.
  À lancer avec *Save Version → Save & Run All (Commit)* : il tourne en arrière-plan, navigateur fermé.
- YOLO11s, 50 epochs. En sortie : mAP, précision et rappel par classe, et **parasitémie par image**
  (parasites / (parasites + globules rouges)) comparée à la vérité : erreur moyenne, corrélation, et exactitude
  « infecté / non infecté ». Résultats dans `allegri_palu_resultats.zip`.

**Version Colab : `entrainement/train_palu_colab.ipynb`.** Même entraînement, mais tout est écrit sur Google Drive
(`MyDrive/allegri_palu/`) : si Colab se déconnecte, *Exécution → Tout exécuter* reprend l'entraînement à la dernière
epoch terminée (le jeu de données est recopié depuis Drive, sans retéléchargement). Résultats dans
`MyDrive/allegri_palu/allegri_palu_resultats.zip`.

**Résultat de la v1** (test officiel, 120 images) : mAP50 de 0,37 contre 0,80 en validation, car les images de test sont plus
grises et moins saturées. 81 % des anneaux sont pris pour des globules sains, et la parasitémie est sous-estimée de moitié.

### Paludisme v2 : `entrainement/train_palu_v2_kaggle.ipynb` (ADR-0012)

Même recette, avec la **couleur normalisée** (référence enregistrée dans `reference_couleur.json`) et des **copies aux
couleurs variées**. Sur le test BBBC041 : anneaux retrouvés à 48 % (contre 23 %), 110/115 images infectées détectées
(contre 91), parasitémie moyenne de 5,6 % pour 5,7 % annotée, et corrélation de 0,61 (contre 0,30). Il reste trop de faux
parasites, et des seuils choisis sur la validation ne les réduisent pas sur le test, car la validation a les couleurs de
l'entraînement (ADR-0012).

### Paludisme v3 : `entrainement/train_palu_v3_kaggle.ipynb` (ADR-0013, à lancer)

Entraînement sur BBBC041 (*vivax*) et NIH (*falciparum*), en 4 classes (sain, infecté, leucocyte, incertain), avec un
découpage NIH par patient. L'évaluation porte sur le test BBBC041, les patients NIH de test (dont des patients non infectés,
pour mesurer les fausses alertes) et MP-IDB. Sur *GPU T4 x2*, avec un seul GPU utilisé par défaut (`DEUX_GPU = True` pour les deux),
environ 8 h ; l'entraînement s'arrête de lui-même au bout de 9 h en gardant le meilleur modèle.

### Gram morpho v2 : `entrainement/train_morpho_v2_kaggle.ipynb` (ADR-0014, à lancer)

Gram morphologique avec des copies d'entraînement à **dominante de couleur variée**, sans rotation de teinte (le violet
et le rose portent l'information), sur *GPU T4 x2* (un seul GPU par défaut, `DEUX_GPU = True` pour les deux), avec arrêt automatique à 9 h, en gardant les poids
`best` et `last`.

---

## Reproduire les résultats (preuves)

Chaque chiffre du journal des décisions peut être recalculé par l'un de ces deux notebooks :

- **Paludisme : `evaluation/evaluation_palu_kaggle.ipynb`**, sur Kaggle, avec des données publiques seulement.
  - Il refait les couleurs validation/test de BBBC041, v1 contre v2 sur le test, le choix des seuils sur la validation et le test externe MP-IDB (*P. falciparum*).
  - **Entrées** : ajouter les notebooks paludisme v1 et v2.
  - **Sortie** : `RAPPORT_evaluation_palu.md`, une figure et des CSV, à copier dans `evaluation/rapports/`.
  - **Preuve** : la version Kaggle exécutée peut être rendue publique, avec son lien ici.
- **Gram : `evaluation/evaluation_gram_photos_hopital.ipynb`**, sur un PC de l'équipe, car les photos ne quittent pas l'hôpital (ADR-0005).
  - Il refait l'ancien modèle ×1 et ×1,5, le morpho v1 (epochs 12 et 32) et la recoloration vers figshare.
  - **Il lui faut** : `CAPTURES/`, `bestGramm.pt` et `allegri_resultats.zip` (sortie Kaggle du morpho v1).
  - **Il n'affiche aucune image** : il écrit seulement des chiffres agrégés dans `evaluation/rapports/gram_photos_hopital.md`.

## Évaluer un modèle réentraîné sur nos photos

1. Détections brutes de l'ancien modèle (une fois pour toutes), à l'échelle d'origine et ×1,5 :

```powershell
$env:ALLEGRI_CAPTURES = "CAPTURES"; $env:ALLEGRI_WEIGHTS = "bestGramm.pt"
$env:ALLEGRI_RAWDETS = "rawdets.json"; $env:ALLEGRI_SCALES = "1.0,1.5"; $env:ALLEGRI_COLORS = "none"
python evaluation/infer_variants.py
```

2. Comparaison avec le nouveau modèle (zip récupéré sur Kaggle, ou `--poids best_morpho.pt`) :

```bash
python evaluation/evaluer_nouveau_modele.py --zip allegri_resultats.zip --captures CAPTURES \
       --ancien-rawdets rawdets.json --sortie eval_nouveau --echelles 1.0,1.5
```

Sorties : `comparaison.csv` (lames correctes par modèle et par échelle), `par_lame.csv`, et une image annotée
par photo avec le nouveau modèle.

---

## Pré-annoter nos photos (CVAT)

Pour constituer un jeu de test avec des boîtes sur nos propres images :

```bash
python preannoter.py --captures CAPTURES --poids bestGramm.pt --sortie preannotations
```

- Boîtes du modèle actuel (image ×1,5, confiance ≥ 0,2), sauf celles posées sur des débris très sombres ;
- plus des boîtes trouvées par la couleur (petits objets roses sur les lames Gram−, sauf *E. coli* ; petits objets
  violet foncé sur les lames Gram+), en excluant les leucocytes ;
- chaque boîte reçoit la classe morphologique du dossier de la lame.

**Annoter en local uniquement** : CVAT installé sur sa machine (Docker Desktop) ou Label Studio en local
(`pip install label-studio`). Ne pas importer les photos de l'hôpital sur un service en ligne comme app.cvat.ai
sans l'accord de l'hôpital (ADR-0005).

Importer `preannotations/import_cvat.zip` dans CVAT (*Actions → Upload annotations → YOLO 1.1*), sur une tâche
contenant les mêmes photos et les 6 étiquettes dans l'ordre de `obj.names`. Des aperçus colorés sont dans
`preannotations/apercus/` (orange : modèle, vert : couleur, rouge : débris retiré).

**C'est une pré-annotation** : une partie des boîtes est fausse et des bactéries manquent. Elle doit être corrigée
à la main, et idéalement validée par un biologiste, avant de servir de vérité terrain.

---

## Feuille de route

Le détail des décisions et de leurs preuves est dans [`docs/decisions/`](docs/decisions/README.md).

1. **Fait** : découpage entraînement/validation/test par image d'origine (ADR-0002).
2. **Fait** : agrandissement ×1,5 à l'inférence pour l'ancien modèle (ADR-0003).
3. **Fait** : entraînement Gram sur 6 classes morphologiques : 71/93 lames sur le test figshare, mais seulement 9/18
   sur nos photos (ADR-0004).
4. **Expérimental** : recoloration de nos photos vers figshare, 9 → 13 lames sur 15 hors *Klebsiella*, à confirmer
   sur de nouvelles photos (ADR-0010).
5. **Fait** : paludisme v2, couleurs variées : parasitémie corrélée à 0,61 sur le test BBBC041 (ADR-0012).
   **En cours** : réglage des seuils sur la validation, puis paludisme v3 avec des données *P. falciparum* (ADR-0013).
6. **À faire** : corriger les pré-annotations dans CVAT pour obtenir un vrai jeu de test avec boîtes (ADR-0006).
7. **À faire** : obtenir de nouvelles photos de l'hôpital, avec une prise de vue réglée (balance des blancs, objectif
   ×100 à immersion), plusieurs champs par lame et plusieurs patients.
8. **Proposé** : entraînement v2 sur figshare et M-ROSE, avec des augmentations de couleur plus fortes et une sélection
   des poids plus stable (ADR-0009, ADR-0011) ; puis affinage sur une partie de nos lames.
9. Mesurer le temps d'inférence sur le Raspberry Pi 5.

---

## ⚠️ Données de santé

Ne jamais pousser sur GitHub d'images de patients, de résultats annotés ni de poids.
Le `.gitignore` exclut les poids, `CAPTURES/`, les images (`.bmp`, `.jpg`, `.tif`), les archives et les sorties des
scripts (`resultats*/`, `eval_*/`, `preannotations*/`, `rawdets*.json`) : vérifier `git status` avant chaque commit.
Les photos de l'hôpital ne doivent pas non plus être envoyées sur Kaggle ou Colab.

## Licence

Les modèles reposent sur [Ultralytics YOLO](https://github.com/ultralytics/ultralytics), sous licence **AGPL-3.0**.
Une utilisation dans un produit distribué impose de respecter cette licence ou d'obtenir une licence commerciale.

## Équipes

- **2026-2027 (équipe 169)** : Thomas Mercier, Maxence O'Kelly, Baptiste Boulangé, Andjab Marfoundine, Hector Decugnière
- **2025-2026** : Camille Catteau, Thomas Mercier, Maxence O'Kelly, Coralia Shan, Othman Bouchentouf, Shubham Nagnath Bollu
- **Encadrement** : Nédra Mellouli (ESILV)
- **Partenaire clinique** : Dr Nolan Hassold (Centre Hospitalier de Saint-Denis)
