# src/datapilot/__main__.py
from __future__ import annotations

import sys


def main() -> None:
    """
    Entry point for `python -m datapilot`.

    CLI is the default execution mode.
    GUI must be launched explicitly via `datapilot-gui`.
    """
    from datapilot.cli import main as cli_main

    cli_main()


if __name__ == "__main__":
    main()
