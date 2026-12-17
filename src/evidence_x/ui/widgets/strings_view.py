from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from evidence_x.analysis.strings_analyzer import extract_strings


RESULTS_PER_PAGE = 100


class StringsView(QWidget):
    """Searchable and paginated view of printable strings."""

    offset_selected = Signal(int)

    def __init__(self, file_path) -> None:
        super().__init__()

        self.file_path = file_path
        self.all_strings = ()
        self.filtered_strings = []
        self.current_min_length = 4
        self.current_page = 0
        self.total_pages = 1
        self.total_found = 0
        self.truncated = False

        self._build_interface()
        self._analyze_strings()

    def _build_interface(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        header = QHBoxLayout()

        title_group = QVBoxLayout()
        title_group.setSpacing(3)

        title = QLabel("STRINGS ANALYSIS")
        title.setObjectName("stringsTitle")

        subtitle = QLabel(
            "Readable ASCII artifacts discovered inside the evidence"
        )
        subtitle.setObjectName("stringsSubtitle")

        title_group.addWidget(title)
        title_group.addWidget(subtitle)

        self.result_count = QLabel()
        self.result_count.setObjectName("stringsCount")

        header.addLayout(title_group)
        header.addStretch()
        header.addWidget(self.result_count)

        layout.addLayout(header)

        controls = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setObjectName("stringsSearch")
        self.search_input.setPlaceholderText("Search extracted strings...")
        self.search_input.textChanged.connect(self._filter_changed)

        minimum_label = QLabel("MIN LENGTH")
        minimum_label.setObjectName("filterLabel")

        self.minimum_combo = QComboBox()
        self.minimum_combo.setObjectName("minimumCombo")
        self.minimum_combo.addItems(["4", "6", "8", "12", "16"])
        self.minimum_combo.currentTextChanged.connect(
            self._minimum_length_changed
        )

        controls.addWidget(self.search_input, 1)
        controls.addSpacing(10)
        controls.addWidget(minimum_label)
        controls.addWidget(self.minimum_combo)

        layout.addLayout(controls)

        column_header = QFrame()
        column_header.setObjectName("stringsColumnHeader")

        column_layout = QHBoxLayout(column_header)
        column_layout.setContentsMargins(12, 8, 12, 8)

        offset = QLabel("OFFSET")
        offset.setObjectName("stringsColumnTitle")
        offset.setFixedWidth(100)

        length = QLabel("LENGTH")
        length.setObjectName("stringsColumnTitle")
        length.setFixedWidth(70)

        value = QLabel("STRING")
        value.setObjectName("stringsColumnTitle")

        column_layout.addWidget(offset)
        column_layout.addWidget(length)
        column_layout.addWidget(value, 1)

        layout.addWidget(column_header)

        self.results_scroll = QScrollArea()
        self.results_scroll.setObjectName("stringsScroll")
        self.results_scroll.setWidgetResizable(True)
        self.results_scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.results_widget = QWidget()
        self.results_widget.setObjectName("stringsResults")

        self.results_layout = QVBoxLayout(self.results_widget)
        self.results_layout.setContentsMargins(0, 0, 0, 0)
        self.results_layout.setSpacing(4)

        self.results_scroll.setWidget(self.results_widget)
        layout.addWidget(self.results_scroll, 1)

        pagination = QHBoxLayout()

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

        pagination.addWidget(self.previous_button)
        pagination.addStretch()
        pagination.addWidget(page_word)
        pagination.addWidget(self.page_input)
        pagination.addWidget(self.page_total_label)
        pagination.addStretch()
        pagination.addWidget(self.next_button)

        layout.addLayout(pagination)

        self.page_error = QLabel()
        self.page_error.setObjectName("jumpError")
        self.page_error.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.page_error)

    def _analyze_strings(self) -> None:
        result = extract_strings(
            self.file_path,
            min_length=self.current_min_length,
        )

        self.all_strings = result.strings
        self.total_found = result.total_found
        self.truncated = result.truncated
        self.current_page = 0

        self._apply_filter()

    def _minimum_length_changed(self, value: str) -> None:
        self.current_min_length = int(value)
        self._analyze_strings()

    def _filter_changed(self) -> None:
        self.current_page = 0
        self._apply_filter()

    def _apply_filter(self) -> None:
        search = self.search_input.text().strip().lower()

        if search:
            self.filtered_strings = [
                item
                for item in self.all_strings
                if search in item.value.lower()
            ]
        else:
            self.filtered_strings = list(self.all_strings)

        self._display_current_page()

    def _display_current_page(self) -> None:
        self._clear_results()

        total_filtered = len(self.filtered_strings)

        self.total_pages = max(
            1,
            (
                total_filtered
                + RESULTS_PER_PAGE
                - 1
            )
            // RESULTS_PER_PAGE,
        )

        if self.current_page >= self.total_pages:
            self.current_page = self.total_pages - 1

        start = self.current_page * RESULTS_PER_PAGE
        end = min(
            start + RESULTS_PER_PAGE,
            total_filtered,
        )

        page_results = self.filtered_strings[start:end]

        if self.truncated:
            self.result_count.setText(
                f"{self.total_found:,} FOUND • "
                f"{total_filtered:,} MATCHING"
            )
        else:
            self.result_count.setText(
                f"{total_filtered:,} OF "
                f"{self.total_found:,} STRINGS"
            )

        self.page_input.setValidator(
            QIntValidator(1, self.total_pages, self)
        )
        self.page_input.setText(str(self.current_page + 1))
        self.page_total_label.setText(
            f"OF {self.total_pages}"
        )

        self.previous_button.setEnabled(
            self.current_page > 0
        )
        self.next_button.setEnabled(
            self.current_page + 1 < self.total_pages
        )

        if not page_results:
            empty = QLabel(
                "No strings match the current filter."
            )
            empty.setObjectName("stringsEmpty")
            empty.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            self.results_layout.addStretch()
            self.results_layout.addWidget(empty)
            self.results_layout.addStretch()
            return

        for item in page_results:
            row = QFrame()
            row.setObjectName("stringRow")

            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(
                12,
                6,
                12,
                6,
            )

            offset_button = QPushButton(
                f"0x{item.offset:08X}"
            )
            offset_button.setObjectName(
                "stringOffsetButton"
            )
            offset_button.setFixedWidth(100)
            offset_button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )
            offset_button.setToolTip(
                "Open this byte offset in the Hex Viewer"
            )

            offset_button.clicked.connect(
                lambda checked=False, offset=item.offset:
                self.offset_selected.emit(offset)
            )

            length = QLabel(str(item.length))
            length.setObjectName("stringLength")
            length.setFixedWidth(70)

            value = QLabel(item.value)
            value.setObjectName("stringValue")
            value.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse
            )

            row_layout.addWidget(offset_button)
            row_layout.addWidget(length)
            row_layout.addWidget(value, 1)

            self.results_layout.addWidget(row)

        self.results_layout.addStretch()
        self.results_scroll.verticalScrollBar().setValue(0)

    def _previous_page(self) -> None:
        if self.current_page > 0:
            self.current_page -= 1
            self.page_error.clear()
            self._display_current_page()

    def _next_page(self) -> None:
        if self.current_page + 1 < self.total_pages:
            self.current_page += 1
            self.page_error.clear()
            self._display_current_page()

    def _jump_to_page(self) -> None:
        value = self.page_input.text().strip()

        if not value:
            return

        try:
            page_number = int(value)

            if not 1 <= page_number <= self.total_pages:
                raise ValueError

            self.current_page = page_number - 1
            self.page_error.clear()
            self._display_current_page()

        except ValueError:
            self.page_error.setText(
                f"Page must be between 1 and {self.total_pages}."
            )

    def _clear_results(self) -> None:
        while self.results_layout.count():
            item = self.results_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()