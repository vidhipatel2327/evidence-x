import pytest

from evidence_x.models.evidence import Evidence


def test_evidence_from_path(tmp_path):
    test_file = tmp_path / "sample.JPG"
    test_file.write_bytes(b"test evidence")

    evidence = Evidence.from_path(test_file)

    assert evidence.name == "sample.JPG"
    assert evidence.extension == ".jpg"
    assert evidence.size_bytes == len(b"test evidence")
    assert evidence.path == test_file.resolve()


def test_missing_evidence_raises_error(tmp_path):
    missing_file = tmp_path / "missing.bin"

    with pytest.raises(FileNotFoundError):
        Evidence.from_path(missing_file)