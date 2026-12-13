"""Module entry point for `python -m todo`."""

from __future__ import annotations

import sys

from todo.cli import main

if __name__ == "__main__":
    sys.exit(main())
