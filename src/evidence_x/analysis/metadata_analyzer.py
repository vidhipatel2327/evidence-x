from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from PIL import ExifTags, Image, UnidentifiedImageError


@dataclass(frozen=True)
class FileSystemMetadata:
    created: datetime
    modified: datetime
    accessed: datetime
    size_bytes: int


@dataclass(frozen=True)
class ImageMetadata:
    format_name: str
    width: int
    height: int
    mode: str


@dataclass(frozen=True)
class MetadataEntry:
    name: str
    value: str


@dataclass(frozen=True)
class GPSMetadata:
    latitude: float | None
    longitude: float | None


@dataclass(frozen=True)
class MetadataResult:
    filesystem: FileSystemMetadata
    image: ImageMetadata | None
    exif: tuple[MetadataEntry, ...]
    xmp: tuple[MetadataEntry, ...]
    gps: GPSMetadata | None


def analyze_metadata(file_path: str | Path) -> MetadataResult:
    """Extract filesystem and supported embedded metadata read-only."""

    path = Path(file_path)
    stat = path.stat()

    filesystem = FileSystemMetadata(
        created=datetime.fromtimestamp(_creation_timestamp(stat)),
        modified=datetime.fromtimestamp(stat.st_mtime),
        accessed=datetime.fromtimestamp(stat.st_atime),
        size_bytes=stat.st_size,
    )

    image_metadata = None
    exif_entries = ()
    xmp_entries = ()
    gps_metadata = None

    try:
        with Image.open(path) as image:
            image_metadata = ImageMetadata(
                format_name=image.format or "Unknown",
                width=image.width,
                height=image.height,
                mode=image.mode,
            )

            exif = image.getexif()

            if exif:
                entries = []

                for tag_id, value in exif.items():
                    tag_name = ExifTags.TAGS.get(
                        tag_id,
                        str(tag_id),
                    )

                    if tag_name == "GPSInfo":
                        continue

                    entries.append(
                        MetadataEntry(
                            name=tag_name,
                            value=_safe_metadata_value(value),
                        )
                    )

                exif_entries = tuple(
                    sorted(
                        entries,
                        key=lambda item: item.name.lower(),
                    )
                )

                gps_metadata = _extract_gps(exif)

            xmp_entries = _extract_xmp_from_image(image)

    except (UnidentifiedImageError, OSError):
        pass

    return MetadataResult(
        filesystem=filesystem,
        image=image_metadata,
        exif=exif_entries,
        xmp=xmp_entries,
        gps=gps_metadata,
    )


def _creation_timestamp(stat) -> float:
    """Return the best available filesystem creation timestamp."""

    if hasattr(stat, "st_birthtime"):
        return stat.st_birthtime

    return stat.st_ctime


def _safe_metadata_value(value) -> str:
    """Convert metadata into a safe display string."""

    if isinstance(value, bytes):
        preview = value[:64].hex(" ").upper()

        if len(value) > 64:
            preview += " ..."

        return preview

    return str(value)


def _extract_xmp_from_image(
    image: Image.Image,
) -> tuple[MetadataEntry, ...]:
    """Extract useful XMP fields embedded in a supported image."""

    candidates = []

    for key, value in image.info.items():
        key_text = str(key).lower()

        if "xmp" not in key_text and "xml" not in key_text:
            continue

        if isinstance(value, bytes):
            text = value.decode(
                "utf-8",
                errors="ignore",
            )
        else:
            text = str(value)

        if "<" in text and ">" in text:
            candidates.append(text)

    if not candidates:
        return ()

    entries = {}

    for candidate in candidates:
        for entry in _parse_xmp(candidate):
            entries[
                (
                    entry.name.lower(),
                    entry.value,
                )
            ] = entry

    return tuple(
        sorted(
            entries.values(),
            key=lambda item: (
                item.name.lower(),
                item.value,
            ),
        )
    )


def _parse_xmp(
    xml_text: str,
) -> tuple[MetadataEntry, ...]:
    """Parse useful leaf values and attributes from an XMP packet."""

    xml_text = _clean_xmp_text(xml_text)

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return _parse_xmp_fallback(xml_text)

    entries = []

    for element in root.iter():
        name = _friendly_xmp_name(element.tag)

        text = (
            element.text.strip()
            if element.text
            else ""
        )

        if text and len(element) == 0:
            entries.append(
                MetadataEntry(
                    name=name,
                    value=text,
                )
            )

        for attribute_name, attribute_value in element.attrib.items():
            value = str(attribute_value).strip()

            if not value:
                continue

            entries.append(
                MetadataEntry(
                    name=_friendly_xmp_name(attribute_name),
                    value=value,
                )
            )

    return _deduplicate_entries(entries)


