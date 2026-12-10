"""Boucle de l'algorithme génétique : évaluer, sélectionner, croiser, muter."""

import time
from dataclasses import dataclass

import numpy as np

from .fitness import similarity
from .operators import crossover, jitter_pixels, paint_patch, random_population, tournament


@dataclass
class Settings:
    population: int = 40
    elite: int = 2
    crossover_rate: float = 0.6
    crossover_mode: str = "bloc"
    patch_span: float = 0.3      # 0 désactive la mutation par aplat
    pixel_rate: float = 0.01     # 0 désactive la mutation fine
    pixel_strength: int = 32
    generations: int = 4000
    seed: int | None = None


@dataclass
class Snapshot:
    generation: int
    best: np.ndarray
    score: float
    average: float
    seconds: float


def evolve(target, settings, on_snapshot=None, every=50):
    """Retourne (meilleur individu, historique [(génération, meilleur, moyenne)])."""
    rng = np.random.default_rng(settings.seed)
    population = random_population(settings.population, target.shape, rng)
    history = []
    start = time.perf_counter()

    for generation in range(1, settings.generations + 1):
        scores = similarity(population, target)
        ranking = np.argsort(scores)[::-1]
        population, scores = population[ranking], scores[ranking]
        history.append((generation, float(scores[0]), float(scores.mean())))

        if on_snapshot and (generation == 1 or generation % every == 0
                            or generation == settings.generations):
            on_snapshot(Snapshot(generation, population[0], float(scores[0]),
                                 float(scores.mean()), time.perf_counter() - start))

        elite = population[:settings.elite].copy()
        children = crossover(tournament(population, scores, rng), rng,
                             settings.crossover_rate, settings.crossover_mode)
        if settings.patch_span:
            children = paint_patch(children, rng, settings.patch_span)
        if settings.pixel_rate:
            children = jitter_pixels(children, rng, settings.pixel_rate, settings.pixel_strength)
        children[:settings.elite] = elite
        population = children

    scores = similarity(population, target)
    return population[int(scores.argmax())], history
