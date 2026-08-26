# Scaling Assistance with λ

**Status:** Active follow-on research direction  
**Published CEG result:** Frozen and unchanged  
**Purpose of this note:** Explain how the assistance scale works, why the published experiment used a deliberately bounded range, and how reviewers can explore stronger assistance with the instrument themselves.

## The published experiment was a measurement regime

The published Counterfactual Echo Gain (CEG) experiment was designed to answer a narrow question:

> Does model-aware assistance improve echo recovery relative to an energy-matched model-blind baseline, while the preregistered instrument gates remain satisfied?

The preregistered configuration used:

```text
N       = 256
dx      = 1.0
dt      = 0.02
steps   = 200
seeds   = 1..12
lambda  = [0.0, 0.1, 0.2, 0.3, 0.5]
budget  = 1e-2
```

Under those conditions, the published run reported a maximum median CEG of **0.054552 at λ = 0.5**, with G1-G4 passing at the required instrument pass rate.

That experiment was intended to isolate whether the **direction supplied by model-aware assistance carries useful information** under equal work. It was not designed to identify the maximum useful assistance strength, and λ = 0.5 should not be interpreted as a physical ceiling or an optimal operating point.

The original results document already identified finer mapping of the λ response as a follow-on direction. The current research direction extends that question: **what happens when assistance is scaled substantially beyond the preregistered measurement range?**

## What λ actually controls

In the authored runner, the per-step assistance work is:

\[
w_{\mathrm{step}} = \lambda B
\]

where:

- `lambda` (`λ`) is the assistance scaling parameter;
- `budget` (`B`) is the configured base work budget;
- `w_step` is the H-energy-norm magnitude applied during each assisted reverse step.

The implementation computes:

```python
work = float(lam) * budget
```

and gives the model-aware assisted trajectory and the model-blind baseline the **same per-step work target**.

The model-aware correction is normalized so that its H-energy norm equals that target. The random baseline correction is normalized to the same H-energy norm. This is the equal-work control used by the published experiment.

With the published `budget = 0.01`:

| λ | per-step work |
|---:|---:|
| 0.1 | 0.001 |
| 0.5 | 0.005 |
| 1.0 | 0.010 |
| 2.0 | 0.020 |
| 4.0 | 0.040 |

The runner does not impose a research-derived ceiling at λ = 0.5. That value was simply the upper edge of the preregistered sweep.

## Try a stronger λ sweep yourself

Do **not** edit the frozen published specification if you want to preserve exact reproducibility.

Instead, make a copy:

```bash
vdm-ceg new-spec lambda_sweep.json --published
```

Open `lambda_sweep.json` and change the tag and λ grid. For example:

```json
{
  "tag": "ceg-lambda-scaling-exploration",
  "grid": {
    "N": 256,
    "dx": 1.0
  },
  "params": {
    "c": 1.0,
    "m": 0.5,
    "D": 1.0,
    "r": 0.1,
    "u": 0.0,
    "m_lap_operator": "spectral"
  },
  "dt": 0.02,
  "steps": 200,
  "seeds": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
  "lambdas": [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0],
  "budget": 0.01
}
```

Then run:

```bash
vdm-ceg run lambda_sweep.json --out ./lambda-scaling
```

The normal artifact pack will be produced: the result ledger, CEG summary, telemetry, gate summaries, and plots.

For a quick exploratory sweep, reduce the grid, steps, or seed count first. Once an interesting region appears, restore the full published numerical configuration and increase seed coverage before treating the behavior as a research result.

## What to watch as λ increases

### 1. CEG

The original metric remains useful:

\[
\mathrm{CEG}
=
\frac{E_{\mathrm{baseline}}-E_{\mathrm{assisted}}}
     {E_{\mathrm{baseline}}}
\]

It answers:

> Given the same correction work, how much does model-aware direction improve recovery relative to model-blind direction?

That remains the cleanest measure of **directional utility**.

### 2. Absolute assisted recovery error

At stronger assistance, also inspect the absolute assisted endpoint error.

This matters because CEG is comparative. A positive CEG means the model-aware intervention outperformed the equal-work random intervention. It does **not by itself guarantee** that the assistance strength is optimal relative to using less assistance or no assistance.

For operational scaling, a useful question becomes:

> At what λ is the assisted trajectory itself closest to the target while the scientific gates remain satisfied?

That is a different optimization question from the original preregistered CEG hypothesis.

### 3. G1-G4

Do not interpret increased recovery in isolation from the instrument gates.

Continue checking:

- **G1 — J/Noether:** reversible-sector conservation
- **G2 — M/H-theorem:** dissipative monotonicity
- **G3 — Energy match:** equal-work baseline versus assistance
- **G4 — Strang defect:** numerical composition quality

If stronger assistance produces a larger apparent gain while degrading the measuring instrument, that is not the same result.

### 4. Work telemetry

The telemetry records per-step and cumulative correction work. Use it to verify that increasing λ is doing what the spec says and that baseline/assisted work parity remains intact.

## The next research question

The immediate follow-on question is not merely whether CEG stays positive.

It is to map the **assistance-response curve**:

1. How far does recovery improve as λ increases?
2. Is there a reproducible maximum or ridge?
3. At what point does stronger assistance stop helping?
4. Does excessive assistance overshoot, destabilize, or merely saturate?
5. Does the location of the useful regime survive changes in seed, grid resolution, and timestep?
6. How do `lambda` and `budget` trade off when their product determines nominal per-step work?
7. Can a state-dependent assistance schedule outperform a constant work level?

That final question motivates a possible later controller in which assistance is strong when the system is far from the reference and tapers as recovery improves. Such an adaptive controller is **not part of the published CEG result or the current canonical instrument**; it is a prospective extension to be tested rather than assumed.

## Research status

**This is research in progress.**

The published claim remains exactly the preregistered one: under the published configuration and gates, model-aware assistance produced a statistically positive CEG relative to an energy-matched model-blind baseline.

Scaling λ beyond the published grid is a follow-on experiment. Results from a wider sweep should be reported as new results, not retroactively folded into the original preregistration.

## Reviewer invitation

The instrument intentionally exposes the experiment specification rather than hiding λ behind a fixed interface.

If you are reviewing or reproducing this work, you are encouraged to copy the published spec, widen the λ grid, and see what happens.

Useful outcomes include all of the following:

- finding a stronger assistance regime;
- locating a plateau or optimum;
- finding a regime where CEG reverses;
- finding gate failures at high assistance;
- finding resolution or timestep dependence;
- finding a counterexample to the current interpretation.

The point of the instrument is not only to reproduce the published number. It is to make the mechanism easy to vary, stress, and potentially break.

## Preserve the published baseline

For exact reproduction, continue to use:

```bash
vdm-ceg reproduce --out ./ceg-published-reproduction
```

That command loads the frozen bundled `assisted_echo.v1c.json`.

Use copied specs with `vdm-ceg run` for scaling experiments. This keeps the historical measurement and the active research direction cleanly separated.
