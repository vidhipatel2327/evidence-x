from dataclasses import dataclass

from evidence_x.analysis.file_identity import FileIdentity
from evidence_x.analysis.hashing import HashResults
from evidence_x.models.evidence import Evidence


@dataclass(frozen=True)
class InvestigationResult:
    """Complete result of the initial Evidence X examination."""

    evidence: Evidence
    identity: FileIdentity
    extension_match: bool | None
    hashes: HashResults