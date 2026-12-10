# Résolution automatique d'un Sudoku

Recherche en profondeur avec retour arrière, guidée par l'heuristique MRV et
par la propagation de contraintes.

## 1. Formulation du problème

Compléter une grille 9x9 partiellement remplie avec des chiffres de 1 à 9, de
sorte que chaque ligne, chaque colonne et chaque région 3x3 contienne les neuf
chiffres exactement une fois. Une grille correctement posée admet une solution
unique.

## 2. Description du problème

C'est un problème de satisfaction de contraintes (CSP) :

- **variables** : les 81 cases ;
- **domaine** : les chiffres 1 à 9 ;
- **contraintes** : deux cases d'une même ligne, colonne ou région portent des
  valeurs différentes.

L'espace de recherche brut est gigantesque (jusqu'à 9^81 combinaisons), mais la
quasi-totalité est éliminée par les contraintes : tout l'enjeu est de ne jamais
l'explorer.

## 3. Modélisation et représentation

Deux représentations coexistent :

- un **graphe de contraintes** : chaque case est un sommet, une arête relie deux
  cases qui doivent différer. Chaque case possède exactement 20 voisins
  (« pairs »), précalculés une fois pour toutes dans `sudoku/board.py` ;
- un **arbre de recherche** : la racine est la grille initiale, chaque niveau
  correspond à une case choisie, chaque branche à un chiffre essayé. Une feuille
  est soit une solution, soit une impasse. Le mode `arbre` de la démonstration
  affiche cet arbre tel qu'il a réellement été parcouru.

## 4. Algorithmes choisis

**Retour arrière (backtracking)** — une recherche en profondeur : choisir une
case vide, essayer un chiffre compatible, descendre d'un niveau ; en cas
d'impasse, revenir en arrière et essayer la valeur suivante.

Deux variantes sont implémentées, dans `sudoku/solver.py` :

| Stratégie | Choix de la case | Propagation |
|---|---|---|
| `naive` | la première case vide rencontrée | aucune |
| `mrv` | la case au plus petit domaine (*Minimum Remaining Values*) | oui |

**MRV** choisit toujours la case la plus contrainte : si une case n'a plus que
deux candidats, s'y tromper coûte au plus un retour arrière, alors qu'une case
à neuf candidats ouvre neuf branches.

**Propagation de contraintes** : avant chaque choix, toute case dont le domaine
est réduit à un seul candidat est remplie d'office, en cascade. Si un domaine
devient vide, la branche est abandonnée immédiatement.

## 5. Architecture de la solution

```
main.py              ouvre la fenêtre
sudoku/ui.py         fenêtre : grille, boutons, résolution animée, métriques
sudoku/board.py      la grille, les voisins, les domaines
sudoku/solver.py     recherche, retour arrière, MRV, propagation
sudoku/generator.py  génération de grilles à solution unique
sudoku/library.py    accès au catalogue de grilles
sudoku/report.py     tableaux texte de l'étude comparative
puzzles/classic.txt  grilles livrées, une par ligne
compare.py           comparaison des deux stratégies
```

Le solveur ne connaît pas l'affichage : il émet des événements (`try`,
`propagate`, `undo`) qu'un observateur enregistre. La fenêtre les rejoue
ensuite, ce qui permet d'animer la recherche sans mélanger affichage et
algorithme.

## 6. Implémentation et simulation

```
python main.py       ouvre la fenêtre de démonstration
python compare.py    l'étude comparative, en console
```

La fenêtre propose quatre grilles (facile, difficile, Inkala 2012, aléatoire)
et un bouton **Résoudre**. La grille se remplit sous les yeux : en bleu les
cases déduites par propagation, en vert les chiffres essayés par la recherche,
et les retours arrière effacent les cases. Les métriques s'affichent à la fin,
avec le coût de la stratégie naïve sur la même grille.

Aucune dépendance : `tkinter` fait partie de la bibliothèque standard.

## 7. Optimisation et comparaison

`compare.py` exécute les deux stratégies sur les mêmes grilles.

| Grille | Nœuds MRV | Nœuds naïve | Gain |
|---|---|---|---|
| facile | 0 | 93 | résolue sans recherche |
| moyen | 0 | 125 | résolue sans recherche |
| difficile | 10 | 17 628 | x1763 |
| diabolique | 8 | plus de 300 000 | x37500 |
| ai escargot | 14 | 8 892 | x635 |
| inkala 2012 | 928 | 49 558 | x53 |

Un « nœud » est une case où la recherche a dû choisir un chiffre.

## 8. Interprétation des résultats

- Sur les grilles faciles et moyennes, **le nombre de nœuds tombe à zéro** : la
  propagation suffit, il n'y a plus de recherche du tout. L'algorithme cesse
  d'être une exploration pour devenir une déduction.
- L'écart se creuse avec la difficulté : la version naïve explose de façon
  combinatoire là où MRV reste quasi constant.
- La grille d'Inkala est le seul cas où MRV travaille vraiment (928 nœuds) :
  elle est précisément construite pour tromper les heuristiques simples.
- Le gain n'est donc pas une optimisation de code mais **une réduction de
  l'espace exploré** : les deux versions explorent le même espace, seul l'ordre
  des décisions change.

## 9. Limites et perspectives

- Les domaines sont recalculés à chaque appel plutôt que maintenus
  incrémentalement : plus lisible, mais plus lent sur les grilles extrêmes.
- Pistes : propagation AC-3 complète, heuristique de valeur (*least constraining
  value*), ou réduction à un problème de couverture exacte (algorithme X).
