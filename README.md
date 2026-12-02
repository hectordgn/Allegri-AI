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
| `imagekernel.ipynb` | Gram : découpage des images en tuiles 1024 px, conversion au format YOLO, entraînement et évaluation de YOLO11l (57 espèces) |
| `mala.ipynb` | Paludisme : analyse du jeu de données, découpage en tuiles, entraînement de YOLO11l (5 classes) |
| `tester_images.py` | Test des modèles sur un dossier d'images (par exemple les photos prises à l'hôpital), avec score automatique |
| `requirements.txt` | Dépendances Python |
| `.gitignore` | Exclut l'environnement virtuel, les poids, les images patients et les résultats |

Les notebooks ont été exécutés sur la machine de l'équipe précédente. Les données et les fichiers intermédiaires
(`dataset_index.csv`, `annotations.json`, dossiers de tuiles) ne sont pas versionnés.

---

## Modèles

Les poids ne sont pas versionnés (fichiers lourds) : **[lien Drive à ajouter]**

| Fichier | Tâche | Architecture | Classes | Entraînement |
|---|---|---|---|---|
| `bestGramm.pt` | Gram | YOLO11l | 57 espèces | Ultralytics 8.3.235, tuiles 1024 px, mars 2026 |
| `bestPalu.pt` | Paludisme | YOLO11l | globule rouge, trophozoïte, anneau, schizonte, gamétocyte | Ultralytics 8.3.235, tuiles 1024 px, mars 2026 |

## Données d'entraînement

- **Gram** : *An annotated dataset of gram stains from positive blood cultures*
  (figshare, DOI [10.6084/m9.figshare.26004610](https://doi.org/10.6084/m9.figshare.26004610), CC BY 4.0) :
  505 images, 7 528 annotations, jusqu'à 57 espèces. L'espèce est déduite du préfixe du nom de fichier.
- **Paludisme** : [BBBC041](https://bbbc.broadinstitute.org/BBBC041) (*Plasmodium vivax*, coloration Giemsa).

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

L'inférence se fait par tuiles de 1024 px (SAHI), comme à l'entraînement. Le script produit :

- une image annotée par image testée ;
- `resultats.csv` : nombre de détections, les 3 espèces les plus probables pour l'image entière, et la comparaison
  avec l'espèce attendue (genre correct, Gram et forme corrects) ;
- un score global affiché dans le terminal.

| Option | Description |
|---|---|
| `--modele yolo` | Modèle à tester |
| `--poids` | Chemin du fichier `.pt` |
| `--images` | Dossier d'images (`.jpg`, `.png`, `.bmp`, `.tif`), sous-dossiers acceptés |
| `--conf` | Seuil de confiance (défaut 0,25) |
| `--sortie` | Dossier de sortie (défaut `resultats_test`) |
| `--verite` | CSV `fichier;attendu`, si les images ne sont pas rangées par espèce |

Pour le paludisme, utiliser `--poids bestPalu.pt` sur des images de frottis sanguins.

---

## Résultats et limites connues

**Scores publiés par l'équipe précédente** (jeu de test interne) : mAP50 = 0,93–0,95 (Gram) et 0,73 (paludisme).

**Limites identifiées** (détail dans le rapport d'avancement de décembre 2026) :

- **Gram : fuite de données.** Les tuiles, qui se chevauchent de 256 px, sont réparties au hasard entre
  entraînement et test : des tuiles d'une même image se retrouvent des deux côtés. Le score de test est donc surestimé.
  Exemple : le modèle « distingue » *K. pneumoniae* sensible et résistante aux carbapénèmes, ce qui est invisible au microscope.
- **Gram : étiquettes par image.** L'espèce est attribuée à toutes les bactéries d'une image à partir du nom de fichier.
- **Paludisme : globules rouges.** Une partie de leurs annotations a été supprimée alors que les cellules restent
  visibles : le modèle ne les détecte plus (rappel = 0), ce qui empêche le calcul de la parasitémie.
- **Paludisme : espèce.** Le jeu d'entraînement porte sur *P. vivax*, alors que *P. falciparum* est majoritaire en France.

**Premier test sur nos images** (18 photos prises à l'hôpital avec notre montage, 9 espèces) :

| Critère | Résultat |
|---|---|
| Espèce correcte | 0/18 |
| Genre correct | 2/18 |
| Lames de cocci Gram+ classées « cocci Gram+ » | 8/8 |
| Bacilles Gram− pâles (*Klebsiella*, *Bacteroides*) | quasiment non détectés |

---

## Feuille de route

1. Refaire les découpages entraînement/validation/test **par image d'origine**, puis mesurer des scores de référence fiables.
2. Annoter nos propres images (classes morphologiques) pour constituer un jeu de test réel.
3. Entraîner un détecteur sur les **classes morphologiques** (cocci Gram+, bacilles Gram+, bacilles Gram−,
   cocci Gram−, levures), plus réalistes que l'espèce.
4. Paludisme : garder toutes les annotations de globules rouges, et chercher des données *P. falciparum*.
5. Mesurer le temps d'inférence sur le Raspberry Pi 5.

---

## ⚠️ Données de santé

Ne jamais pousser sur GitHub d'images de patients, de résultats annotés ni de poids.
Ces fichiers sont exclus par le `.gitignore` : vérifier `git status` avant chaque commit.

## Licence

Les modèles reposent sur [Ultralytics YOLO](https://github.com/ultralytics/ultralytics), sous licence **AGPL-3.0**.
Une utilisation dans un produit distribué impose de respecter cette licence ou d'obtenir une licence commerciale.

## Équipes

- **2026-2027 (équipe 169)** : Thomas Mercier, Maxence O'Kelly, Baptiste Boulangé, Andjab Marfoundine, Hector Decugnière
- **2025-2026** : Camille Catteau, Thomas Mercier, Maxence O'Kelly, Coralia Shan, Othman Bouchentouf, Shubham Nagnath Bollu
- **Encadrement** : Nédra Mellouli (ESILV)
- **Partenaire clinique** : Dr Nolan Hassold (Centre Hospitalier de Saint-Denis)
