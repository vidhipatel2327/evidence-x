from dataclasses import dataclass

from evidence_x.analysis.entropy_analyzer import EntropyResult
from evidence_x.analysis.metadata_analyzer import MetadataResult
from evidence_x.models.investigation import InvestigationResult


@dataclass(frozen=True)
class ForensicFinding:
    title: str
    description: str
    severity: str


def build_core_findings(
    result: InvestigationResult,
) -> tuple[ForensicFinding, ...]:
    """Build findings available immediately after file investigation."""

    findings = []

    if result.identity.recognized:
        findings.append(
            ForensicFinding(
                title="✓  FILE IDENTIFIED",
                description=(
                    f"{result.identity.format_name} detected "
                    "from its binary signature."
                ),
                severity="success",
            )
        )
    else:
        findings.append(
            ForensicFinding(
                title="•  UNKNOWN SIGNATURE",
                description=(
                    "No supported file signature was identified."
                ),
                severity="info",
            )
        )

    if result.extension_match is True:
        findings.append(
            ForensicFinding(
                title="✓  EXTENSION VERIFIED",
                description=(
                    "The claimed extension agrees with "
                    "the detected format."
                ),
                severity="success",
            )
        )

    elif result.extension_match is False:
        claimed_extension = (
            result.evidence.extension
            or "no extension"
        )

        findings.append(
            ForensicFinding(
                title="⚠  EXTENSION MISMATCH",
                description=(
                    f"File claims {claimed_extension}, but "
                    f"its contents identify as "
                    f"{result.identity.format_name}."
                ),
                severity="warning",
            )
        )

    findings.append(
        ForensicFinding(
            title="✓  INTEGRITY CAPTURED",
            description=(
                "SHA-256, SHA-1 and MD5 fingerprints "
                "were calculated."
            ),
            severity="success",
        )
    )

    return tuple(findings)


def build_metadata_findings(
    metadata: MetadataResult,
) -> tuple[ForensicFinding, ...]:
    """Build findings discovered during metadata analysis."""

    findings = []

    if metadata.exif or metadata.xmp:
        sources = []

        if metadata.exif:
            sources.append("EXIF")

        if metadata.xmp:
            sources.append("XMP")

        findings.append(
            ForensicFinding(
                title="✓  EMBEDDED METADATA",
                description=(
                    f"{' and '.join(sources)} metadata "
                    "was recovered from the evidence."
                ),
                severity="success",
            )
        )

    if metadata.xmp:
        findings.append(
            ForensicFinding(
                title="•  XMP DETECTED",
                description=(
                    f"{len(metadata.xmp)} structured XMP "
                    f"field{'s' if len(metadata.xmp) != 1 else ''} "
                    "were recovered."
                ),
                severity="info",
            )
        )

    user_comment = _find_metadata_value(
        metadata.xmp,
        "User Comment",
    )

    if (
        user_comment
        and "screenshot" in user_comment.lower()
    ):
        findings.append(
            ForensicFinding(
                title="•  IMAGE CONTEXT",
                description=(
                    "Embedded XMP metadata identifies "
                    "the image as a screenshot."
                ),
                severity="info",
            )
        )

    if (
        metadata.gps is not None
        and metadata.gps.latitude is not None
        and metadata.gps.longitude is not None
    ):
        findings.append(
            ForensicFinding(
                title="⚠  GPS METADATA PRESENT",
                description=(
                    "Embedded geographic coordinates "
                    "were recovered from the evidence."
                ),
                severity="warning",
            )
        )

    return tuple(findings)


def build_entropy_findings(
    entropy: EntropyResult,
) -> tuple[ForensicFinding, ...]:
    """Build findings discovered during entropy analysis."""

    if entropy.classification == "VERY HIGH":
        return (
            ForensicFinding(
                title="•  VERY HIGH ENTROPY",
                description=(
                    f"Overall entropy is "
                    f"{entropy.overall_entropy:.3f} / 8.000. "
                    "This can be consistent with compressed, "
                    "encrypted, or densely encoded data."
                ),
                severity="info",
            ),
        )

    if entropy.classification == "HIGH":
        return (
            ForensicFinding(
                title="•  HIGH ENTROPY",
                description=(
                    f"Overall entropy is "
                    f"{entropy.overall_entropy:.3f} / 8.000."
                ),
                severity="info",
            ),
        )

    return ()


def _find_metadata_value(
    entries,
    name: str,
) -> str | None:
    for entry in entries:
        if entry.name.lower() == name.lower():
            return entry.value

    return None