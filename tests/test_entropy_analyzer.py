import pytest

from evidence_x.analysis.entropy_analyzer import (
    analyze_entropy,
    calculate_entropy,
    classify_entropy,
)


def test_repeated_data_has_zero_entropy():
    data = b"A" * 1000

    entropy = calculate_entropy(data)

    assert entropy == pytest.approx(0.0)


def test_two_equally_likely_values_have_one_bit_entropy():
    data = b"AB" * 500

    entropy = calculate_entropy(data)

    assert entropy == pytest.approx(1.0)


def test_entropy_classification():
    assert classify_entropy(1.0) == "LOW"
    assert classify_entropy(4.0) == "MODERATE"
    assert classify_entropy(6.0) == "HIGH"
    assert classify_entropy(7.8) == "VERY HIGH"


def test_analyzes_regions(tmp_path):
    test_file = tmp_path / "entropy.bin"

    test_file.write_bytes(
        (b"A" * 4096)
        + bytes(range(256)) * 16
    )

    result = analyze_entropy(
        test_file,
        block_size=4096,
    )

    assert result.file_size == 8192
    assert len(result.regions) == 2

    assert result.regions[0].offset == 0
    assert result.regions[0].entropy == pytest.approx(0.0)

    assert result.regions[1].offset == 4096
    assert result.regions[1].entropy == pytest.approx(8.0)

    assert result.highest_region == result.regions[1]
    assert result.lowest_region == result.regions[0]


def test_empty_file(tmp_path):
    test_file = tmp_path / "empty.bin"
    test_file.write_bytes(b"")

    result = analyze_entropy(test_file)

    assert result.overall_entropy == 0.0
    assert result.regions == ()
    assert result.highest_region is None
    assert result.lowest_region is None


def test_invalid_block_size(tmp_path):
    test_file = tmp_path / "sample.bin"
    test_file.write_bytes(b"Evidence X")

    with pytest.raises(ValueError):
        analyze_entropy(
            test_file,
            block_size=0,
        )