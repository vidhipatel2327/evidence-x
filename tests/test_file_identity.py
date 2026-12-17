from evidence_x.analysis.file_identity import (
    extension_matches,
    identify_file,
)


def test_identifies_png_from_signature(tmp_path):
    test_file = tmp_path / "image.png"
    test_file.write_bytes(
        b"\x89PNG\r\n\x1a\n" + b"fake png content"
    )

    identity = identify_file(test_file)

    assert identity.recognized is True
    assert identity.format_name == "PNG Image"
    assert identity.mime_type == "image/png"
    assert extension_matches(test_file, identity) is True


def test_detects_extension_mismatch(tmp_path):
    disguised_file = tmp_path / "totally_normal.txt"
    disguised_file.write_bytes(
        b"\xff\xd8\xff" + b"fake jpeg content"
    )

    identity = identify_file(disguised_file)

    assert identity.format_name == "JPEG Image"
    assert extension_matches(disguised_file, identity) is False


def test_unknown_signature(tmp_path):
    test_file = tmp_path / "mystery.bin"
    test_file.write_bytes(b"\x01\x02\x03\x04UNKNOWN")

    identity = identify_file(test_file)

    assert identity.recognized is False
    assert identity.format_name == "Unknown"
    assert extension_matches(test_file, identity) is None