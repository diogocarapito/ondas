"""Real-time audio engine. Runs in its own process.

HARD RULE: nothing in this package may import PySide6, pyqtgraph, mido or anything
that starts threads (enforced by tests/test_engine_no_qt.py). Callbacks never
allocate, lock, log or print (TECH_SPEC §5.3).
"""
