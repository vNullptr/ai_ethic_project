"""Tableaux texte pour l'étude comparative (compare.py)."""

import sys

# Les consoles Windows démarrent sur une page de code historique : on force l'UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def comparison_lines(results):
    lines = [f"  {'stratégie':<20}{'nœuds':>9}{'essais':>9}{'retours':>9}{'déduites':>10}{'temps':>10}",
             "  " + "-" * 67]
    for label, stats in results:
        name = label + (" (abandon)" if stats.aborted else "")
        lines.append(f"  {name:<20}{stats.nodes:>9}{stats.assignments:>9}{stats.backtracks:>9}"
                     f"{stats.propagated:>10}{stats.seconds:>9.3f}s")
    return lines


def summary_lines(rows):
    """Une ligne par grille : ce que l'heuristique économise."""
    lines = [f"  {'grille':<16}{'nœuds MRV':>11}{'nœuds naïve':>13}{'gain':>24}",
             "  " + "-" * 64]
    for name, smart, naive in rows:
        gain = "résolue sans recherche" if smart.nodes == 0 else f"x{naive.nodes / smart.nodes:.0f}"
        count = f"{naive.nodes}" + ("+" if naive.aborted else "")
        lines.append(f"  {name:<16}{smart.nodes:>11}{count:>13}{gain:>24}")
    return lines
