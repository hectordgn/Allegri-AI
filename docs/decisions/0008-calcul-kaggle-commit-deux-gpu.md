# ADR-0008 : Calcul : Kaggle en mode Commit, deux GPU avec repli automatique

- **Statut** : Acceptée
- **Date** : 2026-12-15
- **Liée à** : ADR-0004, ADR-0007

## Contexte
- **Aucun GPU disponible chez nous** : le PC de l'équipe a un Ryzen 5, 16 Go de RAM, sans GPU dédié.
- **Kaggle en mode interactif** (*Draft Session*) : les fichiers de `/kaggle/working` disparaissent à la fin de la session.
- **Colab gratuit** : un T4 et 2 cœurs, des déconnexions possibles et un arrêt après inactivité. On y a mesuré environ 1,3 it/s, avec des lots de 16 tuiles de 1024 px.

## Options envisagées
1. Kaggle en mode interactif, avec un seul GPU : simple, mais les fichiers sont perdus si la session s'arrête.
2. Colab, avec les résultats sur Google Drive et une reprise automatique : solution de secours.
3. **Kaggle en mode « Save & Run All (Commit) »**, avec deux T4 : tourne en arrière-plan jusqu'à 12 h, et les fichiers sont gardés avec la version.

## Décision
- **Kaggle en mode Commit avec deux GPU**. L'entraînement se lance dans un processus surveillé, qui **bascule sur un seul GPU** et reprend depuis `last.pt` dans deux cas :
  - le mode multi-GPU plante ;
  - aucune epoch ne se termine pendant 40 minutes.
- On fixe `NCCL_P2P_DISABLE=1` pour éviter des blocages connus du multi-GPU sur Kaggle.
- **Version Colab de secours** : sauvegarde sur Drive à chaque epoch et reprise automatique.

## Preuves
- **Sur Kaggle avec deux T4** : 2,1 à 2,2 it/s, soit environ 3 min 30 par epoch, contre environ 5 min 30 sur Colab avec un T4.
- **Tests à vide sur processeur** des trois cas : marche normale, multi-GPU qui plante, multi-GPU qui se bloque. Les trois vont au bout.

## Conséquences
- **Sur Colab**, pour arrêter puis reprendre un entraînement, il faut redémarrer la session avant de relancer. Sinon, l'ancien processus occupe encore la mémoire du GPU et la reprise échoue faute de mémoire.
- **Quota Kaggle** : environ 30 h de GPU par semaine et par compte. Deux sessions en parallèle le consomment deux fois plus vite.
