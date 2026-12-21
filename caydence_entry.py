"""
Standalone executable entrypoint for Caydence Windows binary.
"""
import logging
import sys
import os

logger = logging.getLogger(__name__)

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception as exc:
        logger.warning("Failed to reconfigure stdio encoding: %s", exc)

from modules.cli import main

if __name__ == "__main__":
    main()
