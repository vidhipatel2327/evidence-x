import pytest

from evidence_x.analysis.hex_viewer import read_hex_page


def test_hex_page_formats_bytes(tmp_path):
    test_file = tmp_path / "sample.bin"
    test_file.write_bytes(b"Evidence X\x00\x01ABC")

    page = read_hex_page(test_file)

    assert page.start_offset == 0
    assert page.file_size == 15
    assert len(page.rows) == 1
    assert page.rows[0].offset == 0
    assert page.rows[0].hex_bytes == "45 76 69 64 65 6E 63 65 20 58 00 01 41 42 43"
    assert page.rows[0].ascii_text == "Evidence X..ABC"


def test_hex_page_reads_only_requested_chunk(tmp_path):
    test_file = tmp_path / "large.bin"
    test_file.write_bytes(bytes(range(256)) * 40)

    page = read_hex_page(test_file, start_offset=4096, page_size=4096)

    assert page.start_offset == 4096
    assert page.end_offset == 8192
    assert page.has_previous is True
    assert page.has_next is True
    assert len(page.rows) == 256


def test_hex_page_rejects_negative_offset(tmp_path):
    test_file = tmp_path / "sample.bin"
    test_file.write_bytes(b"test")

    with pytest.raises(ValueError):
        read_hex_page(test_file, start_offset=-1)