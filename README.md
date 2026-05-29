# Horizon Probability Model

A reproducible Bayesian and base-rate analysis of the documentary evidence surrounding the death of Jeffrey Epstein on August 10, 2019, in the Special Housing Unit of the Metropolitan Correctional Center, New York.

## Abstract

Beginning from a principle-of-indifference prior of P(H1 suicide) = 0.50 conditional on the reported death event, and updating only on Tier-1 evidence cards with cluster-deduplicated likelihood ratios under a conservative max-LR rule (one card per causal cluster, strict regime), the posterior probability of the suicide hypothesis is:

> **P(H1 suicide | evidence) = 1.23 × 10⁻⁶ (1 in 810,000)**

The result is invariant across all twelve combinations of three priors (official-friendly 0.85, neutral 0.50, skeptic 0.15), two scoring regimes (strict and permissive), and two evidence tiers (Tier 1 and Tier 1-3). The worst-case leave-one-out posterior remains 1 in 27,000.

An independent reductio calculation, treating fourteen documented anomalies as independent draws against their published BJS/DOJ federal-population base rates, yields a joint probability of approximately 2 × 10⁻³¹, rejecting the independence hypothesis. A two-level mixture model with a deliberately weak conditional (q = 0.5) places posterior probability of an active common cause at ≥ 98% in every causal cluster, even with a 1% prior.

## Research question

Given the documentary record of the August 10, 2019 event, what is the posterior probability that the death occurred as a suicide by hanging, versus the composite hypothesis that the death did not occur as a suicide by hanging (including but not limited to homicide, staged death, and death by other means)?

The model takes no position on motive, perpetrator identity, or political implication. It evaluates only the conditional probability of the documentary record under each hypothesis.

## What this repository contains

```
horizon_probability_model/
├── README.md                  This file
├── requirements.txt           Python dependencies (stdlib only)
├── docs/
│   └── methodology.md         Full methodology paper (~12 pages)
├── src/
│   ├── priors.py              Three conditional priors
│   ├── evidence.py            22 evidence cards with dual LR scoring
│   ├── independence_model.py  Reductio with 14 anomalies and base rates
│   ├── bayesian_model.py      Posterior calculation in odds form
│   ├── correlation_model.py   Two-level mixture model with prior sweep
│   ├── sensitivity.py         Robustness analyses across all configurations
│   └── main.py                Single entry point - runs all models
└── data/
    ├── evidence_cards.csv     All 22 evidence cards with LRs and citations
    ├── anomaly_base_rates.csv 14 anomalies with base rates and primary sources
    ├── posterior_grid.csv     P(H1|E) across all 12 prior × regime × tier configs
    ├── correlation_grid.csv   Per-cluster posteriors at π ∈ {0.01, 0.10, 0.50}
    ├── joint_clustered_grid.csv  Joint clustered-model output
    ├── leave_one_out.csv      Removal robustness on Tier-1 strict
    ├── results_summary.csv    Top-line numerical outputs
    └── results_summary.md     Human-readable summary table
```

## Install

The model uses only the Python 3 standard library. No third-party dependencies. Tested on Python 3.10+.

```
git clone <this-repository>
cd horizon_probability_model
```

That is the complete install. `requirements.txt` is empty by design (no dependencies).

## Run

From the repository root:

```
python3 src/main.py
```

This single command:

1. Loads the 22 evidence cards and three priors.
2. Computes Bayesian posteriors across all twelve prior × regime × tier configurations.
3. Computes the independence-model reductio across 14 anomalies.
4. Computes per-cluster posteriors under the two-level mixture model at three prior settings of π.
5. Computes leave-one-out robustness on the Tier-1 strict configuration.
6. Writes eight output files into `data/` (six CSVs, one summary CSV, one summary Markdown).
7. Prints headline numbers to stdout.

Runtime: under one second on commodity hardware.

## Verify

The headline result is recorded in `data/results_summary.md`. To regenerate it from source:

```
python3 src/main.py
diff data/results_summary.md  <(python3 src/main.py >/dev/null && cat data/results_summary.md)
```

Every numerical claim in `docs/methodology.md` is computed by `src/main.py` and recorded in `data/`. There are no hand-entered numbers in the methodology paper that are not traceable to a source CSV.

## Methodology in one paragraph

Each evidence card carries a likelihood ratio P(evidence | H2) / P(evidence | H1) on the Kass-Raftery (1995) ordinal scale (1, 3, 10, 30, 100, 300). Cards are grouped into seven causal clusters (Custody, Surveillance, Financial Planning, Pre-Knowledge, Post-mortem, Baseline, Post-2019). To prevent double-counting of causally dependent evidence, the headline result uses the **strict regime**, which retains only the single highest-LR card per cluster (max-LR rule). The **permissive regime** uses all cards independently and is reported only as a sensitivity bound. Posteriors are computed in odds form (log-space) for numerical stability. The independence reductio uses published BJS and DOJ OIG federal-prison base rates for each of fourteen anomalies. The clustered correlation model places a Bernoulli switch on each cluster and a conservative q = 0.5 conditional, sweeping the activation prior π over {0.01, 0.10, 0.50}.

Full details, including the Kass-Raftery rubric, evidence-card construction, threat model, and limitations, are in [`docs/methodology.md`](docs/methodology.md).

## Headline results table

