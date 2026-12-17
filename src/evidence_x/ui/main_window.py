from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from evidence_x.core.investigator import investigate_file
from evidence_x.models.investigation import InvestigationResult


class MainWindow(QMainWindow):
    """Main application window for Evidence X."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Evidence X")
        self.resize(1380, 820)
        self.setMinimumSize(1050, 650)
        self._build_interface()
        self._apply_styles()

    def _build_interface(self) -> None:
        """Build the main forensic workspace."""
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
        workspace.addWidget(self._create_evidence_workspace(), 6)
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

        brand_layout = QVBoxLayout()
        brand_layout.setSpacing(2)

        title = QLabel("EVIDENCE X")
        title.setObjectName("appTitle")

        subtitle = QLabel("FILE INTELLIGENCE LABORATORY")
        subtitle.setObjectName("appSubtitle")

        brand_layout.addWidget(title)
        brand_layout.addWidget(subtitle)

        layout.addLayout(brand_layout)
        layout.addStretch()

        mode = QLabel("READ-ONLY FORENSICS")
        mode.setObjectName("modeBadge")
        layout.addWidget(mode)

        return header

    def _create_navigation(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("sidePanel")
        panel.setMinimumWidth(190)
        panel.setMaximumWidth(240)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 18, 14, 18)
        layout.setSpacing(7)

        heading = QLabel("INVESTIGATION")
        heading.setObjectName("sectionHeading")
        layout.addWidget(heading)
        layout.addSpacing(8)

        for index, section in enumerate(["Overview", "Hex", "Strings", "Metadata", "Entropy"]):
            button = QPushButton(section)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            if index == 0:
                button.setChecked(True)

            layout.addWidget(button)

        layout.addStretch()

        safety = QLabel("READ ONLY\nOriginal evidence is never modified.")
        safety.setObjectName("safetyNote")
        safety.setWordWrap(True)
        layout.addWidget(safety)

        return panel

    def _create_evidence_workspace(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("workspacePanel")
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(32, 32, 32, 32)

        layout.addStretch()

        self.workspace_state = QLabel("NO EVIDENCE LOADED")
        self.workspace_state.setObjectName("emptyState")
        self.workspace_state.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.workspace_content = QLabel("Drop a file into the investigation workspace\nor select evidence from your computer.")
        self.workspace_content.setObjectName("emptyDescription")
        self.workspace_content.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.workspace_content.setWordWrap(True)

        select_button = QPushButton("SELECT EVIDENCE")
        select_button.setObjectName("primaryButton")
        select_button.setFixedWidth(190)
        select_button.setCursor(Qt.CursorShape.PointingHandCursor)
        select_button.clicked.connect(self._select_evidence)

        safety = QLabel("Evidence X analyzes files without modifying the original.")
        safety.setObjectName("workspaceSafety")
        safety.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.workspace_state)
        layout.addSpacing(10)
        layout.addWidget(self.workspace_content)
        layout.addSpacing(22)
        layout.addWidget(select_button, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addSpacing(14)
        layout.addWidget(safety)
        layout.addStretch()

        return panel

    def _create_findings_panel(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("sidePanel")
        panel.setMinimumWidth(230)
        panel.setMaximumWidth(310)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        heading = QLabel("FINDINGS")
        heading.setObjectName("sectionHeading")
        layout.addWidget(heading)
        layout.addSpacing(4)

        self.findings_content = QLabel("No findings yet.\n\nLoad evidence to begin file identification, integrity checks and forensic analysis.")
        self.findings_content.setObjectName("findingsEmpty")
        self.findings_content.setWordWrap(True)
        self.findings_content.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        layout.addWidget(self.findings_content)
        layout.addStretch()

        return panel

    def _create_status_bar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("statusBar")
        bar.setFixedHeight(42)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(22, 0, 22, 0)

        self.ready_status = QLabel("●  READY")
        self.ready_status.setObjectName("readyStatus")

        integrity = QLabel("READ ONLY")
        integrity.setObjectName("statusText")

        self.evidence_status = QLabel("NO ACTIVE EVIDENCE")
        self.evidence_status.setObjectName("statusText")

        layout.addWidget(self.ready_status)
        layout.addSpacing(22)
        layout.addWidget(integrity)
        layout.addStretch()
        layout.addWidget(self.evidence_status)

        return bar

    def _select_evidence(self) -> None:
        """Open a file picker and begin a read-only investigation."""
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Evidence", "", "All Files (*)")

        if not file_path:
            return

        try:
            self.ready_status.setText("●  ANALYZING")
            result = investigate_file(file_path)
            self._display_investigation(result)
        except (OSError, ValueError) as error:
            self.workspace_state.setText("ANALYSIS FAILED")
            self.workspace_content.setText(str(error))
            self.ready_status.setText("●  ERROR")

    def _display_investigation(self, result: InvestigationResult) -> None:
        """Display the initial forensic examination."""
        evidence = result.evidence
        identity = result.identity
        size = self._format_file_size(evidence.size_bytes)

        if result.extension_match is True:
            extension_status = "VERIFIED"
        elif result.extension_match is False:
            extension_status = "MISMATCH DETECTED"
        else:
            extension_status = "NOT VERIFIED"

        self.workspace_state.setText(evidence.name)

        overview = (
            f"FILE SIZE\n{size}\n\n"
            f"EXTENSION\n{evidence.extension or 'None'}\n\n"
            f"DETECTED FORMAT\n{identity.format_name}\n\n"
            f"MIME TYPE\n{identity.mime_type}\n\n"
            f"BINARY SIGNATURE\n{identity.signature_hex}\n\n"
            f"EXTENSION STATUS\n{extension_status}\n\n"
            f"SHA-256\n{result.hashes.sha256}\n\n"
            f"SHA-1\n{result.hashes.sha1}\n\n"
            f"MD5\n{result.hashes.md5}"
        )

        self.workspace_content.setText(overview)
        self.workspace_content.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.workspace_content.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        self._display_findings(result)

        self.ready_status.setText("●  ANALYSIS COMPLETE")
        self.evidence_status.setText(evidence.name.upper())

    def _display_findings(self, result: InvestigationResult) -> None:
        """Create a human-readable forensic findings summary."""
        findings = []

        if result.identity.recognized:
            findings.append(f"✓ FILE IDENTIFIED\n{result.identity.format_name} detected from binary signature.")
        else:
            findings.append("• UNKNOWN SIGNATURE\nNo known file signature was identified.")

        if result.extension_match is True:
            findings.append("✓ EXTENSION VERIFIED\nFilename extension agrees with the detected format.")
        elif result.extension_match is False:
            findings.append("⚠ EXTENSION MISMATCH\nFilename extension does not agree with the binary signature.")
        else:
            findings.append("• EXTENSION UNVERIFIED\nThe detected format does not provide an extension comparison.")

        findings.append("✓ INTEGRITY CAPTURED\nSHA-256, SHA-1 and MD5 fingerprints calculated.")

        self.findings_content.setText("\n\n".join(findings))

    @staticmethod
    def _format_file_size(size_bytes: int) -> str:
        """Convert bytes into a readable file size."""
        size = float(size_bytes)

        for unit in ("B", "KB", "MB", "GB", "TB"):
            if size < 1024 or unit == "TB":
                return f"{size:.2f} {unit}"
            size /= 1024

        return f"{size_bytes} B"

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QWidget#root {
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

            QLabel#appSubtitle {
                color: #69727d;
                font-size: 10px;
                font-weight: 600;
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

            QLabel#sectionHeading {
                color: #78828e;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 2px;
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
                color: #ffffff;
                border-left: 2px solid #76d7c4;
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

            QLabel#emptyDescription {
                color: #77818c;
                font-size: 13px;
            }

            QPushButton#primaryButton {
                background-color: #76d7c4;
                color: #08100e;
                border: none;
                border-radius: 7px;
                padding: 12px 18px;
                font-size: 11px;
                font-weight: 800;
                letter-spacing: 1px;
            }

            QPushButton#primaryButton:hover {
                background-color: #8be2d1;
            }

            QPushButton#primaryButton:pressed {
                background-color: #63c3b1;
            }

            QLabel#workspaceSafety {
                color: #59636d;
                font-size: 10px;
            }

            QLabel#findingsEmpty {
                color: #8a949f;
                font-size: 12px;
                padding-top: 6px;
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
            """
        )