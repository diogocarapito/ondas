"""QApplication setup: fonts, theme and main window."""

from __future__ import annotations

import sys
from collections.abc import Sequence

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from ondas.resources import resource_path
from ondas.ui.main_window import MainWindow, app_icon
from ondas.ui.theme import UI_FONT_FAMILY, UI_FONT_PT, ThemeName, get_theme, stylesheet


def register_fonts() -> list[str]:
    """Register the bundled IBM Plex fonts; return the families that loaded."""
    families: set[str] = set()
    for ttf in sorted(resource_path("fonts").glob("*.ttf")):
        font_id = QFontDatabase.addApplicationFont(str(ttf))
        if font_id != -1:
            families.update(QFontDatabase.applicationFontFamilies(font_id))
    return sorted(families)


def apply_theme(app: QApplication, name: ThemeName = "dark") -> None:
    """Apply the theme stylesheet and default font to ``app``."""
    app.setFont(QFont(UI_FONT_FAMILY, UI_FONT_PT))
    app.setStyleSheet(stylesheet(get_theme(name)))


def create_app(argv: Sequence[str] | None = None) -> QApplication:
    """Create (or reuse) the QApplication and configure it."""
    existing = QApplication.instance()
    app = existing if isinstance(existing, QApplication) else QApplication(list(argv or sys.argv))
    app.setApplicationName("ondas")
    app.setOrganizationName("ondas")
    app.setOrganizationDomain("diogocarapito.github.io")
    app.setWindowIcon(app_icon())
    register_fonts()
    apply_theme(app)
    return app


def run(argv: Sequence[str] | None = None) -> int:
    """Run the GUI event loop and return the exit code."""
    app = create_app(argv)
    window = MainWindow()
    window.show()
    return app.exec()
