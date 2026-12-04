# Advanced NMA Pooling

`nma-pool` is a Python toolkit for advanced evidence-synthesis workflows in
network meta-analysis. The package includes aggregate-data NMA, arm-level
network meta-regression on AD+IPD (exposed as `MLNMRPooler`; not multilevel NMR), design-stratified bias adjustment, Bayesian analytic and
Stan backends, survival non-proportional-hazards modeling, and
publication-grade validation pipelines.

## Status

- Package status: alpha, research-oriented
- Python support: 3.11+
- License: MIT

## What Is Included

- `nma_pool.data`: strict schema validation and dataset construction
- `nma_pool.models`: frequentist and Bayesian NMA/ML-NMR/bias-adjusted/survival fitters
- `nma_pool.inference`: config-driven model execution
- `nma_pool.validation`: diagnostics, benchmarks, simulation studies, and publication gates
- `nma_pool.reporting`: model-card JSON output helpers
- `nma_pool.pipelines`: installable workflow entrypoints for all example pipelines
- `external/r/`: optional `netmeta` and `multinma` benchmark adapters

The built wheel bundles the packaged Stan models used by the Bayesian ML-NMR
and Bayesian bias-adjusted workflows.

## Installation

Standard install:

```bash
python -m pip install .
```

Development install:

```bash
python -m pip install -e ".[dev]"
```

Install with the optional Stan backend:

```bash
python -m pip install -e ".[dev,stan]"
```

Build and validate release artifacts locally:

```bash
python scripts/build_release_artifacts.py --outdir dist
python -m twine check dist/*
```

## Installed CLI

The package installs a primary `nma-pool` command with workflow subcommands:

```bash
nma-pool analysis --config configs/example-analysis.json --out artifacts/model-card.json
nma-pool benchmark --config configs/example-benchmark.json --out artifacts/benchmark-results.json
nma-pool bias-adjusted --config configs/example-bias-adjusted.json --out artifacts/bias-adjusted-result.json
nma-pool bias-adjusted-bayesian --config configs/example-bias-adjusted-bayesian.json --out artifacts/bias-adjusted-bayesian-result.json
nma-pool bias-sensitivity --config configs/example-bias-sensitivity.json --out artifacts/bias-sensitivity-result.json
nma-pool mlnmr --config configs/example-mlnmr.json --out artifacts/mlnmr-result.json
nma-pool mlnmr-bayesian --config configs/example-mlnmr.json --out artifacts/mlnmr-bayesian-result.json
nma-pool survival-nph --config configs/example-survival-nph.json --out artifacts/survival-nph-result.json
nma-pool publication-suite --config configs/example-publication-suite.json --out artifacts/publication-suite.json --summary artifacts/publication-summary.md
nma-pool paper1-bundle --config configs/example-paper1-bundle.json --out-dir artifacts/paper1-bundle
```

Run `nma-pool --help` to list the supported workflow subcommands.

## Release Governance

Release governance is tag-driven and documented in `RELEASE.md`.

- Local release artifacts can be fingerprinted with `python scripts/release_manifest.py --version 0.1.1`.
- GitHub releases are built from annotated `v*` tags by `.github/workflows/release.yml`.
- The release workflow runs tests, builds the wheel and sdist, emits `SHA256SUMS.txt` and `release-manifest.json`, and generates a GitHub artifact attestation for provenance.

## Source-Tree Wrappers

The repo-root `pipelines/run_*.py` scripts remain available for local source
execution and now delegate to the same packaged modules used by the installed
CLI. That keeps source-tree and installed behavior aligned.

## Quick Start

Run the test suite and one representative analysis:

```bash
pytest
nma-pool analysis --config configs/example-analysis.json --out artifacts/model-card.json
```

Build the example paper bundle:

```bash
nma-pool paper1-bundle --config configs/example-paper1-bundle.json --out-dir artifacts/paper1-bundle-publish-check
```

That example bundle was previously verified locally and produced
`overall_pass: True` in the publication summary for the bundled example
configuration.

## Example Outputs

- `artifacts/model-card.json`: core AD NMA model card
- `artifacts/benchmark-results.json`: adapter comparison and scoring summary
- `artifacts/publication-suite.json`: simulation-based publication readiness results
- `artifacts/publication-summary.md`: human-readable gate summary
- `artifacts/paper1-bundle/`: reproducible paper bundle with manifest and copied docs

## Configuration Notes

- Boolean config fields are parsed strictly. Use real booleans or standard forms such as `true`, `false`, `1`, `0`, `yes`, `no`, `on`, `off`.
- Integer schema fields such as study year, arm size, and survival event counts reject non-integer numerics.
- YAML configs are supported by the config loader only when `pyyaml` is installed. JSON examples are included in `configs/`.

## External Benchmarks

