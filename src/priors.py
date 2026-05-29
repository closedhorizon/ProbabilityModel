"""
priors.py

Base-rate priors for the binary hypothesis pair regarding the manner
of death of Jeffrey E. Epstein on or about August 10, 2019, at the
Metropolitan Correctional Center, New York (MCC-NY).

The two mutually exclusive and collectively exhaustive hypotheses are:

    H1: The manner of death (or reported death) was suicide.
    H2: The manner of death (or reported death) was not suicide.
        This composite hypothesis covers homicide, staged-death
        (subject alive or later deceased), and any other non-self-
        inflicted cause.

CONDITIONAL FRAMING
-------------------
The priors below are CONDITIONAL on the documented fact that a death
event was officially reported at MCC-NY on August 10, 2019 (body
removed, autopsy performed, death certificate issued). The priors
therefore answer:

    "GIVEN that a death event was reported on August 10, 2019, what
     is the prior probability that the manner was suicide vs. not?"

This is the standard forensic-Bayesian convention. It avoids the
degenerate per-individual-per-window framing in which the prior on
ANY specific manner of death is vanishingly small simply because
deaths in custody are rare events. Under that degenerate framing
the prior would dominate the posterior and the evidence would do
no work; the conditional framing leaves the evidence room to move
the posterior in either direction.

ELICITATION OF THE THREE PRIOR SETS
-----------------------------------
The three prior sets are constructed to bracket the defensible range
of starting positions a reasonable analyst could hold before examining
the case-specific evidence:

    "official_friendly": Anchored to the DOJ Office of the Inspector
        General's official finding that the death was a suicide. This
        is the prior an analyst would hold if they assigned heavy
        weight to the official conclusion.

    "neutral": A principle-of-indifference starting point. An analyst
        with no opinion on the merits of the official finding, who
        treats suicide and not-suicide as equally plausible manners
        of death before examining the case-specific evidence.

    "skeptic": Anchored to the documented historical performance of
        MCC-NY itself. The facility recorded one suicide in the 21
        years preceding 2019, against an estimated 14,700 inmate-
        years that included many other inmates with elevated risk
        profiles (prior attempts, high-profile detainees, etc.). The
        empirical share of MCC-NY deaths attributable to suicide
        across that period was substantially less than the federal
        average. This prior reflects an analyst who weighs the
        facility's institutional track record heavily.

All three sets sum to 1.0 across the two hypotheses.

NUMERIC ANCHORS FOR THE SKEPTIC PRIOR
-------------------------------------
The federal prison death-manner distribution (BJS, 2001-2019) shows
that suicide accounts for approximately 6-8% of all federal prison
deaths in a typical year, with illness accounting for the majority.
Within the in-custody-death subset, the ratio of suicide-to-non-
suicide deaths is therefore roughly 1:13.

The skeptic prior of P(H1 | reported death) = 0.15 represents an
upper-edge weighting of MCC-NY's institutional history while
remaining within range of the federal share-of-deaths figure. It
does NOT incorporate the case-specific evidence cards (the cards
provide the likelihood ratios used downstream).
"""

from dataclasses import dataclass
from typing import Dict


# ---------------------------------------------------------------------------
# Source references (machine-readable)
# ---------------------------------------------------------------------------

SOURCES = {
    "doj_2024_suicide_report": (
        "U.S. Department of Justice, Report on Actions to Reduce the Risk "
        "of Suicide by Adults in Federal Custody (Dec 2024). FY19-FY23 "
        "FBOP average suicide mortality rate: 14.47 per 100,000. "
        "https://www.justice.gov/archives/media/1378906/dl"
    ),
    "bjs_2021_msfp": (
        "Bureau of Justice Statistics, Mortality in State and Federal "
        "Prisons, 2001-2019 - Statistical Tables (Dec 2021). "
        "https://bjs.ojp.gov/library/publications/"
        "mortality-state-and-federal-prisons-2001-2019-statistical-tables"
    ),
    "bjs_msfp_0118": (
        "Bureau of Justice Statistics, Mortality in State and Federal "
        "Prisons, 2001-2018, Statistical Tables. Federal prisoner "
        "suicide rate 2001-2018: 11 per 100,000; share of deaths by "
        "manner. "
        "https://bjs.ojp.gov/content/pub/pdf/msfp0118st.pdf"
    ),
    "doj_oig_2023_finding": (
        "U.S. Department of Justice Office of the Inspector General, "
        "Investigation and Review of the Federal Bureau of Prisons' "
        "Custody of Inmate Jeffrey Epstein at the Metropolitan "
        "Correctional Center New York (June 2023). Concluded manner "
        "of death was suicide; documented extensive procedural failures. "
        "https://oig.justice.gov/sites/default/files/reports/23-079.pdf"
    ),
    "mcc_ny_history": (
        "Horizon Report, Card 12 (Statistical Anomaly): Only one "
        "documented suicide at MCC-NY in the 21 years prior to Aug 10, "
        "2019 (Louis Turra, 1998). "
        "https://nypost.com/2019/08/10/"
        "suicide-supposedly-nearly-impossible-at-ulta-secure-jeffrey-"
        "epstein-lockup/"
    ),
    "mcc_ny_capacity": (
        "Metropolitan Correctional Center, New York: design capacity "
        "449; reported population 796 (2017). "
        "https://en.wikipedia.org/wiki/"
        "Metropolitan_Correctional_Center,_New_York"
    ),
}


