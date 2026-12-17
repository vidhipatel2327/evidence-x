from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout


class HashRow(QFrame):
    """Displays a cryptographic hash with clipboard feedback."""

    def __init__(self, algorithm: str, value: str) -> None:
        super().__init__()
        self.setObjectName("hashRow")
        self.hash_value = value

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(12)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(3)

        algorithm_label = QLabel(algorithm)
        algorithm_label.setObjectName("hashAlgorithm")

        value_label = QLabel(value)
        value_label.setObjectName("hashValue")
        value_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        value_label.setWordWrap(True)

        text_layout.addWidget(algorithm_label)
        text_layout.addWidget(value_label)

        self.copy_button = QPushButton("COPY")
        self.copy_button.setObjectName("copyButton")
        self.copy_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_button.clicked.connect(self._copy_hash)

        layout.addLayout(text_layout, 1)
        layout.addWidget(self.copy_button)

    def _copy_hash(self) -> None:
        """Copy the hash and briefly confirm the action."""
        QGuiApplication.clipboard().setText(self.hash_value)

        self.copy_button.setText("COPIED ✓")
        self.copy_button.setProperty("copied", True)
        self.copy_button.style().unpolish(self.copy_button)
        self.copy_button.style().polish(self.copy_button)

        QTimer.singleShot(1600, self._reset_copy_button)

    def _reset_copy_button(self) -> None:
        """Return the copy button to its normal state."""
        self.copy_button.setText("COPY")
        self.copy_button.setProperty("copied", False)
        self.copy_button.style().unpolish(self.copy_button)
        self.copy_button.style().polish(self.copy_button)