import pytest

from evidence_x.analysis.strings_analyzer import extract_strings


def test_extracts_ascii_strings(tmp_path):
    test_file = tmp_path / "sample.bin"
    test_file.write_bytes(
        b"\x00Hello World\x00\x01Evidence X\x00ABC\x00"
    )

    result = extract_strings(test_file, min_length=4)

    assert result.total_found == 2
    assert result.strings[0].value == "Hello World"
    assert result.strings[0].offset == 1
    assert result.strings[1].value == "Evidence X"


def test_respects_minimum_length(tmp_path):
    test_file = tmp_path / "sample.bin"
    test_file.write_bytes(b"\x00ABC\x00ABCD\x00ABCDE\x00")

    result = extract_strings(test_file, min_length=5)

    assert result.total_found == 1
    assert result.strings[0].value == "ABCDE"


def test_string_can_cross_chunk_boundary(tmp_path):
    test_file = tmp_path / "boundary.bin"
    test_file.write_bytes(b"\x00ABCDE12345\x00")

    result = extract_strings(
        test_file,
        min_length=4,
        chunk_size=4,
    )

    assert result.total_found == 1
    assert result.strings[0].value == "ABCDE12345"
    assert result.strings[0].offset == 1


def test_limits_stored_results(tmp_path):
    test_file = tmp_path / "many.bin"
    test_file.write_bytes(
        b"AAAA\x00BBBB\x00CCCC\x00DDDD\x00"
    )

    result = extract_strings(
        test_file,
        min_length=4,
        max_results=2,
    )

    assert result.total_found == 4
    assert len(result.strings) == 2
    assert result.truncated is True


def test_rejects_invalid_minimum_length(tmp_path):
    test_file = tmp_path / "sample.bin"
    test_file.write_bytes(b"Evidence")

    with pytest.raises(ValueError):
        extract_strings(test_file, min_length=0)