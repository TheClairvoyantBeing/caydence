import json
import os
import re
import logging
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Force UTF-8 for everything to prevent 'charmap' errors on Windows
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# Enterprise Logging Configuration
class UTF8StreamHandler(logging.StreamHandler):
    def emit(self, record):
        try:
            msg = self.format(record)
            self.stream.write(msg + self.terminator)
            self.flush()
        except UnicodeEncodeError:
            # Fallback for terminals that simply can't handle emojis
            msg = self.format(record).encode('ascii', 'ignore').decode('ascii')
            self.stream.write(msg + self.terminator)
            self.flush()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pipeline.log", encoding='utf-8'),
        UTF8StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("YouTubePipeline")

def save_json(path, data):
    """Saves data to a JSON file."""
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Failed to save JSON to {path}: {str(e)}")

def load_json(path):
    """Loads data from a JSON file."""
    if not os.path.exists(path):
        return {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load JSON from {path}: {str(e)}")
        return {}

def ensure_dir(path):
    """Ensures a directory exists."""
    Path(path).mkdir(parents=True, exist_ok=True)

def slugify(text):
    """Simple slugify for filenames."""
    return re.sub(r'[^a-zA-Z0-9]', '_', text.lower()).strip('_')
