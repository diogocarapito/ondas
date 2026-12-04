"""Entry point: ``python -m ondas`` / ``briefcase dev``.

``freeze_support()`` and the ``spawn`` start method must come first, before any
Qt import, so the engine process can be spawned from a packaged (frozen) app.
"""

from __future__ import annotations

import multiprocessing
import sys


def main() -> int:
    multiprocessing.freeze_support()
    multiprocessing.set_start_method("spawn", force=True)

    if "--version" in sys.argv[1:]:
        from ondas import __version__

        print(__version__)
        return 0

    from ondas.app import run

    return run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
