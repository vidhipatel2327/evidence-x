from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout


class EvidenceCard(QFrame):
    """Reusable card for displaying forensic evidence properties."""

    def __init__(self, title: str) -> None:
        super().__init__()
        self.setObjectName("evidenceCard")

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(18, 16, 18, 16)
        self.layout.setSpacing(10)

        heading = QLabel(title.upper())
        heading.setObjectName("cardHeading")
        self.layout.addWidget(heading)

    def add_property(self, label: str, value: str) -> None:
        row = QHBoxLayout()

        property_name = QLabel(label)
        property_name.setObjectName("propertyName")

        property_value = QLabel(value)
        property_value.setObjectName("propertyValue")
        property_value.setWordWrap(True)

        row.addWidget(property_name)
        row.addStretch()
        row.addWidget(property_value)

        self.layout.addLayout(row)