from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

@dataclass(slots=True)
class FileInfo:
    # Metadatos básicos recopilados durante el escaneo.
    path: Path
    name: str
    extension: str
    file_type: str
    size: int
    modified: datetime
