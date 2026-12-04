"""The app starts, registers its fonts and shows an empty main window."""

from __future__ import annotations

from pytestqt.qtbot import QtBot

from ondas.app import create_app, register_fonts
from ondas.resources import resource_path
from ondas.ui.main_window import MainWindow


def test_resources_are_bundled() -> None:
    assert len(list(resource_path("fonts").glob("*.ttf"))) == 6
    assert resource_path("fonts", "OFL.txt").is_file()
    assert resource_path("icons", "ondas-mark.svg").is_file()


def test_fonts_register(qapp: object) -> None:
    families = register_fonts()
    assert "IBM Plex Sans" in families
    assert "IBM Plex Mono" in families


def test_main_window_shows(qtbot: QtBot) -> None:
    create_app([])
    window = MainWindow()
    qtbot.addWidget(window)
    window.show()
    qtbot.waitExposed(window)
    assert window.windowTitle() == "ondas"
    assert not window.windowIcon().isNull()
    assert window.statusBar().currentMessage() == "Engine not started"


def test_version_flag() -> None:
    import sys

    from ondas.__main__ import main

    argv = sys.argv
    sys.argv = ["ondas", "--version"]
    try:
        assert main() == 0
    finally:
        sys.argv = argv
