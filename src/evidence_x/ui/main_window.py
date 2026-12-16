from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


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

        sections = [
            "Overview",
            "Hex",
            "Strings",
            "Metadata",
            "Entropy",
        ]

        for index, section in enumerate(sections):
            button = QPushButton(section)
            button.setObjectName("navButton")
            button.setCheckable(True)

            if index == 0:
                button.setChecked(True)

            layout.addWidget(button)

        layout.addStretch()

        safety = QLabel(
            "READ ONLY\n"
            "Original evidence is never modified."
        )
        safety.setObjectName("safetyNote")
        safety.setWordWrap(True)

        layout.addWidget(safety)

        return panel

    def _create_evidence_workspace(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("workspacePanel")
        panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(32, 32, 32, 32)

        layout.addStretch()

        state = QLabel("NO EVIDENCE LOADED")
        state.setObjectName("emptyState")
        state.setAlignment(Qt.AlignmentFlag.AlignCenter)

        instruction = QLabel(
            "Drop a file into the investigation workspace\n"
            "or select evidence from your computer."
        )
        instruction.setObjectName("emptyDescription")
        instruction.setAlignment(Qt.AlignmentFlag.AlignCenter)

        select_button = QPushButton("SELECT EVIDENCE")
        select_button.setObjectName("primaryButton")
        select_button.setFixedWidth(190)
        select_button.setCursor(Qt.CursorShape.PointingHandCursor)

        safety = QLabel(
            "Evidence X analyzes files without modifying the original."
        )
        safety.setObjectName("workspaceSafety")
        safety.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(state)
        layout.addSpacing(10)
        layout.addWidget(instruction)
        layout.addSpacing(22)
        layout.addWidget(
            select_button,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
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

        empty = QLabel(
            "No findings yet.\n\n"
            "Load evidence to begin file identification, "
            "integrity checks and forensic analysis."
        )
        empty.setObjectName("findingsEmpty")
        empty.setWordWrap(True)
        empty.setAlignment(
            Qt.AlignmentFlag.AlignTop
            | Qt.AlignmentFlag.AlignLeft
        )

        layout.addWidget(empty)
        layout.addStretch()

        return panel

    def _create_status_bar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("statusBar")
        bar.setFixedHeight(42)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(22, 0, 22, 0)

        ready = QLabel("●  READY")
        ready.setObjectName("readyStatus")

        integrity = QLabel("READ ONLY")
        integrity.setObjectName("statusText")

        case = QLabel("NO ACTIVE EVIDENCE")
        case.setObjectName("statusText")

        layout.addWidget(ready)
        layout.addSpacing(22)
        layout.addWidget(integrity)
        layout.addStretch()
        layout.addWidget(case)

        return bar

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
                line-height: 1.5;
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
                color: #66717c;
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