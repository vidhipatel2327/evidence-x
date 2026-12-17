from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget

from evidence_x.analysis.hex_viewer import DEFAULT_PAGE_SIZE, HexPage, read_hex_page


class HexView(QWidget):
    """Paged hexadecimal viewer for read-only evidence inspection."""

    page_changed = Signal(int)

    def __init__(self, file_path) -> None:
        super().__init__()

        self.file_path = file_path
        self.current_offset = 0
        self.page_size = DEFAULT_PAGE_SIZE

        self._build_interface()
        self._load_page(0)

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
        self.hex_content.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.hex_content.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        layout.addWidget(self.hex_content, 1)

        controls = QHBoxLayout()

        self.previous_button = QPushButton("◀  PREVIOUS")
        self.previous_button.setObjectName("secondaryButton")
        self.previous_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.previous_button.clicked.connect(self._previous_page)

        self.page_label = QLabel()
        self.page_label.setObjectName("pageLabel")

        self.next_button = QPushButton("NEXT  ▶")
        self.next_button.setObjectName("secondaryButton")
        self.next_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.next_button.clicked.connect(self._next_page)

        controls.addWidget(self.previous_button)
        controls.addStretch()
        controls.addWidget(self.page_label)
        controls.addStretch()
        controls.addWidget(self.next_button)

        layout.addLayout(controls)

        jump = QHBoxLayout()

        jump_label = QLabel("GO TO OFFSET")
        jump_label.setObjectName("jumpLabel")

        self.offset_input = QLineEdit()
        self.offset_input.setObjectName("offsetInput")
        self.offset_input.setPlaceholderText("0x00000000")
        self.offset_input.setMaximumWidth(180)
        self.offset_input.returnPressed.connect(self._jump_to_offset)

        jump_button = QPushButton("GO")
        jump_button.setObjectName("secondaryButton")
        jump_button.setCursor(Qt.CursorShape.PointingHandCursor)
        jump_button.clicked.connect(self._jump_to_offset)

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
        page = read_hex_page(self.file_path, offset, self.page_size)
        self.current_offset = page.start_offset

        self._display_page(page)
        self.page_changed.emit(page.start_offset)

    def _display_page(self, page: HexPage) -> None:
        lines = []

        for row in page.rows:
            padded_hex = row.hex_bytes.ljust(47)
            lines.append(f"{row.offset:08X}    {padded_hex}    {row.ascii_text}")

        self.hex_content.setText("\n".join(lines) if lines else "No bytes to display.")

        self.range_label.setText(f"0x{page.start_offset:08X} — 0x{page.end_offset:08X}")

        current_page = (page.start_offset // page.page_size) + 1
        total_pages = max(1, (page.file_size + page.page_size - 1) // page.page_size)

        self.page_label.setText(f"PAGE {current_page} OF {total_pages}")
        self.previous_button.setEnabled(page.has_previous)
        self.next_button.setEnabled(page.has_next)

    def _previous_page(self) -> None:
        new_offset = max(0, self.current_offset - self.page_size)
        self._load_page(new_offset)

    def _next_page(self) -> None:
        self._load_page(self.current_offset + self.page_size)

    def _jump_to_offset(self) -> None:
        value = self.offset_input.text().strip()

        if not value:
            return

        try:
            offset = int(value, 0)

            if offset < 0:
                raise ValueError

            page_start = (offset // self.page_size) * self.page_size
            self.jump_error.clear()
            self._load_page(page_start)

        except ValueError:
            self.jump_error.setText("Enter a valid offset, e.g. 0x1000")