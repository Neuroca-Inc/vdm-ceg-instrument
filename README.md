# VDM Counterfactual Echo Gain (CEG) Instrument

An installable interface to the **authored metriplectic assisted-echo instrument used for the published CEG experiment**, with the original numerical runner, metric, gates, preregistered specification, and source provenance preserved inside the package.

> Lietz, J. (2025). *Counterfactual Echo Gain (CEG): Future-Aware Metriplectic Assistance Yields Gate-Certified Echo Improvement* (Version v4). Zenodo. https://doi.org/10.5281/zenodo.19613111

## What this package is

The published experiment asks whether model-aware assistance during an echo/reversal phase improves recovery relative to an **energy-matched model-blind baseline**. Its observable is

\[
\mathrm{CEG}=\frac{E_{\mathrm{baseline}}-E_{\mathrm{assisted}}}{E_{\mathrm{baseline}}}.
\]

The claim is conditional on the same instrument gates used in the research:

- **G1:** J/Noether reversibility
- **G2:** M-monotonicity / H-theorem
- **G3:** assisted and baseline work are energy-matched
- **G4:** Strang composition defect QC
- **G5:** median CEG reaches the preregistered outcome threshold

The 2025 run reported median-max CEG **0.054552 at λ=0.5 across 12 seeds**, with G1-G4 passing at 100% pass rate.

This standalone repository does **not** replace the research runner with a new generic echo model. The numerical implementation under `src/vdm_ceg/_research/` is copied from the supplied VDM `Derivation/code` source and hash-checked. The small `vdm_ceg` layer only makes that instrument easier to install, invoke, and write to a normal output directory.

## Install

```bash
python -m pip install -e '.[dev]'
```

## Fast start

```bash
vdm-ceg verify
vdm-ceg quick --out ./ceg-output
```

`quick` uses the original CEG runner with a small two-seed configuration so you can confirm the instrument works without waiting for the full preregistered run.

## Run your own spec

Create a starting spec:

```bash
vdm-ceg new-spec my_ceg_spec.json
```

Then run it:

```bash
vdm-ceg run my_ceg_spec.json --out ./ceg-output
```

Outputs include the full JSON result ledger, CEG summary CSV, per-step telemetry CSV, and the original figure pack when plotting succeeds.

## Next research direction: scale the assistance

The published sweep ended at `lambda = 0.5` because it was designed as a controlled equal-work test of whether model-aware direction improved recovery. That endpoint is not a hard limit in the runner.

Scaling `lambda` beyond the preregistered range is now an **active follow-on research direction**. Reviewers can copy the published spec, widen the lambda grid, and run the same instrument themselves.

See **[docs/ASSISTANCE_SCALING.md](docs/ASSISTANCE_SCALING.md)** for the exact scaling law, interpretation cautions, a ready-to-run wider sweep, and the questions currently being investigated.

## Reproduce the published configuration

```bash
vdm-ceg reproduce --out ./ceg-published-reproduction
```

This loads the exact bundled `assisted_echo.v1c.json` configuration:

- `N = 256`, `dx = 1`
- `dt = 0.02`
- `steps = 200`
- seeds `1..12`
- `lambda = [0, 0.1, 0.2, 0.3, 0.5]`
- budget `1e-2`

It is much slower than `vdm-ceg quick` because it executes the full research configuration.

To inspect the frozen published outcome without rerunning it:

```bash
vdm-ceg published
```

## Python API

```python
from vdm_ceg import quick_spec, run

result = run(quick_spec())
print(result["ceg_summary"])
print(result["gate_ledger_summary"])
```

The authored CEG metric is also available directly:

```python
from vdm_ceg import counterfactual_echo_gain

value = counterfactual_echo_gain(
    baseline_error=1.20,
    assisted_error=1.14,
)
print(value)  # 0.05
```

## Research fidelity

`SOURCE_PROVENANCE.json` records SHA-256 identities for the bundled research files. Run:

```bash
vdm-ceg verify
```

before release or reproduction. The package intentionally keeps the original research implementation separate from the convenience layer so scientific changes cannot be disguised as packaging changes.

The bundled source includes the exact assisted-echo runner and its dependency closure, the v1c preregistered spec/schema, and the CEG approval/preregistration artifacts supplied with the original VDM code.

## Development check

```bash
pytest
python -m build
```
