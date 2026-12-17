import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


DEFAULT_BLOCK_SIZE = 4096


@dataclass(frozen=True)
class EntropyRegion:
    offset: int
    size: int
    entropy: float
    classification: str


@dataclass(frozen=True)
class EntropyResult:
    overall_entropy: float
    classification: str
    regions: tuple[EntropyRegion, ...]
    block_size: int
    file_size: int
    highest_region: EntropyRegion | None
    lowest_region: EntropyRegion | None


def calculate_entropy(data: bytes) -> float:
    """Calculate Shannon entropy in bits per byte."""

    if not data:
        return 0.0

    counts = Counter(data)
    length = len(data)
    entropy = 0.0

    for count in counts.values():
        probability = count / length
        entropy -= probability * math.log2(probability)

    return entropy


def classify_entropy(entropy: float) -> str:
    """Convert an entropy score into a readable assessment."""

    if entropy < 3.0:
        return "LOW"

    if entropy < 5.5:
        return "MODERATE"

    if entropy < 7.0:
        return "HIGH"

    return "VERY HIGH"


def analyze_entropy(
    file_path: str | Path,
    block_size: int = DEFAULT_BLOCK_SIZE,
) -> EntropyResult:
    """Analyze file entropy globally and in fixed-size regions."""

    if block_size <= 0:
        raise ValueError("Block size must be greater than zero.")

    path = Path(file_path)
    file_size = path.stat().st_size

    regions = []
    total_counts = Counter()
    total_bytes = 0
    offset = 0

    with path.open("rb") as evidence_file:
        while True:
            block = evidence_file.read(block_size)

            if not block:
                break

            region_entropy = calculate_entropy(block)

            regions.append(
                EntropyRegion(
                    offset=offset,
                    size=len(block),
                    entropy=region_entropy,
                    classification=classify_entropy(region_entropy),
                )
            )

            total_counts.update(block)
            total_bytes += len(block)
            offset += len(block)

    if total_bytes == 0:
        overall_entropy = 0.0
    else:
        overall_entropy = 0.0

        for count in total_counts.values():
            probability = count / total_bytes
            overall_entropy -= probability * math.log2(probability)

    region_tuple = tuple(regions)

    highest_region = (
        max(region_tuple, key=lambda region: region.entropy)
        if region_tuple
        else None
    )

    lowest_region = (
        min(region_tuple, key=lambda region: region.entropy)
        if region_tuple
        else None
    )

    return EntropyResult(
        overall_entropy=overall_entropy,
        classification=classify_entropy(overall_entropy),
        regions=region_tuple,
        block_size=block_size,
        file_size=file_size,
        highest_region=highest_region,
        lowest_region=lowest_region,
    )