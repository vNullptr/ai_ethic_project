"""Reconstruction d'une image à l'aide d'un algorithme génétique.

Une population d'images de bruit évolue vers l'image cible par sélection,
croisement et mutation. Ouvre la fenêtre de démonstration.
"""

import argparse
import sys
from pathlib import Path

from genetic.display import ConsoleProgress, LiveView, save_curve
from genetic.evolution import Settings, evolve
from genetic.image import load_target, save, side_by_side

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "output"
DEFAULT_IMAGE = HERE / "samples" / "formes.png"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main():
    args = _parse_args()
    path = Path(args.image) if args.image else DEFAULT_IMAGE
    if not path.exists():
        raise SystemExit(f"Image introuvable : {path}")

    target = load_target(path, args.size)
    settings = Settings(generations=args.generations, seed=args.seed)

    print(f"\nCible : {path.name} — {args.size}x{args.size} pixels, "
          f"{target.size} gènes par individu")
    print(f"Population : {settings.population} individus, {settings.elite} élites conservées\n")

    live = None if args.no_view else LiveView(target, f"{path.name} — ")
    observers = [ConsoleProgress()] + ([live] if live else [])
    best, history = evolve(target, settings,
                           lambda snapshot: [observer(snapshot) for observer in observers],
                           every=max(1, args.generations // 50))

    OUTPUT.mkdir(exist_ok=True)
    save(best, OUTPUT / f"{path.stem}_reconstruction.png")
    side_by_side(target, best, OUTPUT / f"{path.stem}_comparaison.png")
    save_curve(history, OUTPUT / f"{path.stem}_convergence.png")

    print(f"\nRessemblance finale : {history[-1][1]:.2%} après {args.generations} générations")
    print(f"Images écrites dans {OUTPUT}\n")
    if live:
        live.hold()


def _parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", help="image cible (par défaut samples/formes.png)")
    parser.add_argument("--size", type=int, default=64, help="définition de travail")
    parser.add_argument("--generations", type=int, default=4000)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--no-view", action="store_true", help="sans fenêtre graphique")
    return parser.parse_args()


if __name__ == "__main__":
    main()
