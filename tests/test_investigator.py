from evidence_x.core.investigator import investigate_file


def test_investigate_file(tmp_path):
    test_file = tmp_path / "evidence.png"
    test_file.write_bytes(
        b"\x89PNG\r\n\x1a\n" + b"Evidence X test data"
    )

    result = investigate_file(test_file)

    assert result.evidence.name == "evidence.png"
    assert result.identity.format_name == "PNG Image"
    assert result.extension_match is True
    assert len(result.hashes.sha256) == 64
    assert len(result.hashes.sha1) == 40
    assert len(result.hashes.md5) == 32