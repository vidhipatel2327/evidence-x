from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout


class FindingCard(QFrame):
    """Visual card representing a forensic finding."""

    def __init__(self, title: str, description: str, severity: str = "info") -> None:
        super().__init__()

        self.setObjectName("findingCard")
        self.setProperty("severity", severity)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 11, 12, 11)
        layout.setSpacing(5)

        title_label = QLabel(title)
        title_label.setObjectName("findingTitle")

        description_label = QLabel(description)
        description_label.setObjectName("findingDescription")
        description_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(description_label)