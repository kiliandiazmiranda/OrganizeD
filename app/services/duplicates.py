from collections import defaultdict
from pathlib import Path
import hashlib


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    # Calcula el hash del contenido en bloques para no cargar todo el archivo.
    digest = hashlib.sha256()

    with path.open("rb") as file:
        while chunk := file.read(chunk_size):
            digest.update(chunk)

    return digest.hexdigest()


def byte_equal(a: Path, b: Path, chunk_size: int = 1024 * 1024) -> bool:
    # Confirma que dos archivos tengan exactamente el mismo contenido.
    try:
        if a.stat().st_size != b.stat().st_size:
            return False

        with a.open("rb") as fa, b.open("rb") as fb:
            while True:
                left = fa.read(chunk_size)
                right = fb.read(chunk_size)

                if left != right:
                    return False

                if not left:
                    return True

    except (OSError, PermissionError):
        return False


def find_duplicates(files):
    # Verifica duplicados progresivamente: tamaño, SHA-256 y bytes.
    # El tamaño reduce primero el número de archivos que deben compararse.
    by_size = defaultdict(list)

    for file in files:
        by_size[file.size].append(file)

    groups = []

    for same_size in by_size.values():
        if len(same_size) < 2:
            continue

        # SHA-256 reduce aún más los candidatos antes de comparar bytes.
        by_hash = defaultdict(list)

        for file in same_size:
            try:
                by_hash[sha256_file(file.path)].append(file)
            except (OSError, PermissionError):
                continue

        for same_hash in by_hash.values():
            if len(same_hash) < 2:
                continue

            remaining = list(same_hash)

            while remaining:
                base = remaining.pop(0)
                group = [base]
                not_equal = []

                for candidate in remaining:
                    if byte_equal(base.path, candidate.path):
                        group.append(candidate)
                    else:
                        not_equal.append(candidate)

                remaining = not_equal

                if len(group) > 1:
                    groups.append(group)

    return groups
