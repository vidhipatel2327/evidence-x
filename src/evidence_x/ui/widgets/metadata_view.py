from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from evidence_x.analysis.metadata_analyzer import MetadataResult


class MetadataView(QWidget):
    """Structured forensic metadata viewer."""

    def __init__(self, metadata: MetadataResult) -> None:
        super().__init__()

        self.metadata = metadata
        self._build_interface()

    def _build_interface(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setObjectName("metadataScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content.setObjectName("metadataContent")

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(14)

        header = QHBoxLayout()

        title_group = QVBoxLayout()
        title_group.setSpacing(3)

        title = QLabel("METADATA ANALYSIS")
        title.setObjectName("metadataTitle")

        subtitle = QLabel(
            "Filesystem and embedded information recovered from the evidence"
        )
        subtitle.setObjectName("metadataSubtitle")

        title_group.addWidget(title)
        title_group.addWidget(subtitle)

        header.addLayout(title_group)
        header.addStretch()

        content_layout.addLayout(header)

        content_layout.addWidget(
            self._create_filesystem_section()
        )

        if self.metadata.image is not None:
            content_layout.addWidget(
                self._create_image_section()
            )

        content_layout.addWidget(
            self._create_exif_section()
        )

        content_layout.addWidget(
            self._create_xmp_section()
        )

        content_layout.addWidget(
            self._create_location_section()
        )

        content_layout.addStretch()

        scroll.setWidget(content)
        layout.addWidget(scroll)

    def _create_section(
        self,
        title: str,
    ) -> tuple[QFrame, QVBoxLayout]:
        section = QFrame()
        section.setObjectName("metadataSection")

        layout = QVBoxLayout(section)
        layout.setContentsMargins(
            16,
            14,
            16,
            14,
        )
        layout.setSpacing(8)

        heading = QLabel(title.upper())
        heading.setObjectName(
            "metadataSectionTitle"
        )

        layout.addWidget(heading)

        return section, layout

    def _add_row(
        self,
        layout: QVBoxLayout,
        name: str,
        value: str,
    ) -> None:
        row = QHBoxLayout()

        name_label = QLabel(name)
        name_label.setObjectName(
            "metadataName"
        )
        name_label.setMinimumWidth(150)

        value_label = QLabel(value)
        value_label.setObjectName(
            "metadataValue"
        )
        value_label.setWordWrap(True)
        value_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        row.addWidget(name_label)
        row.addWidget(value_label, 1)

        layout.addLayout(row)

    def _create_filesystem_section(
        self,
    ) -> QFrame:
        section, layout = self._create_section(
            "Filesystem Metadata"
        )

        metadata = self.metadata.filesystem

        self._add_row(
            layout,
            "Created",
            metadata.created.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
        )

        self._add_row(
            layout,
            "Modified",
            metadata.modified.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
        )

        self._add_row(
            layout,
            "Accessed",
            metadata.accessed.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
        )

        self._add_row(
            layout,
            "Size",
            self._format_file_size(
                metadata.size_bytes
            ),
        )

        return section

    def _create_image_section(
        self,
    ) -> QFrame:
        section, layout = self._create_section(
            "Image Properties"
        )

        image = self.metadata.image

        self._add_row(
            layout,
            "Format",
            image.format_name,
        )

        self._add_row(
            layout,
            "Dimensions",
            f"{image.width} × {image.height} pixels",
        )

        self._add_row(
            layout,
            "Width",
            f"{image.width} px",
        )

        self._add_row(
            layout,
            "Height",
            f"{image.height} px",
        )

        self._add_row(
            layout,
            "Color Mode",
            image.mode,
        )

        return section

    def _create_exif_section(
        self,
    ) -> QFrame:
        section, layout = self._create_section(
            "Embedded EXIF"
        )

        if not self.metadata.exif:
            empty = QLabel(
                "No standard EXIF fields were recovered from this file."
            )
            empty.setObjectName(
                "metadataEmpty"
            )
            empty.setWordWrap(True)

            layout.addWidget(empty)

            return section

        for entry in self.metadata.exif:
            self._add_row(
                layout,
                entry.name,
                entry.value,
            )

        return section

    def _create_xmp_section(
        self,
    ) -> QFrame:
        section, layout = self._create_section(
            "XMP Metadata"
        )

        if not self.metadata.xmp:
            empty = QLabel(
                "No XMP metadata was recovered from this file."
            )
            empty.setObjectName(
                "metadataEmpty"
            )
            empty.setWordWrap(True)

            layout.addWidget(empty)

            return section

        count_label = QLabel(
            f"{len(self.metadata.xmp)} XMP field"
            f"{'' if len(self.metadata.xmp) == 1 else 's'} recovered."
        )
        count_label.setObjectName(
            "metadataHint"
        )

        layout.addWidget(count_label)

        for entry in self.metadata.xmp:
            self._add_row(
                layout,
                entry.name,
                entry.value,
            )

        return section

    def _create_location_section(
        self,
    ) -> QFrame:
        section, layout = self._create_section(
            "Location Intelligence"
        )

        gps = self.metadata.gps

        if (
            gps is None
            or gps.latitude is None
            or gps.longitude is None
        ):
            empty = QLabel(
                "No GPS coordinates were recovered from the evidence."
            )
            empty.setObjectName(
                "metadataEmpty"
            )
            empty.setWordWrap(True)

            layout.addWidget(empty)

            return section

        latitude = f"{gps.latitude:.6f}"
        longitude = f"{gps.longitude:.6f}"

        coordinates = (
            f"{latitude}, {longitude}"
        )

        self._add_row(
            layout,
            "Latitude",
            latitude,
        )

        self._add_row(
            layout,
            "Longitude",
            longitude,
        )

        copy_button = QPushButton(
            "COPY COORDINATES"
        )
        copy_button.setObjectName(
            "secondaryButton"
        )
        copy_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        copy_button.clicked.connect(
            lambda: self._copy_coordinates(
                coordinates,
                copy_button,
            )
        )

        layout.addWidget(
            copy_button,
            alignment=Qt.AlignmentFlag.AlignLeft,
        )

        return section

    @staticmethod
    def _copy_coordinates(
        coordinates: str,
        button: QPushButton,
    ) -> None:
        QGuiApplication.clipboard().setText(
            coordinates
        )

        button.setText("COPIED ✓")
        button.setEnabled(False)

        QTimer.singleShot(
            1600,
            lambda: MetadataView._reset_copy_button(
                button
            ),
        )

    @staticmethod
    def _reset_copy_button(
        button: QPushButton,
    ) -> None:
        button.setText(
            "COPY COORDINATES"
        )
        button.setEnabled(True)

    @staticmethod
    def _format_file_size(
        size_bytes: int,
    ) -> str:
        size = float(size_bytes)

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