from datetime import datetime

from evidence_x.analysis.investigation_summary import (
    build_investigation_summary,
)
from evidence_x.analysis.metadata_analyzer import (
    FileSystemMetadata,
    GPSMetadata,
    MetadataResult,
)


def _filesystem():
    now = datetime.now()

    return FileSystemMetadata(
        created=now,
        modified=now,
        accessed=now,
        size_bytes=100,
    )


def test_summary_marks_gps_as_warning(
    monkeypatch,
):
    class Evidence:
        extension = ".jpg"

    class Investigation:
        extension_match = True
        evidence = Evidence()

    metadata = MetadataResult(
        filesystem=_filesystem(),
        image=None,
        exif=(),
        xmp=(),
        gps=GPSMetadata(
            latitude=33.0,
            longitude=-83.0,
        ),
    )

    summary = build_investigation_summary(
        Investigation(),
        metadata=metadata,
    )

    assert summary.format_integrity == "VERIFIED"
    assert summary.location_data == "PRESENT"
    assert summary.warning_count == 1