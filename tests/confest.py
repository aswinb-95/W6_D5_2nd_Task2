import sys
from pathlib import Path

PROJECT_ROOT = Path(_file_).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))