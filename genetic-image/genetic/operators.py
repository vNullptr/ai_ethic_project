"""Opérateurs génétiques : population initiale, sélection, croisement, mutations.

Un individu est une image complète : un tableau (h, w, 3) d'octets. Son génome
est donc l'ensemble de ses pixels.
"""

import numpy as np


def random_population(size, shape, rng):
    """Des images de bruit : aucune information sur la cible."""
    return rng.integers(0, 256, size=(size, *shape), dtype=np.uint8)


def tournament(population, scores, rng, entrants=3):
    """Sélection par tournoi : on tire `entrants` individus, le meilleur gagne."""
    draws = rng.integers(0, len(population), size=(len(population), entrants))
    winners = draws[np.arange(len(population)), scores[draws].argmax(axis=1)]
    return population[winners]


def crossover(parents, rng, rate=0.6, mode="bloc"):
    """Croisement de deux parents consécutifs.

    "bloc"     : un rectangle est échangé, ce qui préserve les structures.
    "uniforme" : chaque pixel est tiré de l'un ou l'autre parent.
    """
    children = parents.copy()
    for first in range(0, len(parents) - 1, 2):
        if rng.random() > rate:
            continue
        second = first + 1
        mask = (_block_mask(parents.shape[1:3], rng) if mode == "bloc"
                else rng.random(parents.shape[1:3]) < 0.5)
        children[first][mask] = parents[second][mask]
        children[second][mask] = parents[first][mask]
    return children


def paint_patch(population, rng, span=0.3):
    """Mutation par aplat : un rectangle reçoit une couleur unique tirée au sort.

    C'est elle qui permet de couvrir vite les grandes zones uniformes.
    """
    mutants = population.copy()
    count, height, width = mutants.shape[:3]
    for index in range(count):
        box_height = int(rng.integers(1, max(2, int(height * span))))
        box_width = int(rng.integers(1, max(2, int(width * span))))
        top = int(rng.integers(0, height - box_height + 1))
        left = int(rng.integers(0, width - box_width + 1))
        mutants[index, top:top + box_height, left:left + box_width] = rng.integers(0, 256, size=3, dtype=np.uint8)
    return mutants


def jitter_pixels(population, rng, rate=0.01, strength=32):
    """Mutation fine : une fraction `rate` des pixels est légèrement perturbée."""
    mask = rng.random(population.shape[:3]) < rate
    shift = np.zeros(population.shape, dtype=np.int16)
    shift[mask] = rng.integers(-strength, strength + 1, size=(int(mask.sum()), 3))
    return np.clip(population.astype(np.int16) + shift, 0, 255).astype(np.uint8)


def _block_mask(shape, rng):
    """Un rectangle aléatoire de l'image."""
    height, width = shape
    top, left = int(rng.integers(0, height)), int(rng.integers(0, width))
    mask = np.zeros(shape, dtype=bool)
    mask[top:top + int(rng.integers(1, height // 2 + 1)), left:left + int(rng.integers(1, width // 2 + 1))] = True
    return mask
