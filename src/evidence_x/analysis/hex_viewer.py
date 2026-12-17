from dataclasses import dataclass
from pathlib import Path


BYTES_PER_ROW = 16
DEFAULT_PAGE_SIZE = 4096


@dataclass(frozen=True)
class HexRow:
    offset: int
    hex_bytes: str
    ascii_text: str


@dataclass(frozen=True)
class HexPage:
    rows: tuple[HexRow, ...]
    start_offset: int
    end_offset: int
    file_size: int
    page_size: int

    @property
    def has_previous(self) -> bool:
        return self.start_offset > 0

    @property
    def has_next(self) -> bool:
        return self.end_offset < self.file_size


def read_hex_page(file_path: str | Path, start_offset: int = 0, page_size: int = DEFAULT_PAGE_SIZE) -> HexPage:
    """Read one chunk of a file and convert it into hexadecimal rows."""
    path = Path(file_path)

    if start_offset < 0:
        raise ValueError("Start offset cannot be negative.")

    if page_size <= 0:
        raise ValueError("Page size must be greater than zero.")

    file_size = path.stat().st_size
    start_offset = min(start_offset, file_size)

    with path.open("rb") as evidence_file:
        evidence_file.seek(start_offset)
        data = evidence_file.read(page_size)

    rows = []

    for position in range(0, len(data), BYTES_PER_ROW):
        chunk = data[position:position + BYTES_PER_ROW]
        absolute_offset = start_offset + position

        hex_bytes = " ".join(f"{byte:02X}" for byte in chunk)
        ascii_text = "".join(chr(byte) if 32 <= byte <= 126 else "." for byte in chunk)

        rows.append(HexRow(offset=absolute_offset, hex_bytes=hex_bytes, ascii_text=ascii_text))

    return HexPage(
        rows=tuple(rows),
        start_offset=start_offset,
        end_offset=start_offset + len(data),
        file_size=file_size,
        page_size=page_size,
    )