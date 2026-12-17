from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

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
    gps: GPSMetadata | None


def analyze_metadata(file_path: str | Path) -> MetadataResult:
    """Extract filesystem and supported embedded metadata read-only."""

    path = Path(file_path)
    stat = path.stat()

    filesystem = FileSystemMetadata(
        created=datetime.fromtimestamp(stat.st_birthtime),
        modified=datetime.fromtimestamp(stat.st_mtime),
        accessed=datetime.fromtimestamp(stat.st_atime),
        size_bytes=stat.st_size,
    )

    image_metadata = None
    exif_entries = ()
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
                    tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))

                    if tag_name == "GPSInfo":
                        continue

                    entries.append(
                        MetadataEntry(
                            name=tag_name,
                            value=_safe_metadata_value(value),
                        )
                    )

                exif_entries = tuple(
                    sorted(entries, key=lambda item: item.name.lower())
                )

                gps_metadata = _extract_gps(exif)

    except (UnidentifiedImageError, OSError):
        pass

    return MetadataResult(
        filesystem=filesystem,
        image=image_metadata,
        exif=exif_entries,
        gps=gps_metadata,
    )


def _safe_metadata_value(value) -> str:
    """Convert metadata into a safe display string."""

    if isinstance(value, bytes):
        preview = value[:64].hex(" ").upper()

        if len(value) > 64:
            preview += " ..."

        return preview

    return str(value)


def _extract_gps(exif) -> GPSMetadata | None:
    """Extract decimal GPS coordinates from EXIF data when available."""

    gps_ifd = exif.get_ifd(ExifTags.IFD.GPSInfo)

    if not gps_ifd:
        return None

    latitude = _convert_coordinate(
        gps_ifd.get(ExifTags.GPS.GPSLatitude),
        gps_ifd.get(ExifTags.GPS.GPSLatitudeRef),
    )

    longitude = _convert_coordinate(
        gps_ifd.get(ExifTags.GPS.GPSLongitude),
        gps_ifd.get(ExifTags.GPS.GPSLongitudeRef),
    )

    if latitude is None and longitude is None:
        return None

    return GPSMetadata(
        latitude=latitude,
        longitude=longitude,
    )


def _convert_coordinate(values, reference) -> float | None:
    """Convert EXIF degrees/minutes/seconds into decimal degrees."""

    if not values or not reference:
        return None

    try:
        degrees = float(values[0])
        minutes = float(values[1])
        seconds = float(values[2])

        coordinate = degrees + minutes / 60 + seconds / 3600

        if reference in ("S", "W"):
            coordinate *= -1

        return coordinate

    except (TypeError, ValueError, IndexError, ZeroDivisionError):
        return None