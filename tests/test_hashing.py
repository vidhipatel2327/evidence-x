import hashlib

from evidence_x.analysis.hashing import calculate_hashes


def test_calculate_hashes(tmp_path):
    test_file = tmp_path / "evidence.txt"
    content = b"Evidence X forensic test file"
    test_file.write_bytes(content)

    results = calculate_hashes(test_file)

    assert results.sha256 == hashlib.sha256(content).hexdigest()
    assert results.sha1 == hashlib.sha1(content).hexdigest()
    assert results.md5 == hashlib.md5(content).hexdigest()