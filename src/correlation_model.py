"""
correlation_model.py

CLUSTERED JOINT-FAILURE PROBABILITY (DEFENSIBLE COMPANION TO REDUCTIO)
======================================================================

Purpose
-------
The independence_model.py module computed the joint probability that
all documented anomalies occurred by independent chance, and found that
joint to be implausibly small (on the order of 1e-31). That result is a
reductio: it rejects independence and forces the conclusion that the
anomalies share one or more common causes. This module then asks the
defensible follow-up:

    "Given that the anomalies do share common causes, what is the joint
     probability of observing the documented pattern under a clustered-
     causes model, and what does that imply about the probability that
     each cluster's common cause was active?"

Model
-----
We use a two-level mixture model. For each causal cluster k:

    1. Define a binary latent variable C_k in {0, 1}, where:
           C_k = 1 means the cluster's common cause is ACTIVE
                  (e.g., for the surveillance cluster, "surveillance
                  integrity was deliberately compromised").
           C_k = 0 means the cluster's common cause is NOT active
                  (i.e., any anomalies are independent random failures).

    2. For each anomaly i in cluster k:
           P(observe anomaly i | C_k = 1) = q_i  (high: anomaly is expected
                                                  when the cause is active)
           P(observe anomaly i | C_k = 0) = p_i  (low base rate from
                                                  independence_model.py)

    3. The marginal probability of observing all anomalies in cluster k:
           P(cluster_k obs | pi_k) = pi_k * prod_i q_i
                                   + (1 - pi_k) * prod_i p_i
       where pi_k = P(C_k = 1) is the prior on the common cause being
       active.

    4. The full joint, assuming clusters are independent of each other
       (a much weaker and more defensible assumption than per-anomaly
       independence), is:
           P(all obs | {pi_k}) = prod_k P(cluster_k obs | pi_k)

Cross-cluster independence is itself an idealization. A still-stricter
model would couple the clusters via a global "coordination" latent
variable. We omit that here because it requires either an arbitrary
prior on coordination or an explicit graph of which clusters are
plausibly co-driven. The cluster-level decomposition is the level at
which the Horizon Report's evidence is naturally organized, and it is
what a hostile reviewer can audit directly.

Output
------
We compute the implied posterior P(C_k = 1 | cluster_k observations)
for each cluster using Bayes' rule:

    P(C_k = 1 | obs) =
        [ pi_k * prod_i q_i ] /
        [ pi_k * prod_i q_i + (1 - pi_k) * prod_i p_i ]

We report this posterior under three prior settings for pi_k:

    pi_k = 0.01   (prior strongly skeptical of coordinated cause)
    pi_k = 0.10   (prior moderately skeptical of coordinated cause)
    pi_k = 0.50   (principle-of-indifference prior on coordinated cause)

The result is the cluster-by-cluster posterior probability that the
common cause was active, given the documented observations. It is the
quantitative form of the reductio.

Parameter assignments
---------------------
Per-anomaly base rates p_i are imported directly from
independence_model.py (same values, no double-bookkeeping).

The conditional q_i = P(observe | C_k = 1) is set to 0.5 for each
anomaly. This is a deliberately conservative choice: it states that
even when a cluster's common cause is active, each specific anomaly
manifests with no better than even odds. A more aggressive analyst
might set q_i = 0.8 or higher; we use 0.5 to ensure the model is not
attackable on the basis of inflated conditional probabilities. Setting
q_i = 0.5 also gives the model a clean physical interpretation: "if
the cause is active, the observation is no more than a coin-flip."
The fact that the cumulative posterior on the cause being active is
still extremely high under this conservative setting strengthens the
defensibility of the conclusion.
"""

from dataclasses import dataclass
from typing import Dict, List

from evidence import CARDS, Cluster
from independence_model import ANOMALIES, AnomalyBaseRate


# ---------------------------------------------------------------------------
# Conditional probability q_i = P(observe anomaly | common cause active)
# ---------------------------------------------------------------------------

Q_OBS_GIVEN_CAUSE = 0.5  # conservative; see module docstring


# Priors to sweep across for the "common cause active" hypothesis.
PI_PRIORS = (0.01, 0.10, 0.50)


# ---------------------------------------------------------------------------
# Cluster organization
# ---------------------------------------------------------------------------

def anomalies_by_cluster() -> Dict[Cluster, List[AnomalyBaseRate]]:
    """Group the 14 anomalies into their 7 evidence clusters."""
    id_to_cluster = {c.card_id: c.cluster for c in CARDS}
    grouped: Dict[Cluster, List[AnomalyBaseRate]] = {}
    for a in ANOMALIES:
        cl = id_to_cluster.get(a.card_id)
        if cl is None:
            raise ValueError(
                f"Anomaly card_id {a.card_id!r} not found in CARDS."
            )
        grouped.setdefault(cl, []).append(a)
    return grouped


# ---------------------------------------------------------------------------
# Mixture-model probabilities
# ---------------------------------------------------------------------------

def _prod_p(cluster_anomalies: List[AnomalyBaseRate]) -> float:
    """prod_i p_i over a cluster's anomalies (independence case)."""
    p = 1.0
    for a in cluster_anomalies:
        p *= a.base_rate
    return p


