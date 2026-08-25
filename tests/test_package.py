from pathlib import Path

import vdm_ceg
from vdm_ceg.provenance import verify_sources


def test_source_custody():
    rows = verify_sources()
    assert len(rows) >= 18
    assert all(r["ok"] for r in rows)


def test_metric_uses_authored_function():
    assert abs(vdm_ceg.counterfactual_echo_gain(2.0, 1.0) - 0.5) < 1e-15


def test_quick_runner_structure():
    spec = vdm_ceg.quick_spec()
    spec["grid"] = {"N": 16, "dx": 1.0}
    spec["steps"] = 1
    spec["seeds"] = [1]
    spec["lambdas"] = [0.0, 0.5]
    out = vdm_ceg.run(spec)
    assert "ceg_summary" in out
    assert "gate_ledger_summary" in out
    for gate in ["G1_Noether_J", "G2_H_theorem_M", "G3_EnergyMatch", "G4_StrangDefect", "G5_CEG_Positive"]:
        assert gate in out["gate_ledger_summary"]


def test_published_reference_matches_record():
    ref = vdm_ceg.published_reference()
    assert abs(ref["published_median_max"] - 0.05455216977339637) < 1e-15
    assert ref["grid"]["N"] == 256
    assert ref["dt"] == 0.02
    assert len(ref["seeds"]) == 12
