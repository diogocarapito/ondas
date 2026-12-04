"""Bundled runtime resources (fonts, icons)."""

from __future__ import annotations

from pathlib import Path

_ROOT = Path(__file__).resolve().parent


def resource_path(*parts: str) -> Path:
    """Absolute path of a bundled resource, e.g. ``resource_path("fonts", "x.ttf")``."""
    return _ROOT.joinpath(*parts)
