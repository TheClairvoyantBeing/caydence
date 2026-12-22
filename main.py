"""Thin CLI compatibility wrapper delegating to `modules.cli`."""

from modules.cli import build_caydence_parser as build_parser
from modules.cli import (
    cleanup_empty_folders,
    main,
)

__all__ = ["build_parser", "cleanup_empty_folders", "main"]

if __name__ == "__main__":
    main()