`configs/example-benchmark.json` includes optional external adapters for:

- `Rscript --vanilla external/r/netmeta_runner.R`
- `Rscript --vanilla external/r/multinma_runner.R`

The `--vanilla` flag is recommended so `.Rprofile` / `Renviron` / `renv::activate` noise does not pollute stdout that the adapter parses as JSON. If `Rscript` or the required R packages are unavailable, those adapters are reported as `unavailable` without breaking the internal benchmark suite.

## Methods

`nma-pool` implements four pooling families behind a common `inference` interface:

1. **Aggregate-data NMA (`nma_pool.models.ad`).** Frequentist arm-based and contrast-based parameterisations with random treatment effects on the log-odds-ratio / log-rate-ratio scale. The Hartung–Knapp–Sidik–Jonkman variance correction is applied with the `max(1, Q/(k-1))` floor so the interval cannot narrow below the underlying DerSimonian–Laird interval when Q < k−1.
2. **Arm-level network meta-regression (`nma_pool.models.ml_nmr`, class `MLNMRPooler`).** Despite the name, this is not multilevel network meta-regression (ML-NMR): individual-patient data are reduced to arm means and the model is a fixed-effect contrast GLS regression on arm-level covariate means, with no individual-level likelihood and no integration over each study's covariate distribution. It is therefore exposed to aggregation (ecological) bias. The Bayesian variant (`bayesian_ml_nmr`) fits the same arm-level design with an analytic or Stan backend.
3. **Design-stratified bias adjustment (`nma_pool.models.bias_adjusted`).** Bias parameters stratified by trial-design class with a shared shrinkage hyperprior; the analytic backend produces a Wald-tested adjustment, the Stan backend produces a full posterior on the bias term.
4. **Survival non-proportional-hazards modeling (`nma_pool.models.survival`).** Flexible parametric and Royston–Parmar spline baselines with optional time-varying treatment effects; RMST contrasts are integrated to a user-specified τ.

Diagnostics in `nma_pool.validation` cover (a) Cochran Q with the Q-profile CI for τ², (b) prediction intervals on the `t_{k-1}` × √(τ² + SE²) scale per Cochrane Handbook v6.5 §10.10.4.3, (c) Egger / radial / Peters small-study tests with the conditional PET → PEESE selector, (d) ROB-ME-style reporting-bias screening at the meta-analysis level, and (e) simulation-based publication gates (`publication-suite.json`).

R cross-validation: the optional `external/r/` adapters re-run the same inputs through `netmeta` and `multinma` and emit metrics in a normalised JSON for the benchmark scorer.

## Limitations

- **Alpha, research-oriented.** Public API and config schema may change between minor releases. Pin a version when wiring this into a downstream pipeline.
- **Stan backend is optional and adds substantial install cost.** Pure-Python users get the analytic backends; the Stan path is gated behind `[stan]` extras and requires a working compiler toolchain. Bayesian results in the analytic backends are derived approximations, not full posteriors.
- **HKSJ floor and PI scale follow Cochrane Handbook v6.5.** A reviewer expecting the older IntHout / Higgins / Tudur Smith 2016 `t_{k-2}` PI scale will see a different (slightly wider) interval; the v6.5 `t_{k-1}` convention is chosen so RevMan-2025 bit-reproducibility is preserved.
- **DL is not auto-used at low k.** With k < 10, DL underestimates τ²; the analytic AD pipeline exposes REML and Paule–Mandel but does not auto-switch. Users running low-k networks should pick REML or PM explicitly.
- **ML-NMR identifiability requires non-empty IPD coverage.** The analytic and Bayesian ML-NMR backends both assume at least one trial contributes IPD; an all-aggregate network falls back to AD NMA with a warning rather than producing a misleading "ML-NMR" output.
- **R-side benchmarks need a real R installation.** Adapter unavailability is reported but the comparative scoring obviously drops out for any backend not installed locally.

## Conclusions

Use `nma-pool` when (a) the analysis is a research-grade NMA that benefits from explicit bias adjustment, ML-NMR, or NPH survival modelling, (b) reproducible model-card outputs and publication gates are part of the deliverable, and (c) either the analytic backend is acceptable or Stan can be installed in the target environment. For routine pairwise meta-analysis with classic 2×2 outcomes, lighter-weight tools in the rest of this portfolio are simpler. For full posterior inference on hierarchical NMA priors, drive the Bayesian backend with the Stan extras installed.

## Project Layout

- `src/nma_pool/`: installable package
- `configs/`: runnable example payloads
- `tests/`: unit, integration, and simulation tests
- `docs/`: technical spec and manuscript-supporting material
- `artifacts/`: generated outputs from example runs

Primary design docs:

- `docs/specs/technical-spec-v1.md`
- `docs/specs/milestone-tickets-v1.md`