def _parse_xmp_fallback(
    xml_text: str,
) -> tuple[MetadataEntry, ...]:
    """Recover simple XMP values when an XMP packet is malformed."""

    entries = []

    pattern = re.compile(
        r"<(?:[\w.-]+:)?([\w.-]+)[^>]*>"
        r"\s*([^<]+?)\s*"
        r"</(?:[\w.-]+:)?\1>",
        re.DOTALL,
    )

    for match in pattern.finditer(xml_text):
        name = _humanize_name(
            match.group(1)
        )
        value = match.group(2).strip()

        if value:
            entries.append(
                MetadataEntry(
                    name=name,
                    value=value,
                )
            )

    return _deduplicate_entries(entries)


def _clean_xmp_text(text: str) -> str:
    """Trim non-XML bytes around an XMP packet."""

    starts = [
        position
        for marker in (
            "<x:xmpmeta",
            "<xmpmeta",
            "<rdf:RDF",
            "<?xpacket",
        )
        if (position := text.find(marker)) >= 0
    ]

    if starts:
        text = text[min(starts):]

    endings = (
        "</x:xmpmeta>",
        "</xmpmeta>",
        "</rdf:RDF>",
    )

    end_positions = []

    for marker in endings:
        position = text.rfind(marker)

        if position >= 0:
            end_positions.append(
                position + len(marker)
            )

    if end_positions:
        text = text[:max(end_positions)]

    return text.strip()


def _friendly_xmp_name(name: str) -> str:
    """Turn an XML namespace/tag name into a readable field name."""

    if "}" in name:
        name = name.split("}", 1)[1]

    if ":" in name:
        name = name.split(":", 1)[1]

    return _humanize_name(name)


def _humanize_name(name: str) -> str:
    """Convert metadata names such as PixelXDimension into readable text."""

    name = name.replace(
        "_",
        " ",
    ).replace(
        "-",
        " ",
    )

    name = re.sub(
        r"(?<=[a-z0-9])(?=[A-Z])",
        " ",
        name,
    )

    name = re.sub(
        r"\s+",
        " ",
        name,
    ).strip()

    replacements = {
        "Pixel XDimension": "Pixel X Dimension",
        "Pixel YDimension": "Pixel Y Dimension",
        "User Comment": "User Comment",
        "Creator Tool": "Creator Tool",
        "Metadata Date": "Metadata Date",
        "Modify Date": "Modify Date",
        "Create Date": "Create Date",
    }

    return replacements.get(
        name,
        name,
    )


def _deduplicate_entries(
    entries: list[MetadataEntry],
) -> tuple[MetadataEntry, ...]:
    """Remove duplicate metadata fields while preserving useful values."""

    unique = {}

    for entry in entries:
        key = (
            entry.name.lower(),
            entry.value,
        )

        unique[key] = entry

    return tuple(
        sorted(
            unique.values(),
            key=lambda item: (
                item.name.lower(),
                item.value,
            ),
        )
    )


def _extract_gps(exif) -> GPSMetadata | None:
    """Extract decimal GPS coordinates from EXIF data when available."""

    gps_ifd = exif.get_ifd(
        ExifTags.IFD.GPSInfo
    )

    if not gps_ifd:
        return None

    latitude = _convert_coordinate(
        gps_ifd.get(
            ExifTags.GPS.GPSLatitude
        ),
        gps_ifd.get(
            ExifTags.GPS.GPSLatitudeRef
        ),
    )

    longitude = _convert_coordinate(
        gps_ifd.get(
            ExifTags.GPS.GPSLongitude
        ),
        gps_ifd.get(
            ExifTags.GPS.GPSLongitudeRef
        ),
    )

    if (
        latitude is None
        and longitude is None
    ):
        return None

    return GPSMetadata(
        latitude=latitude,
        longitude=longitude,
    )


def _convert_coordinate(
    values,
    reference,
) -> float | None:
    """Convert EXIF degrees/minutes/seconds into decimal degrees."""

    if not values or not reference:
        return None

    try:
        degrees = float(values[0])
        minutes = float(values[1])
        seconds = float(values[2])

        coordinate = (
            degrees
            + minutes / 60
            + seconds / 3600
        )

        if reference in ("S", "W"):
            coordinate *= -1

        return coordinate

    except (
        TypeError,
        ValueError,
        IndexError,
        ZeroDivisionError,
    ):
        return None