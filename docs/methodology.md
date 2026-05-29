# A Forensic-Bayesian Probability Model for the August 10, 2019 Death of Jeffrey E. Epstein

## Abstract

We construct a transparent, reproducible probability model for the binary hypothesis pair concerning the manner of death of Jeffrey E. Epstein at the Metropolitan Correctional Center, New York (MCC-NY) on or about August 10, 2019:

- **H1**: The manner of death was suicide.
- **H2**: The manner of death was not suicide (composite hypothesis covering homicide, staged death, and any other non-self-inflicted cause).

Using documentary evidence catalogued in the May 2026 Closed Horizon report (epsteinisntdead.com), the model combines:

1. Conditional base-rate priors anchored in published federal corrections statistics;
2. Per-card likelihood ratios assigned on the Kass-Raftery (1995) ordinal Bayes-factor scale;
3. A cluster-deduplication rule that prevents double-counting causally linked evidence;
4. A reductio ad absurdum independence calculation;
5. A clustered-common-cause mixture model that quantifies the implausibility of the independence hypothesis.

Under the principle-of-indifference prior (P(H1) = 0.50) and the conservative cluster-deduplicated scoring regime, restricted to Tier-1 documentary evidence, the posterior probability that the manner of death was suicide is approximately **1 in 810,000**. The qualitative finding, that P(H1 \| E) is many orders of magnitude below 0.5, is invariant to the choice of prior across the defensible range and to the inclusion or exclusion of any single evidence card.

The model and all generated data tables are released as a public software repository for independent verification.

---

## 1. Scope and design goals

This work is a forensic-Bayesian analysis of one narrow factual question: was the manner of Mr. Epstein's death on or about August 10, 2019, suicide or not?

The model is **not** a criminal investigation. It does not attempt to identify perpetrators, motives, or any specific alternative manner of death. The composite hypothesis H2 deliberately bundles homicide, staged death, and any other non-self-inflicted manner because the documented evidence does not, on its own, discriminate between those sub-cases.

The model is designed to satisfy three constraints:

- **Reproducibility**. Every numeric input, every formula, and every source is recorded in machine-readable form. A reviewer can clone the repository and rerun every reported number with one command.
- **Auditability**. Every likelihood ratio is justified in prose alongside the source documents on which it is based. Every conservative choice is flagged.
- **Defensibility**. Per-card likelihood ratios are conservative; the most aggressive single-card LR used in the headline calculation is 30, which sits in the "strong" category of the Kass-Raftery scale, two ordinal categories below the "decisive" threshold (categories LR=100 and LR=300 separate "strong" from "decisive"). The cumulative shift in the posterior emerges from the joint weight of many independent or near-independent moderate-LR cards, not from any single inflated assignment.

---

## 2. Hypothesis structure and conditional framing

The hypothesis space is binary and exhaustive: H1 (suicide) and H2 (not suicide). The model does not attempt to estimate P(Epstein alive in 2026) as a separable quantity; under H2, the question of whether the subject is currently alive becomes a downstream inference that is not addressable from the death-event evidence alone.

The priors are stated **conditional on the documented fact that a death event was reported on August 10, 2019** (body removed, autopsy performed, death certificate issued). The conditional framing avoids the degenerate per-individual-per-day base rate that would otherwise dominate the posterior and leave the evidence with nothing to do. It is the standard forensic-Bayesian convention.

The prior therefore answers: "Given that a death event was reported on this date, what is the prior probability that the manner was suicide vs. not?"

---

## 3. Priors

Three prior sets bracket the defensible starting positions an analyst could hold before examining case-specific evidence.

### 3.1 Official-friendly prior: P(H1) = 0.85

Anchored to the Department of Justice Office of the Inspector General's June 2023 finding that the manner of death was suicide ([DOJ OIG Report 23-085](https://oig.justice.gov/sites/default/files/reports/23-085.pdf)). Represents an analyst who places heavy weight on the official conclusion before examining case-specific evidence.

### 3.2 Neutral prior: P(H1) = 0.50

Principle of indifference. Equal prior mass on each hypothesis. Represents an analyst with no opinion on the merits of the official finding before examining case-specific evidence.

### 3.3 Skeptic prior: P(H1) = 0.15

Anchored to two empirical observations:

