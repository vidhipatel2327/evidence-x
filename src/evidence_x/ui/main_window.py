from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from evidence_x.core.investigator import investigate_file
from evidence_x.models.investigation import InvestigationResult
from evidence_x.ui.widgets.evidence_card import EvidenceCard
from evidence_x.ui.widgets.finding_card import FindingCard
from evidence_x.ui.widgets.hash_row import HashRow
from evidence_x.ui.widgets.hex_view import HexView


class MainWindow(QMainWindow):
    """Main application window for Evidence X."""

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("Evidence X")
        self.resize(1420, 850)
        self.setMinimumSize(1100, 680)

        self.current_result = None

        self._build_interface()
        self._apply_styles()

    def _build_interface(self) -> None:
        root = QWidget()
        root.setObjectName("root")

        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._create_header())

        workspace = QHBoxLayout()
        workspace.setContentsMargins(18, 18, 18, 18)
        workspace.setSpacing(12)

        workspace.addWidget(self._create_navigation(), 2)
        workspace.addWidget(self._create_center_panel(), 7)
        workspace.addWidget(self._create_findings_panel(), 3)

        workspace_container = QWidget()
        workspace_container.setLayout(workspace)

        root_layout.addWidget(workspace_container, 1)
        root_layout.addWidget(self._create_status_bar())

        self.setCentralWidget(root)

    def _create_header(self) -> QWidget:
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(78)

        layout = QHBoxLayout(header)
        layout.setContentsMargins(24, 12, 24, 12)

        brand = QVBoxLayout()
        brand.setSpacing(2)

        title = QLabel("EVIDENCE X")
        title.setObjectName("appTitle")

        subtitle = QLabel("FILE INTELLIGENCE LABORATORY")
        subtitle.setObjectName("appSubtitle")

        brand.addWidget(title)
        brand.addWidget(subtitle)

        layout.addLayout(brand)
        layout.addStretch()

        mode = QLabel("READ-ONLY FORENSICS")
        mode.setObjectName("modeBadge")

        layout.addWidget(mode)

        return header

    def _create_navigation(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("sidePanel")
        panel.setMinimumWidth(190)
        panel.setMaximumWidth(235)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 18, 14, 18)
        layout.setSpacing(7)

        heading = QLabel("INVESTIGATION")
        heading.setObjectName("sectionHeading")

        layout.addWidget(heading)
        layout.addSpacing(8)

        self.navigation_group = QButtonGroup(self)
        self.navigation_group.setExclusive(True)
        self.navigation_buttons = {}

        sections = ["Overview", "Hex", "Strings", "Metadata", "Entropy"]

        for index, section in enumerate(sections):
            button = QPushButton(section)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            self.navigation_group.addButton(button)
            self.navigation_buttons[section] = button

            if index == 0:
                button.setChecked(True)

            if section == "Overview":
                button.clicked.connect(self._show_current_overview)

            elif section == "Hex":
                button.clicked.connect(self._show_hex_view)

            else:
                button.setEnabled(False)
                button.setToolTip("Coming in a future Evidence X milestone.")

            layout.addWidget(button)

        layout.addStretch()

        safety = QLabel("READ ONLY\nOriginal evidence is never modified.")
        safety.setObjectName("safetyNote")
        safety.setWordWrap(True)

        layout.addWidget(safety)

        return panel

    def _create_center_panel(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("workspacePanel")
        panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        outer_layout = QVBoxLayout(panel)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self.center_scroll = QScrollArea()
        self.center_scroll.setObjectName("centerScroll")
        self.center_scroll.setWidgetResizable(True)
        self.center_scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.center_content = QWidget()
        self.center_content.setObjectName("centerContent")

        self.center_layout = QVBoxLayout(self.center_content)
        self.center_layout.setContentsMargins(28, 26, 28, 26)
        self.center_layout.setSpacing(16)

        self.center_scroll.setWidget(self.center_content)

        outer_layout.addWidget(self.center_scroll)

        self._show_empty_state()

        return panel

    def _show_empty_state(self) -> None:
        self._clear_layout(self.center_layout)

        self.center_layout.addStretch()

        title = QLabel("NO EVIDENCE LOADED")
        title.setObjectName("emptyState")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        description = QLabel(
            "Drop a file into the investigation workspace\n"
            "or select evidence from your computer."
        )
        description.setObjectName("emptyDescription")
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)

        select_button = QPushButton("SELECT EVIDENCE")
        select_button.setObjectName("primaryButton")
        select_button.setFixedWidth(190)
        select_button.setCursor(Qt.CursorShape.PointingHandCursor)
        select_button.clicked.connect(self._select_evidence)

        safety = QLabel(
            "Evidence X analyzes files without modifying the original."
        )
        safety.setObjectName("workspaceSafety")
        safety.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.center_layout.addWidget(title)
        self.center_layout.addSpacing(8)
        self.center_layout.addWidget(description)
        self.center_layout.addSpacing(18)
        self.center_layout.addWidget(
            select_button,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        self.center_layout.addSpacing(10)
        self.center_layout.addWidget(safety)

        self.center_layout.addStretch()

    def _create_findings_panel(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("sidePanel")
        panel.setMinimumWidth(250)
        panel.setMaximumWidth(330)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 18, 16, 18)
        layout.setSpacing(10)

        heading = QLabel("FINDINGS")
        heading.setObjectName("sectionHeading")

        layout.addWidget(heading)
        layout.addSpacing(4)

        self.findings_layout = QVBoxLayout()
        self.findings_layout.setSpacing(9)

        self.findings_empty = QLabel(
            "No findings yet.\n\n"
            "Load evidence to begin forensic analysis."
        )
        self.findings_empty.setObjectName("findingsEmpty")
        self.findings_empty.setWordWrap(True)

        self.findings_layout.addWidget(self.findings_empty)
        self.findings_layout.addStretch()

        layout.addLayout(self.findings_layout)

        return panel

    def _create_status_bar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("statusBar")
        bar.setFixedHeight(42)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(22, 0, 22, 0)

        self.ready_status = QLabel("●  READY")
        self.ready_status.setObjectName("readyStatus")

        read_only = QLabel("READ ONLY")
        read_only.setObjectName("statusText")

        self.evidence_status = QLabel("NO ACTIVE EVIDENCE")
        self.evidence_status.setObjectName("statusText")

        layout.addWidget(self.ready_status)
        layout.addSpacing(22)
        layout.addWidget(read_only)
        layout.addStretch()
        layout.addWidget(self.evidence_status)

        return bar

    def _select_evidence(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Evidence",
            "",
            "All Files (*)",
        )

        if not file_path:
            return

        try:
            self.ready_status.setText("●  ANALYZING")

            result = investigate_file(file_path)

            self.current_result = result
            self.navigation_buttons["Overview"].setChecked(True)

            self._display_overview(result)
            self._display_findings(result)

            self.ready_status.setText("●  ANALYSIS COMPLETE")
            self.evidence_status.setText(result.evidence.name.upper())

        except (OSError, ValueError) as error:
            self.ready_status.setText("●  ERROR")
            self._show_error(str(error))

    def _display_overview(
        self,
        result: InvestigationResult,
    ) -> None:
        self._clear_layout(self.center_layout)

        evidence = result.evidence
        identity = result.identity

        header = QHBoxLayout()

        title_group = QVBoxLayout()
        title_group.setSpacing(3)

        filename = QLabel(evidence.name)
        filename.setObjectName("evidenceTitle")

        subtitle = QLabel(
            f"{self._format_file_size(evidence.size_bytes)}"
            "  •  Read-only examination"
        )
        subtitle.setObjectName("evidenceSubtitle")

        title_group.addWidget(filename)
        title_group.addWidget(subtitle)

        status_badge = QLabel()
        status_badge.setObjectName("analysisBadge")

        if result.extension_match is False:
            status_badge.setText("⚠  MISMATCH DETECTED")
            status_badge.setProperty("status", "warning")

        elif result.extension_match is True:
            status_badge.setText("✓  FORMAT VERIFIED")
            status_badge.setProperty("status", "success")

        else:
            status_badge.setText("•  FORMAT UNKNOWN")
            status_badge.setProperty("status", "neutral")

        header.addLayout(title_group)
        header.addStretch()
        header.addWidget(status_badge)

        self.center_layout.addLayout(header)
        self.center_layout.addSpacing(4)

        cards = QHBoxLayout()
        cards.setSpacing(12)

        identity_card = EvidenceCard("File Identity")
        identity_card.add_property("Filename", evidence.name)
        identity_card.add_property(
            "Extension",
            evidence.extension or "None",
        )
        identity_card.add_property(
            "Size",
            self._format_file_size(evidence.size_bytes),
        )

        verification_card = EvidenceCard("Format Verification")
        verification_card.add_property(
            "Detected",
            identity.format_name,
        )
        verification_card.add_property(
            "MIME",
            identity.mime_type,
        )
        verification_card.add_property(
            "Signature",
            identity.signature_hex,
        )

        if result.extension_match is True:
            verification_card.add_property("Status", "VERIFIED")

        elif result.extension_match is False:
            verification_card.add_property("Status", "MISMATCH")

        else:
            verification_card.add_property("Status", "UNVERIFIED")

        cards.addWidget(identity_card)
        cards.addWidget(verification_card)

        self.center_layout.addLayout(cards)

        hash_heading = QLabel("CRYPTOGRAPHIC FINGERPRINTS")
        hash_heading.setObjectName("sectionHeading")

        self.center_layout.addSpacing(6)
        self.center_layout.addWidget(hash_heading)

        self.center_layout.addWidget(
            HashRow("SHA-256", result.hashes.sha256)
        )
        self.center_layout.addWidget(
            HashRow("SHA-1", result.hashes.sha1)
        )
        self.center_layout.addWidget(
            HashRow("MD5", result.hashes.md5)
        )

        select_another = QPushButton("SELECT DIFFERENT EVIDENCE")
        select_another.setObjectName("secondaryButton")
        select_another.setCursor(Qt.CursorShape.PointingHandCursor)
        select_another.clicked.connect(self._select_evidence)

        self.center_layout.addSpacing(4)
        self.center_layout.addWidget(
            select_another,
            alignment=Qt.AlignmentFlag.AlignLeft,
        )
        self.center_layout.addStretch()

    def _display_findings(
        self,
        result: InvestigationResult,
    ) -> None:
        self._clear_layout(self.findings_layout)

        if result.identity.recognized:
            self.findings_layout.addWidget(
                FindingCard(
                    "✓  FILE IDENTIFIED",
                    (
                        f"{result.identity.format_name} detected "
                        "from its binary signature."
                    ),
                    "success",
                )
            )

        else:
            self.findings_layout.addWidget(
                FindingCard(
                    "•  UNKNOWN SIGNATURE",
                    "No supported file signature was identified.",
                    "info",
                )
            )

        if result.extension_match is True:
            self.findings_layout.addWidget(
                FindingCard(
                    "✓  EXTENSION VERIFIED",
                    (
                        "The claimed extension agrees with "
                        "the detected format."
                    ),
                    "success",
                )
            )

        elif result.extension_match is False:
            claimed_extension = (
                result.evidence.extension or "no extension"
            )

            self.findings_layout.addWidget(
                FindingCard(
                    "⚠  EXTENSION MISMATCH",
                    (
                        f"File claims {claimed_extension}, but its "
                        f"contents identify as "
                        f"{result.identity.format_name}."
                    ),
                    "warning",
                )
            )

        self.findings_layout.addWidget(
            FindingCard(
                "✓  INTEGRITY CAPTURED",
                (
                    "SHA-256, SHA-1 and MD5 fingerprints "
                    "were calculated."
                ),
                "success",
            )
        )

        self.findings_layout.addStretch()

    def _show_current_overview(self) -> None:
        if self.current_result is None:
            self._show_empty_state()
            return

        self._display_overview(self.current_result)

    def _show_hex_view(self) -> None:
        if self.current_result is None:
            self._show_empty_state()
            self.navigation_buttons["Overview"].setChecked(True)
            return

        self._clear_layout(self.center_layout)

        hex_view = HexView(
            self.current_result.evidence.path
        )

        self.center_layout.addWidget(hex_view)

    def _show_error(self, message: str) -> None:
        self._clear_layout(self.center_layout)

        title = QLabel("ANALYSIS FAILED")
        title.setObjectName("errorTitle")

        description = QLabel(message)
        description.setObjectName("errorDescription")
        description.setWordWrap(True)

        retry = QPushButton("SELECT DIFFERENT EVIDENCE")
        retry.setObjectName("primaryButton")
        retry.setCursor(Qt.CursorShape.PointingHandCursor)
        retry.clicked.connect(self._select_evidence)

        self.center_layout.addStretch()

        self.center_layout.addWidget(
            title,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        self.center_layout.addWidget(
            description,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        self.center_layout.addWidget(
            retry,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        self.center_layout.addStretch()

    @staticmethod
    def _clear_layout(layout) -> None:
        while layout.count():
            item = layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

            elif item.layout():
                MainWindow._clear_layout(item.layout())

    @staticmethod
    def _format_file_size(size_bytes: int) -> str:
        size = float(size_bytes)

        for unit in ("B", "KB", "MB", "GB", "TB"):
            if size < 1024 or unit == "TB":
                return f"{size:.2f} {unit}"

            size /= 1024

        return f"{size_bytes} B"

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QWidget#root,
            QWidget#centerContent {
                background-color: #0b0d10;
                color: #e7ebef;
                font-family: "SF Pro Display", "Helvetica Neue", sans-serif;
            }

            QFrame#header {
                background-color: #111419;
                border-bottom: 1px solid #252a31;
            }

            QLabel#appTitle {
                color: #f5f7f9;
                font-size: 22px;
                font-weight: 700;
                letter-spacing: 2px;
            }

            QLabel#appSubtitle,
            QLabel#sectionHeading {
                color: #69727d;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 2px;
            }

            QLabel#modeBadge {
                color: #76d7c4;
                background-color: #10231f;
                border: 1px solid #21483f;
                border-radius: 6px;
                padding: 7px 11px;
                font-size: 10px;
                font-weight: 700;
            }

            QFrame#sidePanel,
            QFrame#workspacePanel {
                background-color: #111419;
                border: 1px solid #252a31;
                border-radius: 10px;
            }

            QScrollArea#centerScroll {
                background: transparent;
                border: none;
            }

            QPushButton#navButton {
                background-color: transparent;
                color: #9aa3ad;
                border: none;
                border-radius: 6px;
                padding: 10px 12px;
                text-align: left;
                font-size: 13px;
            }

            QPushButton#navButton:hover {
                background-color: #181c22;
                color: #eef1f4;
            }

            QPushButton#navButton:checked {
                background-color: #1a2027;
                color: white;
                border-left: 2px solid #76d7c4;
            }

            QPushButton#navButton:disabled {
                color: #454c54;
            }

            QLabel#safetyNote {
                color: #5e6873;
                background-color: #0d1014;
                border: 1px solid #20252b;
                border-radius: 7px;
                padding: 11px;
                font-size: 10px;
            }

            QLabel#emptyState {
                color: #f2f4f6;
                font-size: 18px;
                font-weight: 700;
                letter-spacing: 2px;
            }

            QLabel#emptyDescription,
            QLabel#workspaceSafety,
            QLabel#findingsEmpty {
                color: #66717c;
                font-size: 11px;
            }

            QPushButton#primaryButton {
                background-color: #76d7c4;
                color: #08100e;
                border: none;
                border-radius: 7px;
                padding: 12px 18px;
                font-size: 11px;
                font-weight: 800;
            }

            QPushButton#secondaryButton {
                background-color: #171c22;
                color: #c9d0d7;
                border: 1px solid #2a3139;
                border-radius: 6px;
                padding: 9px 13px;
                font-size: 10px;
                font-weight: 700;
            }

            QPushButton#primaryButton:hover {
                background-color: #8be2d1;
            }

            QPushButton#secondaryButton:hover {
                background-color: #20262e;
                color: white;
            }

            QPushButton#secondaryButton:disabled {
                color: #464e56;
                background-color: #11151a;
                border-color: #20262c;
            }

            QLabel#evidenceTitle {
                color: #f5f7f9;
                font-size: 22px;
                font-weight: 700;
            }

            QLabel#evidenceSubtitle {
                color: #68727d;
                font-size: 11px;
            }

            QLabel#analysisBadge {
                border-radius: 6px;
                padding: 7px 10px;
                font-size: 10px;
                font-weight: 800;
            }

            QLabel#analysisBadge[status="success"] {
                color: #76d7c4;
                background-color: #10231f;
                border: 1px solid #21483f;
            }

            QLabel#analysisBadge[status="warning"] {
                color: #f2c66d;
                background-color: #2a2111;
                border: 1px solid #59451d;
            }

            QLabel#analysisBadge[status="neutral"] {
                color: #a8b0b8;
                background-color: #181c22;
                border: 1px solid #30363e;
            }

            QFrame#evidenceCard {
                background-color: #0e1115;
                border: 1px solid #252b32;
                border-radius: 8px;
            }

            QLabel#cardHeading {
                color: #78838e;
                font-size: 10px;
                font-weight: 800;
                letter-spacing: 1px;
            }

            QLabel#propertyName {
                color: #68727d;
                font-size: 11px;
            }

            QLabel#propertyValue {
                color: #e2e6ea;
                font-size: 11px;
                font-weight: 600;
            }

            QFrame#hashRow {
                background-color: #0e1115;
                border: 1px solid #242a31;
                border-radius: 7px;
            }

            QLabel#hashAlgorithm {
                color: #78838e;
                font-size: 9px;
                font-weight: 800;
            }

            QLabel#hashValue {
                color: #d9dee3;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
            }

            QPushButton#copyButton {
                background-color: #171c22;
                color: #76d7c4;
                border: 1px solid #2b333b;
                border-radius: 5px;
                padding: 6px 9px;
                font-size: 9px;
                font-weight: 800;
            }

            QPushButton#copyButton:hover {
                background-color: #20272e;
            }

            QPushButton#copyButton[copied="true"] {
                background-color: #10231f;
                color: #76d7c4;
                border: 1px solid #21483f;
            }

            QFrame#findingCard {
                background-color: #0e1115;
                border: 1px solid #252b32;
                border-radius: 7px;
            }

            QFrame#findingCard[severity="success"] {
                border-left: 2px solid #76d7c4;
            }

            QFrame#findingCard[severity="warning"] {
                border-left: 2px solid #f2c66d;
            }

            QLabel#findingTitle {
                color: #dfe4e8;
                font-size: 10px;
                font-weight: 800;
            }

            QLabel#findingDescription {
                color: #737e89;
                font-size: 10px;
            }

            QFrame#statusBar {
                background-color: #0d1014;
                border-top: 1px solid #20252b;
            }

            QLabel#readyStatus {
                color: #76d7c4;
                font-size: 10px;
                font-weight: 700;
            }

            QLabel#statusText {
                color: #59636d;
                font-size: 10px;
                font-weight: 600;
            }

            QLabel#errorTitle {
                color: #f2c66d;
                font-size: 18px;
                font-weight: 800;
            }

            QLabel#errorDescription {
                color: #89939d;
                font-size: 12px;
            }

            QLabel#hexTitle {
                color: #f5f7f9;
                font-size: 20px;
                font-weight: 700;
                letter-spacing: 1px;
            }

            QLabel#hexSubtitle,
            QLabel#hexRange {
                color: #69737e;
                font-size: 10px;
            }

            QFrame#hexColumnHeader {
                background-color: #0e1115;
                border: 1px solid #252b32;
                border-radius: 6px;
            }

            QLabel#hexColumnTitle {
                color: #75808b;
                font-family: Menlo, Monaco, monospace;
                font-size: 9px;
                font-weight: 800;
            }

            QLabel#hexContent {
                color: #cfd5da;
                background-color: #090b0e;
                border: 1px solid #22282f;
                border-radius: 7px;
                padding: 12px;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
            }

            QLabel#pageLabel,
            QLabel#jumpLabel {
                color: #747f89;
                font-size: 9px;
                font-weight: 700;
            }

            QLineEdit#offsetInput {
                color: #dce1e5;
                background-color: #0d1014;
                border: 1px solid #2a3139;
                border-radius: 5px;
                padding: 7px 9px;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
            }

            QLineEdit#offsetInput:focus {
                border: 1px solid #76d7c4;
            }

            QLabel#jumpError {
                color: #f2c66d;
                font-size: 9px;
            }
            """
        )