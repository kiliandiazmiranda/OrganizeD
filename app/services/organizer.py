from pathlib import Path
import shutil


def unique_path(path: Path) -> Path:
    # Genera un nombre alternativo cuando el destino ya existe.
    if not path.exists():
        return path

    number = 1

    while True:
        candidate = path.with_name(f"{path.stem} ({number}){path.suffix}")

        if not candidate.exists():
            return candidate

        number += 1


def build_plan(files, root: Path):
    # Prepara los movimientos sin modificar todavía ningún archivo.
    plan = []

    for file in files:
        destination_dir = root / file.file_type
        destination = destination_dir / file.name

        if file.path.parent.resolve() == destination_dir.resolve():
            continue

        plan.append((file.path, unique_path(destination)))

    return plan


def execute_plan(plan):
    # Ejecuta los movimientos y separa operaciones exitosas de fallos.
    moved = []
    failed = []

    for source, destination in plan:
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            final_destination = unique_path(destination)
            shutil.move(str(source), str(final_destination))
            moved.append((source, final_destination))
        except (OSError, shutil.Error) as exc:
            failed.append((source, str(exc)))

    return moved, failed


def cleanup_empty_dirs(root: Path):
    # Elimina solo carpetas vacías y nunca elimina la carpeta raíz.
    removed = []
    if not root.exists() or not root.is_dir():
        return removed

    for directory in sorted(
        (p for p in root.rglob("*") if p.is_dir()),
        key=lambda p: len(p.parts),
        reverse=True,
    ):
        if directory.resolve() == root.resolve():
            continue

        try:
            if not any(directory.iterdir()):
                directory.rmdir()
                removed.append(directory)
        except (OSError, PermissionError):
            continue

    return removed
