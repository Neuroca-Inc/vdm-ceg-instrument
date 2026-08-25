from __future__ import annotations

from importlib.resources import files
from pathlib import Path
import hashlib
import json

from ._bridge import research_root


def _manifest_path() -> Path:
    # SOURCE_PROVENANCE.json lives at the distribution root in source checkouts.
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        cand = parent / "SOURCE_PROVENANCE.json"
        if cand.exists():
            return cand
    # Installed wheel copy is packaged inside vdm_ceg/data.
    cand = Path(str(files("vdm_ceg").joinpath("data", "source_provenance.json")))
    if cand.exists():
        return cand
    raise FileNotFoundError("SOURCE_PROVENANCE.json not found")


def verify_sources() -> list[dict]:
    manifest = json.loads(_manifest_path().read_text(encoding="utf-8"))
    rows = []
    failures = []
    for item in manifest["files"]:
        p = research_root() / item["path"]
        actual = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
        ok = actual == item["sha256"]
        row = {"path": item["path"], "expected": item["sha256"], "actual": actual, "ok": ok}
        rows.append(row)
        if not ok:
            failures.append(row)
    if failures:
        msg = "Authored research-source verification failed:\n" + "\n".join(
            f"  {r['path']}: expected {r['expected']} actual {r['actual']}" for r in failures
        )
        raise RuntimeError(msg)
    return rows
