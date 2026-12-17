from pathlib import Path

from evidence_x.analysis.file_identity import (
    extension_matches,
    identify_file,
)
from evidence_x.analysis.hashing import calculate_hashes
from evidence_x.models.evidence import Evidence
from evidence_x.models.investigation import InvestigationResult


def investigate_file(file_path: str | Path) -> InvestigationResult:
    """Perform the initial read-only examination of an evidence file."""

    evidence = Evidence.from_path(file_path)
    identity = identify_file(evidence.path)
    hashes = calculate_hashes(evidence.path)
    extension_match = extension_matches(evidence.path, identity)

    return InvestigationResult(
        evidence=evidence,
        identity=identity,
        extension_match=extension_match,
        hashes=hashes,
    )