"""B4: multi-arm random effects and the design shift must not depend on arm labels.

Two faults, both silent (no error, plausible numbers):

* D1 - the random-effects covariance was ``tau2 * I`` on the contrasts of a study. For a
  multi-arm study the contrasts share a baseline arm, so the correct structure is
  ``Var = tau2, Cov = tau2/2``. With ``tau2 * I`` the fitted tau, estimates and SEs change
  with which arm happens to be the baseline (the first arm id).
* D2 - the design shift took its sign from arm-id order, so relabelling arms reversed it.

References are written independently in R (``tests/r_reference/b4_reference.R``:
metafor ``rma.mv`` with ``struct="CS", rho=1/2``, REML; netmeta REML/DL as a second
check) and stored in ``tests/r_reference/b4_reference.json``. Every fit is run twice,
with the original arm ids and with the arm ids reversed (which moves the baseline arm),
and both must match the same reference values.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from nma_pool.data.builder import DatasetBuilder
from nma_pool.models.bayesian_bias_adjusted import BayesianBiasAdjustedNMAPooler
from nma_pool.models.bias_adjusted import BiasAdjustedNMAPooler
from nma_pool.models.core_ad import ADNMAPooler
from nma_pool.models.spec import (
    BayesianBiasAdjustedSpec,
    BiasAdjustedSpec,
    ModelSpec,
    SurvivalNPHSpec,
)
from nma_pool.models.survival_nph import SurvivalNPHPooler

REF = json.loads(
    (Path(__file__).resolve().parents[1] / "r_reference" / "b4_reference.json").read_text(
        encoding="utf-8"
    )
)
FLAT = 1e6  # bias prior sd standing in for the flat prior used by the R reference
LABELS = ["original_arm_ids", "reversed_arm_ids"]


def _reverse(arm_ids: list[str]) -> dict[str, str]:
    """Map arm ids to the same ids in reverse sort order (first arm becomes last)."""
    ordered = sorted(arm_ids)
    return dict(zip(ordered, reversed(ordered)))


def continuous_payload(reverse: bool) -> dict:
    studies, arms, outcomes, seen = [], [], [], set()
    rows = REF["continuous_arms"]
    for row in rows:
        sid = row["study"]
        if sid not in seen:
            seen.add(sid)
            studies.append(
                {"study_id": sid, "design": row["design"], "year": 2020,
                 "source_id": sid, "rob_domain_summary": "low"}
            )
    for sid in sorted(seen):
        study_rows = [r for r in rows if r["study"] == sid]
        relabel = _reverse([r["arm_id"] for r in study_rows]) if reverse else {}
        for r in study_rows:
            arm_id = relabel.get(r["arm_id"], r["arm_id"])
            arms.append({"study_id": sid, "arm_id": arm_id, "treatment_id": r["treatment"],
                         "n": int(r["n"])})
            outcomes.append({"study_id": sid, "arm_id": arm_id, "outcome_id": "o",
                             "measure_type": "continuous", "value": r["mean"], "se": r["se"]})
    return {"studies": studies, "arms": arms, "outcomes_ad": outcomes}


def survival_payload(reverse: bool) -> dict:
    rows = REF["survival_arms"]
    sids = sorted({r["study"] for r in rows})
    studies = [{"study_id": s, "design": "rct", "year": 2025, "source_id": s,
                "rob_domain_summary": "low"} for s in sids]
    arms, surv = [], []
    for r in rows:
        trt = r["treatment"]
        # reverse=True renames A's arm so it sorts last: the baseline moves from A to B
        arm_id = (("z" if trt == "A" else "a") + trt) if reverse else ("a" + trt)
        arms.append({"study_id": r["study"], "arm_id": arm_id, "treatment_id": trt, "n": 200})
        surv.append({"study_id": r["study"], "arm_id": arm_id, "outcome_id": "os",
                     "interval_id": "I1", "t_start": 0.0, "t_end": 3.0,
                     "events": int(r["events"]), "person_time": float(r["pt"])})
    return {"studies": studies, "arms": arms, "survival_ad": surv}


def ds(reverse: bool):
    return DatasetBuilder().from_payload(continuous_payload(reverse))


# ---------------------------------------------------------------- D1, core NMA (REML)
@pytest.mark.parametrize("reverse", [False, True], ids=LABELS)
def test_core_random_effects_match_r_reml(reverse: bool) -> None:
    fit = ADNMAPooler().fit(ds(reverse), ModelSpec("o", "continuous", "A", random_effects=True))
    ref = REF["core_reml_metafor"]
    assert fit.tau == pytest.approx(ref["tau"], abs=1e-4)
    for t in ("B", "C"):
        assert fit.treatment_effects[t] == pytest.approx(ref["effects"][t], abs=1e-5)
        assert fit.treatment_ses[t] == pytest.approx(ref["ses"][t], abs=1e-4)


def test_r_references_agree_with_each_other() -> None:
    """metafor (CS, rho=1/2) and netmeta REML are the same model: they must agree."""
    a, b = REF["core_reml_metafor"], REF["core_reml_netmeta"]
    assert a["tau"] == pytest.approx(b["tau"], abs=1e-6)
    for t in ("B", "C"):
        assert a["effects"][t] == pytest.approx(b["effects"][t], abs=1e-6)
        assert a["ses"][t] == pytest.approx(b["ses"][t], abs=1e-6)


def test_core_random_effects_do_not_depend_on_baseline_arm() -> None:
    spec = ModelSpec("o", "continuous", "A", random_effects=True)
    a, b = ADNMAPooler().fit(ds(False), spec), ADNMAPooler().fit(ds(True), spec)
    assert b.tau == pytest.approx(a.tau, abs=1e-6)
    for t in ("B", "C"):
        assert b.treatment_effects[t] == pytest.approx(a.treatment_effects[t], abs=1e-6)
        assert b.treatment_ses[t] == pytest.approx(a.treatment_ses[t], abs=1e-6)


# ------------------------------------------------- D2 (+D1), frequentist bias model
@pytest.mark.parametrize("reverse", [False, True], ids=LABELS)
def test_bias_fixed_effect_shift_matches_r(reverse: bool) -> None:
    fit = BiasAdjustedNMAPooler().fit(
        ds(reverse),
        BiasAdjustedSpec("o", "continuous", "A", random_effects=False,
                         reference_design="rct", bias_prior_sd=FLAT),
    )
    ref = REF["bias_fe_flat_metafor"]
    assert fit.design_bias_effects["nrs"] == pytest.approx(ref["shift_nrs"], abs=1e-6)
    assert fit.design_bias_ses["nrs"] == pytest.approx(ref["shift_nrs_se"], abs=1e-6)
    for t in ("B", "C"):
        assert fit.treatment_effects[t] == pytest.approx(ref["effects"][t], abs=1e-6)
        assert fit.treatment_ses[t] == pytest.approx(ref["ses"][t], abs=1e-6)


@pytest.mark.parametrize("reverse", [False, True], ids=LABELS)
def test_bias_random_effects_match_r_reml(reverse: bool) -> None:
    fit = BiasAdjustedNMAPooler().fit(
        ds(reverse),
        BiasAdjustedSpec("o", "continuous", "A", random_effects=True,
                         reference_design="rct", bias_prior_sd=FLAT),
    )
    ref = REF["bias_re_reml_metafor"]
    assert fit.tau == pytest.approx(ref["tau"], abs=1e-4)
    assert fit.design_bias_effects["nrs"] == pytest.approx(ref["shift_nrs"], abs=1e-4)
    for t in ("B", "C"):
        assert fit.treatment_effects[t] == pytest.approx(ref["effects"][t], abs=1e-4)
        assert fit.treatment_ses[t] == pytest.approx(ref["ses"][t], abs=1e-4)


# ------------------------------------------------ D1 + D2, Bayesian bias model
def test_bayesian_bias_tau_matches_r_reml_both_labellings() -> None:
    spec = BayesianBiasAdjustedSpec("o", "continuous", "A", random_effects=True,
                                    reference_design="rct", n_draws=4000, seed=7)
    ref_tau = REF["bias_re_reml_metafor"]["tau"]
    for reverse in (False, True):
        fit = BayesianBiasAdjustedNMAPooler().fit(ds(reverse), spec)
        assert fit.tau == pytest.approx(ref_tau, abs=1e-4), f"reverse={reverse}"


def test_bayesian_bias_posterior_does_not_depend_on_baseline_arm() -> None:
    spec = BayesianBiasAdjustedSpec("o", "continuous", "A", random_effects=True,
                                    reference_design="rct", n_draws=4000, seed=7)
    a = BayesianBiasAdjustedNMAPooler().fit(ds(False), spec)
    b = BayesianBiasAdjustedNMAPooler().fit(ds(True), spec)
    # same seed and the same posterior => identical draws, so the means agree tightly
    for t in ("B", "C"):
        assert b.treatment_effects[t] == pytest.approx(a.treatment_effects[t], abs=1e-6)


# ------------------- D2, design-specific contrasts use the same orientation as the fit
@pytest.mark.parametrize("pooler", ["frequentist", "bayesian"])
def test_design_specific_contrast_is_antisymmetric(pooler: str) -> None:
    """contrast(a, b, design=d) must equal -contrast(b, a, design=d).

    The fitted shift is carried by the higher-sorted treatment of a study, so in a
    two-arm study of design d the shift enters B - A with +1 and A - B with -1.
    """
    if pooler == "frequentist":
        fit = BiasAdjustedNMAPooler().fit(
            ds(False),
            BiasAdjustedSpec("o", "continuous", "A", random_effects=False,
                             reference_design="rct", bias_prior_sd=FLAT),
        )
        ref = REF["bias_fe_flat_metafor"]
        ba, _ = fit.contrast("B", "A", design="nrs")
        assert ba == pytest.approx(ref["effects"]["B"] + ref["shift_nrs"], abs=1e-6)
    else:
        fit = BayesianBiasAdjustedNMAPooler().fit(
            ds(False),
            BayesianBiasAdjustedSpec("o", "continuous", "A", random_effects=False,
                                     reference_design="rct", n_draws=2000, seed=7),
        )
    for a, b in (("B", "A"), ("C", "A"), ("C", "B")):
        ab, se_ab = fit.contrast(a, b, design="nrs")
        ba, se_ba = fit.contrast(b, a, design="nrs")
        assert ba == pytest.approx(-ab, abs=1e-9), (a, b)
        assert se_ba == pytest.approx(se_ab, abs=1e-9), (a, b)


# ------------------------------------------------------ D1, survival (non-PH) model
@pytest.mark.parametrize("reverse", [False, True], ids=LABELS)
def test_survival_random_effects_match_r_reml(reverse: bool) -> None:
    fit = SurvivalNPHPooler().fit(
        DatasetBuilder().from_payload(survival_payload(reverse)),
        SurvivalNPHSpec(outcome_id="os", reference_treatment="A", random_effects=True),
    )
    ref = REF["survival_reml_metafor"]
    assert fit.tau == pytest.approx(ref["tau"], abs=1e-4)
    for t in ("B", "C"):
        assert fit.treatment_effects_by_interval["I1"][t] == pytest.approx(ref["effects"][t], abs=1e-4)
        assert fit.treatment_ses_by_interval["I1"][t] == pytest.approx(ref["ses"][t], abs=1e-4)
