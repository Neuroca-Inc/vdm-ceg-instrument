from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import sys

_RESEARCH_ROOT = Path(__file__).resolve().parent / "_research"


def research_root() -> Path:
    return _RESEARCH_ROOT


@contextmanager
def research_imports():
    root = str(_RESEARCH_ROOT)
    added = root not in sys.path
    if added:
        sys.path.insert(0, root)
    try:
        yield
    finally:
        if added:
            try:
                sys.path.remove(root)
            except ValueError:
                pass
