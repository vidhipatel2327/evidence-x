import sys
from pathlib import Path

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QApplication

from evidence_x.ui.main_window import MainWindow


def configure_qt_plugins() -> None:
    """Register the Qt plugin directory before QApplication starts."""
    import PySide6

    pyside_dir = Path(PySide6.__file__).resolve().parent
    plugin_dir = pyside_dir / "Qt" / "plugins"

    if plugin_dir.exists():
        QCoreApplication.addLibraryPath(str(plugin_dir))


def main() -> None:
    configure_qt_plugins()

    app = QApplication(sys.argv)
    app.setApplicationName("Evidence X")
    app.setOrganizationName("Evidence X")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()