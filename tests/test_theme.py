"""Theme tokens must match TECH_SPEC §8 exactly."""

from __future__ import annotations

import re

import pytest

from ondas.ui.theme import DARK, LIGHT, TOKEN_NAMES, get_theme, stylesheet

HEX = re.compile(r"^#[0-9a-f]{6}$")


def test_dark_tokens_match_spec() -> None:
    assert DARK == {
        "bg": "#0d0b17", "panel": "#16131f", "plot_bg": "#0a0812", "line": "#29233a",
        "grid": "#1e1a2b", "text": "#ece8f5", "muted": "#a39bb9", "accent": "#a78bfa",
        "accent_bg": "#241c3d", "ch1": "#c4b5fd", "ch2": "#f472b6", "note_dim": "#4b3f78",
        "note_lit": "#f472b6", "meter_hot": "#f472b6", "clip": "#ff4d4d",
    }  # fmt: skip


def test_light_tokens_match_spec() -> None:
    assert LIGHT == {
        "bg": "#f6f4fb", "panel": "#ffffff", "line": "#e2ddf0", "text": "#0d0b17",
        "muted": "#5a5470", "accent": "#6d4aff", "ch1": "#7c5cf0", "ch2": "#db2777",
        "note_dim": "#c9bff0", "clip": "#dc2626",
    }  # fmt: skip


@pytest.mark.parametrize("name", ["dark", "light"])
def test_theme_is_complete_and_valid(name: str) -> None:
    theme = get_theme(name)  # type: ignore[arg-type]
    for token in TOKEN_NAMES:
        assert HEX.match(getattr(theme, token)), f"{name}.{token}"


def test_light_overrides_win_over_derived() -> None:
    light = get_theme("light")
    for key, value in LIGHT.items():
        assert getattr(light, key) == value


def test_stylesheet_uses_theme_colours() -> None:
    qss = stylesheet(get_theme("dark"))
    assert DARK["bg"] in qss
    assert DARK["text"] in qss
