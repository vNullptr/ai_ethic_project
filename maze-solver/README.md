# Résolution automatique d'un labyrinthe par apprentissage par renforcement

Un agent apprend à sortir d'un labyrinthe par essais et erreurs (Q-learning).

## 1. Formulation du problème

Aller de l'entrée à la sortie d'un labyrinthe sans connaître son plan.

## 2. Description du problème

C'est un processus de décision de Markov :

- **état** : la case occupée ;
- **actions** : haut, droite, bas, gauche ;
- **récompenses** : +100 à la sortie, -1 par déplacement, -5 contre un mur ;
- **but** : maximiser la somme des récompenses, donc sortir au plus vite.

## 3. Modélisation et représentation

Une table Q donne, pour chaque case et chaque action, la valeur estimée de cette
action. Elle est nulle au départ : l'agent ne sait rien.

## 4. Algorithme choisi

Q-learning. Après chaque déplacement :

```
Q(s,a) <- Q(s,a) + alpha * (r + gamma * max Q(s',a') - Q(s,a))
```

- **alpha** (0,5) : vitesse d'apprentissage ;
- **gamma** (0,99) : importance des récompenses futures ;
- **epsilon** (de 1 à 0,05) : probabilité d'essayer une action au hasard.

## 5. Architecture de la solution

```
main.py              ouvre la fenêtre
maze/grid.py         labyrinthe, génération, longueur optimale (vérification)
maze/qlearning.py    environnement et agent
maze/ui.py           fenêtre et apprentissage animé
compare.py           influence des paramètres
```

## 6. Implémentation et simulation

```
python main.py       ouvre la fenêtre, puis cliquer sur Apprendre
python compare.py    l'étude comparative, en console
```

Les flèches montrent l'action préférée de l'agent dans chaque case, le bleu la
valeur estimée, le jaune le chemin appris. Aucune dépendance.

## 7. Optimisation et comparaison

30 labyrinthes 15x21, 600 épisodes chacun.

| Variante | Chemin optimal | Déplacements pendant l'apprentissage |
|---|---|---|
| référence | 30/30 | 63 075 |
| alpha = 0,1 | 30/30 | 91 767 |
| alpha = 1,0 | 30/30 | 61 327 |
| gamma = 0,8 | 30/30 | 63 229 |
| epsilon fixe 0,3 | 30/30 | 51 551 |
| sans exploration | 30/30 | 37 882 |

## 8. Interprétation des résultats

- Toutes les variantes trouvent le chemin optimal ; elles diffèrent par le coût
  de l'apprentissage.
- Un alpha faible (0,1) apprend plus lentement : environ 45 % de déplacements en plus.
- Sans exploration aléatoire, l'agent apprend ici le plus vite : la table démarre
  à 0 alors que chaque pas coûte -1, donc toute action non essayée paraît
  meilleure. Il explore de lui-même.

## 9. Limites et perspectives

- La table ne vaut que pour un labyrinthe : un nouveau plan demande de réapprendre.
- Elle grandit avec le nombre de cases.
- Pistes : SARSA, Deep Q-learning, labyrinthes plus grands.
