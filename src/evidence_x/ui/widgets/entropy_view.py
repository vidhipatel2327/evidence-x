from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QIntValidator, QPainter, QPen
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from evidence_x.analysis.entropy_analyzer import EntropyResult


REGIONS_PER_PAGE = 15


class EntropyGraph(QWidget):
    """Lightweight entropy profile visualization."""

    def __init__(self, result: EntropyResult) -> None:
        super().__init__()

        self.result = result
        self.setMinimumHeight(190)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()

        left = 46
        right = 20
        top = 18
        bottom = 38

        graph_width = max(1, width - left - right)
        graph_height = max(1, height - top - bottom)

        axis_pen = QPen(QColor("#56616b"))
        axis_pen.setWidth(1)
        painter.setPen(axis_pen)

        painter.drawLine(
            left,
            top,
            left,
            top + graph_height,
        )

        painter.drawLine(
            left,
            top + graph_height,
            left + graph_width,
            top + graph_height,
        )

        grid_pen = QPen(QColor("#252b32"))
        grid_pen.setWidth(1)

        text_pen = QPen(QColor("#7b858f"))

        for entropy_value in (0, 2, 4, 6, 8):
            y = (
                top
                + graph_height
                - int(
                    (entropy_value / 8.0)
                    * graph_height
                )
            )

            painter.setPen(grid_pen)

            painter.drawLine(
                left,
                y,
                left + graph_width,
                y,
            )

            painter.setPen(text_pen)

            painter.drawText(
                10,
                y + 4,
                str(entropy_value),
            )

        regions = self.result.regions

        if regions:
            start_text = "0x00000000"

            end_offset = max(
                0,
                self.result.file_size - 1,
            )

            end_text = f"0x{end_offset:08X}"

            painter.setPen(text_pen)

            painter.drawText(
                left,
                height - 8,
                start_text,
            )

            end_width = painter.fontMetrics().horizontalAdvance(
                end_text
            )

            painter.drawText(
                left + graph_width - end_width,
                height - 8,
                end_text,
            )

        if len(regions) < 2:
            return

        graph_pen = QPen(QColor("#47d7cf"))
        graph_pen.setWidth(2)
        painter.setPen(graph_pen)

        previous_x = None
        previous_y = None

        for index, region in enumerate(regions):
            x = left + int(
                index
                / (len(regions) - 1)
                * graph_width
            )

            y = (
                top
                + graph_height
                - int(
                    (region.entropy / 8.0)
                    * graph_height
                )
            )

            if previous_x is not None:
                painter.drawLine(
                    previous_x,
                    previous_y,
                    x,
                    y,
                )

            previous_x = x
            previous_y = y