- MCC-NY's documented institutional history: one suicide across the 21 years preceding August 2019, against approximately 14,700 inmate-years that included many other elevated-risk detainees ([NY Post coverage of the 21-year MCC record](https://nypost.com/2019/08/10/suicide-supposedly-nearly-impossible-at-ulta-secure-jeffrey-epstein-lockup/); [DOJ OIG Report 23-085](https://oig.justice.gov/sites/default/files/reports/23-085.pdf)).
- The Bureau of Justice Statistics share-of-deaths-by-suicide figure for federal prisoners, approximately 7 percent of all federal-prison deaths ([BJS, Mortality in State and Federal Prisons, 2001-2019](https://bjs.ojp.gov/library/publications/mortality-state-and-federal-prisons-2001-2019-statistical-tables); [BJS, 2001-2018 statistical tables](https://bjs.ojp.gov/content/pub/pdf/msfp0118st.pdf)).

The skeptic prior of 0.15 sits at the upper edge of what those anchors support.

### 3.4 What the priors do not encode

The case-specific evidence cards described in Section 4 are *not* incorporated into the prior. The priors reflect only general institutional and statistical anchors; the case-specific anomalies enter the model through the likelihood-ratio update in Section 5. This separation is essential to avoid double-counting Mr. Epstein's particular case against itself.

---

## 4. Evidence cards

The Closed Horizon report ([epsteinisntdead.com](https://epsteinisntdead.com)) catalogues 22 evidence items spanning pre-event background, contemporaneous procedural anomalies, post-mortem forensic disputes, and post-2019 digital artifacts. Each card is reproduced in the source repository (`src/evidence.py`) with its full title, category, source citations, and prose justification.

### 4.1 Tier classification

To insulate the headline calculation from weak or single-source evidence, each card is assigned a credibility tier:

- **Tier 1**: hard documentary evidence from federal sources, court filings, indicted-and-admitted misconduct, on-the-record statements by named officials, or credentialed expert testimony. Used in the headline calculation.
- **Tier 2**: credible but partially verified or single-source-mediated. Used in sensitivity analysis only.
- **Tier 3**: observational, lay-witness, or absence-of-evidence claims. Used in sensitivity analysis only.
- **Tier 4**: weak, speculative, anonymous-attribution, or tabloid-sourced. Excluded from all probability calculations; recorded for documentation only.

Of the 22 cards: 15 are Tier 1, 2 are Tier 2, 2 are Tier 3, 3 are Tier 4.

### 4.2 Causal clusters

The 22 cards are organized into seven causally distinct clusters. Within a cluster, the constituent cards share a common underlying causal driver (e.g., the same personnel, the same surveillance subsystem, the same forensic dispute). Treating cards in the same cluster as conditionally independent would constitute double-counting. The clusters are:

- **A. Custody / supervision** (cards 03, 05, 07)
- **B. Physical surveillance integrity** (cards 17, 18, 19)
- **C. Financial / pre-event planning** (cards 01, 02, 04)
- **D. Pre-knowledge / insider artifacts** (cards 06, 08, 10, 15)
- **E. Post-mortem / forensic** (cards 09, 11, 13, 14, 16)
- **F. Statistical baseline** (card 12)
- **G. Post-2019 digital artifacts** (cards 20, 21, 22)

### 4.3 Likelihood ratio scale

Each card's contribution to the posterior is encoded as a likelihood ratio:

\[
LR_i = \frac{P(E_i \mid H2)}{P(E_i \mid H1)}
\]

We assign LR values on the Kass-Raftery (1995) ordinal Bayes-factor scale:

| Category | LR  | Interpretation |
| -------- | --- | -------------- |
| 1        | 1   | not worth more than a bare mention |
| 2        | 3   | positive (substantive but not strong) |
| 3        | 10  | substantial |
| 4        | 30  | strong |
| 5        | 100 | very strong |
| 6        | 300 | decisive |

Reference: Kass, R. E., and A. E. Raftery (1995). "Bayes Factors." *Journal of the American Statistical Association* 90 (430): 773-795. [PDF](https://www.stat.cmu.edu/~kass/papers/bayesfactors.pdf).

The categories were chosen conservatively. The most aggressive Tier-1 category in the headline calculation is 4 (LR = 30). No card is rated at category 5 or 6. This ensures the headline result cannot be attacked on the basis of any single inflated LR.

### 4.4 Two scoring regimes

Each card carries **two** LR assignments:

- **Strict** (`bf_category_strict`): the LR used when each causal cluster is collapsed to a single piece of evidence. Within a cluster, the card with the highest standalone LR keeps its category; every other card in the same cluster is set to category 1 (LR = 1). This is the headline calculation. It does not assume conditional independence of cards within a cluster.
- **Permissive** (`bf_category_permissive`): the LR each card would receive if scored on its own merits, in isolation from every other card. The permissive calculation assumes conditional independence of all cards given the hypothesis. It is reported as an upper-bound sensitivity calculation only.

Card 12 (MCC-NY 21-year baseline) is held at LR = 1 in both regimes because its statistical content is already encoded in the skeptic prior; reactivating it as a separate LR would double-count against the prior rather than against another card.

### 4.5 Cluster representatives (strict regime)

Applying the max-LR rule:

| Cluster | Representative | LR_strict |
| ------- | -------------- | --------- |
| A. Custody | Card 07 (guards falsified federal logs) | 10 |
| B. Surveillance | Card 17 (FBI hard-drive removal) | 30 |
| C. Financial | Card 04 ($577M trust restructuring 48h before death) | 3 |
| D. Pre-knowledge | Card 10 (escape-planning cell notes) | 30 |
| E. Post-mortem | Card 14 (autopsy / LabCorp prostate contradiction) | 30 |
| F. Baseline | Card 12 | 1 (in prior) |
| G. Post-2019 | (no Tier 1 cards) | 1 |

Strict cumulative LR over Tier-1 cards: \(3 \times 10 \times 30 \times 30 \times 30 = 8.1 \times 10^5\).

Permissive cumulative LR over Tier-1 cards: \(5.9 \times 10^{14}\).

---

## 5. Bayesian update

The posterior probability of H1 given the evidence is computed via the standard odds-form Bayes update:

\[
\text{posterior odds}(H_2 / H_1) = \text{prior odds}(H_2 / H_1) \times \prod_i LR_i
\]

\[
P(H_1 \mid E) = \frac{1}{1 + \text{posterior odds}}
\]

The direct odds formulation is used in code (`src/bayesian_model.py`) to avoid floating-point underflow when P(H2|E) approaches 1.

### 5.1 Headline result

| Quantity | Value |
| -------- | ----- |
| Prior P(H1 suicide) | 0.5000 (neutral) |
| Prior P(H2 not suicide) | 0.5000 |
| Cumulative LR (strict, Tier 1) | \(8.1 \times 10^5\) |
| Posterior P(H1 suicide \| E) | \(1.23 \times 10^{-6}\) (1 in 810,000) |
| Posterior P(H2 not suicide \| E) | 0.999999 |

### 5.2 Full grid

| Prior | Regime | Tier set | Cards | Cumulative LR | P(H1 \| E) | 1 in N |
| ----- | ------ | -------- | ----- | ------------- | ---------- | ------ |
| official_friendly | strict | tier1 | 15 | 8.10e+05 | 7.00e-06 | 1.43e+05 |
| official_friendly | permissive | tier1 | 15 | 5.90e+14 | 9.60e-15 | 1.04e+14 |
| official_friendly | strict | tier1-3 | 19 | 8.10e+05 | 7.00e-06 | 1.43e+05 |
| official_friendly | permissive | tier1-3 | 19 | 1.77e+16 | 3.20e-16 | 3.13e+15 |
| neutral | strict | tier1 | 15 | 8.10e+05 | 1.23e-06 | 8.10e+05 |
| neutral | permissive | tier1 | 15 | 5.90e+14 | 1.69e-15 | 5.90e+14 |
| neutral | strict | tier1-3 | 19 | 8.10e+05 | 1.23e-06 | 8.10e+05 |
| neutral | permissive | tier1-3 | 19 | 1.77e+16 | 5.65e-17 | 1.77e+16 |
| skeptic | strict | tier1 | 15 | 8.10e+05 | 2.18e-07 | 4.59e+06 |
| skeptic | permissive | tier1 | 15 | 5.90e+14 | 2.99e-16 | 3.35e+15 |
| skeptic | strict | tier1-3 | 19 | 8.10e+05 | 2.18e-07 | 4.59e+06 |
| skeptic | permissive | tier1-3 | 19 | 1.77e+16 | 9.96e-18 | 1.00e+17 |

The qualitative finding, that P(H1 \| E) is many orders of magnitude below 0.5, is invariant to all twelve configurations. The most pro-official configuration (official_friendly + strict + Tier 1) yields a posterior of approximately 1 in 143,000 against suicide; the most anti-official configuration (skeptic + permissive + tiers 1-3) yields approximately 1 in 10^17 against suicide.

---

## 6. Independence reductio

The simultaneous-failures question, "what is the probability that all the documented procedural and physical anomalies happened by independent chance?", is answered by an independence calculation provided as a reductio ad absurdum.

For each of 14 documented anomalies, we assign a base rate \(p_i\) representing the probability the anomaly would occur in isolation on a randomly selected high-profile federal pretrial detainee on a random day at MCC-NY, under standard BOP conditions and absent coordination. The reference class "high-profile federal pretrial detainee at MCC-NY" is narrower than the general MCC-NY inmate population used to anchor the skeptic prior in Section 3.3. This narrowing is deliberate: the anomalies in this section concern personnel decisions and institutional behaviors that are specific to the handling of a detainee under heightened scrutiny, and using the broader inmate-population rate would understate the rarity of the anomalies. The trade-off is acknowledged: the joint probability computed here is not directly derived from the same denominator as any published federal statistic, and the comparison to a prior on a single coordinated event is qualitative rather than exact. All base rates are conservative upper bounds: where the DOJ Office of the Inspector General documents a rate, we use that rate; where no federal base rate exists, we use a reasoned upper-bound estimate with explicit justification. Where uncertainty exists, the *higher* probability is chosen, which weakens (not strengthens) the reductio.

The joint probability under independence is:

\[
P(\text{all anomalies} \mid \text{independence}) = \prod_i p_i = 2.0 \times 10^{-31} \approx 1 \text{ in } 5 \times 10^{30}
\]

This figure is many orders of magnitude smaller than any reasonable prior on a single coordinated event. The independence hypothesis is therefore rejected as a statistical matter: the observed combination of anomalies is too improbable to be explained by mutually independent random failures. This rejection establishes that the anomalies are correlated; Section 7 then models the specific structure of that dependence and quantifies the posterior probability of a cluster-level common cause under conservative assumptions.

Sources for the base-rate assignments are documented per-anomaly in `src/independence_model.py`. Key references include [DOJ OIG Report 23-085](https://oig.justice.gov/sites/default/files/reports/23-085.pdf); [DOJ OIG Report 23-053 on BOP suicide-prevention practices](https://oig.justice.gov/reports/review-federal-bureau-prisons-management-inmate-suicide-prevention-program); the [DOJ indictment of MCC guards Tova Noel and Michael Thomas](https://www.justice.gov/usao-sdny/press-release/file/1218466/dl?inline=); the [WIRED 2025 forensic analysis of the DOJ "raw" prison video](https://www.wired.com/story/metadata-shows-the-dojs-raw-jeffrey-epstein-prison-video-was-likely-modified); and the DOJ-released documents EFTA00064309 (hard-drive removal), EFTA00013180 (pre-dated death announcement), EFTA00141120 (FBI FD-302 decoy-body memo), EFTA00134596-7 (cell notes), and EFTA00048963 / EFTA00432804 / EFTA00727561 (autopsy / interview / LabCorp triangulation).

---

## 7. Clustered common-cause model

The reductio in Section 6 rejects independence but does not, by itself, give a defensible joint probability. To produce that defensible number, we use a two-level mixture model.

For each cluster \(k\), let \(C_k \in \{0, 1\}\) be a latent binary variable: \(C_k = 1\) means the cluster's common cause is active (e.g., for the surveillance cluster, "surveillance integrity was deliberately compromised"), and \(C_k = 0\) means it is not.

For each anomaly \(i\) in cluster \(k\):

\[
P(\text{observe } i \mid C_k = 1) = q_i, \qquad P(\text{observe } i \mid C_k = 0) = p_i
\]

where \(p_i\) is the independence base rate from Section 6 and \(q_i\) is the conditional probability that the anomaly manifests when the common cause is active. We set \(q_i = 0.5\) for all anomalies by default, a deliberately conservative choice that states the anomaly manifests with no better than even odds even when the cause is active.

The marginal probability of all anomalies in cluster \(k\) is then:

\[
P(\text{cluster } k \text{ obs} \mid \pi_k) = \pi_k \prod_i q_i + (1 - \pi_k) \prod_i p_i
\]

where \(\pi_k = P(C_k = 1)\) is the prior on the cause being active.

### 7.1 Per-cluster posteriors

Applying Bayes' rule to obtain the posterior \(P(C_k = 1 \mid \text{cluster } k \text{ obs})\), under three priors on the cause and the conservative \(q = 0.5\). In the table below, \(n\) is the number of anomalies from the independence model (Section 6) assigned to each cluster. This count differs from the number of evidence cards per cluster in Section 4.2 because not all evidence cards have a corresponding independence-model anomaly entry.

| Cluster | n | π=0.01 | π=0.10 | π=0.50 |
| ------- | - | ------ | ------ | ------ |
| A. Custody / supervision | 3 | 0.9921 | 0.9993 | 0.9999 |
| B. Physical surveillance integrity | 2 | 0.9806 | 0.9982 | 0.9998 |
| C. Financial / pre-event planning | 3 | 0.9992 | 0.9999 | >0.9999 |
| D. Pre-knowledge / insider artifacts | 3 | >0.9999 | >0.9999 | >0.9999 |
| E. Post-mortem / forensic | 3 | >0.9999 | >0.9999 | >0.9999 |

Every cluster's common cause is at least 98 percent probable under the most skeptical prior considered.

### 7.2 Full clustered joint

Assuming inter-cluster independence (a much weaker and more defensible assumption than per-anomaly independence), the full joint:

| π (per cluster) | Joint P(observations) | Ratio over independence |
| --------------- | --------------------- | ----------------------- |
| 0.01 | 6.3e-15 | 3.1e+16 × more plausible |
| 0.10 | 6.1e-10 | 3.1e+21 × more plausible |
| 0.50 | 1.9e-06 | 9.5e+24 × more plausible |

The clustered model makes the observed pattern 16 to 24 orders of magnitude more plausible than per-anomaly independence, depending on the prior. That ratio is the formal reductio.

If the clusters themselves share a higher-order common cause (e.g., a single coordinated operation), the joint under independence is even less plausible. The cluster-level independence assumption is therefore conservative in the direction of weakening the model's own conclusion.

---

## 8. Sensitivity analysis

Three additional robustness checks were performed.

### 8.1 Leave-one-out

The headline calculation (neutral prior, strict regime, Tier 1) was rerun with each of the five contributing cards removed in turn:

| Removed card | LR removed | Remaining cumulative LR | P(H1 \| E) | 1 in N |
| ------------ | ---------- | ----------------------- | ---------- | ------ |
| (none, baseline) | 1.0 | 8.1e+05 | 1.23e-06 | 8.10e+05 |
| 04: Trust restructuring 48h before death | 3.0 | 2.7e+05 | 3.70e-06 | 2.70e+05 |
| 07: Guards falsified federal check-in logs | 10.0 | 8.1e+04 | 1.23e-05 | 8.10e+04 |
| 10: Cell notes indicate escape plan | 30.0 | 2.7e+04 | 3.70e-05 | 2.70e+04 |
| 14: Autopsy / LabCorp prostate contradiction | 30.0 | 2.7e+04 | 3.70e-05 | 2.70e+04 |
| 17: FBI hard-drive removal from MCC video system | 30.0 | 2.7e+04 | 3.70e-05 | 2.70e+04 |

No single card's removal qualitatively alters the conclusion. The worst-case posterior, after removing the most impactful card, remains approximately 1 in 27,000 against suicide.

### 8.2 Conditional probability sweep (correlation model)

The clustered model's conditional \(q\) was swept across {0.3, 0.5, 0.7, 0.9}. Per-cluster posteriors remain above 0.95 under the skeptic prior \(\pi = 0.01\) and \(q \geq 0.3\). Full grid: `data/correlation_grid.csv`.

### 8.3 Tier expansion

Adding Tier-2 and Tier-3 cards (sensitivity regime) does not change the strict cumulative LR (because the additional cards in the strict regime are already in clusters dominated by Tier-1 representatives), and increases the permissive cumulative LR by a factor of approximately 30. In neither direction does the addition or removal of Tier-2/3 evidence weaken the headline result.

---

## 9. Threat model

This section enumerates the attacks a hostile reviewer could mount against the model and explains how each is defended.

### 9.1 "Your priors are subjective"

**Attack**: the prior P(H1) is a judgment call.

**Defense**: three priors are reported, covering the defensible range from heavily pro-official (0.85) to MCC-history-anchored skeptic (0.15). The posterior direction is qualitatively invariant across all three. More generally, under the strict-regime cumulative LR of \(8.1 \times 10^5\), the posterior P(H1 \| E) crosses 0.5 only when the prior P(H1) exceeds approximately 0.999999 (which corresponds to prior odds of 810,000:1 in favor of the null; the exact threshold is 810,000/810,001 = 0.99999877), and the posterior remains below 0.01 for any prior P(H1) below approximately 0.999878 (equivalently, prior odds of at least about 8,182:1 in favor of the null). No defensible analyst position in the published literature places the prior in that extreme upper region. The prior-odds threshold calculation above constitutes the model's formal defense: a reviewer who holds P(H1) > 0.999878 before examining any case-specific evidence is not reachable by this model, and should state that prior explicitly and defend it against the published BJS and DOJ base rates cited in Section 3.

### 9.2 "Your individual LRs are inflated"

**Attack**: the LR=30 assignments on cards 10, 14, 16, and 17 are too high.

**Defense**: the strict regime uses only three cards at LR=30: cards 10, 14, and 17 (card 16 is set to LR=1 in the strict regime, as a within-cluster sibling of card 14). The Kass-Raftery scale places LR=30 in the "strong" category (categories 1-6: 1, 3, 10, 30, 100, 300). No card is rated "very strong" (100) or "decisive" (300). Each LR=30 assignment is justified against a specific DOJ-released document where the H1 explanation carries a substantially heavier explanatory burden than H2. For example, cell notes containing detailed escape-route planning, airport sketches, and a prison-exit date matching the death date require a substantially more complex explanation under H1 (whether by negligence, coincidence, or deliberate misdirection) than under H2. The leave-one-out analysis (Section 8.1) demonstrates that the qualitative finding survives the removal of any single card.

### 9.3 "Your cards are not conditionally independent"

**Attack**: the cards within the same cluster reflect the same underlying event and should not be multiplied as if independent.

**Defense**: this is the central methodological concern, and the strict regime exists to address it. Within each cluster, only the highest-LR card contributes its full LR; every other card in the cluster is set to LR=1. The permissive regime (which does assume conditional independence) is reported separately as an upper-bound sensitivity, not as the headline. The strict regime explicitly does *not* assume within-cluster independence.

### 9.4 "Your clusters themselves are not independent"

**Attack**: the clusters might share a higher-order common cause.

**Defense**: this attack has different force depending on which calculation is being challenged. For the independence reductio (Section 6), cross-cluster dependence strengthens rather than weakens the argument: if the clusters share a higher-order common cause, the per-anomaly independence assumption is even more conservative, making the independence hypothesis look even less plausible. For the Bayesian update (Section 5), cross-cluster dependence would reduce the headline cumulative LR below 8.1e5 if the cluster-representative cards are themselves conditionally dependent given the hypothesis. The model cannot rule out cross-cluster dependence for the Bayesian calculation; no within-cluster deduplication rule eliminates it. The correct characterization is that the strict regime eliminates within-cluster dependence, but cross-cluster dependence remains an unaddressed limitation of the Bayesian headline. Section 11 acknowledges LR assignments as subjective expert judgments; the same limitation applies to the implicit cross-cluster independence assumption. The headline result should be read as an upper bound on the cumulative LR in this specific sense.

### 9.5 "Your independence reductio uses guessed base rates"

**Attack**: the base rates in Section 6 are not federally measured for every anomaly.

**Defense**: where federal rates are documented (cards 03, 05, 02, 18 partial), they are used directly. Where no documented rate exists, we apply conservative upper bounds with explicit justification, and the joint probability of \(2 \times 10^{-31}\) is so far below any defensible coordinated-event prior that the reductio's conclusion is insensitive to plausible variation in any single base rate. The single most attackable assignment (card 08, the 4chan post, at \(p = 10^{-4}\)) could be raised to \(p = 1\) and the reductio's joint would still be approximately \(2 \times 10^{-27}\): still absurd. The reductio is structurally robust.

### 9.6 "Tier 2 and Tier 3 evidence should not be allowed in at all"

**Attack**: cards 08, 09, 11, 12 should be excluded from probability calculations entirely.

**Defense**: the headline calculation already restricts to Tier 1. Tier 2 and Tier 3 cards appear only in the sensitivity grid, never in the headline. A reviewer who rejects Tiers 2-3 entirely reads only the Tier-1 rows of the grid table in Section 5.2; the qualitative finding is the same.

### 9.7 "The Kass-Raftery scale is not the right scale"

**Attack**: another LR scale (e.g., Jeffreys 1961, or a continuous likelihood from a generative model) would give different results.

**Defense**: the Kass-Raftery scale is the most widely cited ordinal scale in published Bayesian methodology and is no more aggressive than Jeffreys (1961) at the upper end (Jeffreys' "decisive" begins at BF approximately 100, corresponding to 2 ln(BF) approximately 9.2; Kass-Raftery's "decisive" threshold is 2 ln(BF) > 10, approximately BF > 150). The strict regime uses only categories 1-4 in the headline; any of these would be rounded up under Jeffreys' scale. A continuous-likelihood generative model would require specifying a parametric process for each card, which would introduce more, not fewer, free parameters and reduce auditability. The ordinal scale is the appropriate choice for forensic evidence where exact data-generating processes are unknown.

### 9.8 "The Closed Horizon report is not a primary source"

**Attack**: the model relies on the Horizon report's enumeration of evidence.

**Defense**: the Horizon report is a documentation vehicle. Every Tier-1 card in this model cites primary sources directly: DOJ-released documents from `justice.gov/epstein/files`, court filings on CourtListener and DocumentCloud, the DOJ Office of the Inspector General's June 2023 report, named-official statements in major news outlets, and federal indictments. The model does not depend on the Horizon report's framing; it depends only on the primary documents that the Horizon report assembles.

---

## 10. Reproducibility

The complete source code, including every base rate, every likelihood ratio, every justification, and every source citation, is provided as a Python package. The repository structure:

```
horizon_probability_model/
├── src/
│   ├── priors.py              # prior sets and base-rate references
│   ├── evidence.py            # 22 cards, dual LR scoring, clusters
│   ├── independence_model.py  # reductio ad absurdum
│   ├── correlation_model.py   # clustered common-cause mixture
│   ├── bayesian_model.py      # posterior calculation
│   ├── sensitivity.py         # all sensitivity tables
│   └── main.py                # single entry point
├── data/                      # generated CSV/MD outputs
└── docs/
    └── methodology.md         # this document
```

To reproduce all reported numbers:

```bash
cd horizon_probability_model
python3 src/main.py
```

All eight output files in `data/` will be regenerated. No dependencies beyond the Python standard library are required.

---

## 11. Limitations and what this model does not claim

- The model does not identify perpetrators, motives, or any specific alternative manner of death.
- The model does not estimate the probability that Mr. Epstein is currently alive. That question is a downstream inference from H2 that requires additional, post-2019 evidence not formally incorporated here.
- The base rates in the independence reductio (Section 6) are conservative upper bounds, not measured federal statistics in every case. Where federal measurements exist, they were used; where they did not, reasoned upper bounds were used and documented in the source code (`src/independence_model.py`) with per-anomaly rationale strings. A reader of this methodology paper alone cannot distinguish which base rates are federally measured and which are reasoned upper bounds; this distinction is noted here for transparency.
- Cross-cluster independence is assumed implicitly when the per-cluster representative likelihood ratios are multiplied to form the headline cumulative LR. The strict regime removes within-cluster dependence by retaining one representative per cluster, but it does not remove dependence between cluster representatives. If such dependence exists, the headline cumulative LR is an upper bound on the true value. The independence reductio (Section 6) is not affected by this limitation in the same direction: cross-cluster dependence makes the per-anomaly independence assumption used in the reductio even more conservative, strengthening rather than weakening that argument.
- The model treats Tier-4 cards (drone footage from Little St. James, the "littlestjeff1" War Thunder registration, the Fortnite gameplay activity) as documentation-only and assigns them LR = 1 in all calculations. Should any Tier-4 card be subsequently corroborated to Tier 1 or Tier 2 standard, the model can be rerun with that card promoted; the strict-regime headline would only strengthen.

---

## 12. Conclusion

The documented record surrounding the August 10, 2019 death of Jeffrey E. Epstein is, under a conservative forensic-Bayesian model that explicitly accounts for the non-independence of within-cluster evidence, sufficient to update the posterior against the official suicide hypothesis by a factor of approximately 800,000 to 1 from a neutral starting prior, and by a factor of at least 140,000 to 1 from a prior that begins by heavily weighting the official finding. The qualitative direction of the posterior update is invariant to prior choice across the defensible range and to the removal of any single piece of evidence.

The assumption that the documented anomalies occurred by independent chance is rejected by reductio. Under the clustered common-cause model, every cluster of evidence yields a posterior probability above 0.98 that its cluster-specific common cause was active, even under priors that strongly favor independence at the outset.

This finding is a Bayesian posterior conditional on the documented record, the priors stated in Section 3, and the likelihood-ratio assignments justified in Section 4. It is not a verdict, a criminal-investigative conclusion, an identification of perpetrators, or a claim about the mechanism of death. It is a quantitative statement about the rational degree of belief that a suitably informed observer should hold in H1 given the evidence assembled here.

---

## Source repository

The full source repository, including all data files and this document, is available for independent review and reproduction.

---

## Primary source citations

The references below are the primary sources on which the model's likelihood-ratio assignments and base-rate estimates depend.

### Federal investigative and statistical sources

- [DOJ Office of the Inspector General, Investigation and Review of the Federal Bureau of Prisons' Custody of Inmate Jeffrey Epstein at the Metropolitan Correctional Center New York, Report 23-085 (June 2023)](https://oig.justice.gov/sites/default/files/reports/23-085.pdf)
- [DOJ Office of the Inspector General, Review of the Federal Bureau of Prisons' Management of Inmate Suicide Prevention, Report 23-053](https://oig.justice.gov/reports/review-federal-bureau-prisons-management-inmate-suicide-prevention-program)
- [U.S. Department of Justice, Report on Actions to Reduce the Risk of Suicide by Adults in Federal Custody, December 2024](https://www.justice.gov/archives/media/1378906/dl)
- [Bureau of Justice Statistics, Mortality in State and Federal Prisons, 2001-2019: Statistical Tables](https://bjs.ojp.gov/library/publications/mortality-state-and-federal-prisons-2001-2019-statistical-tables)
- [Bureau of Justice Statistics, Mortality in State and Federal Prisons, 2001-2018: Statistical Tables](https://bjs.ojp.gov/content/pub/pdf/msfp0118st.pdf)
- [DOJ Statement of Attorney General William P. Barr on the Death of Jeffrey Epstein](https://www.justice.gov/archives/opa/pr/statement-attorney-general-william-p-barr-death-jeffrey-epstein)
- [DOJ U.S. Attorney's Office, SDNY, Indictment of Tova Noel and Michael Thomas](https://www.justice.gov/usao-sdny/press-release/file/1218466/dl?inline=)

### DOJ-released primary documents (justice.gov/epstein)

- [EFTA00013180 (pre-dated SDNY death announcement)](https://www.justice.gov/epstein/files/DataSet%208/EFTA00013180.pdf)
- [EFTA00014572 (passport material)](https://www.justice.gov/epstein/files/DataSet%208/EFTA00014572.pdf)
- [EFTA00048963 (autopsy)](https://www.justice.gov/epstein/files/DataSet%209/EFTA00048963.pdf)
- [EFTA00064309 (FBI hard-drive removal)](https://www.justice.gov/epstein/files/DataSet%209/EFTA00064309.pdf)
- [EFTA00133623 (4chan-related grand jury material)](https://www.justice.gov/epstein/files/DataSet%209/EFTA00133623.pdf)
- [EFTA00134596 (cell notes, Cyprus / Interpol)](https://www.justice.gov/epstein/files/DataSet%209/EFTA00134596.pdf)
- [EFTA00134597 (cell notes, airport sketch, "JAIL OUT = 10")](https://www.justice.gov/epstein/files/DataSet%209/EFTA00134597.pdf)
- [EFTA00141120 (FBI FD-302 decoy-body memo)](https://www.justice.gov/epstein/files/DataSet%209/EFTA00141120.pdf)
- [EFTA00432804 (recorded interview, prostate statement)](https://www.justice.gov/epstein/files/DataSet%209/EFTA00432804.pdf)
- [EFTA00629064 ("littlestjeff1" username documentation)](https://www.justice.gov/epstein/files/DataSet%209/EFTA00629064.pdf)
- [EFTA00727561 (LabCorp prostatectomy records)](https://www.justice.gov/epstein/files/DataSet%209/EFTA00727561.pdf)
- [EFTA01687705 (additional 4chan / subpoena material)](https://www.justice.gov/epstein/files/DataSet%2010/EFTA01687705.pdf)

### Court filings

- [SDNY Docket #30, United States v. Epstein (CourtListener)](https://www.courtlistener.com/docket/15887848/30/united-states-v-epstein/)
- [USVI v. Epstein Estate, Second Amended Complaint (DocumentCloud)](https://www.documentcloud.org/documents/20476797-second-amended-complaint-marked-up-redacted-virgin-islands-vs-epstein-estate/)

### Independent expert and forensic sources

- [WIRED: metadata analysis of DOJ "raw" Jeffrey Epstein prison video](https://www.wired.com/story/metadata-shows-the-dojs-raw-jeffrey-epstein-prison-video-was-likely-modified)
- [NPR coverage of Baden's autopsy dissent](https://www.npr.org/2019/10/30/774838950/jeffrey-epstein-case-expert-hired-by-his-family-suggests-doubt-on-suicide-findin)
- [Washington Post coverage of autopsy findings and broken neck bones](https://www.washingtonpost.com/politics/autopsy-finds-broken-bones-in-jeffrey-epsteins-neck-deepening-questions-around-his-death/2019/08/14/d09ac934-bdd9-11e9-b873-63ace636af08_story.html)
- [BBC Verify: post-mortem analysis](https://www.bbc.com/news/articles/cm2y33q8l1qo)

### Statistical and methodological references

- Kass, R. E., and A. E. Raftery (1995). "Bayes Factors." [Journal of the American Statistical Association 90 (430): 773-795](https://www.stat.cmu.edu/~kass/papers/bayesfactors.pdf).

### News-of-record contemporaneous sources

- [NY Post: MCC New York 21-year suicide record](https://nypost.com/2019/08/10/suicide-supposedly-nearly-impossible-at-ulta-secure-jeffrey-epstein-lockup/)
- [NY Post: gurney photographs](https://nypost.com/2019/08/10/photos-show-jeffrey-epstein-as-hes-wheeled-into-downtown-hospital/)
- [Reuters: suicide watch removal](https://www.reuters.com/article/us-people-jeffrey-epstein-suicide/psychologist-approved-jeffrey-epsteins-removal-from-suicide-watch-idUSKCN1VE00R/)
- [Business Insider: vending-machine attorney visits](https://www.businessinsider.com/epstein-spent-last-days-emptying-vending-machines-with-lawyers-2019-8)
- [The Guardian: trust fund signed before death](https://www.theguardian.com/us-news/2019/aug/22/jeffrey-epstein-trust-fund-will-damages)
- [The Daily Beast: prosecutors' pre-death announcement](https://www.thedailybeast.com/epstein-files-reveal-prosecutors-announcement-dated-before-his-death)
- [ABC7: cellmate threats allegation](https://abc7ny.com/post/epsteins-former-cellmate-alleges-threats-from-prison-guards/5481525/)
- [NBC News: Epstein and Saudi Arabia passport use](https://www.nbcnews.com/politics/justice-department/jeffrey-epstein-used-foreign-passport-fake-name-enter-saudi-arabia-n1031046)
- [NBC News: body claimed by family associate](https://www.nbcnews.com/news/crime-courts/jeffrey-epstein-s-body-claimed-unidentified-associate-n1042551)
- [AP: Barr camera statements (November 2019)](https://apnews.com/article/ap-top-news-politics-new-york-business-suicides-4ff27f28f32d446795b65ac7dd8cc4ac)
- [AP: guards' plea deal](https://apnews.com/article/business-government-and-politics-3a0b465c080e1b0a53ce15315179d542)
- [AP: MCC suicide history coverage](https://apnews.com/article/jeffrey-epstein-jail-suicide-prison-death-8d194a756f2b429067f009a0c70f96c0)
- [CBS News / 60 Minutes: cell-note coverage](https://www.cbsnews.com/news/the-handwritten-note-found-in-jeffrey-epstein-jail-cell-60-minutes-2020-01-05/)
- [Sunday Guardian: Roberto Grijalva (4chan attribution coverage)](https://sundayguardianlive.com/world/who-is-roberto-grijalva-what-the-new-epstein-files-reveal-about-the-prison-official-4chan-claims-168119/)
- [4chan archive thread 222518349](https://archive.4plebs.org/pol/thread/222518349/#222520442)
