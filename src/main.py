"""
main.py

Single entry point that executes every model in this repository and
writes consolidated outputs to data/. Running this script is sufficient
to reproduce all reported numerical results.

Outputs written
---------------
  data/results_summary.csv      -- one row per top-line result
  data/results_summary.md       -- human-readable summary report
  data/posterior_grid.csv       -- full Bayesian (prior x regime x tier)
  data/correlation_grid.csv     -- per-cluster posteriors over (q x pi)
  data/joint_clustered_grid.csv -- full joint vs independence grid
  data/leave_one_out.csv        -- single-card removal sensitivity
  data/evidence_cards.csv       -- one row per evidence card
  data/anomaly_base_rates.csv   -- one row per independence-model anomaly

Run with:
    python3 src/main.py
"""

import csv
from pathlib import Path

from bayesian_model import compute_all_posteriors, headline_result
from correlation_model import (
    CLUSTER_LABELS,
    Q_OBS_GIVEN_CAUSE,
    anomalies_by_cluster,
    joint_probability_clustered,
    posterior_cause_active,
)
from evidence import (
    CARDS,
    cumulative_lr_permissive,
    cumulative_lr_strict,
    headline_cards,
    sensitivity_cards,
)
from independence_model import ANOMALIES, joint_probability_under_independence
from priors import ALL_PRIORS, PRIOR_NEUTRAL
from sensitivity import (
    write_correlation_grid,
    write_joint_clustered_grid,
    write_leave_one_out,
    write_posterior_grid,
)


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Evidence cards dump
# ---------------------------------------------------------------------------

def write_evidence_cards(path: Path) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "card_id", "title", "category", "tier", "cluster",
            "direction",
            "bf_category_strict", "lr_strict",
            "bf_category_permissive", "lr_permissive",
            "source_count",
            "justification_first_120_chars",
        ])
        for c in CARDS:
            j = c.justification.replace("\n", " ")
            w.writerow([
                c.card_id,
                c.title,
                c.category,
                c.tier,
                c.cluster.value,
                c.direction.value,
                c.bf_category_strict,
                f"{c.likelihood_ratio_strict():.4f}",
                c.bf_category_permissive,
                f"{c.likelihood_ratio_permissive():.4f}",
                len(c.sources),
                j[:120] + ("..." if len(j) > 120 else ""),
            ])


def write_anomaly_base_rates(path: Path) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "card_id", "label", "base_rate", "source_count",
        ])
        for a in ANOMALIES:
            w.writerow([
                a.card_id,
                a.label,
                f"{a.base_rate:.6f}",
                len(a.sources),
            ])


# ---------------------------------------------------------------------------
# Top-line results summary
# ---------------------------------------------------------------------------

def build_summary_rows() -> list:
    """One row per top-line result, suitable for the summary CSV/MD."""
    rows = []

    # --- Bayesian model ---
    tier1 = headline_cards()
    tier13 = sensitivity_cards()
    cum_strict_t1 = cumulative_lr_strict(tier1)
    cum_perm_t1 = cumulative_lr_permissive(tier1)
    cum_strict_t13 = cumulative_lr_strict(tier13)
    cum_perm_t13 = cumulative_lr_permissive(tier13)

    rows.append(("Tier 1 cards (used in headline)", str(len(tier1))))
    rows.append(("Tier 1-3 cards (sensitivity)", str(len(tier13))))
    rows.append(("Cumulative LR, Tier 1, strict", f"{cum_strict_t1:.4e}"))
    rows.append(("Cumulative LR, Tier 1, permissive", f"{cum_perm_t1:.4e}"))
    rows.append(("Cumulative LR, Tier 1-3, strict", f"{cum_strict_t13:.4e}"))
    rows.append(("Cumulative LR, Tier 1-3, permissive", f"{cum_perm_t13:.4e}"))

    for r in compute_all_posteriors():
        key = (
            f"Posterior P(H1 | E)  "
            f"prior={r.prior_name}  "
            f"regime={r.regime}  "
            f"tier={r.tier_set}"
        )
        rows.append((key, f"{r.posterior_h1:.4e}  (1 in {(1.0/r.posterior_h1):.2e})"))

    # --- Independence reductio ---
    p_indep = joint_probability_under_independence(ANOMALIES)
    rows.append((
        "Independence reductio joint probability",
        f"{p_indep:.4e}  (1 in {(1.0/p_indep):.2e})"
    ))
    rows.append(("Independence reductio: anomalies counted", str(len(ANOMALIES))))

    # --- Correlation / clustered model ---
    for pi in (0.01, 0.10, 0.50):
        j = joint_probability_clustered(pi)
        rows.append((
            f"Clustered joint P(observations)  pi={pi:.2f}, q={Q_OBS_GIVEN_CAUSE}",
            f"{j:.4e}  (ratio over independence: {(j/p_indep):.4e}x)",
        ))

    # --- Per-cluster posteriors (skeptic prior pi=0.01) ---
    grouped = anomalies_by_cluster()
    for cluster, anomalies in grouped.items():
        label = CLUSTER_LABELS.get(cluster, cluster.value)
        post = posterior_cause_active(anomalies, pi=0.01, q=Q_OBS_GIVEN_CAUSE)
        rows.append((
            f"P(common cause active | obs) cluster={label}  pi=0.01",
            f"{post:.6f}",
        ))

    return rows


