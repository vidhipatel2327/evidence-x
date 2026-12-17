from datetime import datetime

from evidence_x.analysis.entropy_analyzer import EntropyResult
from evidence_x.analysis.findings_analyzer import (
    build_entropy_findings,
    build_metadata_findings,
)
from evidence_x.analysis.metadata_analyzer import (
    FileSystemMetadata,
    GPSMetadata,
    ImageMetadata,
    MetadataEntry,
    MetadataResult,
)


def _filesystem_metadata():
    now = datetime.now()

    return FileSystemMetadata(
        created=now,
        modified=now,
        accessed=now,
        size_bytes=100,
    )


def test_xmp_generates_metadata_findings():
    metadata = MetadataResult(
        filesystem=_filesystem_metadata(),
        image=ImageMetadata(
            format_name="PNG",
            width=100,
            height=100,
            mode="RGB",
        ),
        exif=(),
        xmp=(
            MetadataEntry(
                name="User Comment",
                value="Screenshot",
            ),
        ),
        gps=None,
    )

    findings = build_metadata_findings(metadata)

    titles = {
        finding.title
        for finding in findings
    }

    assert "✓  EMBEDDED METADATA" in titles
    assert "•  XMP DETECTED" in titles
    assert "•  IMAGE CONTEXT" in titles


def test_gps_generates_warning():
    metadata = MetadataResult(
        filesystem=_filesystem_metadata(),
        image=None,
        exif=(),
        xmp=(),
        gps=GPSMetadata(
            latitude=33.0,
            longitude=-83.0,
        ),
    )

    findings = build_metadata_findings(metadata)

    assert any(
        finding.title == "⚠  GPS METADATA PRESENT"
        and finding.severity == "warning"
        for finding in findings
    )


def test_very_high_entropy_generates_finding():
    entropy = EntropyResult(
        overall_entropy=7.9,
        classification="VERY HIGH",
        regions=(),
        block_size=4096,
        file_size=100,
        highest_region=None,
        lowest_region=None,
    )

    findings = build_entropy_findings(entropy)

    assert len(findings) == 1
    assert findings[0].title == "•  VERY HIGH ENTROPY"
    assert "7.900" in findings[0].description


def test_moderate_entropy_does_not_create_noise():
    entropy = EntropyResult(
        overall_entropy=4.2,
        classification="MODERATE",
        regions=(),
        block_size=4096,
        file_size=100,
        highest_region=None,
        lowest_region=None,
    )

    assert build_entropy_findings(entropy) == ()