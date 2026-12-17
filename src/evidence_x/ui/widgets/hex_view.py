from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from evidence_x.analysis.hex_viewer import (
    DEFAULT_PAGE_SIZE,
    HexPage,
    read_hex_page,
)


class HexView(QWidget):
    """Paged hexadecimal viewer for read-only evidence inspection."""

    def __init__(self, file_path, initial_offset: int = 0) -> None:
        super().__init__()

        self.file_path = file_path
        self.page_size = DEFAULT_PAGE_SIZE
        self.current_offset = 0
        self.requested_offset = max(0, initial_offset)
        self.total_pages = 1

        self._build_interface()
        self.jump_to_offset(self.requested_offset)

    def _build_interface(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        header = QHBoxLayout()

        title_group = QVBoxLayout()
        title_group.setSpacing(3)

        title = QLabel("HEX VIEWER")
        title.setObjectName("hexTitle")

        subtitle = QLabel("Read-only byte-level evidence inspection")
        subtitle.setObjectName("hexSubtitle")

        title_group.addWidget(title)
        title_group.addWidget(subtitle)

        self.range_label = QLabel()
        self.range_label.setObjectName("hexRange")

        header.addLayout(title_group)
        header.addStretch()
        header.addWidget(self.range_label)

        layout.addLayout(header)

        column_header = QFrame()
        column_header.setObjectName("hexColumnHeader")

        column_layout = QHBoxLayout(column_header)
        column_layout.setContentsMargins(12, 8, 12, 8)

        offset_heading = QLabel("OFFSET")
        offset_heading.setObjectName("hexColumnTitle")
        offset_heading.setFixedWidth(90)

        bytes_heading = QLabel("HEX BYTES")
        bytes_heading.setObjectName("hexColumnTitle")

        ascii_heading = QLabel("ASCII")
        ascii_heading.setObjectName("hexColumnTitle")
        ascii_heading.setFixedWidth(150)

        column_layout.addWidget(offset_heading)
        column_layout.addWidget(bytes_heading, 1)
        column_layout.addWidget(ascii_heading)

        layout.addWidget(column_header)

        self.hex_content = QLabel()
        self.hex_content.setObjectName("hexContent")
        self.hex_content.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.hex_content.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft
        )

        layout.addWidget(self.hex_content, 1)

        controls = QHBoxLayout()

        self.previous_button = QPushButton("◀  PREVIOUS")
        self.previous_button.setObjectName("secondaryButton")
        self.previous_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.previous_button.clicked.connect(self._previous_page)

        page_word = QLabel("PAGE")
        page_word.setObjectName("pageLabel")

        self.page_input = QLineEdit()
        self.page_input.setObjectName("pageInput")
        self.page_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.page_input.setFixedWidth(58)
        self.page_input.setValidator(QIntValidator(1, 1, self))
        self.page_input.returnPressed.connect(self._jump_to_page)

        self.page_total_label = QLabel("OF 1")
        self.page_total_label.setObjectName("pageLabel")

        self.next_button = QPushButton("NEXT  ▶")
        self.next_button.setObjectName("secondaryButton")
        self.next_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.next_button.clicked.connect(self._next_page)

        controls.addWidget(self.previous_button)
        controls.addStretch()
        controls.addWidget(page_word)
        controls.addWidget(self.page_input)
        controls.addWidget(self.page_total_label)
        controls.addStretch()
        controls.addWidget(self.next_button)

        layout.addLayout(controls)

        self.page_error = QLabel()
        self.page_error.setObjectName("jumpError")
        self.page_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.page_error)

        jump = QHBoxLayout()

        jump_label = QLabel("GO TO OFFSET")
        jump_label.setObjectName("jumpLabel")

        self.offset_input = QLineEdit()
        self.offset_input.setObjectName("offsetInput")
        self.offset_input.setPlaceholderText("0x00000000")
        self.offset_input.setMaximumWidth(180)
        self.offset_input.returnPressed.connect(self._jump_from_input)

        jump_button = QPushButton("GO")
        jump_button.setObjectName("secondaryButton")
        jump_button.setCursor(Qt.CursorShape.PointingHandCursor)
        jump_button.clicked.connect(self._jump_from_input)

        self.jump_error = QLabel()
        self.jump_error.setObjectName("jumpError")

        jump.addWidget(jump_label)
        jump.addWidget(self.offset_input)
        jump.addWidget(jump_button)
        jump.addSpacing(8)
        jump.addWidget(self.jump_error)
        jump.addStretch()

        layout.addLayout(jump)

    def _load_page(self, offset: int) -> None:
        page = read_hex_page(
            self.file_path,
            offset,
            self.page_size,
        )

        self.current_offset = page.start_offset
        self._display_page(page)

    def _display_page(self, page: HexPage) -> None:
        lines = []

        for row in page.rows:
            padded_hex = row.hex_bytes.ljust(47)

            marker = (
                "▶"
                if row.offset <= self.requested_offset < row.offset + 16
                else " "
            )

            lines.append(
                f"{marker} {row.offset:08X}    "
                f"{padded_hex}    "
                f"{row.ascii_text}"
            )

        self.hex_content.setText(
            "\n".join(lines) if lines else "No bytes to display."
        )

        self.range_label.setText(
            f"0x{page.start_offset:08X} — 0x{page.end_offset:08X}"
        )

        current_page = (page.start_offset // page.page_size) + 1

        self.total_pages = max(
            1,
            (page.file_size + page.page_size - 1) // page.page_size,
        )

        self.page_input.setValidator(
            QIntValidator(1, self.total_pages, self)
        )
        self.page_input.setText(str(current_page))
        self.page_total_label.setText(f"OF {self.total_pages}")

        self.previous_button.setEnabled(page.has_previous)
        self.next_button.setEnabled(page.has_next)

    def _previous_page(self) -> None:
        new_offset = max(
            0,
            self.current_offset - self.page_size,
        )

        self.requested_offset = new_offset
        self.page_error.clear()
        self._load_page(new_offset)

    def _next_page(self) -> None:
        new_offset = self.current_offset + self.page_size

        self.requested_offset = new_offset
        self.page_error.clear()
        self._load_page(new_offset)

    def _jump_to_page(self) -> None:
        value = self.page_input.text().strip()

        if not value:
            return

        try:
            page_number = int(value)

            if not 1 <= page_number <= self.total_pages:
                raise ValueError

            offset = (page_number - 1) * self.page_size

            self.requested_offset = offset
            self.page_error.clear()
            self._load_page(offset)

        except ValueError:
            self.page_error.setText(
                f"Page must be between 1 and {self.total_pages}."
            )

    def _jump_from_input(self) -> None:
        value = self.offset_input.text().strip()

        if not value:
            return

        try:
            offset = int(value, 0)

            if offset < 0:
                raise ValueError

            self.jump_error.clear()
            self.jump_to_offset(offset)

        except ValueError:
            self.jump_error.setText(
                "Enter a valid offset, e.g. 0x1000"
            )

    def jump_to_offset(self, offset: int) -> None:
        """Open the page containing an exact byte offset."""

        if offset < 0:
            offset = 0

        self.requested_offset = offset

        page_start = (
            offset // self.page_size
        ) * self.page_size

        self.offset_input.setText(f"0x{offset:X}")
        self._load_page(page_start)