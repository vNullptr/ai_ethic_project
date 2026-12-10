"""Fonction d'évaluation : ressemblance d'un individu avec l'image cible."""

import numpy as np


def similarity(population, target):
    """Score dans [0, 1], 1 = identique à la cible.

    population : (n, h, w, 3) ; retour : (n,)
    """
    gap = np.abs(population.astype(np.int16) - target.astype(np.int16))
    return 1.0 - gap.reshape(len(population), -1).mean(axis=1) / 255.0
