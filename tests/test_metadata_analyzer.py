from PIL import Image
from PIL.PngImagePlugin import PngInfo

from evidence_x.analysis.metadata_analyzer import (
    _parse_xmp,
    analyze_metadata,
)


def test_extracts_filesystem_metadata(tmp_path):
    test_file = tmp_path / "evidence.txt"
    test_file.write_text("Evidence X")

    result = analyze_metadata(test_file)

    assert result.filesystem.size_bytes == len(
        "Evidence X"
    )
    assert result.filesystem.created is not None
    assert result.filesystem.modified is not None
    assert result.image is None
    assert result.exif == ()
    assert result.xmp == ()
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
    assert result.xmp == ()
    assert result.gps is None


def test_parses_xmp_leaf_values():
    xmp = """
    <x:xmpmeta
        xmlns:x="adobe:ns:meta/"
        xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
        xmlns:exif="http://ns.adobe.com/exif/1.0/">
        <rdf:RDF>
            <rdf:Description>
                <exif:PixelXDimension>2940</exif:PixelXDimension>
                <exif:PixelYDimension>1912</exif:PixelYDimension>
                <exif:UserComment>Screenshot</exif:UserComment>
            </rdf:Description>
        </rdf:RDF>
    </x:xmpmeta>
    """

    entries = _parse_xmp(xmp)

    values = {
        entry.name: entry.value
        for entry in entries
    }

    assert values["Pixel X Dimension"] == "2940"
    assert values["Pixel Y Dimension"] == "1912"
    assert values["User Comment"] == "Screenshot"


def test_extracts_xmp_from_png(tmp_path):
    test_file = tmp_path / "xmp.png"

    image = Image.new(
        "RGB",
        (320, 200),
    )

    png_info = PngInfo()

    png_info.add_itxt(
        "XML:com.adobe.xmp",
        """
        <x:xmpmeta
            xmlns:x="adobe:ns:meta/"
            xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
            xmlns:exif="http://ns.adobe.com/exif/1.0/">
            <rdf:RDF>
                <rdf:Description>
                    <exif:PixelXDimension>320</exif:PixelXDimension>
                    <exif:PixelYDimension>200</exif:PixelYDimension>
                    <exif:UserComment>Evidence X Test</exif:UserComment>
                </rdf:Description>
            </rdf:RDF>
        </x:xmpmeta>
        """,
    )

    image.save(
        test_file,
        pnginfo=png_info,
    )

    result = analyze_metadata(test_file)

    values = {
        entry.name: entry.value
        for entry in result.xmp
    }

    assert values["Pixel X Dimension"] == "320"
    assert values["Pixel Y Dimension"] == "200"
    assert values["User Comment"] == "Evidence X Test"