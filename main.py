"""Thin CLI compatibility wrapper delegating to `modules.cli:main`."""

from modules.cli import main

__all__ = ["main"]

if __name__ == "__main__":
    main()
