import hashlib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class HashResults:
    """Cryptographic fingerprints calculated for an evidence file."""

    sha256: str
    sha1: str
    md5: str


def calculate_hashes(
    file_path: str | Path,
    chunk_size: int = 1024 * 1024,
) -> HashResults:
    """Calculate cryptographic hashes without modifying the file."""

    path = Path(file_path)

    sha256 = hashlib.sha256()
    sha1 = hashlib.sha1()
    md5 = hashlib.md5()

    with path.open("rb") as evidence_file:
        while chunk := evidence_file.read(chunk_size):
            sha256.update(chunk)
            sha1.update(chunk)
            md5.update(chunk)

    return HashResults(
        sha256=sha256.hexdigest(),
        sha1=sha1.hexdigest(),
        md5=md5.hexdigest(),
    )