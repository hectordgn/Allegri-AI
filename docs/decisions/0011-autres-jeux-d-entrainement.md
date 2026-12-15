# ADR-0011 : Élargir l'entraînement à d'autres jeux publics

- **Statut** : Proposée
- **Date** : 2026-12-15
- **Liée à** : ADR-0004, ADR-0010

## Contexte
Un seul jeu d'entraînement (figshare : un laboratoire, une caméra, une coloration) donne un modèle sensible à la couleur et à l'aspect des images (ADR-0004).

## Options envisagées
1. **Clinical Bacterial Dataset (M-ROSE)**, Wang et al., *Scientific Data* 2024, doi:10.1038/s41597-024-03370-5, données sur Zenodo (doi:10.5281/zenodo.10526360, CC BY 4.0) :
   - **Images** : 1 705 images de 4912×3684 px, microscope Olympus CX31, objectif ×100, issues de lavages broncho-alvéolaires et d'aspirations endotrachéales.
   - **Boîtes pour 4 classes** : cocci Gram− (3 371), cocci Gram+ (1 462), bacilles Gram− (5 799), bacilles Gram+ (1 192).
   - **Points forts** : un autre hôpital, une autre caméra et une autre coloration, ce qui apporte de la variété. Beaucoup de bacilles Gram+.
   - **Limites** : ce ne sont pas des hémocultures, et les cocci Gram+ ne sont pas séparés en amas et chaînettes.
2. **DIBaS**, Zieliński et al., *PLoS ONE* 2017, doi:10.1371/journal.pone.0184554 : 660 images de cultures pures (33 espèces), avec une étiquette par image et sans boîtes. Il faudrait les annoter.
3. **Jeu de Dartmouth** (McMahon et al., *J Clin Microbiol* 2025, doi:10.1128/jcm.01514-24) : 475 lames entières. **Non public** : la déclaration de disponibilité ne couvre que le code.

## Décision proposée
Entraîner une version 2 sur **figshare + M-ROSE**, avec des augmentations de teinte plus fortes.

Pour concilier les classes, deux options :
- (a) entraîner sur 4 classes communes (Gram × forme), puis distinguer amas et chaînettes séparément ;
- (b) garder 6 classes et utiliser M-ROSE seulement pour les bacilles et les cocci Gram−.

## Conséquences
- Plus de calcul et de stockage : environ 2 Go pour le sous-ensemble de détection de M-ROSE.
- Aucun jeu public ne reproduit notre montage (caméra sur l'oculaire). **Nos propres photos annotées restent indispensables** (ADR-0005, ADR-0006).
