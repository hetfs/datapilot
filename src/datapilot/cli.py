# src/datapilot/cli.py
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Iterable, Optional

from datapilot.core.cleaner import CleaningConfig
from datapilot.core.processor import DataProcessor

# =============================================================================
# Helpers
# =============================================================================


def _gui_available() -> bool:
    """
    Detect GUI availability lazily.

    This avoids importing PyQt at module import time, which is critical
    for headless CI, servers, and minimal installs.
    """
    try:
        import PyQt6  # noqa: F401

        return True
    except Exception:
        return False


def _positive_int(value: str) -> int:
    """Argparse validator for positive integers."""
    ivalue = int(value)
    if ivalue <= 0:
        raise argparse.ArgumentTypeError("Value must be a positive integer")
    return ivalue


def _exit_error(message: str, code: int = 1) -> None:
    """Print error message and exit with code."""
    print(f"[ERROR] {message}", file=sys.stderr)
    sys.exit(code)


# =============================================================================
# CLI
# =============================================================================


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="datapilot",
        description="DataPilot CLI: process CSV and Excel files incrementally",
    )

    parser.add_argument(
        "input",
        type=Path,
        help="Input CSV or Excel file",
    )
    parser.add_argument(
        "output",
        type=Path,
        help="Output file (CSV or Excel)",
    )

    parser.add_argument(
        "--chunk-size",
        type=_positive_int,
        default=100_000,
        help="Number of rows processed per chunk (default: 100000)",
    )

    parser.add_argument(
        "--keep-columns",
        nargs="*",
        metavar="COLUMN",
        help="Optional list of columns to keep",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="DataPilot 1.0.0",
    )

    return parser


def run(
    *,
    input_path: Path,
    output_path: Path,
    chunk_size: int,
    keep_columns: Optional[Iterable[str]],
    verbose: bool,
) -> int:
    """
    Execute the DataPilot processing pipeline.

    Returns an exit code instead of exiting directly to improve testability.
    """
    if not input_path.exists():
        _exit_error(f"Input file not found: {input_path}", code=2)

    if verbose:
        gui = _gui_available()
        print(f"[INFO] GUI available: {'yes' if gui else 'no'}")

    try:
        processor = DataProcessor(
            chunk_size=chunk_size,
            cleaning_config=CleaningConfig(),
            verbose=verbose,
        )

        for chunk in processor.process(
            str(input_path),
            columns_to_keep=keep_columns,
        ):
            if verbose:
                print(f"[INFO] Processed chunk with {len(chunk)} rows")

        processor.save(str(output_path))

        if verbose:
            print(f"[INFO] Output written to {output_path}")

        return 0

    except KeyboardInterrupt:
        print("\n[INFO] Interrupted by user", file=sys.stderr)
        return 130

    except Exception as exc:
        _exit_error(str(exc), code=1)

    return 1  # Defensive fallback


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    exit_code = run(
        input_path=args.input,
        output_path=args.output,
        chunk_size=args.chunk_size,
        keep_columns=args.keep_columns,
        verbose=args.verbose,
    )
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
