from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FileIdentity:
    """Result of identifying a file from its binary signature."""

    format_name: str
    mime_type: str
    expected_extensions: tuple[str, ...]
    signature_hex: str
    recognized: bool


FILE_SIGNATURES = (
    (b"\x89PNG\r\n\x1a\n", "PNG Image", "image/png", (".png",)),
    (b"\xff\xd8\xff", "JPEG Image", "image/jpeg", (".jpg", ".jpeg")),
    (b"%PDF-", "PDF Document", "application/pdf", (".pdf",)),
    (b"GIF87a", "GIF Image", "image/gif", (".gif",)),
    (b"GIF89a", "GIF Image", "image/gif", (".gif",)),
    (b"PK\x03\x04", "ZIP Archive", "application/zip", (".zip",)),
    (b"\x7fELF", "ELF Executable", "application/x-elf", ("",)),
)


def identify_file(file_path: str | Path) -> FileIdentity:
    """Identify a file using its leading binary signature."""

    path = Path(file_path)

    with path.open("rb") as evidence_file:
        header = evidence_file.read(16)

    for signature, format_name, mime_type, extensions in FILE_SIGNATURES:
        if header.startswith(signature):
            return FileIdentity(
                format_name=format_name,
                mime_type=mime_type,
                expected_extensions=extensions,
                signature_hex=signature.hex(" ").upper(),
                recognized=True,
            )

    return FileIdentity(
        format_name="Unknown",
        mime_type="application/octet-stream",
        expected_extensions=(),
        signature_hex=header[:8].hex(" ").upper(),
        recognized=False,
    )


def extension_matches(
    file_path: str | Path,
    identity: FileIdentity,
) -> bool | None:
    """Check whether the filename extension agrees with the detected format."""

    if not identity.recognized or not identity.expected_extensions:
        return None

    extension = Path(file_path).suffix.lower()
    return extension in identity.expected_extensions