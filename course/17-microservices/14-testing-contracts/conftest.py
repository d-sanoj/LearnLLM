import sys
from pathlib import Path

HERE = Path(__file__).parent
for lesson in ("06-ticket-service",):
    path = str(HERE.parent / lesson)
    if path not in sys.path:
        sys.path.insert(0, path)
