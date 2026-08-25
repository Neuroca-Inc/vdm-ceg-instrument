from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import json

from ._bridge import research_root


def published_spec() -> dict:
    p = research_root() / "physics" / "metriplectic" / "specs" / "assisted_echo.v1c.json"
    return json.loads(p.read_text(encoding="utf-8"))


def quick_spec() -> dict:
    spec = published_spec()
    spec.update({
        "tag": "ceg-quick-demo",
        "grid": {"N": 64, "dx": 1.0},
        "dt": 0.02,
        "steps": 20,
        "seeds": [1, 2],
        "lambdas": [0.0, 0.3, 0.5],
        "budget": 1e-2,
    })
    return spec


def load_spec(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_spec(spec: dict, path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    return p
