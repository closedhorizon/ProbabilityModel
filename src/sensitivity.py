"""
sensitivity.py

SENSITIVITY ANALYSIS
====================

Purpose
-------
Sweep the model's free parameters and report how the headline
conclusion changes (or fails to change) across the parameter space.
The sensitivity tables produced here are intended for the methodology
paper's appendix; they allow any reviewer to verify the robustness of
the headline result without re-running the model themselves.

Parameters swept
----------------
1. Prior set        : official_friendly (0.85), neutral (0.50),
                      skeptic (0.15) -- as defined in priors.py
2. Scoring regime   : strict (cluster-deduplicated), permissive
                      (argument-by-argument) -- as defined in
                      evidence.py
3. Tier set         : tier1 only (headline), tier1-3 (sensitivity)
4. q (conditional)  : 0.3, 0.5, 0.7, 0.9 -- the conditional
                      probability that an anomaly is observed when
                      the cluster's common cause is active. The
                      defensible default is 0.5 (used in
                      correlation_model.py). Sweeping this parameter
                      tests robustness of the clustered model.
5. pi (cluster prior): 0.01, 0.10, 0.50 -- the prior probability that
                      a cluster's common cause is active. The default
                      in correlation_model.py is to report all three.
6. Per-card LR jitter: each card's strict LR is replaced with
                       1 - one_card_at_a_time, to test whether the
                       headline survives removing the single most
                       impactful card.

Outputs
-------
The module writes three CSV files to data/:

    data/posterior_grid.csv         -- Bayesian model: posteriors over
                                       the full (prior x regime x tier)
                                       grid.
    data/correlation_grid.csv       -- Correlation model: per-cluster
                                       posteriors over (q x pi) grid.
    data/leave_one_out.csv          -- Bayesian headline with each
                                       Tier-1 strict-regime card
                                       removed in turn.

These CSV files are the canonical sensitivity tables for the paper.
"""

import csv
import os
from pathlib import Path
from typing import List

from bayesian_model import (
    compute_all_posteriors,
    posterior_h1_given_evidence,
    posterior_h2_given_evidence,
)
from correlation_model import (
    CLUSTER_LABELS,
    anomalies_by_cluster,
    joint_probability_clustered,
    posterior_cause_active,
)
from evidence import (
    CARDS,
    Cluster,
    cumulative_lr_strict,
    headline_cards,
)
from independence_model import (
    ANOMALIES,
    joint_probability_under_independence,
)
from priors import ALL_PRIORS


# ---------------------------------------------------------------------------
# Output directory
# ---------------------------------------------------------------------------

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. Bayesian posterior grid
# ---------------------------------------------------------------------------

def write_posterior_grid(path: Path) -> None:
    """Write data/posterior_grid.csv."""
    results = compute_all_posteriors()
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "prior_name", "prior_h1", "prior_h2",
            "regime", "tier_set", "n_cards",
            "cumulative_lr", "posterior_h1", "posterior_h2",
            "one_in_n_h1",
        ])
        for r in results:
            one_in_n = (1.0 / r.posterior_h1) if r.posterior_h1 > 0 else float("inf")
            w.writerow([
                r.prior_name,
                f"{r.prior_h1:.4f}",
                f"{r.prior_h2:.4f}",
                r.regime,
                r.tier_set,
                r.n_cards,
                f"{r.cumulative_lr:.6e}",
                f"{r.posterior_h1:.6e}",
                f"{r.posterior_h2:.10f}",
                f"{one_in_n:.4e}",
            ])


# ---------------------------------------------------------------------------
# 2. Correlation model grid
# ---------------------------------------------------------------------------

Q_SWEEP = (0.3, 0.5, 0.7, 0.9)
PI_SWEEP = (0.01, 0.10, 0.50)


def write_correlation_grid(path: Path) -> None:
    """Write data/correlation_grid.csv with per-cluster posteriors."""
    grouped = anomalies_by_cluster()
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "cluster", "cluster_label", "n_anomalies",
            "pi_prior_cause_active", "q_obs_given_cause",
            "posterior_cause_active",
        ])
        for cluster, anomalies in grouped.items():
            label = CLUSTER_LABELS.get(cluster, cluster.value)
            for pi in PI_SWEEP:
                for q in Q_SWEEP:
                    post = posterior_cause_active(anomalies, pi, q=q)
                    w.writerow([
                        cluster.value,
                        label,
                        len(anomalies),
                        f"{pi:.2f}",
                        f"{q:.2f}",
                        f"{post:.6f}",
                    ])


