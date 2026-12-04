#!/usr/bin/env python3
"""Bazani to'liq qayta yaratish: clean.py -> curate.py -> enrich.py -> validate.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clean  # noqa: E402
import curate  # noqa: E402
import enrich  # noqa: E402
import validate  # noqa: E402

if __name__ == "__main__":
    rc = clean.main([]) or curate.main([]) or enrich.main([]) or validate.main([])
    sys.exit(rc)