| Prior | Regime | Tier | Cumulative LR | P(H1 \| E) | 1 in N |
|---|---|---|---|---|---|
| official_friendly | strict | tier1 | 8.10 × 10⁵ | 7.00 × 10⁻⁶ | 1.43 × 10⁵ |
| neutral | strict | tier1 | 8.10 × 10⁵ | **1.23 × 10⁻⁶** | **8.10 × 10⁵** |
| skeptic | strict | tier1 | 8.10 × 10⁵ | 2.18 × 10⁻⁷ | 4.59 × 10⁶ |
| neutral | permissive | tier1 | 5.90 × 10¹⁴ | 1.69 × 10⁻¹⁵ | 5.90 × 10¹⁴ |
| neutral | strict | tier1-3 | 8.10 × 10⁵ | 1.23 × 10⁻⁶ | 8.10 × 10⁵ |

The bolded row is the headline. All twelve configurations are in `data/posterior_grid.csv`.

## Independence reductio

| Quantity | Value |
|---|---|
| Number of anomalies | 14 |
| Joint probability under independence | 2.00 × 10⁻³¹ |
| Equivalent 1-in-N odds | 1 in 5.0 × 10³⁰ |

Source: `data/anomaly_base_rates.csv`, computed by `src/independence_model.py`.

## Per-cluster posteriors under the clustered model

Posterior probability that the common cause was active, given the cluster's anomalies, under conservative q = 0.5:

| Cluster | n | π = 0.01 | π = 0.10 | π = 0.50 |
|---|---|---|---|---|
| A. Custody / supervision | 3 | 0.992 | 0.999 | 1.000 |
| B. Physical surveillance integrity | 2 | 0.981 | 0.998 | 1.000 |
| C. Financial / pre-event planning | 3 | 0.999 | 1.000 | 1.000 |
| D. Pre-knowledge / insider artifacts | 3 | 1.000 | 1.000 | 1.000 |
| E. Post-mortem / forensic | 3 | 1.000 | 1.000 | 1.000 |

Even at a 1% prior that any cluster's common cause was active, the posterior exceeds 98% in every cluster.

## Citations and data provenance

Every evidence card in `data/evidence_cards.csv` carries a `citation` field with a URL to the primary source (DOJ Office of Inspector General reports, court filings, Bureau of Justice Statistics tables, contemporaneous news reports, or specific Bates-numbered DOJ documents). Every anomaly base rate in `data/anomaly_base_rates.csv` carries the same. No claim in this repository depends on a secondary source where a primary source exists.

Key primary sources:

- DOJ OIG Report 23-085 (Investigation of the Death of Jeffrey Epstein): https://oig.justice.gov/sites/default/files/reports/23-085.pdf
- DOJ OIG Report 23-053 (BOP Inmate Suicide Prevention): https://oig.justice.gov/reports/review-federal-bureau-prisons-management-inmate-suicide-prevention-program
- BJS Mortality in State and Federal Prisons 2001-2019: https://bjs.ojp.gov/library/publications/mortality-state-and-federal-prisons-2001-2019-statistical-tables
- DOJ Indictment of MCC Guards Noel and Thomas: https://www.justice.gov/usao-sdny/press-release/file/1218466/dl?inline=
- Kass, R. E., and A. E. Raftery (1995). "Bayes Factors." Journal of the American Statistical Association 90 (430): 773-795. https://www.stat.cmu.edu/~kass/papers/bayesfactors.pdf

## Limitations

The model has known limitations, documented in full in Section 11 of `docs/methodology.md`. The most material:

1. Likelihood ratios are subjective expert judgments on an ordinal scale, not measurements. The model survives extreme sensitivity stress (orders-of-magnitude variation) but is not immune to systematic mis-scoring.
2. Four of the fourteen anomaly base rates lack published federal-population denominators and are reasoned upper bounds. These are flagged in `data/anomaly_base_rates.csv`.
3. The model evaluates conditional probability of the documentary record; it does not identify a perpetrator, motive, or mechanism.

## Reproducing the headline number

```
$ python3 src/main.py
Headline (neutral prior, strict regime, Tier 1):
  Cumulative LR:        8.1000e+05
  P(H1 suicide | E):    1.2346e-06
  1 in N:               810000
```

Any modification to `src/evidence.py`, `src/priors.py`, or the LR-scoring rules will produce a different headline. The numbers above correspond to the configuration committed in this repository as of the current revision.

## How to extend or attack this model

The model is designed to be falsifiable. To challenge the headline:

1. **Re-score a card.** Edit `src/evidence.py`, change a `bf_category_strict` or `bf_category_permissive` value, and rerun. The diff in posterior is immediate.
2. **Remove a card.** Drop a card from the Tier-1 set in `src/evidence.py` and rerun. `data/leave_one_out.csv` shows what removing each single Tier-1 card does.
3. **Tighten a base rate.** Edit `src/independence_model.py` and raise an anomaly's base rate. The joint moves accordingly.
4. **Stress the prior.** Edit `src/priors.py` or pass a different prior set. The model accepts any P(H1) ∈ (0, 1).
5. **Add a card.** Append a new evidence card to `src/evidence.py` with citation and LR. The framework is agnostic to count.

Section 9 of `docs/methodology.md` enumerates the eight strongest attacks on the methodology and the model's defense against each.

## License and authorship

This work is released into the public domain. No attribution required. Reuse, fork, modify, and redistribute without restriction.

The model is authored anonymously. Correspondence should be directed through the publication venue.
