from datetime import datetime

from evidence_x.analysis.findings_analyzer import ForensicFinding
from evidence_x.analysis.investigation_summary import (
    InvestigationSummary,
)
from evidence_x.analysis.metadata_analyzer import (
    FileSystemMetadata,
    MetadataResult,
)
from evidence_x.reporting.report_generator import (
    export_pdf_report,
    export_txt_report,
)


class Evidence:
    name = "evidence.bin"
    path = "/tmp/evidence.bin"
    size_bytes = 100
    extension = ".bin"


class Identity:
    format_name = "Unknown"
    mime_type = "application/octet-stream"
    signature_hex = "00 01 02"


class Hashes:
    sha256 = "a" * 64
    sha1 = "b" * 40
    md5 = "c" * 32


class Investigation:
    evidence = Evidence()
    identity = Identity()
    hashes = Hashes()
    extension_match = None


def _metadata():
    now = datetime.now()

    return MetadataResult(
        filesystem=FileSystemMetadata(
            created=now,
            modified=now,
            accessed=now,
            size_bytes=100,
        ),
        image=None,
        exif=(),
        xmp=(),
        gps=None,
    )


def _summary():
    return InvestigationSummary(
        format_integrity="UNVERIFIED",
        embedded_metadata="NONE",
        location_data="NONE",
        entropy="NOT ANALYZED",
        extension_anomaly="UNKNOWN",
        warning_count=0,
    )


def test_exports_txt_report(tmp_path):
    output = tmp_path / "report.txt"

    export_txt_report(
        output,
        Investigation(),
        _metadata(),
        None,
        (
            ForensicFinding(
                title="•  TEST FINDING",
                description="Evidence X test.",
                severity="info",
            ),
        ),
        _summary(),
    )

    text = output.read_text(
        encoding="utf-8"
    )

    assert "EVIDENCE X" in text
    assert "evidence.bin" in text
    assert "SHA-256" in text
    assert "TEST FINDING" in text


def test_exports_pdf_report(tmp_path):
    output = tmp_path / "report.pdf"

    export_pdf_report(
        output,
        Investigation(),
        _metadata(),
        None,
        (),
        _summary(),
    )

    assert output.exists()
    assert output.stat().st_size > 0

    assert output.read_bytes().startswith(
        b"%PDF"
    )