# ---------------------------------------------------------------------------
# Contextual facility statistics (recorded for reference; not used as
# direct numeric inputs to the conditional prior, but documented here
# so any reviewer can reconstruct the reasoning behind the skeptic
# prior anchor).
# ---------------------------------------------------------------------------

MCC_NY_SUICIDES_21Y = 1
MCC_NY_AVG_POPULATION = 700
MCC_NY_OBSERVATION_YEARS = 21
MCC_NY_INMATE_YEARS = MCC_NY_AVG_POPULATION * MCC_NY_OBSERVATION_YEARS
MCC_NY_SUICIDE_RATE_PER_INMATE_YEAR = (
    MCC_NY_SUICIDES_21Y / MCC_NY_INMATE_YEARS
)
BOP_SUICIDE_RATE_PER_INMATE_YEAR = 14.47 / 100_000

# Approximate share of federal prison deaths attributable to suicide
# (BJS, 2001-2018). Used as a numeric anchor for discussion of the
# skeptic prior; not multiplied into any computation.
FED_SUICIDE_SHARE_OF_DEATHS = 0.07


# ---------------------------------------------------------------------------
# Prior sets
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PriorSet:
    """A prior distribution over the binary hypothesis pair (H1, H2)."""

    name: str
    h1_suicide: float
    h2_not_suicide: float
    rationale: str

    def as_dict(self) -> Dict[str, float]:
        return {
            "H1_suicide": self.h1_suicide,
            "H2_not_suicide": self.h2_not_suicide,
        }

    def prior_odds_h2_over_h1(self) -> float:
        """Return prior odds of H2 over H1."""
        return self.h2_not_suicide / self.h1_suicide

    def validate(self) -> None:
        total = self.h1_suicide + self.h2_not_suicide
        if not (0.9999 < total < 1.0001):
            raise ValueError(
                f"PriorSet {self.name!r} does not sum to 1.0 "
                f"(actual: {total!r})"
            )
        if not (0.0 < self.h1_suicide < 1.0):
            raise ValueError(
                f"PriorSet {self.name!r} H1 must lie strictly in (0,1): "
                f"{self.h1_suicide!r}"
            )


# Official-narrative-friendly prior.
# Anchored to the DOJ OIG's official finding. An analyst who assigns
# heavy weight to the official conclusion would begin with P(H1) ~ 0.85.
PRIOR_OFFICIAL_FRIENDLY = PriorSet(
    name="official_friendly",
    h1_suicide=0.85,
    h2_not_suicide=0.15,
    rationale=(
        "Anchored to the DOJ Office of the Inspector General's June "
        "2023 finding that the manner of death was suicide. Represents "
        "the prior of an analyst who assigns heavy weight to the "
        "official conclusion before examining the case-specific "
        "evidence cards."
    ),
)

# Neutral prior.
# Principle of indifference: equal mass on each hypothesis. Represents
# an analyst with no opinion on the merits of the official finding
# before examining the case-specific evidence.
PRIOR_NEUTRAL = PriorSet(
    name="neutral",
    h1_suicide=0.50,
    h2_not_suicide=0.50,
    rationale=(
        "Principle of indifference. Equal prior mass on each hypothesis. "
        "Represents an analyst who treats suicide and not-suicide as "
        "equally plausible manners of death before examining the "
        "case-specific evidence cards."
    ),
)

# Skeptic prior.
# Anchored to MCC-NY's institutional history and the BJS federal
# share-of-deaths figure (~7%). The skeptic prior of 0.15 sits at the
# upper edge of what those anchors support.
PRIOR_SKEPTIC = PriorSet(
    name="skeptic",
    h1_suicide=0.15,
    h2_not_suicide=0.85,
    rationale=(
        "Anchored to MCC-NY's documented 21-year institutional history "
        "(one suicide across approximately 14,700 inmate-years that "
        "included many other elevated-risk detainees) and to the BJS "
        "federal share-of-deaths-by-suicide figure (approximately 7%). "
        "Represents an analyst who weighs the facility's institutional "
        "track record heavily before examining the case-specific "
        "evidence cards."
    ),
)


ALL_PRIORS = (
    PRIOR_OFFICIAL_FRIENDLY,
    PRIOR_NEUTRAL,
    PRIOR_SKEPTIC,
)

for _p in ALL_PRIORS:
    _p.validate()


if __name__ == "__main__":
    print(f"MCC-NY observation window:    {MCC_NY_OBSERVATION_YEARS} years")
    print(f"MCC-NY avg population:        {MCC_NY_AVG_POPULATION}")
    print(f"MCC-NY documented suicides:   {MCC_NY_SUICIDES_21Y}")
    print(
        f"MCC-NY suicide rate:          "
        f"{MCC_NY_SUICIDE_RATE_PER_INMATE_YEAR * 100_000:.4f} "
        f"per 100,000 inmate-years"
    )
    print(
        f"BOP suicide rate:             "
        f"{BOP_SUICIDE_RATE_PER_INMATE_YEAR * 100_000:.2f} "
        f"per 100,000 inmate-years"
    )
    print(
        f"BJS suicide share of deaths:  "
        f"{FED_SUICIDE_SHARE_OF_DEATHS * 100:.1f}%"
    )
    print()
    for p in ALL_PRIORS:
        print(f"--- Prior set: {p.name} ---")
        for k, v in p.as_dict().items():
            print(f"  {k:30s} = {v:.4f}")
        print(
            f"  prior odds (H2/H1)             "
            f"= {p.prior_odds_h2_over_h1():.4f}"
        )
        print()
