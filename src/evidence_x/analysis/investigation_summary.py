from dataclasses import dataclass

from evidence_x.analysis.entropy_analyzer import EntropyResult
from evidence_x.analysis.metadata_analyzer import MetadataResult
from evidence_x.models.investigation import InvestigationResult


@dataclass(frozen=True)
class InvestigationSummary:
    format_integrity: str
    embedded_metadata: str
    location_data: str
    entropy: str
    extension_anomaly: str
    warning_count: int


def build_investigation_summary(
    investigation: InvestigationResult,
    metadata: MetadataResult | None = None,
    entropy: EntropyResult | None = None,
) -> InvestigationSummary:
    """Build a concise evidence assessment without making malware claims."""

    if investigation.extension_match is True:
        format_integrity = "VERIFIED"
        extension_anomaly = "NONE"
        warning_count = 0

    elif investigation.extension_match is False:
        format_integrity = "MISMATCH"
        extension_anomaly = "DETECTED"
        warning_count = 1

    else:
        format_integrity = "UNVERIFIED"
        extension_anomaly = "UNKNOWN"
        warning_count = 0

    if metadata is None:
        embedded_metadata = "NOT ANALYZED"
        location_data = "NOT ANALYZED"
    else:
        embedded_metadata = (
            "PRESENT"
            if metadata.exif or metadata.xmp
            else "NONE"
        )

        gps = metadata.gps

        location_data = (
            "PRESENT"
            if (
                gps is not None
                and gps.latitude is not None
                and gps.longitude is not None
            )
            else "NONE"
        )

        if location_data == "PRESENT":
            warning_count += 1

    entropy_status = (
        entropy.classification
        if entropy is not None
        else "NOT ANALYZED"
    )

    return InvestigationSummary(
        format_integrity=format_integrity,
        embedded_metadata=embedded_metadata,
        location_data=location_data,
        entropy=entropy_status,
        extension_anomaly=extension_anomaly,
        warning_count=warning_count,
    )