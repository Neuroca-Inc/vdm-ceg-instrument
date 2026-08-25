from __future__ import annotations

import argparse
import json
from pathlib import Path

from .api import counterfactual_echo_gain, run_to_directory
from .provenance import verify_sources
from .reference import published_reference
from .specs import published_spec, quick_spec, save_spec


def _print_summary(results: dict, artifacts: dict | None = None) -> None:
    gates = results.get("gate_ledger_summary", {})
    g5 = gates.get("G5_CEG_Positive", {})
    print("CEG summary")
    for k, v in results.get("ceg_summary", {}).items():
        print(f"  lambda={k:>5}  median={float(v.get('median',0.0)):.6f}  mean={float(v.get('mean',0.0)):.6f}  n={v.get('n',0)}")
    print("Gates")
    for name in ["G1_Noether_J", "G2_H_theorem_M", "G3_EnergyMatch", "G4_StrangDefect"]:
        if name in gates:
            x=gates[name]
            print(f"  {name}: {x.get('passed',0)}/{x.get('n',0)} passed; rate={float(x.get('pass_rate',0.0)):.3f}")
    if g5:
        print(f"  G5_CEG_Positive: median_max={float(g5.get('median_max',0.0)):.6f} threshold={float(g5.get('tol',0.05)):.6f} {'PASS' if g5.get('passed') else 'FAIL'}")
    if results.get("CONTRADICTION_REPORT"):
        print("Instrument gates did not satisfy the configured pass-rate. See ceg_results.json.")
    if artifacts:
        print("Artifacts")
        for k,v in artifacts.items(): print(f"  {k}: {v}")


def main(argv=None) -> None:
    p=argparse.ArgumentParser(prog="vdm-ceg", description="Standalone interface to the authored VDM CEG assisted-echo research instrument.")
    sub=p.add_subparsers(dest="command", required=True)

    q=sub.add_parser("quick", help="Run a fast two-seed demonstration through the original CEG runner.")
    q.add_argument("--out", default="./ceg-output", help="Output directory.")
    q.add_argument("--no-plots", action="store_true")

    r=sub.add_parser("run", help="Run the original CEG runner with a JSON spec.")
    r.add_argument("spec", help="Path to an EchoSpec JSON file.")
    r.add_argument("--out", default="./ceg-output")
    r.add_argument("--no-plots", action="store_true")

    rep=sub.add_parser("reproduce", help="Run the exact bundled preregistered v1c specification used by the published result.")
    rep.add_argument("--out", default="./ceg-published-reproduction")
    rep.add_argument("--no-plots", action="store_true")

    ns=sub.add_parser("new-spec", help="Write a starting JSON spec.")
    ns.add_argument("path")
    ns.add_argument("--published", action="store_true", help="Copy the exact published v1c spec instead of the fast demo spec.")

    v=sub.add_parser("verify", help="Verify the bundled authored research-source bytes against their recorded hashes.")

    pub=sub.add_parser("published", help="Print the frozen published CEG/gate summary without rerunning the experiment.")
    pub.add_argument("--json", action="store_true")

    m=sub.add_parser("metric", help="Compute CEG from baseline and assisted echo errors using the authored metric function.")
    m.add_argument("baseline", type=float)
    m.add_argument("assisted", type=float)

    a=p.parse_args(argv)
    if a.command=="quick":
        results, arts=run_to_directory(quick_spec(), a.out, plots=not a.no_plots); _print_summary(results, arts)
    elif a.command=="run":
        results, arts=run_to_directory(a.spec, a.out, plots=not a.no_plots); _print_summary(results, arts)
    elif a.command=="reproduce":
        print("Running the exact published v1c spec (N=256, 12 seeds, 200 steps, 5 lambda values). This is substantially slower than 'vdm-ceg quick'.")
        results, arts=run_to_directory(published_spec(), a.out, plots=not a.no_plots); _print_summary(results, arts)
    elif a.command=="new-spec":
        path=save_spec(published_spec() if a.published else quick_spec(), a.path); print(path)
    elif a.command=="verify":
        rows=verify_sources(); print(f"Verified {len(rows)} authored research-source/spec files.")
        for row in rows: print(f"  OK  {row['path']}  {row['actual']}")
    elif a.command=="published":
        ref=published_reference()
        if a.json: print(json.dumps(ref,indent=2))
        else:
            print(f"Published CEG: median_max={ref['published_median_max']:.6f} at lambda={ref['published_lambda_max']}; seeds={len(ref['seeds'])}; dt={ref['dt']}; N={ref['grid']['N']}")
            for name,x in ref['gate_ledger_summary'].items():
                if name.startswith('G'):
                    print(f"  {name}: pass_rate={float(x.get('pass_rate',0.0)):.3f}")
    elif a.command=="metric":
        print(f"{counterfactual_echo_gain(a.baseline,a.assisted):.12g}")

if __name__ == "__main__":
    main()
