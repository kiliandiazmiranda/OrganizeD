from pathlib import Path

from app.core.constants import CATEGORIES


def classify(path: Path) -> str:
    # Clasifica el archivo según su extensión.
    extension = path.suffix.lower()

    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category

    return "Otros"
