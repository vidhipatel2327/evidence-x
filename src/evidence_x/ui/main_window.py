from pathlib import Path

from PySide6.QtCore import QEvent, Qt
from PySide6.QtWidgets import (
    QButtonGroup,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from evidence_x.analysis.entropy_analyzer import analyze_entropy
from evidence_x.analysis.findings_analyzer import (
    build_core_findings,
    build_entropy_findings,
    build_metadata_findings,
)
from evidence_x.analysis.investigation_summary import (
    build_investigation_summary,
)
from evidence_x.analysis.metadata_analyzer import analyze_metadata
from evidence_x.core.investigator import investigate_file
from evidence_x.models.investigation import InvestigationResult
from evidence_x.reporting.report_generator import (
    export_pdf_report,
    export_txt_report,
)
from evidence_x.ui.widgets.entropy_view import EntropyView
from evidence_x.ui.widgets.evidence_card import EvidenceCard
from evidence_x.ui.widgets.finding_card import FindingCard
from evidence_x.ui.widgets.hash_row import HashRow
from evidence_x.ui.widgets.hex_view import HexView
from evidence_x.ui.widgets.metadata_view import MetadataView
from evidence_x.ui.widgets.strings_view import StringsView


class MainWindow(QMainWindow):
    """Main application window for Evidence X."""

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("Evidence X")
        self.resize(1420, 850)
        self.setMinimumSize(1100, 680)
        self.setAcceptDrops(True)

        self.current_result = None
        self.metadata_result = None
        self.entropy_result = None
        self.active_findings = []

        self.overview_view = None
        self.hex_view = None
        self.strings_view = None
        self.metadata_view = None
        self.entropy_view = None

        self._build_interface()
        self._apply_styles()

    def _build_interface(self) -> None:
        root = QWidget()
        root.setObjectName("root")

        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(
            self._create_header()
        )

        workspace = QHBoxLayout()
        workspace.setContentsMargins(
            18,
            18,
            18,
            18,
        )
        workspace.setSpacing(12)

        workspace.addWidget(
            self._create_navigation(),
            2,
        )

        workspace.addWidget(
            self._create_center_panel(),
            7,
        )

        workspace.addWidget(
            self._create_findings_panel(),
            3,
        )

        workspace_container = QWidget()
        workspace_container.setLayout(
            workspace
        )

        root_layout.addWidget(
            workspace_container,
            1,
        )

        root_layout.addWidget(
            self._create_status_bar()
        )

        self.setCentralWidget(root)

        self.setCentralWidget(root)

        self.centralWidget().setAcceptDrops(True)
        self.centralWidget().installEventFilter(self)

    def _create_header(self) -> QWidget:
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(78)

        layout = QHBoxLayout(header)
        layout.setContentsMargins(
            24,
            12,
            24,
            12,
        )

        brand = QVBoxLayout()
        brand.setSpacing(2)

        title = QLabel("EVIDENCE X")
        title.setObjectName("appTitle")

        subtitle = QLabel(
            "FILE INTELLIGENCE LABORATORY"
        )
        subtitle.setObjectName(
            "appSubtitle"
        )

        brand.addWidget(title)
        brand.addWidget(subtitle)

        layout.addLayout(brand)
        layout.addStretch()

        self.export_button = QPushButton(
            "EXPORT REPORT"
        )
        self.export_button.setObjectName(
            "exportButton"
        )
        self.export_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.export_button.setEnabled(False)
        self.export_button.clicked.connect(
            self._export_report
        )

        mode = QLabel(
            "READ-ONLY FORENSICS"
        )
        mode.setObjectName(
            "modeBadge"
        )

        layout.addWidget(
            self.export_button
        )
        layout.addSpacing(10)
        layout.addWidget(mode)

        return header

    def _create_navigation(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName(
            "sidePanel"
        )
        panel.setMinimumWidth(190)
        panel.setMaximumWidth(235)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            14,
            18,
            14,
            18,
        )
        layout.setSpacing(7)

        heading = QLabel(
            "INVESTIGATION"
        )
        heading.setObjectName(
            "sectionHeading"
        )

        layout.addWidget(heading)
        layout.addSpacing(8)

        self.navigation_group = QButtonGroup(
            self
        )
        self.navigation_group.setExclusive(
            True
        )

        self.navigation_buttons = {}

        sections = [
            "Overview",
            "Hex",
            "Strings",
            "Metadata",
            "Entropy",
        ]

        for index, section in enumerate(
            sections
        ):
            button = QPushButton(
                section
            )
            button.setObjectName(
                "navButton"
            )
            button.setCheckable(True)
            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            self.navigation_group.addButton(
                button
            )

            self.navigation_buttons[
                section
            ] = button

            if index == 0:
                button.setChecked(True)

            if section == "Overview":
                button.clicked.connect(
                    self._show_current_overview
                )

            elif section == "Hex":
                button.clicked.connect(
                    self._show_hex_view
                )

            elif section == "Strings":
                button.clicked.connect(
                    self._show_strings_view
                )

            elif section == "Metadata":
                button.clicked.connect(
                    self._show_metadata_view
                )

            elif section == "Entropy":
                button.clicked.connect(
                    self._show_entropy_view
                )

            layout.addWidget(button)

        layout.addStretch()

        safety = QLabel(
            "READ ONLY\n"
            "Original evidence is never modified."
        )
        safety.setObjectName(
            "safetyNote"
        )
        safety.setWordWrap(True)

        layout.addWidget(safety)

        return panel

    def _create_center_panel(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName(
            "workspacePanel"
        )

        panel.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        self.view_stack = QStackedWidget()
        self.view_stack.setObjectName(
            "viewStack"
        )

        self.empty_view = (
            self._create_empty_view()
        )

        self.view_stack.addWidget(
            self.empty_view
        )

        layout.addWidget(
            self.view_stack
        )

        return panel

    def _create_empty_view(self) -> QWidget:
        widget = QWidget()
        widget.setObjectName(
            "centerContent"
        )

        layout = QVBoxLayout(widget)
        layout.setContentsMargins(
            28,
            26,
            28,
            26,
        )

        layout.addStretch()

        self.empty_title = QLabel(
            "NO EVIDENCE LOADED"
        )
        self.empty_title.setObjectName(
            "emptyState"
        )
        self.empty_title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.empty_description = QLabel(
            "Drop a file into the investigation workspace\n"
            "or select evidence from your computer."
        )
        self.empty_description.setObjectName(
            "emptyDescription"
        )
        self.empty_description.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        select_button = QPushButton(
            "SELECT EVIDENCE"
        )
        select_button.setObjectName(
            "primaryButton"
        )
        select_button.setFixedWidth(190)
        select_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        select_button.clicked.connect(
            self._select_evidence
        )

        safety = QLabel(
            "Evidence X analyzes files without "
            "modifying the original."
        )
        safety.setObjectName(
            "workspaceSafety"
        )
        safety.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            self.empty_title
        )
        layout.addSpacing(8)

        layout.addWidget(
            self.empty_description
        )
        layout.addSpacing(18)

        layout.addWidget(
            select_button,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        layout.addSpacing(10)
        layout.addWidget(safety)
        layout.addStretch()

        return widget

    def _create_findings_panel(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName(
            "sidePanel"
        )
        panel.setMinimumWidth(250)
        panel.setMaximumWidth(330)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(
            16,
            18,
            16,
            18,
        )
        layout.setSpacing(10)

        heading = QLabel(
            "FINDINGS"
        )
        heading.setObjectName(
            "sectionHeading"
        )

        layout.addWidget(heading)
        layout.addSpacing(4)

        self.summary_frame = QFrame()
        self.summary_frame.setObjectName(
            "summaryFrame"
        )
        self.summary_frame.setVisible(False)

        self.summary_layout = QVBoxLayout(
            self.summary_frame
        )
        self.summary_layout.setContentsMargins(
            10,
            10,
            10,
            10,
        )
        self.summary_layout.setSpacing(5)

        layout.addWidget(
            self.summary_frame
        )

        findings_scroll = QScrollArea()
        findings_scroll.setObjectName(
            "findingsScroll"
        )
        findings_scroll.setWidgetResizable(
            True
        )
        findings_scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        findings_content = QWidget()
        findings_content.setObjectName(
            "findingsContent"
        )

        self.findings_layout = QVBoxLayout(
            findings_content
        )
        self.findings_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )
        self.findings_layout.setSpacing(9)

        self.findings_empty = QLabel(
            "No findings yet.\n\n"
            "Load evidence to begin forensic analysis."
        )
        self.findings_empty.setObjectName(
            "findingsEmpty"
        )
        self.findings_empty.setWordWrap(
            True
        )

        self.findings_layout.addWidget(
            self.findings_empty
        )
        self.findings_layout.addStretch()

        findings_scroll.setWidget(
            findings_content
        )

        layout.addWidget(
            findings_scroll,
            1,
        )

        return panel

    def _create_status_bar(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName(
            "statusBar"
        )
        bar.setFixedHeight(42)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(
            22,
            0,
            22,
            0,
        )

        self.ready_status = QLabel(
            "●  READY"
        )
        self.ready_status.setObjectName(
            "readyStatus"
        )

        read_only = QLabel(
            "READ ONLY"
        )
        read_only.setObjectName(
            "statusText"
        )

        self.evidence_status = QLabel(
            "NO ACTIVE EVIDENCE"
        )
        self.evidence_status.setObjectName(
            "statusText"
        )

        layout.addWidget(
            self.ready_status
        )
        layout.addSpacing(22)

        layout.addWidget(
            read_only
        )
        layout.addStretch()

        layout.addWidget(
            self.evidence_status
        )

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

        self._load_evidence(
            file_path
        )

    def _load_evidence(
        self,
        file_path: str,
    ) -> None:
        try:
            self.ready_status.setText(
                "●  ANALYZING"
            )

            result = investigate_file(
                file_path
            )

            self.current_result = result
            self.metadata_result = None
            self.entropy_result = None

            self._reset_cached_views()

            self.active_findings = list(
                build_core_findings(
                    result
                )
            )

            self._refresh_findings()
            self._refresh_summary()

            self.navigation_buttons[
                "Overview"
            ].setChecked(True)

            self._show_current_overview()

            self.ready_status.setText(
                "●  ANALYSIS COMPLETE"
            )

            self.evidence_status.setText(
                result.evidence.name.upper()
            )

            self.export_button.setEnabled(
                True
            )

        except (
            OSError,
            ValueError,
        ) as error:
            self.ready_status.setText(
                "●  ERROR"
            )

            self._show_error(
                str(error)
            )
    
    def eventFilter(
        self,
        watched,
        event,
    ) -> bool:
     if watched is self.centralWidget():
        if event.type() == QEvent.Type.DragEnter:
            if self._can_accept_drop(
                event.mimeData()
            ):
                event.acceptProposedAction()

                self.empty_title.setText(
                    "DROP EVIDENCE TO ANALYZE"
                )

                self.empty_description.setText(
                    "Release the file to begin "
                    "read-only forensic examination."
                )

                return True

        elif event.type() == QEvent.Type.DragLeave:
            self._reset_drop_message()
            event.accept()

            return True

        elif event.type() == QEvent.Type.Drop:
            urls = event.mimeData().urls()

            self._reset_drop_message()

            if (
                len(urls) == 1
                and urls[0].isLocalFile()
            ):
                file_path = urls[
                    0
                ].toLocalFile()

                if Path(
                    file_path
                ).is_file():
                    event.acceptProposedAction()

                    self._load_evidence(
                        file_path
                    )

                    return True

     return super().eventFilter(
        watched,
        event,
    )

    def _can_accept_drop(
        self,
        mime_data,
    ) -> bool:
        if not mime_data.hasUrls():
          return False

        urls = mime_data.urls()

        if len(urls) != 1:
          return False

        if not urls[0].isLocalFile():
          return False

        return Path(
             urls[0].toLocalFile()
        ).is_file()

    
    def dragEnterEvent(
        self,
        event,
    ) -> None:
        mime_data = event.mimeData()

        if not mime_data.hasUrls():
            event.ignore()
            return

        urls = mime_data.urls()

        if (
            len(urls) == 1
            and urls[0].isLocalFile()
            and Path(
                urls[0].toLocalFile()
            ).is_file()
        ):
            event.acceptProposedAction()

            self.empty_title.setText(
                "DROP EVIDENCE TO ANALYZE"
            )

            self.empty_description.setText(
                "Release the file to begin "
                "read-only forensic examination."
            )

            return

        event.ignore()

    def dragLeaveEvent(
        self,
        event,
    ) -> None:
        self._reset_drop_message()
        event.accept()

    def dropEvent(
        self,
        event,
    ) -> None:
        urls = event.mimeData().urls()

        self._reset_drop_message()

        if (
            len(urls) != 1
            or not urls[0].isLocalFile()
        ):
            event.ignore()
            return

        file_path = urls[0].toLocalFile()

        if not Path(file_path).is_file():
            event.ignore()
            return

        event.acceptProposedAction()

        self._load_evidence(
            file_path
        )

    def _reset_drop_message(self) -> None:
        self.empty_title.setText(
            "NO EVIDENCE LOADED"
        )

        self.empty_description.setText(
            "Drop a file into the investigation workspace\n"
            "or select evidence from your computer."
        )

    def _reset_cached_views(self) -> None:
        for view in (
            self.overview_view,
            self.hex_view,
            self.strings_view,
            self.metadata_view,
            self.entropy_view,
        ):
            if view is not None:
                self.view_stack.removeWidget(
                    view
                )

                view.deleteLater()

        self.overview_view = None
        self.hex_view = None
        self.strings_view = None
        self.metadata_view = None
        self.entropy_view = None

    def _build_overview_view(
        self,
        result: InvestigationResult,
    ) -> QWidget:
        scroll = QScrollArea()
        scroll.setObjectName(
            "centerScroll"
        )
        scroll.setWidgetResizable(
            True
        )
        scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        content = QWidget()
        content.setObjectName(
            "centerContent"
        )

        layout = QVBoxLayout(content)
        layout.setContentsMargins(
            28,
            26,
            28,
            26,
        )
        layout.setSpacing(16)

        evidence = result.evidence
        identity = result.identity

        header = QHBoxLayout()

        title_group = QVBoxLayout()
        title_group.setSpacing(3)

        filename = QLabel(
            evidence.name
        )
        filename.setObjectName(
            "evidenceTitle"
        )

        subtitle = QLabel(
            f"{self._format_file_size(evidence.size_bytes)}"
            "  •  Read-only examination"
        )
        subtitle.setObjectName(
            "evidenceSubtitle"
        )

        title_group.addWidget(
            filename
        )
        title_group.addWidget(
            subtitle
        )

        status_badge = QLabel()
        status_badge.setObjectName(
            "analysisBadge"
        )

        if result.extension_match is False:
            status_badge.setText(
                "⚠  MISMATCH DETECTED"
            )

            status_badge.setProperty(
                "status",
                "warning",
            )

        elif result.extension_match is True:
            status_badge.setText(
                "✓  FORMAT VERIFIED"
            )

            status_badge.setProperty(
                "status",
                "success",
            )

        else:
            status_badge.setText(
                "•  FORMAT UNKNOWN"
            )

            status_badge.setProperty(
                "status",
                "neutral",
            )

        header.addLayout(
            title_group
        )
        header.addStretch()
        header.addWidget(
            status_badge
        )

        layout.addLayout(header)
        layout.addSpacing(4)

        cards = QHBoxLayout()
        cards.setSpacing(12)

        identity_card = EvidenceCard(
            "File Identity"
        )

        identity_card.add_property(
            "Filename",
            evidence.name,
        )

        identity_card.add_property(
            "Extension",
            evidence.extension or "None",
        )

        identity_card.add_property(
            "Size",
            self._format_file_size(
                evidence.size_bytes
            ),
        )

        verification_card = EvidenceCard(
            "Format Verification"
        )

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
            verification_card.add_property(
                "Status",
                "VERIFIED",
            )

        elif result.extension_match is False:
            verification_card.add_property(
                "Status",
                "MISMATCH",
            )

        else:
            verification_card.add_property(
                "Status",
                "UNVERIFIED",
            )

        cards.addWidget(
            identity_card
        )

        cards.addWidget(
            verification_card
        )

        layout.addLayout(cards)

        hash_heading = QLabel(
            "CRYPTOGRAPHIC FINGERPRINTS"
        )
        hash_heading.setObjectName(
            "sectionHeading"
        )

        layout.addSpacing(6)
        layout.addWidget(
            hash_heading
        )

        layout.addWidget(
            HashRow(
                "SHA-256",
                result.hashes.sha256,
            )
        )

        layout.addWidget(
            HashRow(
                "SHA-1",
                result.hashes.sha1,
            )
        )

        layout.addWidget(
            HashRow(
                "MD5",
                result.hashes.md5,
            )
        )

        select_another = QPushButton(
            "SELECT DIFFERENT EVIDENCE"
        )
        select_another.setObjectName(
            "secondaryButton"
        )
        select_another.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        select_another.clicked.connect(
            self._select_evidence
        )

        layout.addSpacing(4)

        layout.addWidget(
            select_another,
            alignment=Qt.AlignmentFlag.AlignLeft,
        )

        layout.addStretch()

        scroll.setWidget(
            content
        )

        return scroll

    def _add_findings(
        self,
        findings,
    ) -> None:
        existing = {
            (
                finding.title,
                finding.description,
                finding.severity,
            )
            for finding in self.active_findings
        }

        changed = False

        for finding in findings:
            key = (
                finding.title,
                finding.description,
                finding.severity,
            )

            if key in existing:
                continue

            self.active_findings.append(
                finding
            )

            existing.add(key)
            changed = True

        if changed:
            self._refresh_findings()

    def _refresh_findings(self) -> None:
        self._clear_layout(
            self.findings_layout
        )

        if not self.active_findings:
            empty = QLabel(
                "No findings were recorded."
            )
            empty.setObjectName(
                "findingsEmpty"
            )
            empty.setWordWrap(True)

            self.findings_layout.addWidget(
                empty
            )

        else:
            for finding in self.active_findings:
                self.findings_layout.addWidget(
                    FindingCard(
                        finding.title,
                        finding.description,
                        finding.severity,
                    )
                )

        self.findings_layout.addStretch()

    def _refresh_summary(self) -> None:
        self._clear_layout(
            self.summary_layout
        )

        if self.current_result is None:
            self.summary_frame.setVisible(
                False
            )
            return

        summary = build_investigation_summary(
            self.current_result,
            self.metadata_result,
            self.entropy_result,
        )

        title = QLabel(
            "INVESTIGATION SUMMARY"
        )
        title.setObjectName(
            "summaryTitle"
        )

        self.summary_layout.addWidget(
            title
        )

        rows = (
            (
                "Format integrity",
                summary.format_integrity,
            ),
            (
                "Metadata",
                summary.embedded_metadata,
            ),
            (
                "Location",
                summary.location_data,
            ),
            (
                "Entropy",
                summary.entropy,
            ),
            (
                "Extension anomaly",
                summary.extension_anomaly,
            ),
        )

        for name, value in rows:
            row = QHBoxLayout()

            name_label = QLabel(
                name
            )
            name_label.setObjectName(
                "summaryName"
            )

            value_label = QLabel(
                value
            )
            value_label.setObjectName(
                "summaryValue"
            )

            row.addWidget(
                name_label
            )
            row.addStretch()
            row.addWidget(
                value_label
            )

            self.summary_layout.addLayout(
                row
            )

        warning_label = QLabel(
            f"{summary.warning_count} "
            f"WARNING"
            f"{'' if summary.warning_count == 1 else 'S'}"
        )
        warning_label.setObjectName(
            "summaryWarning"
        )

        warning_label.setProperty(
            "warning",
            "true"
            if summary.warning_count
            else "false",
        )

        self.summary_layout.addWidget(
            warning_label
        )

        self.summary_frame.setVisible(
            True
        )

    def _show_current_overview(self) -> None:
        if self.current_result is None:
            self.navigation_buttons[
                "Overview"
            ].setChecked(True)

            self.view_stack.setCurrentWidget(
                self.empty_view
            )

            return

        if self.overview_view is None:
            self.overview_view = (
                self._build_overview_view(
                    self.current_result
                )
            )

            self.view_stack.addWidget(
                self.overview_view
            )

        self.navigation_buttons[
            "Overview"
        ].setChecked(True)

        self.view_stack.setCurrentWidget(
            self.overview_view
        )

    def _show_hex_view(
        self,
        offset: int | None = None,
    ) -> None:
        if self.current_result is None:
            self.navigation_buttons[
                "Overview"
            ].setChecked(True)

            self.view_stack.setCurrentWidget(
                self.empty_view
            )

            return

        if self.hex_view is None:
            self.hex_view = HexView(
                self.current_result.evidence.path
            )

            self.view_stack.addWidget(
                self.hex_view
            )

        if offset is not None:
            self.hex_view.jump_to_offset(
                offset
            )

        self.navigation_buttons[
            "Hex"
        ].setChecked(True)

        self.view_stack.setCurrentWidget(
            self.hex_view
        )

    def _show_strings_view(self) -> None:
        if self.current_result is None:
            self.navigation_buttons[
                "Overview"
            ].setChecked(True)

            self.view_stack.setCurrentWidget(
                self.empty_view
            )

            return

        if self.strings_view is None:
            self.ready_status.setText(
                "●  ANALYZING STRINGS"
            )

            self.strings_view = StringsView(
                self.current_result.evidence.path
            )

            self.strings_view.offset_selected.connect(
                self._open_hex_at_offset
            )

            self.view_stack.addWidget(
                self.strings_view
            )

            self.ready_status.setText(
                "●  ANALYSIS COMPLETE"
            )

        self.navigation_buttons[
            "Strings"
        ].setChecked(True)

        self.view_stack.setCurrentWidget(
            self.strings_view
        )

    def _show_metadata_view(self) -> None:
        if self.current_result is None:
            self.navigation_buttons[
                "Overview"
            ].setChecked(True)

            self.view_stack.setCurrentWidget(
                self.empty_view
            )

            return

        if self.metadata_view is None:
            self.ready_status.setText(
                "●  ANALYZING METADATA"
            )

            if self.metadata_result is None:
                self.metadata_result = analyze_metadata(
                    self.current_result.evidence.path
                )

                self._add_findings(
                    build_metadata_findings(
                        self.metadata_result
                    )
                )

                self._refresh_summary()

            self.metadata_view = MetadataView(
                self.metadata_result
            )

            self.view_stack.addWidget(
                self.metadata_view
            )

            self.ready_status.setText(
                "●  ANALYSIS COMPLETE"
            )

        self.navigation_buttons[
            "Metadata"
        ].setChecked(True)

        self.view_stack.setCurrentWidget(
            self.metadata_view
        )

    def _show_entropy_view(self) -> None:
        if self.current_result is None:
            self.navigation_buttons[
                "Overview"
            ].setChecked(True)

            self.view_stack.setCurrentWidget(
                self.empty_view
            )

            return

        if self.entropy_view is None:
            self.ready_status.setText(
                "●  ANALYZING ENTROPY"
            )

            if self.entropy_result is None:
                self.entropy_result = analyze_entropy(
                    self.current_result.evidence.path
                )

                self._add_findings(
                    build_entropy_findings(
                        self.entropy_result
                    )
                )

                self._refresh_summary()

            self.entropy_view = EntropyView(
                self.entropy_result
            )

            self.entropy_view.offset_selected.connect(
                self._open_hex_at_offset
            )

            self.view_stack.addWidget(
                self.entropy_view
            )

            self.ready_status.setText(
                "●  ANALYSIS COMPLETE"
            )

        self.navigation_buttons[
            "Entropy"
        ].setChecked(True)

        self.view_stack.setCurrentWidget(
            self.entropy_view
        )

    def _open_hex_at_offset(
        self,
        offset: int,
    ) -> None:
        self._show_hex_view(
            offset
        )

    def _ensure_report_analysis(self) -> None:
        if self.current_result is None:
            return

        if self.metadata_result is None:
            self.ready_status.setText(
                "●  ANALYZING METADATA"
            )

            self.metadata_result = analyze_metadata(
                self.current_result.evidence.path
            )

            self._add_findings(
                build_metadata_findings(
                    self.metadata_result
                )
            )

        if self.entropy_result is None:
            self.ready_status.setText(
                "●  ANALYZING ENTROPY"
            )

            self.entropy_result = analyze_entropy(
                self.current_result.evidence.path
            )

            self._add_findings(
                build_entropy_findings(
                    self.entropy_result
                )
            )

        self._refresh_summary()

        self.ready_status.setText(
            "●  ANALYSIS COMPLETE"
        )

    def _export_report(self) -> None:
        if self.current_result is None:
            return

        self._ensure_report_analysis()

        default_name = (
            Path(
                self.current_result.evidence.name
            ).stem
            + "-evidence-x-report.pdf"
        )

        output_path, selected_filter = (
            QFileDialog.getSaveFileName(
                self,
                "Export Forensic Report",
                default_name,
                (
                    "PDF Report (*.pdf);;"
                    "Text Report (*.txt)"
                ),
            )
        )

        if not output_path:
            return

        try:
            output = Path(
                output_path
            )

            summary = build_investigation_summary(
                self.current_result,
                self.metadata_result,
                self.entropy_result,
            )

            findings = tuple(
                self.active_findings
            )

            if (
                "Text Report" in selected_filter
                or output.suffix.lower() == ".txt"
            ):
                if output.suffix.lower() != ".txt":
                    output = output.with_suffix(
                        ".txt"
                    )

                export_txt_report(
                    output,
                    self.current_result,
                    self.metadata_result,
                    self.entropy_result,
                    findings,
                    summary,
                )

            else:
                if output.suffix.lower() != ".pdf":
                    output = output.with_suffix(
                        ".pdf"
                    )

                export_pdf_report(
                    output,
                    self.current_result,
                    self.metadata_result,
                    self.entropy_result,
                    findings,
                    summary,
                )

            self.ready_status.setText(
                "●  EXPORT COMPLETE"
            )

            QMessageBox.information(
                self,
                "Report Exported",
                (
                    "Evidence X successfully exported "
                    "the forensic report.\n\n"
                    f"{output}"
                ),
            )

        except (
            OSError,
            ValueError,
        ) as error:
            self.ready_status.setText(
                "●  EXPORT ERROR"
            )

            QMessageBox.critical(
                self,
                "Export Failed",
                (
                    "Evidence X could not export "
                    "the report.\n\n"
                    f"{error}"
                ),
            )

    def _show_error(
        self,
        message: str,
    ) -> None:
        error_view = QWidget()
        error_view.setObjectName(
            "centerContent"
        )

        layout = QVBoxLayout(
            error_view
        )
        layout.setContentsMargins(
            28,
            26,
            28,
            26,
        )

        title = QLabel(
            "ANALYSIS FAILED"
        )
        title.setObjectName(
            "errorTitle"
        )

        description = QLabel(
            message
        )
        description.setObjectName(
            "errorDescription"
        )
        description.setWordWrap(
            True
        )

        retry = QPushButton(
            "SELECT DIFFERENT EVIDENCE"
        )
        retry.setObjectName(
            "primaryButton"
        )
        retry.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        retry.clicked.connect(
            self._select_evidence
        )

        layout.addStretch()

        layout.addWidget(
            title,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        layout.addWidget(
            description,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        layout.addWidget(
            retry,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )

        layout.addStretch()

        self.view_stack.addWidget(
            error_view
        )

        self.view_stack.setCurrentWidget(
            error_view
        )

    @staticmethod
    def _clear_layout(
        layout,
    ) -> None:
        while layout.count():
            item = layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

            elif item.layout():
                MainWindow._clear_layout(
                    item.layout()
                )

    @staticmethod
    def _format_file_size(
        size_bytes: int,
    ) -> str:
        size = float(
            size_bytes
        )

        for unit in (
            "B",
            "KB",
            "MB",
            "GB",
            "TB",
        ):
            if (
                size < 1024
                or unit == "TB"
            ):
                return (
                    f"{size:.2f} {unit}"
                )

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

            QStackedWidget#viewStack {
                background-color: #0b0d10;
                border: none;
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

            QPushButton#exportButton {
                color: #76d7c4;
                background-color: #12191d;
                border: 1px solid #285048;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 10px;
                font-weight: 800;
            }

            QPushButton#exportButton:hover {
                color: #08100e;
                background-color: #76d7c4;
                border-color: #76d7c4;
            }

            QPushButton#exportButton:disabled {
                color: #46514f;
                background-color: #101416;
                border-color: #202928;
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

            QScrollArea#findingsScroll,
            QWidget#findingsContent {
                background-color: transparent;
                border: none;
            }

            QFrame#summaryFrame {
                background-color: #0d1216;
                border: 1px solid #263039;
                border-radius: 7px;
            }

            QLabel#summaryTitle {
                color: #76d7c4;
                font-size: 9px;
                font-weight: 800;
                letter-spacing: 1px;
            }

            QLabel#summaryName {
                color: #68737e;
                font-size: 9px;
            }

            QLabel#summaryValue {
                color: #dce1e5;
                font-size: 9px;
                font-weight: 700;
            }

            QLabel#summaryWarning {
                color: #76d7c4;
                font-size: 9px;
                font-weight: 800;
                padding-top: 4px;
            }

            QLabel#summaryWarning[warning="true"] {
                color: #f2c66d;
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

            QLabel#hexTitle,
            QLabel#stringsTitle,
            QLabel#metadataTitle,
            QLabel#entropyTitle {
                color: #f5f7f9;
                font-size: 20px;
                font-weight: 700;
                letter-spacing: 1px;
            }

            QLabel#hexSubtitle,
            QLabel#hexRange,
            QLabel#stringsSubtitle,
            QLabel#stringsCount,
            QLabel#metadataSubtitle,
            QLabel#entropySubtitle {
                color: #69737e;
                font-size: 10px;
            }

            QFrame#hexColumnHeader,
            QFrame#stringsColumnHeader,
            QFrame#entropyColumnHeader {
                background-color: #0e1115;
                border: 1px solid #252b32;
                border-radius: 6px;
            }

            QLabel#hexColumnTitle,
            QLabel#stringsColumnTitle,
            QLabel#entropyColumnTitle {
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
            QLabel#jumpLabel,
            QLabel#filterLabel {
                color: #747f89;
                font-size: 9px;
                font-weight: 700;
            }

            QLineEdit#offsetInput,
            QLineEdit#stringsSearch {
                color: #dce1e5;
                background-color: #0d1014;
                border: 1px solid #2a3139;
                border-radius: 5px;
                padding: 7px 9px;
                font-size: 10px;
            }

            QLineEdit#offsetInput {
                font-family: Menlo, Monaco, monospace;
            }

            QLineEdit#offsetInput:focus,
            QLineEdit#stringsSearch:focus {
                border: 1px solid #76d7c4;
            }

            QLineEdit#pageInput {
                color: #f5f7f9;
                background-color: #0d1014;
                border: 1px solid #2a3139;
                border-radius: 5px;
                padding: 5px 7px;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
                font-weight: 700;
            }

            QLineEdit#pageInput:focus {
                border: 1px solid #76d7c4;
                background-color: #10151a;
            }

            QLabel#jumpError {
                color: #f2c66d;
                font-size: 9px;
            }

            QComboBox#minimumCombo {
                color: #dce1e5;
                background-color: #171c22;
                border: 1px solid #2a3139;
                border-radius: 5px;
                padding: 7px 10px;
                min-width: 55px;
            }

            QScrollArea#stringsScroll,
            QWidget#stringsResults {
                background-color: transparent;
                border: none;
            }

            QFrame#stringRow {
                background-color: #0e1115;
                border: 1px solid #20262d;
                border-radius: 5px;
            }

            QFrame#stringRow:hover {
                background-color: #14191f;
                border-color: #303943;
            }

            QPushButton#stringOffsetButton {
                color: #76d7c4;
                background-color: transparent;
                border: none;
                text-align: left;
                padding: 0;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
                font-weight: 700;
            }

            QPushButton#stringOffsetButton:hover {
                color: #a0eadc;
                text-decoration: underline;
            }

            QLabel#stringLength {
                color: #69737e;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
            }

            QLabel#stringValue {
                color: #d4d9de;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
            }

            QLabel#stringsEmpty {
                color: #69737e;
                font-size: 11px;
            }

            QScrollArea#metadataScroll,
            QWidget#metadataContent {
                background-color: transparent;
                border: none;
            }

            QFrame#metadataSection {
                background-color: #0e1115;
                border: 1px solid #252b32;
                border-radius: 8px;
            }

            QLabel#metadataSectionTitle {
                color: #78838e;
                font-size: 10px;
                font-weight: 800;
                letter-spacing: 1px;
            }

            QLabel#metadataName {
                color: #69737e;
                font-size: 11px;
            }

            QLabel#metadataValue {
                color: #dce1e5;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
            }

            QLabel#metadataEmpty {
                color: #606a74;
                font-size: 10px;
                padding: 5px 0;
            }

            QLabel#metadataHint {
                color: #76d7c4;
                font-size: 9px;
                font-weight: 700;
                padding: 3px 0;
            }

            QFrame#entropySummaryCard,
            QFrame#entropyGraphFrame {
                background-color: #0e1115;
                border: 1px solid #252b32;
                border-radius: 8px;
            }

            QLabel#entropySummaryTitle,
            QLabel#entropySectionTitle {
                color: #78838e;
                font-size: 9px;
                font-weight: 800;
                letter-spacing: 1px;
            }

            QLabel#entropySummaryValue {
                color: #e4e8ec;
                font-family: Menlo, Monaco, monospace;
                font-size: 11px;
                font-weight: 700;
            }

            QFrame#entropyRow {
                background-color: #0e1115;
                border: 1px solid #20262d;
                border-radius: 5px;
            }

            QFrame#entropyRow:hover {
                background-color: #14191f;
                border-color: #303943;
            }

            QLabel#entropyCell {
                color: #cbd2d8;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
            }

            QLabel#entropyAssessment {
                color: #cbd2d8;
                font-size: 10px;
                font-weight: 700;
            }

            QLabel#entropyAssessment[level="very_high"] {
                color: #f2c66d;
            }

            QLabel#entropyAssessment[level="high"] {
                color: #d7c785;
            }

            QLabel#entropyAssessment[level="moderate"] {
                color: #76d7c4;
            }

            QLabel#entropyAssessment[level="low"] {
                color: #7f8b96;
            }

            QLabel#entropyEmpty {
                color: #69737e;
                font-size: 10px;
            }

            QScrollArea#entropyScroll,
            QWidget#entropyContent,
            QWidget#entropyRowsContainer {
                background-color: transparent;
                border: none;
            }

            QLabel#entropyOffset {
                color: #76d7c4;
                font-family: Menlo, Monaco, monospace;
                font-size: 10px;
                font-weight: 700;
            }

            QPushButton#entropyHexButton {
                color: #76d7c4;
                background-color: #12191d;
                border: 1px solid #285048;
                border-radius: 5px;
                padding: 5px 8px;
                font-size: 9px;
                font-weight: 800;
            }

            QPushButton#entropyHexButton:hover {
                color: #08100e;
                background-color: #76d7c4;
                border-color: #76d7c4;
            }

            QFrame#entropyInfo {
                background-color: #10171a;
                border: 1px solid #26363a;
                border-radius: 6px;
            }

            QLabel#entropyInfoText {
                color: #89969f;
                font-size: 10px;
            }
            """
        )