def write_joint_clustered_grid(path: Path) -> None:
    """Write data/joint_clustered_grid.csv: full joint vs independence."""
    p_indep = joint_probability_under_independence(ANOMALIES)
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "pi_prior_cause_active", "q_obs_given_cause",
            "joint_probability_clustered",
            "joint_probability_independence",
            "ratio_clustered_over_independence",
        ])
        for pi in PI_SWEEP:
            for q in Q_SWEEP:
                joint = joint_probability_clustered(pi, q)
                ratio = joint / p_indep if p_indep > 0 else float("inf")
                w.writerow([
                    f"{pi:.2f}",
                    f"{q:.2f}",
                    f"{joint:.6e}",
                    f"{p_indep:.6e}",
                    f"{ratio:.4e}",
                ])


# ---------------------------------------------------------------------------
# 3. Leave-one-out sensitivity
# ---------------------------------------------------------------------------

def write_leave_one_out(path: Path) -> None:
    """
    For each Tier-1 card with strict LR != 1, remove that card from
    the headline calculation and recompute the cumulative LR and the
    posterior under the neutral prior. Tests whether the headline
    conclusion survives the removal of any single card.
    """
    cards = headline_cards()
    full_lr = cumulative_lr_strict(cards)

    rows = []
    # Baseline row.
    rows.append({
        "removed_card_id": "none (baseline)",
        "removed_card_title": "",
        "removed_card_strict_lr": 1.0,
        "remaining_n": len(cards),
        "remaining_cumulative_lr": full_lr,
    })

    for c in cards:
        lr_removed = c.likelihood_ratio_strict()
        if lr_removed == 1.0:
            continue  # removing a neutral card changes nothing
        remaining_lr = full_lr / lr_removed
        rows.append({
            "removed_card_id": c.card_id,
            "removed_card_title": c.title,
            "removed_card_strict_lr": lr_removed,
            "remaining_n": len(cards) - 1,
            "remaining_cumulative_lr": remaining_lr,
        })

    # Compute posterior under the neutral prior for each row.
    from priors import PRIOR_NEUTRAL
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "removed_card_id",
            "removed_card_title",
            "removed_card_strict_lr",
            "remaining_n_cards",
            "remaining_cumulative_lr",
            "posterior_h1_neutral_prior",
            "posterior_h2_neutral_prior",
            "one_in_n_h1",
        ])
        for row in rows:
            lr = row["remaining_cumulative_lr"]
            p_h1 = posterior_h1_given_evidence(PRIOR_NEUTRAL, lr)
            p_h2 = posterior_h2_given_evidence(PRIOR_NEUTRAL, lr)
            one_in_n = (1.0 / p_h1) if p_h1 > 0 else float("inf")
            w.writerow([
                row["removed_card_id"],
                row["removed_card_title"],
                f"{row['removed_card_strict_lr']:.4f}",
                row["remaining_n"],
                f"{lr:.6e}",
                f"{p_h1:.6e}",
                f"{p_h2:.10f}",
                f"{one_in_n:.4e}",
            ])


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def run() -> None:
    posterior_path = DATA_DIR / "posterior_grid.csv"
    correlation_path = DATA_DIR / "correlation_grid.csv"
    joint_path = DATA_DIR / "joint_clustered_grid.csv"
    loo_path = DATA_DIR / "leave_one_out.csv"

    write_posterior_grid(posterior_path)
    write_correlation_grid(correlation_path)
    write_joint_clustered_grid(joint_path)
    write_leave_one_out(loo_path)

    print("Sensitivity tables written to:")
    print(f"  {posterior_path}")
    print(f"  {correlation_path}")
    print(f"  {joint_path}")
    print(f"  {loo_path}")
    print()

    # Summary readout of leave-one-out.
    print("LEAVE-ONE-OUT SUMMARY (neutral prior, strict regime, Tier 1):")
    print("-" * 78)
    with loo_path.open() as f:
        reader = csv.DictReader(f)
        print(f"{'Removed':<10}{'Card LR':<10}{'Remaining LR':<18}{'P(H1|E)':<14}{'1 in N':<14}")
        for row in reader:
            cid = row["removed_card_id"]
            cid_short = cid if len(cid) <= 9 else cid[:9]
            print(
                f"{cid_short:<10}"
                f"{row['removed_card_strict_lr']:<10}"
                f"{row['remaining_cumulative_lr']:<18}"
                f"{row['posterior_h1_neutral_prior']:<14}"
                f"{row['one_in_n_h1']:<14}"
            )


if __name__ == "__main__":
    run()
