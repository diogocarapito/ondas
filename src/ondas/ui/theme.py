"""Theme tokens: the single source of truth for every colour in ondas (TECH_SPEC §8).

``DARK`` and ``LIGHT`` are copied verbatim from the spec; do not edit them without
updating TECH_SPEC §8 and the website CSS. Never hard-code hex colours elsewhere.
"""

from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Literal

DARK: dict[str, str] = dict(
    bg="#0d0b17", panel="#16131f", plot_bg="#0a0812", line="#29233a", grid="#1e1a2b",
    text="#ece8f5", muted="#a39bb9",
    accent="#a78bfa", accent_bg="#241c3d",   # active pills, monitor button, meters
    ch1="#c4b5fd", ch2="#f472b6",            # In 1 lavender, In 2 pink (differ in lightness too)
    note_dim="#4b3f78", note_lit="#f472b6",  # piano black keys held / chromatic ring
    meter_hot="#f472b6", clip="#ff4d4d",
)  # fmt: skip

LIGHT: dict[str, str] = dict(
    bg="#f6f4fb", panel="#ffffff", line="#e2ddf0", text="#0d0b17", muted="#5a5470",
    accent="#6d4aff", ch1="#7c5cf0", ch2="#db2777", note_dim="#c9bff0", clip="#dc2626",
)  # fmt: skip

# The spec's LIGHT dict omits a few tokens that DARK defines. They are derived here,
# from LIGHT's own values where possible, so every theme has the full token set.
_LIGHT_DERIVED: dict[str, str] = dict(
    plot_bg=LIGHT["panel"],
    grid=LIGHT["line"],
    accent_bg="#ece6ff",  # pale tint of LIGHT accent for active pills
    note_lit=LIGHT["ch2"],
    meter_hot=LIGHT["ch2"],
)

ThemeName = Literal["dark", "light"]


@dataclass(frozen=True, slots=True)
class Theme:
    """A complete set of colour tokens."""

    name: ThemeName
    bg: str
    panel: str
    plot_bg: str
    line: str
    grid: str
    text: str
    muted: str
    accent: str
    accent_bg: str
    ch1: str
    ch2: str
    note_dim: str
    note_lit: str
    meter_hot: str
    clip: str


def get_theme(name: ThemeName = "dark") -> Theme:
    """Return the full token set for ``name``."""
    tokens = dict(DARK) if name == "dark" else {**_LIGHT_DERIVED, **LIGHT}
    return Theme(name=name, **tokens)


TOKEN_NAMES: tuple[str, ...] = tuple(f.name for f in fields(Theme) if f.name != "name")

UI_FONT_FAMILY = "IBM Plex Sans"
MONO_FONT_FAMILY = "IBM Plex Mono"
UI_FONT_PT = 11  # PRD §5: text >= 11 pt


def stylesheet(theme: Theme) -> str:
    """Application-wide Qt stylesheet for ``theme``."""
    t = theme
    return f"""
QWidget {{
    background-color: {t.bg};
    color: {t.text};
    font-family: "{UI_FONT_FAMILY}";
    font-size: {UI_FONT_PT}pt;
}}
QMainWindow::separator {{ background: {t.line}; width: 1px; height: 1px; }}
QToolBar {{ background: {t.panel}; border: none; border-bottom: 1px solid {t.line}; spacing: 6px; }}
QStatusBar {{ background: {t.panel}; color: {t.muted}; border-top: 1px solid {t.line}; }}
QStatusBar QLabel {{
    background: transparent; color: {t.muted}; font-family: "{MONO_FONT_FAMILY}";
}}
QLabel#placeholder {{ color: {t.muted}; background: transparent; }}
QToolTip {{ background: {t.panel}; color: {t.text}; border: 1px solid {t.line}; }}
"""
