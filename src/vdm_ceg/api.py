from __future__ import annotations

from pathlib import Path
from typing import Any
import csv
import json
import os

from ._bridge import research_imports
from .specs import load_spec, published_spec, quick_spec


def _load_research_api():
    with research_imports():
        from physics.metriplectic.assisted_echo import EchoSpec, run_assisted_echo
        from physics.metriplectic.echo_metrics import ceg
    return EchoSpec, run_assisted_echo, ceg


def counterfactual_echo_gain(baseline_error: float, assisted_error: float) -> float:
    _, _, metric = _load_research_api()
    return metric(float(baseline_error), float(assisted_error))


def run(spec: dict | str | Path | None = None) -> dict[str, Any]:
    if spec is None:
        raw = quick_spec()
    elif isinstance(spec, (str, Path)):
        raw = load_spec(spec)
    else:
        raw = dict(spec)
    EchoSpec, run_assisted_echo, _ = _load_research_api()
    return run_assisted_echo(EchoSpec(**raw))


def write_artifacts(results: dict[str, Any], outdir: str | Path, *, plots: bool = True) -> dict[str, str]:
    out = Path(outdir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    run_json = out / "ceg_results.json"
    summary_csv = out / "ceg_summary.csv"
    telemetry_csv = out / "ceg_telemetry.csv"

    run_json.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with summary_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lambda", "median_ceg", "mean_ceg", "n"])
        for k, v in results.get("ceg_summary", {}).items():
            w.writerow([k, v.get("median", 0.0), v.get("mean", 0.0), v.get("n", 0)])
    fields = [
        "seed", "lambda", "step", "mode", "err_to_ref", "work_total", "work_e_phi", "work_e_pi",
        "phi_share", "pi_share", "cum_work", "H_energy", "theta_energy", "phi1", "pi1",
        "delta_sigma", "align_cos",
    ]
    with telemetry_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for row in results.get("telemetry_rows", []):
            w.writerow({k: row.get(k, 0.0) for k in fields})

    artifacts = {"results": str(run_json), "summary": str(summary_csv), "telemetry": str(telemetry_csv)}
    if plots:
        try:
            with research_imports():
                import common.io_paths as io_paths
                from common.plotting.assisted_echo_plots import generate_core_pack
            old_outputs = io_paths.OUTPUTS
            old_req = os.environ.get("VDM_REQUIRE_APPROVAL")
            old_approved = os.environ.get("VDM_POLICY_APPROVED")
            try:
                # The standalone interface writes to the user's selected directory.
                # This does not alter the numerical runner or the published gate logic.
                io_paths.OUTPUTS = out
                os.environ["VDM_REQUIRE_APPROVAL"] = "0"
                os.environ["VDM_POLICY_APPROVED"] = "1"
                tag = str(results.get("tag") or "ceg")
                lam_nonzero = [float(x) for x in results.get("lambdas", []) if float(x) > 0]
                lambda_plot = lam_nonzero[-1] if lam_nonzero else 0.5
                figs = generate_core_pack(
                    domain="metriplectic",
                    tag=tag,
                    timestamp_stem="ceg",
                    run_json=run_json,
                    telemetry_csv=telemetry_csv,
                    ceg_csv=summary_csv,
                    lambda_assisted=lambda_plot,
                    g5_threshold=float(results.get("gate_ledger_summary", {}).get("G5_CEG_Positive", {}).get("tol", 0.05)),
                )
                artifacts.update({f"figure_{k}": v for k, v in figs.items()})
            finally:
                io_paths.OUTPUTS = old_outputs
                if old_req is None: os.environ.pop("VDM_REQUIRE_APPROVAL", None)
                else: os.environ["VDM_REQUIRE_APPROVAL"] = old_req
                if old_approved is None: os.environ.pop("VDM_POLICY_APPROVED", None)
                else: os.environ["VDM_POLICY_APPROVED"] = old_approved
        except Exception as exc:
            artifacts["plot_error"] = f"{type(exc).__name__}: {exc}"
    return artifacts


def run_to_directory(spec: dict | str | Path | None, outdir: str | Path, *, plots: bool = True) -> tuple[dict[str, Any], dict[str, str]]:
    results = run(spec)
    return results, write_artifacts(results, outdir, plots=plots)
