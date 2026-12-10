# Reconstruction d'une image à l'aide d'un algorithme génétique

Une population d'images de bruit évolue, génération après génération, vers une
image cible qu'aucun individu ne connaît.

## 1. Formulation du problème

Retrouver une image cible en ne disposant que d'une mesure de ressemblance.
L'algorithme ne voit jamais la cible : il sait seulement, pour un individu
donné, à quel point il s'en rapproche.

## 2. Description du problème

C'est un problème d'optimisation dans un espace immense. Pour une image de
64x64 pixels en couleurs, un individu compte 64 x 64 x 3 = **12 288 gènes**,
chacun entre 0 et 255. L'espace de recherche vaut 256^12288 : ni l'énumération
ni une descente de gradient classique n'ont de sens ici. D'où une
**métaheuristique** : explorer intelligemment sans jamais tout parcourir.

## 3. Modélisation et représentation

- **Individu** : une image complète, tableau `(hauteur, largeur, 3)` d'octets.
  Le génome est donc l'ensemble des pixels.
- **Population** : 40 individus, au départ du bruit pur.
- **Fonction d'évaluation** (`genetic/fitness.py`) :
  `ressemblance = 1 - écart_moyen_par_canal / 255`, dans `[0, 1]`.
  Deux images aléatoires obtiennent environ 0,66 : c'est le point de départ à
  battre.
- **Représentation du déroulement** : un cycle `évaluer → sélectionner →
  croiser → muter → remplacer`. La courbe de convergence affichée en direct en
  est la trace.

## 4. Algorithme choisi

Algorithme génétique, dans `genetic/operators.py` et `genetic/evolution.py` :

- **sélection par tournoi** : trois individus tirés au hasard, le meilleur
  devient parent. Elle laisse une chance aux individus moyens, contrairement à
  une sélection purement élitiste qui appauvrit la population ;
- **croisement par bloc** : un rectangle de l'image est échangé entre deux
  parents. Le croisement uniforme pixel à pixel, testé d'abord, détruit toute
  structure : il mélange deux bruits différents ;
- **mutation par aplat** : un rectangle reçoit une couleur unique tirée au sort.
  C'est elle qui permet de couvrir rapidement les grandes zones uniformes ;
- **mutation par pixel** : 1 % des pixels sont légèrement perturbés. Elle affine
  ce que l'aplat a grossièrement posé ;
- **élitisme** : les 2 meilleurs individus passent intacts à la génération
  suivante, ce qui garantit que le meilleur score ne régresse jamais.

## 5. Architecture de la solution

```
main.py                menu, arguments, enchaînement de la démonstration
genetic/evolution.py   la boucle génétique et ses paramètres
genetic/operators.py   sélection, croisement, mutations
genetic/fitness.py     la fonction d'évaluation
genetic/image.py       chargement, redimensionnement, écriture des images
genetic/display.py     fenêtre temps réel, avancement console, courbes
samples/               images d'exemple
compare.py             influence des opérateurs et des paramètres
```

La boucle d'évolution ne connaît pas l'affichage : elle émet des instantanés
que des observateurs consomment (fenêtre graphique, console).

## 6. Implémentation et simulation

```
python main.py                              ouvre la fenêtre sur l'image d'exemple
python main.py --image chemin/vers/photo.jpg
python compare.py                           l'étude comparative, en console
```

Une fenêtre affiche en direct l'image cible, le meilleur individu et la courbe
de convergence ; la console affiche les mêmes métriques. Les résultats sont
écrits dans `output/` : reconstruction, comparaison côte à côte et courbe.

N'importe quelle image est acceptée : elle est convertie en RGB et réduite à la
définition demandée.

## 7. Optimisation et comparaison

La première version utilisait un croisement uniforme et une seule mutation par
pixel. Elle plafonnait à **79 % après 6 000 générations**, à peine au-dessus du
hasard. `compare.py` mesure ce qui a corrigé cela (48x48, 1 500 générations,
même graine aléatoire) :

| Expérience | Variante | Ressemblance finale |
|---|---|---|
| mutation | pixels seuls | 76,5 % |
| mutation | aplats seuls | 90,6 % |
| mutation | aplats + pixels | 89,6 % |
| population | 10 individus | 88,8 % |
| population | 40 individus | 89,6 % |
| population | 100 individus | 89,8 % |
| élitisme | sans élite | 83,1 % |
| élitisme | 2 élites | 89,6 % |
| élitisme | 8 élites | 90,8 % |

Configuration retenue : 64x64, 40 individus, 2 élites, aplats + pixels, soit
**91,3 % de ressemblance en une vingtaine de secondes**, les trois formes de
l'image d'exemple étant nettement reconnaissables.

## 8. Interprétation des résultats

- **L'opérateur de mutation est le facteur décisif** : +14 points entre pixels
  seuls et aplats. Muter un pixel à la fois sur 12 288 gènes produit autant
  d'améliorations que de dégradations, et le score stagne. Muter un aplat
  modifie des centaines de pixels corrélés d'un coup : c'est un pas utile dans
  l'espace de recherche. La leçon générale est que **l'opérateur doit être
  adapté à la structure du problème**, ici des zones de couleur.
- **L'élitisme protège le progrès** : sans lui, le meilleur individu peut être
  perdu au croisement, et la courbe oscille au lieu de monter (−6 points).
- **La taille de la population a peu d'effet** (+1 point entre 10 et 100 pour
  dix fois plus de calcul) : sur ce problème, l'intensification compte plus que
  la diversité.
- La convergence est rapide puis ralentit : les aplats règlent vite les grandes
  zones, le reste se gagne pixel par pixel. Les derniers pour-cents coûtent plus
  cher que les trente premiers.

## 9. Limites et perspectives

- Le score plafonne vers 92 % : le bruit résiduel des zones détaillées demande
  des mutations toujours plus fines.
- Une représentation par **polygones semi-transparents** (quelques centaines de
  gènes au lieu de 12 288) convergerait vers un rendu plus net, au prix d'une
  étape de rendu à chaque évaluation.
- Pistes : mutation adaptative décroissante, population structurée en îlots,
  comparaison avec un recuit simulé sur la même fonction d'évaluation.