class EntropyView(QWidget):
    """Visual and tabular entropy analysis."""

    offset_selected = Signal(int)

    def __init__(self, result: EntropyResult) -> None:
        super().__init__()

        self.result = result
        self.current_page = 0

        self.total_pages = max(
            1,
            (
                len(result.regions)
                + REGIONS_PER_PAGE
                - 1
            )
            // REGIONS_PER_PAGE,
        )

        self._build_interface()
        self._display_current_page()

    def _build_interface(self) -> None:
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea()
        self.scroll.setObjectName("entropyScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content.setObjectName("entropyContent")

        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        header = QHBoxLayout()

        title_group = QVBoxLayout()
        title_group.setSpacing(3)

        title = QLabel("ENTROPY ANALYSIS")
        title.setObjectName("entropyTitle")

        subtitle = QLabel(
            "Statistical randomness profile across the evidence"
        )
        subtitle.setObjectName("entropySubtitle")

        title_group.addWidget(title)
        title_group.addWidget(subtitle)

        header.addLayout(title_group)
        header.addStretch()

        layout.addLayout(header)

        summary = QHBoxLayout()
        summary.setSpacing(10)

        summary.addWidget(
            self._summary_card(
                "OVERALL ENTROPY",
                f"{self.result.overall_entropy:.3f} / 8.000",
            )
        )

        summary.addWidget(
            self._summary_card(
                "CLASSIFICATION",
                self.result.classification,
            )
        )

        if self.result.highest_region is not None:
            summary.addWidget(
                self._summary_card(
                    "HIGHEST REGION",
                    (
                        f"{self.result.highest_region.entropy:.3f}\n"
                        f"0x{self.result.highest_region.offset:08X}"
                    ),
                )
            )

        if self.result.lowest_region is not None:
            summary.addWidget(
                self._summary_card(
                    "LOWEST REGION",
                    (
                        f"{self.result.lowest_region.entropy:.3f}\n"
                        f"0x{self.result.lowest_region.offset:08X}"
                    ),
                )
            )

        layout.addLayout(summary)

        graph_frame = QFrame()
        graph_frame.setObjectName("entropyGraphFrame")

        graph_layout = QVBoxLayout(graph_frame)
        graph_layout.setContentsMargins(12, 10, 12, 10)
        graph_layout.setSpacing(6)

        graph_heading = QLabel("ENTROPY PROFILE")
        graph_heading.setObjectName("entropySectionTitle")

        graph_layout.addWidget(graph_heading)
        graph_layout.addWidget(
            EntropyGraph(self.result)
        )

        layout.addWidget(graph_frame)

        explanation = QFrame()
        explanation.setObjectName("entropyInfo")

        explanation_layout = QHBoxLayout(explanation)
        explanation_layout.setContentsMargins(
            12,
            9,
            12,
            9,
        )

        explanation_text = QLabel(
            "High entropy can occur in compressed, encrypted, or densely "
            "encoded data. Entropy alone does not indicate malicious content."
        )
        explanation_text.setObjectName("entropyInfoText")
        explanation_text.setWordWrap(True)

        explanation_layout.addWidget(
            explanation_text
        )

        layout.addWidget(explanation)

        table_heading = QLabel("REGION ANALYSIS")
        table_heading.setObjectName("entropySectionTitle")

        layout.addWidget(table_heading)

        column_header = QFrame()
        column_header.setObjectName("entropyColumnHeader")

        column_layout = QHBoxLayout(column_header)
        column_layout.setContentsMargins(
            12,
            8,
            12,
            8,
        )

        offset_heading = QLabel("OFFSET")
        offset_heading.setObjectName(
            "entropyColumnTitle"
        )
        offset_heading.setFixedWidth(120)

        size_heading = QLabel("SIZE")
        size_heading.setObjectName(
            "entropyColumnTitle"
        )
        size_heading.setFixedWidth(80)

        entropy_heading = QLabel("ENTROPY")
        entropy_heading.setObjectName(
            "entropyColumnTitle"
        )
        entropy_heading.setFixedWidth(90)

        assessment_heading = QLabel("ASSESSMENT")
        assessment_heading.setObjectName(
            "entropyColumnTitle"
        )

        action_heading = QLabel("ACTION")
        action_heading.setObjectName(
            "entropyColumnTitle"
        )
        action_heading.setFixedWidth(90)

        column_layout.addWidget(offset_heading)
        column_layout.addWidget(size_heading)
        column_layout.addWidget(entropy_heading)
        column_layout.addWidget(
            assessment_heading,
            1,
        )
        column_layout.addWidget(action_heading)

        layout.addWidget(column_header)

        self.rows_container = QWidget()
        self.rows_container.setObjectName(
            "entropyRowsContainer"
        )

        self.rows_layout = QVBoxLayout(
            self.rows_container
        )
        self.rows_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )
        self.rows_layout.setSpacing(4)

        layout.addWidget(self.rows_container)

        pagination = QHBoxLayout()

        self.previous_button = QPushButton(
            "◀  PREVIOUS"
        )
        self.previous_button.setObjectName(
            "secondaryButton"
        )
        self.previous_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.previous_button.clicked.connect(
            self._previous_page
        )

        page_word = QLabel("PAGE")
        page_word.setObjectName("pageLabel")

        self.page_input = QLineEdit()
        self.page_input.setObjectName("pageInput")
        self.page_input.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.page_input.setFixedWidth(58)
        self.page_input.setValidator(
            QIntValidator(
                1,
                self.total_pages,
                self,
            )
        )
        self.page_input.returnPressed.connect(
            self._jump_to_page
        )

        self.page_total_label = QLabel(
            f"OF {self.total_pages}"
        )
        self.page_total_label.setObjectName(
            "pageLabel"
        )

        self.next_button = QPushButton(
            "NEXT  ▶"
        )
        self.next_button.setObjectName(
            "secondaryButton"
        )
        self.next_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.next_button.clicked.connect(
            self._next_page
        )

        pagination.addWidget(
            self.previous_button
        )
        pagination.addStretch()
        pagination.addWidget(page_word)
        pagination.addWidget(self.page_input)
        pagination.addWidget(
            self.page_total_label
        )
        pagination.addStretch()
        pagination.addWidget(
            self.next_button
        )

        layout.addLayout(pagination)

        self.page_error = QLabel()
        self.page_error.setObjectName("jumpError")
        self.page_error.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(self.page_error)
        layout.addStretch()

        self.scroll.setWidget(content)
        root_layout.addWidget(self.scroll)

    def _summary_card(
        self,
        title: str,
        value: str,
    ) -> QFrame:
        card = QFrame()
        card.setObjectName("entropySummaryCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(
            12,
            10,
            12,
            10,
        )
        layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setObjectName(
            "entropySummaryTitle"
        )

        value_label = QLabel(value)
        value_label.setObjectName(
            "entropySummaryValue"
        )
        value_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card

    def _display_current_page(self) -> None:
        self._clear_rows()

        start = (
            self.current_page
            * REGIONS_PER_PAGE
        )

        end = min(
            start + REGIONS_PER_PAGE,
            len(self.result.regions),
        )

        regions = self.result.regions[start:end]

        if not regions:
            empty = QLabel(
                "No entropy regions are available."
            )
            empty.setObjectName("entropyEmpty")

            self.rows_layout.addWidget(empty)

        for region in regions:
            row = QFrame()
            row.setObjectName("entropyRow")
            row.setMinimumHeight(38)

            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(
                12,
                6,
                12,
                6,
            )

            offset_label = QLabel(
                f"0x{region.offset:08X}"
            )
            offset_label.setObjectName(
                "entropyOffset"
            )
            offset_label.setFixedWidth(120)
            offset_label.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse
            )

            size_label = QLabel(
                self._format_size(region.size)
            )
            size_label.setObjectName(
                "entropyCell"
            )
            size_label.setFixedWidth(80)

            score_label = QLabel(
                f"{region.entropy:.3f}"
            )
            score_label.setObjectName(
                "entropyCell"
            )
            score_label.setFixedWidth(90)

            assessment_label = QLabel(
                region.classification
            )
            assessment_label.setObjectName(
                "entropyAssessment"
            )

            assessment_label.setProperty(
                "level",
                region.classification
                .lower()
                .replace(" ", "_"),
            )

            view_button = QPushButton(
                "VIEW HEX"
            )
            view_button.setObjectName(
                "entropyHexButton"
            )
            view_button.setFixedWidth(90)
            view_button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )
            view_button.setToolTip(
                f"Open offset 0x{region.offset:08X} "
                "in the Hex Viewer"
            )

            view_button.clicked.connect(
                lambda checked=False,
                offset=region.offset:
                self._open_hex(offset)
            )

            row_layout.addWidget(offset_label)
            row_layout.addWidget(size_label)
            row_layout.addWidget(score_label)
            row_layout.addWidget(
                assessment_label,
                1,
            )
            row_layout.addWidget(view_button)

            self.rows_layout.addWidget(row)

        self.page_input.setText(
            str(self.current_page + 1)
        )

        self.page_total_label.setText(
            f"OF {self.total_pages}"
        )

        self.previous_button.setEnabled(
            self.current_page > 0
        )

        self.next_button.setEnabled(
            self.current_page + 1
            < self.total_pages
        )

        self.scroll.verticalScrollBar().setValue(0)

    def _open_hex(self, offset: int) -> None:
        self.offset_selected.emit(offset)

    def _previous_page(self) -> None:
        if self.current_page > 0:
            self.current_page -= 1
            self.page_error.clear()
            self._display_current_page()

    def _next_page(self) -> None:
        if (
            self.current_page + 1
            < self.total_pages
        ):
            self.current_page += 1
            self.page_error.clear()
            self._display_current_page()

    def _jump_to_page(self) -> None:
        value = self.page_input.text().strip()

        if not value:
            self.page_input.setText(
                str(self.current_page + 1)
            )
            return

        try:
            page_number = int(value)

            if not (
                1
                <= page_number
                <= self.total_pages
            ):
                raise ValueError

            self.current_page = (
                page_number - 1
            )

            self.page_error.clear()
            self._display_current_page()

        except ValueError:
            self.page_error.setText(
                f"Page must be between 1 "
                f"and {self.total_pages}."
            )

            self.page_input.setText(
                str(self.current_page + 1)
            )

    def _clear_rows(self) -> None:
        while self.rows_layout.count():
            item = self.rows_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        if size_bytes < 1024:
            return f"{size_bytes} B"

        return f"{size_bytes / 1024:.1f} KB"