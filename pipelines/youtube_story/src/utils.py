import json
import logging
import os
import re
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("pipeline.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("YouTubePipeline")

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError as exc:
    logger.warning("python-dotenv not installed; skipping .env loading: %s", exc)

# FORCE UTF-8 for Windows Terminals to prevent 'charmap' errors
if sys.stdout.encoding != "utf-8":
    try:
        import codecs

        sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
        sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())
    except Exception as exc:
        logger.warning("Failed to reconfigure stdout/stderr to UTF-8: %s", exc)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_json(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)


def slugify(text):
    sanitized = re.sub(r"[^a-zA-Z0-9]", "_", text.lower())
    return re.sub(r"_+", "_", sanitized).strip("_")
