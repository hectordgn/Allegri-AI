# ADR-0002 : Corriger la fuite de données par un découpage par image d'origine

- **Statut** : Acceptée
- **Date** : décembre 2026 (consignée le 2026-12-15)
- **Liée à** : ADR-0004, ADR-0007

## Contexte
- Dans `imagekernel.ipynb`, les images sont découpées en tuiles de 1024 px qui se chevauchent de 256 px. Ces tuiles sont ensuite **mélangées au hasard entre entraînement et validation**. Des morceaux d'une même image, et même des zones identiques, se retrouvent donc des deux côtés.
- Le score publié (mAP50 = 0,928 en validation) est donc surestimé.
- Signe révélateur : le modèle « distingue » *K. pneumoniae* sensible et résistante aux carbapénèmes, ce qui est invisible au microscope. Il a appris à reconnaître les images, pas les bactéries.

## Options envisagées
1. Garder le découpage existant : les scores restent faux. Écarté.
2. Découper par tuile en retirant le chevauchement : la même image reste des deux côtés. Écarté.
3. **Découper par image d'origine**, puis tuiler chaque ensemble séparément.

## Décision
Dans les nouveaux notebooks (`entrainement/`) :
- **Gram** : découpage **70/15/15 par image d'origine**, réparti selon l'espèce. La liste des images de chaque ensemble est enregistrée dans `split_par_image.csv`.
- **Paludisme** : découpage officiel de BBBC041 (`test.json` à part).

## Preuves
Modèle Gram réentraîné, sur le test figshare sans fuite (`allegri_resultats.zip`, `metrics.json`) :
- **mAP50 de 0,685 sur les tuiles** de test (mAP50-95 de 0,481).
- **71 lames de test correctes sur 93** (76 %) en classe morphologique.

Ces chiffres sont plus bas que le 0,928 de l'an dernier, mais ils sont honnêtes.

## Conséquences
On ne compare plus les scores de l'équipe 2025-2026 avec les nôtres : ils ne mesurent pas la même chose.
