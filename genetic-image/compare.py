"""Optimisation et comparaison : effet des opérateurs et des paramètres.

Trois expériences, chacune sur la même image et la même graine aléatoire :
le type de mutation, la taille de la population, le nombre d'élites.
"""

import sys
from pathlib import Path

from genetic.display import save_runs
from genetic.evolution import Settings, evolve
from genetic.image import load_target

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "output"
SIZE = 48
GENERATIONS = 1500

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

EXPERIMENTS = {
    "mutation": {
        "aplats + pixels": Settings(patch_span=0.3, pixel_rate=0.01),
        "pixels seuls": Settings(patch_span=0.0, pixel_rate=0.02),
        "aplats seuls": Settings(patch_span=0.3, pixel_rate=0.0),
    },
    "population": {
        "10 individus": Settings(population=10),
        "40 individus": Settings(population=40),
        "100 individus": Settings(population=100),
    },
    "elitisme": {
        "sans élite": Settings(elite=0),
        "2 élites": Settings(elite=2),
        "8 élites": Settings(elite=8),
    },
}


def main():
    target = load_target(HERE / "samples" / "formes.png", SIZE)
    OUTPUT.mkdir(exist_ok=True)

    for name, variants in EXPERIMENTS.items():
        print(f"\n{name}")
        runs = []
        for label, base in variants.items():
            settings = Settings(**{**base.__dict__, "generations": GENERATIONS, "seed": 1})
            _, history = evolve(target, settings)
            runs.append((label, history))
            print(f"  {label:18} ressemblance finale {history[-1][1]:.2%}")
        save_runs(runs, OUTPUT / f"comparaison_{name}.png", f"Influence : {name}")

    print(f"\nCourbes écrites dans {OUTPUT}")


if __name__ == "__main__":
    main()
