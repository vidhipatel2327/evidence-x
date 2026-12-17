from dataclasses import dataclass
from pathlib import Path


DEFAULT_MIN_LENGTH = 4
DEFAULT_CHUNK_SIZE = 1024 * 1024
MAX_RESULTS = 10_000


@dataclass(frozen=True)
class ExtractedString:
    offset: int
    length: int
    value: str


@dataclass(frozen=True)
class StringsResult:
    strings: tuple[ExtractedString, ...]
    total_found: int
    truncated: bool


def extract_strings(
    file_path: str | Path,
    min_length: int = DEFAULT_MIN_LENGTH,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    max_results: int = MAX_RESULTS,
) -> StringsResult:
    """Extract printable ASCII strings from a file without modifying it."""

    if min_length < 1:
        raise ValueError("Minimum string length must be at least 1.")

    if chunk_size < 1:
        raise ValueError("Chunk size must be greater than zero.")

    if max_results < 1:
        raise ValueError("Maximum results must be greater than zero.")

    path = Path(file_path)
    results = []

    current_bytes = bytearray()
    current_start = 0
    absolute_offset = 0
    total_found = 0
    truncated = False

    with path.open("rb") as evidence_file:
        while True:
            chunk = evidence_file.read(chunk_size)

            if not chunk:
                break

            for byte in chunk:
                if 32 <= byte <= 126:
                    if not current_bytes:
                        current_start = absolute_offset

                    current_bytes.append(byte)

                else:
                    if len(current_bytes) >= min_length:
                        total_found += 1

                        if len(results) < max_results:
                            results.append(
                                ExtractedString(
                                    offset=current_start,
                                    length=len(current_bytes),
                                    value=current_bytes.decode("ascii"),
                                )
                            )
                        else:
                            truncated = True

                    current_bytes.clear()

                absolute_offset += 1

    if len(current_bytes) >= min_length:
        total_found += 1

        if len(results) < max_results:
            results.append(
                ExtractedString(
                    offset=current_start,
                    length=len(current_bytes),
                    value=current_bytes.decode("ascii"),
                )
            )
        else:
            truncated = True

    return StringsResult(
        strings=tuple(results),
        total_found=total_found,
        truncated=truncated,
    )