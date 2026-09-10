from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QObject, Signal

from app.core.constants import IGNORED_DIRS
from app.models.file_info import FileInfo
from app.services.types import classify


class Scanner(QObject):
    # Recorre las carpetas seleccionadas y emite progreso y resultados.
    progress = Signal(int, str)
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, roots):
        super().__init__()
        self.roots = [Path(root) for root in roots]
        self.cancelled = False

    def cancel(self):
        # Detiene el recorrido en el siguiente punto seguro.
        self.cancelled = True

    def run(self):
        # Recorre el árbol sin seguir enlaces simbólicos ni directorios ignorados.
        result = []
        count = 0
        stack = list(reversed(self.roots))

        try:
            while stack and not self.cancelled:
                current = stack.pop()

                try:
  
                    entries = list(current.iterdir())
                except (OSError, PermissionError):
                    continue

                for entry in entries:
                    if self.cancelled:
                        break

                    try:
                        if entry.is_symlink():
                            continue

                        if entry.is_dir():
                            if entry.name not in IGNORED_DIRS:
                                stack.append(entry)
                            continue

                        if not entry.is_file():
                            continue

                        stat = entry.stat()
                        result.append(
                            FileInfo(
                                path=entry,
                                name=entry.name,
                                extension=entry.suffix.lower(),
                                file_type=classify(entry),
                                size=stat.st_size,
                                modified=datetime.fromtimestamp(stat.st_mtime),
                            )
                        )
                        count += 1

                        if count % 100 == 0:
                            self.progress.emit(count, str(entry))

                    except (OSError, PermissionError):
                        continue

            self.finished.emit(result)

        except Exception as exc:
            self.failed.emit(str(exc))
