from __future__ import annotations

from importlib.resources import files
import json


def published_reference() -> dict:
    p = files("vdm_ceg").joinpath("data", "published_reference.json")
    return json.loads(p.read_text(encoding="utf-8"))
