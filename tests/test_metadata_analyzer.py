from PIL import Image

from evidence_x.analysis.metadata_analyzer import analyze_metadata


def test_extracts_filesystem_metadata(tmp_path):
    test_file = tmp_path / "evidence.txt"
    test_file.write_text("Evidence X")

    result = analyze_metadata(test_file)

    assert result.filesystem.size_bytes == len("Evidence X")
    assert result.filesystem.created is not None
    assert result.filesystem.modified is not None
    assert result.image is None
    assert result.exif == ()
    assert result.gps is None


def test_extracts_image_metadata(tmp_path):
    test_file = tmp_path / "evidence.png"

    image = Image.new(
        "RGB",
        (640, 480),
    )
    image.save(test_file)

    result = analyze_metadata(test_file)

    assert result.image is not None
    assert result.image.format_name == "PNG"
    assert result.image.width == 640
    assert result.image.height == 480
    assert result.image.mode == "RGB"


def test_image_without_exif_has_empty_exif(tmp_path):
    test_file = tmp_path / "clean.jpg"

    image = Image.new(
        "RGB",
        (100, 100),
    )
    image.save(test_file)

    result = analyze_metadata(test_file)

    assert result.image is not None
    assert result.exif == ()
    assert result.gps is None