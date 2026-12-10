"""Optimisation et comparaison : ordre naïf des cases contre heuristique MRV.

Les deux stratégies explorent le même espace de recherche. Seuls changent le
choix de la prochaine case et la propagation des contraintes.
"""

from sudoku.board import Board
from sudoku.report import comparison_lines, summary_lines
from sudoku.library import load
from sudoku.solver import MRV, NAIVE, solve

NODE_LIMIT = 300_000


def main():
    summary = []
    for name, digits in load():
        results = []
        for label, strategy in (("MRV + propagation", MRV), ("naïve", NAIVE)):
            _, stats = solve(Board.from_string(digits), strategy, max_nodes=NODE_LIMIT)
            results.append((label, stats))
        print(f"\ngrille : {name}")
        print("\n".join(comparison_lines(results)))
        summary.append((name, results[0][1], results[1][1]))

    print()
    print("\n".join(summary_lines(summary)))
    print("\n  « nœuds » = cases où la recherche a dû choisir un chiffre.")
    print("  Une grille résolue sans recherche l'a été par la seule propagation des contraintes.")


if __name__ == "__main__":
    main()
