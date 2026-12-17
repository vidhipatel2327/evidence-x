from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Evidence:
    """Represents a file being examined by Evidence X."""

    path: Path
    name: str
    size_bytes: int
    extension: str

    @classmethod
    def from_path(cls, file_path: str | Path) -> "Evidence":
        path = Path(file_path).expanduser().resolve()

        if not path.exists():
            raise FileNotFoundError(f"Evidence file does not exist: {path}")

        if not path.is_file():
            raise ValueError(f"Evidence path is not a file: {path}")

        return cls(
            path=path,
            name=path.name,
            size_bytes=path.stat().st_size,
            extension=path.suffix.lower(),
        )