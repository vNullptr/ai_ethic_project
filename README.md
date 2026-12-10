# Projet d'intelligence artificielle — quatre algorithmes, quatre problèmes

Chaque membre du groupe traite un problème concret avec une famille
d'algorithmes différente du module. Les quatre dossiers sont indépendants :
chacun s'installe, se lance et se présente seul.

| Dossier | Problème | Famille d'algorithmes | Membre |
|---|---|---|---|
| `expert-system-network/` | Diagnostic de pannes réseau | Algorithmes logiques et symboliques | *Latifi* |
| `genetic-image/` | Reconstruction d'une image | Algorithmes heuristiques et métaheuristiques | *Rayan* |
| `sudoku-solver/` | Résolution automatique d'un Sudoku | Algorithmes de recherche | *Younes* |
| `maze-solver/` | Résolution automatique d'un labyrinthe | Apprentissage par renforcement | *Amine* |

## Prérequis

Python 3.10 ou plus. Chaque dossier possède son propre `requirements.txt` ;
ceux du Sudoku et du labyrinthe sont vides, ces projets n'utilisant que la
bibliothèque standard.

```
cd <dossier>
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Structure commune

Les quatre projets suivent la même organisation, ce qui permet de les présenter
comme un seul travail :

- `main.py` — ouvre la fenêtre de démonstration, rien d'autre ;
- un paquet (`sudoku/`, `genetic/`, `expert/`, `maze/`) qui contient l'algorithme ;
- `compare.py` — l'étape « optimisation et comparaison », en console, hors démonstration ;
- `README.md` — le problème, la modélisation, l'algorithme et l'interprétation des résultats.

Chaque démonstration est une fenêtre : `python main.py` suffit, sans option ni
menu. Le Sudoku, le labyrinthe et le système expert utilisent `tkinter` (bibliothèque
standard), la reconstruction d'image utilise la fenêtre de `matplotlib`.