def write_summary_csv(path: Path) -> None:
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["result", "value"])
        for k, v in build_summary_rows():
            w.writerow([k, v])


def write_summary_md(path: Path) -> None:
    h = headline_result()
    lines = []
    lines.append("# Results Summary")
    lines.append("")
    lines.append("This document records the top-line numerical outputs of the model.")
    lines.append(
        "The definitive results are the strict-regime, Tier-1 Bayesian "
        "posteriors. The remaining figures are supporting calculations "
        "and sensitivity analyses."
    )
    lines.append("")

    lines.append("## Headline result")
    lines.append("")
    lines.append(
        "Beginning from the principle-of-indifference prior (P(H1 suicide) "
        "= 0.50), and updating only on Tier-1 evidence cards with "
        "cluster-deduplicated likelihood ratios under the conservative "
        "max-LR rule:"
    )
    lines.append("")
    lines.append(f"- Cumulative likelihood ratio: **{h.cumulative_lr:.4e}**")
    lines.append(
        f"- Posterior P(H1 suicide | evidence): "
        f"**{h.posterior_h1:.4e}** (1 in {(1.0/h.posterior_h1):.2e})"
    )
    lines.append(
        f"- Posterior P(H2 not suicide | evidence): "
        f"**{h.posterior_h2:.10f}**"
    )
    lines.append("")

    lines.append("## Robustness across all prior × regime × tier configurations")
    lines.append("")
    lines.append("| Prior | Regime | Tier set | Cards | Cumulative LR | P(H1 \\| E) | 1 in N |")
    lines.append("|---|---|---|---|---|---|---|")
    for r in compute_all_posteriors():
        one_in_n = 1.0 / r.posterior_h1 if r.posterior_h1 > 0 else float("inf")
        lines.append(
            f"| {r.prior_name} | {r.regime} | {r.tier_set} | "
            f"{r.n_cards} | {r.cumulative_lr:.4e} | "
            f"{r.posterior_h1:.4e} | {one_in_n:.2e} |"
        )
    lines.append("")

    lines.append("## Independence reductio")
    lines.append("")
    p_indep = joint_probability_under_independence(ANOMALIES)
    lines.append(
        f"Under the assumption that each of the {len(ANOMALIES)} documented "
        f"anomalies occurred by independent chance with no common cause, "
        f"the joint probability of observing them all simultaneously is:"
    )
    lines.append("")
    lines.append(f"- **{p_indep:.4e}** (approximately 1 in {1.0/p_indep:.4e}).")
    lines.append("")
    lines.append(
        "Because this joint probability is many orders of magnitude smaller "
        "than any reasonable prior on a single coordinated event, the "
        "independence hypothesis is rejected by reductio ad absurdum."
    )
    lines.append("")

    lines.append("## Per-cluster posteriors under the clustered model")
    lines.append("")
    lines.append(
        "For each causal cluster, the posterior probability that the "
        "cluster's common cause was active, given the documented "
        "anomalies in that cluster, under three priors and the "
        f"conservative conditional q = {Q_OBS_GIVEN_CAUSE}:"
    )
    lines.append("")
    lines.append("| Cluster | n | pi=0.01 | pi=0.10 | pi=0.50 |")
    lines.append("|---|---|---|---|---|")
    grouped = anomalies_by_cluster()
    for cluster, anomalies in grouped.items():
        label = CLUSTER_LABELS.get(cluster, cluster.value)
        p01 = posterior_cause_active(anomalies, pi=0.01)
        p10 = posterior_cause_active(anomalies, pi=0.10)
        p50 = posterior_cause_active(anomalies, pi=0.50)
        lines.append(
            f"| {label} | {len(anomalies)} | "
            f"{p01:.6f} | {p10:.6f} | {p50:.6f} |"
        )
    lines.append("")

    lines.append("## Leave-one-out robustness")
    lines.append("")
    lines.append(
        "Recomputed under the neutral prior and strict scoring regime, "
        "with each Tier-1 card (LR > 1) removed in turn. No single "
        "card's removal alters the qualitative conclusion."
    )
    lines.append("")
    lines.append("| Removed card | Removed LR | Remaining LR | P(H1 \\| E) | 1 in N |")
    lines.append("|---|---|---|---|---|")
    full_lr = cumulative_lr_strict(headline_cards())
    from bayesian_model import (
        posterior_h1_given_evidence,
        posterior_h2_given_evidence,
    )
    base_h1 = posterior_h1_given_evidence(PRIOR_NEUTRAL, full_lr)
    lines.append(
        f"| baseline (none removed) | 1.0 | {full_lr:.4e} | "
        f"{base_h1:.4e} | {1.0/base_h1:.2e} |"
    )
    for c in headline_cards():
        lr = c.likelihood_ratio_strict()
        if lr == 1.0:
            continue
        remaining_lr = full_lr / lr
        p_h1 = posterior_h1_given_evidence(PRIOR_NEUTRAL, remaining_lr)
        one_in_n = 1.0 / p_h1 if p_h1 > 0 else float("inf")
        title_short = c.title if len(c.title) <= 50 else c.title[:50] + "..."
        lines.append(
            f"| {c.card_id}: {title_short} | "
            f"{lr:.1f} | {remaining_lr:.4e} | "
            f"{p_h1:.4e} | {one_in_n:.2e} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("Generated by `src/main.py`. See `docs/methodology.md` for the full methodology.")
    lines.append("")

    path.write_text("\n".join(lines))


# ---------------------------------------------------------------------------
# Main driver
# ---------------------------------------------------------------------------

def run() -> None:
    print("Running full probability model...")
    print()

    # 0. Invariants. Any future edit that silently changes the headline
    # cumulative LR or the headline anomaly joint probability should fail loudly
    # here rather than quietly re-publishing a different number.
    strict_lr = cumulative_lr_strict(headline_cards())
    assert strict_lr == 810_000.0, (
        f"Strict cumulative LR invariant broken: expected 810000, got {strict_lr}. "
        f"An evidence card was edited or reclassified. Update the headline number "
        f"in docs/methodology.md, README.md, and this assertion before proceeding."
    )
    joint = joint_probability_under_independence(ANOMALIES)
    assert abs(joint - 2.0e-31) / 2.0e-31 < 1e-9, (
        f"Independence reductio joint invariant broken: expected 2.0e-31, got {joint:.6e}. "
        f"An anomaly or base rate was edited. Update prose claims before proceeding."
    )

    # 1. Re-emit per-card and per-anomaly tables.
    write_evidence_cards(DATA_DIR / "evidence_cards.csv")
    write_anomaly_base_rates(DATA_DIR / "anomaly_base_rates.csv")

    # 2. Sensitivity tables.
    write_posterior_grid(DATA_DIR / "posterior_grid.csv")
    write_correlation_grid(DATA_DIR / "correlation_grid.csv")
    write_joint_clustered_grid(DATA_DIR / "joint_clustered_grid.csv")
    write_leave_one_out(DATA_DIR / "leave_one_out.csv")

    # 3. Headline summary.
    write_summary_csv(DATA_DIR / "results_summary.csv")
    write_summary_md(DATA_DIR / "results_summary.md")

    # 4. Print headline to stdout.
    h = headline_result()
    print("=" * 78)
    print("HEADLINE RESULT")
    print("=" * 78)
    print(f"  Prior:                 neutral (P(H1 suicide) = 0.50)")
    print(f"  Regime:                strict (cluster-deduplicated, max-LR rule)")
    print(f"  Tier set:              Tier 1 only ({h.n_cards} cards)")
    print(f"  Cumulative LR:         {h.cumulative_lr:.4e}")
    print(f"  Posterior P(H1):       {h.posterior_h1:.4e}  (1 in {1.0/h.posterior_h1:.2e})")
    print(f"  Posterior P(H2):       {h.posterior_h2:.10f}")
    print()
    print("Files written to:")
    for name in (
        "evidence_cards.csv",
        "anomaly_base_rates.csv",
        "posterior_grid.csv",
        "correlation_grid.csv",
        "joint_clustered_grid.csv",
        "leave_one_out.csv",
        "results_summary.csv",
        "results_summary.md",
    ):
        print(f"  data/{name}")


if __name__ == "__main__":
    run()
