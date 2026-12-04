"""Main window. Phase 0: an empty shell with the brand mark and a status bar."""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import QLabel, QMainWindow, QVBoxLayout, QWidget

from ondas import __version__
from ondas.resources import resource_path


class MainWindow(QMainWindow):
    """Top-level window. Docks, toolbar and panels arrive in Phase 3."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("MainWindow")
        self.setWindowTitle("ondas")
        self.setWindowIcon(app_icon())
        self.setMinimumSize(QSize(960, 600))
        self.resize(1280, 800)

        central = QWidget(self)
        layout = QVBoxLayout(central)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        mark = QSvgWidget(str(resource_path("icons", "ondas-mark.svg")), central)
        mark.setFixedSize(QSize(120, 120))
        mark.setStyleSheet("background: transparent;")
        layout.addWidget(mark, alignment=Qt.AlignmentFlag.AlignCenter)

        self.placeholder = QLabel(self.tr("ondas — nothing to monitor yet"), central)
        self.placeholder.setObjectName("placeholder")
        self.placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.placeholder)

        self.setCentralWidget(central)

        self.version_label = QLabel(self.tr("v{0}").format(__version__))
        self.statusBar().addPermanentWidget(self.version_label)
        self.statusBar().showMessage(self.tr("Engine not started"))


def app_icon() -> QIcon:
    """The application icon, at every bundled size."""
    icon = QIcon()
    for size in (32, 64, 256):
        icon.addFile(str(resource_path("icons", f"ondas-{size}.png")), QSize(size, size))
    return icon
