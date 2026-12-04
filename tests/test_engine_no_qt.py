"""The real-time engine must never import Qt, pyqtgraph, mido or threading (TECH_SPEC §3)."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

ENGINE_DIR = Path(__file__).resolve().parents[1] / "src" / "ondas" / "engine"

FORBIDDEN_ROOTS = frozenset(
    {"PySide6", "shiboken6", "pyqtgraph", "mido", "rtmidi", "threading", "concurrent", "asyncio"}
)
# Within the ondas package, the engine may only import itself.
FORBIDDEN_ONDAS = ("ondas.ui", "ondas.app", "ondas.client", "ondas.midi")


def _imported_modules(path: Path) -> list[tuple[int, str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend((node.lineno, alias.name) for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.append((node.lineno, node.module))
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute | ast.Name)
            and getattr(node.func, "attr", getattr(node.func, "id", "")) == "import_module"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            found.append((node.lineno, node.args[0].value))
    return found


def _engine_files() -> list[Path]:
    return sorted(ENGINE_DIR.rglob("*.py"))


def test_engine_package_exists() -> None:
    assert _engine_files(), f"no Python files found under {ENGINE_DIR}"


@pytest.mark.parametrize("path", _engine_files(), ids=lambda p: p.name)
def test_engine_imports_no_qt(path: Path) -> None:
    offenders = [
        f"{path.name}:{line} imports {mod}"
        for line, mod in _imported_modules(path)
        if mod.split(".")[0] in FORBIDDEN_ROOTS or mod.startswith(FORBIDDEN_ONDAS)
    ]
    assert not offenders, "engine/ must stay real-time safe:\n" + "\n".join(offenders)


def test_checker_catches_forbidden_import(tmp_path: Path) -> None:
    bad = tmp_path / "bad.py"
    bad.write_text("from PySide6.QtCore import QTimer\nimport threading\n", encoding="utf-8")
    mods = [m for _, m in _imported_modules(bad)]
    assert mods == ["PySide6.QtCore", "threading"]
