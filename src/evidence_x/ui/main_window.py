from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("Evidence X")
        self.resize(1200, 760)
        self.setMinimumSize(900, 600)

        self._build_interface()

    def _build_interface(self) -> None:
        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)

        title = QLabel("EVIDENCE X")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Every file has a story.")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        status = QLabel("Forensic workspace ready")
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(20)
        layout.addWidget(status)
        layout.addStretch()

        self.setCentralWidget(central_widget)