def _prod_q(cluster_anomalies: List[AnomalyBaseRate], q: float) -> float:
    """prod_i q_i over a cluster's anomalies (common-cause-active case)."""
    return q ** len(cluster_anomalies)


def marginal_cluster_probability(
    cluster_anomalies: List[AnomalyBaseRate],
    pi: float,
    q: float = Q_OBS_GIVEN_CAUSE,
) -> float:
    """
    Marginal probability of observing all anomalies in the cluster:

        P(obs) = pi * prod q_i + (1 - pi) * prod p_i
    """
    return pi * _prod_q(cluster_anomalies, q) + (1.0 - pi) * _prod_p(cluster_anomalies)


def posterior_cause_active(
    cluster_anomalies: List[AnomalyBaseRate],
    pi: float,
    q: float = Q_OBS_GIVEN_CAUSE,
) -> float:
    """
    Posterior P(C_k = 1 | cluster_k observations) via Bayes rule:

        numerator   = pi * prod q_i
        denominator = pi * prod q_i + (1 - pi) * prod p_i
        posterior   = numerator / denominator
    """
    num = pi * _prod_q(cluster_anomalies, q)
    den = marginal_cluster_probability(cluster_anomalies, pi, q)
    return num / den


def joint_probability_clustered(pi: float, q: float = Q_OBS_GIVEN_CAUSE) -> float:
    """
    Joint probability of all anomalies under the clustered mixture model,
    assuming inter-cluster independence with a shared per-cluster prior pi.
    """
    joint = 1.0
    for _, anomalies in anomalies_by_cluster().items():
        joint *= marginal_cluster_probability(anomalies, pi, q)
    return joint


# ---------------------------------------------------------------------------
# Cluster-readable labels
# ---------------------------------------------------------------------------

CLUSTER_LABELS = {
    Cluster.CUSTODY:
        "A. Custody / supervision",
    Cluster.SURVEILLANCE:
        "B. Physical surveillance integrity",
    Cluster.FINANCIAL_PLANNING:
        "C. Financial / pre-event planning",
    Cluster.PRE_KNOWLEDGE:
        "D. Pre-knowledge / insider artifacts",
    Cluster.POSTMORTEM:
        "E. Post-mortem / forensic",
    Cluster.BASELINE:
        "F. Statistical baseline",
    Cluster.POST_2019:
        "G. Post-2019 digital artifacts",
}


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("CORRELATION (CLUSTERED COMMON-CAUSE) MODEL")
    print("=" * 78)
    print()
    print(f"Conditional q = P(observe | common cause active) = {Q_OBS_GIVEN_CAUSE}")
    print(f"Priors swept:  pi in {PI_PRIORS}")
    print()

    grouped = anomalies_by_cluster()

    # Per-cluster posteriors.
    print("PER-CLUSTER POSTERIOR P(common cause active | observations)")
    print("-" * 78)
    header = (
        f"{'Cluster':<42}{'n':<4}"
        + "".join(f"pi={p:<6.2f}  " for p in PI_PRIORS)
    )
    print(header)
    print("-" * 78)
    for cluster, anomalies in grouped.items():
        label = CLUSTER_LABELS.get(cluster, cluster.value)
        row = f"{label:<42}{len(anomalies):<4}"
        for pi in PI_PRIORS:
            post = posterior_cause_active(anomalies, pi)
            row += f"{post:<14.6f}"
        print(row)
    print()

    # Full joint probability under each prior setting.
    print("FULL JOINT P(all observations) UNDER CLUSTERED MODEL")
    print("-" * 78)
    print(f"{'pi (per cluster)':<24}{'Joint P(observations)':<28}{'vs independence':<24}")
    print("-" * 78)

    from independence_model import joint_probability_under_independence
    p_indep = joint_probability_under_independence(ANOMALIES)

    for pi in PI_PRIORS:
        joint = joint_probability_clustered(pi)
        ratio = joint / p_indep if p_indep > 0 else float("inf")
        print(f"{pi:<24.2f}{joint:<28.4e}{ratio:<24.4e}")

    print()
    print("INTERPRETATION")
    print("-" * 78)
    print(
        "Each row of the per-cluster table shows the posterior probability\n"
        "that the cluster's common cause was active, given only that\n"
        "cluster's anomalies. The columns sweep the prior pi on the cause\n"
        "being active. Where the posterior is essentially 1.0, the\n"
        "observed pattern is so much more likely under the active-cause\n"
        "hypothesis than under independence that no reasonable prior can\n"
        "rescue independence.\n"
        "\n"
        "The full-joint table shows how many orders of magnitude more\n"
        "plausible the observations are under the clustered-causes model\n"
        "than under per-anomaly independence. That ratio is the\n"
        "quantitative form of the reductio.\n"
        "\n"
        "The bayesian_model.py module uses cluster-deduplicated likelihood\n"
        "ratios (the strict regime) that already encode the assumption\n"
        "that within-cluster cards share a common cause; the correlation\n"
        "model here quantifies how strong that assumption has to be."
    )
