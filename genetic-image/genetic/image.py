"""Chargement de l'image cible et conversion en tableau de pixels."""

import numpy as np
from PIL import Image


def load_target(path, size=64):
    """L'image cible, réduite à size x size et convertie en RGB."""
    picture = Image.open(path).convert("RGB").resize((size, size), Image.LANCZOS)
    return np.asarray(picture, dtype=np.uint8)


def save(array, path):
    Image.fromarray(np.asarray(array, dtype=np.uint8)).save(path)


def side_by_side(target, best, path, scale=6):
    """Cible et meilleur individu côte à côte, agrandis pour la lecture."""
    height, width = target.shape[:2]
    canvas = Image.new("RGB", (width * 2 * scale + scale, height * scale), (255, 255, 255))
    for index, array in enumerate((target, best)):
        picture = Image.fromarray(np.asarray(array, dtype=np.uint8))
        picture = picture.resize((width * scale, height * scale), Image.NEAREST)
        canvas.paste(picture, (index * (width * scale + scale), 0))
    canvas.save(path)
