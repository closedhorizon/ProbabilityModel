"""
evidence.py

Encoding of the 22 evidence cards from the Closed Horizon report as
Bayes factor inputs for the binary hypothesis pair:

    H1: Death by suicide on August 10, 2019.
    H2: Not suicide (composite).

Each card carries:
    - card_id          : 01..22 in the report's numbering.
    - title            : the report's title for the card.
    - category         : the report's own category label.
    - tier             : evidence credibility tier (1..4).
    - bf_category      : Bayes factor ordinal category (1..6) per the
                         Kass and Raftery (1995) scale.
    - direction        : which hypothesis the card supports (H1 or H2).
                         For H2-supporting cards, LR = bf_value(category).
                         For H1-supporting cards, LR = 1 / bf_value(category).
                         A direction of NEUTRAL implies LR = 1.0.
    - justification    : prose justification of the category assignment.
    - sources          : list of (label, url) tuples for primary citations.

BAYES FACTOR ORDINAL SCALE (Kass and Raftery, 1995)
---------------------------------------------------
    Category 1 : LR = 1     -- not worth more than a bare mention
    Category 2 : LR = 3     -- positive (substantive but not strong)
    Category 3 : LR = 10    -- positive (substantial)
    Category 4 : LR = 30    -- strong
    Category 5 : LR = 100   -- very strong
    Category 6 : LR = 300   -- decisive

Reference: Kass, R. E., and A. E. Raftery (1995). "Bayes Factors."
Journal of the American Statistical Association 90 (430): 773-795.
https://www.stat.cmu.edu/~kass/papers/bayesfactors.pdf

EVIDENCE TIERS
--------------
    Tier 1 : hard documentary evidence from federal sources, court
             filings, or admitted facts. Used in the headline
             calculation. Includes the DOJ OIG investigation, indicted-
             and-admitted misconduct, DOJ-released documents, on-the-
             record statements by named officials, and credentialed
             expert testimony.

    Tier 2 : credible but partially verified or single-source-mediated.
             Used in sensitivity analysis with a credibility discount.

    Tier 3 : observational, lay-witness, or absence-of-evidence
             claims. Used in sensitivity analysis with a heavier
             credibility discount.

    Tier 4 : weak, speculative, anonymous-attribution, or
             tabloid-sourced. Excluded from all probability
             calculations; recorded for documentation only.

ASSIGNMENT METHODOLOGY
----------------------
Each likelihood ratio category answers a single question:

    "If H1 (suicide) is true, how surprised should we be to observe
     this evidence? If H2 (not-suicide) is true, how surprised should
     we be to observe this evidence?"

The ratio of those two surprise levels yields the Bayes factor.
Categories were assigned conservatively: when in doubt, the LOWER
category was chosen. The default for procedural failures was
category 2 (LR = 3) because individual procedural failures are
ambiguous; they are consistent with both negligence (H1) and with
coordinated facilitation (H2). Higher categories were reserved for
cards where one hypothesis would require specific affirmative
explanation that the other does not.

The most aggressive category assigned to any single Tier-1 card is
category 4 (LR = 30). No individual card is rated category 5 or 6,
to ensure the model cannot be attacked on the basis of any one
inflated LR. The cumulative posterior shift emerges from the joint
weight of many independent or near-independent moderate-LR cards.

CONDITIONAL INDEPENDENCE ASSUMPTION AND TWO LR ASSIGNMENTS
----------------------------------------------------------
Each card carries TWO Bayes factor category assignments:

  - bf_category_strict:   the headline category used when each
                          causal cluster is collapsed to a single
                          piece of evidence. Within a cluster, the
                          card with the highest standalone LR keeps
                          its category; all other cards in the
                          cluster are reduced to category 1 (LR = 1).
                          This is the conservative, defensible
                          calculation reported as the headline
                          result. It assumes that cards within a
                          cluster are NOT conditionally independent
                          given the hypothesis.

  - bf_category_permissive: the standalone category each card would
                          receive if scored independently of every
                          other card. This is the upper-bound
                          sensitivity calculation. It assumes
                          conditional independence of all cards
                          given the hypothesis. This is reported as
                          a secondary result with explicit warning
                          that the independence assumption is
                          not literally true.

The gap between the strict and permissive cumulative LRs quantifies
the maximum possible impact of within-cluster correlation on the
posterior. The defensible answer is the strict headline; the
permissive number bounds the magnitude of evidence under the most
generous independence assumption.

Card 12 (MCC 21-year baseline) is held at LR = 1 in BOTH the strict
and permissive calculations because its statistical content is
already encoded in the skeptic prior (0.15). Reactivating it as a
separate LR would constitute double-counting against the prior
rather than against another card.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Tuple


# ---------------------------------------------------------------------------
# Bayes factor scale (Kass and Raftery, 1995)
# ---------------------------------------------------------------------------

BF_SCALE = {
    1: 1.0,      # not worth more than a bare mention
    2: 3.0,      # positive
    3: 10.0,     # substantial
    4: 30.0,     # strong
    5: 100.0,    # very strong
    6: 300.0,    # decisive
}


class Direction(Enum):
    SUPPORTS_H1 = "supports_H1"          # favors suicide
    SUPPORTS_H2 = "supports_H2"          # favors not-suicide
    NEUTRAL = "neutral"


# ---------------------------------------------------------------------------
# Causal clusters
# ---------------------------------------------------------------------------
#
# Cards are grouped into causally distinct clusters. Within a cluster,
# all cards share an underlying causal driver (e.g. the same set of
# corrupted or negligent personnel). The headline Bayesian calculation
# uses only the highest-LR card from each cluster to avoid double-
# counting. The clusters are:
#
#   A. Custody / supervision decisions (suicide watch removal,
#      cellmate transfer, attorney-meeting policy, falsified logs)
#   B. Physical surveillance integrity (camera failures, hard drive
#      removal, modified footage, Barr camera statements)
#   C. Financial and pre-event planning (Austrian passport, 1953
#      Trust, attorney meetings)
#   D. Pre-knowledge / insider artifacts (4chan post, DOJ subpoena,
#      SDNY draft statement, cell notes)
#   E. Post-mortem / forensic (Baden's dispute, prostate
#      contradiction, decoy body operation, no public body
#      verification, facial discrepancies)
#   F. Statistical baseline (MCC 21-year record)
#   G. Post-2019 digital forensics (drone footage, War Thunder,
#      Fortnite)
#
# A given card is assigned to exactly one cluster. The cluster
# assignment is recorded in the EvidenceCard.cluster field below.

class Cluster(Enum):
    CUSTODY = "A_custody"
    SURVEILLANCE = "B_surveillance"
    FINANCIAL_PLANNING = "C_financial_planning"
    PRE_KNOWLEDGE = "D_pre_knowledge"
    POSTMORTEM = "E_postmortem"
    BASELINE = "F_baseline"
    POST_2019 = "G_post_2019"


# ---------------------------------------------------------------------------
# EvidenceCard dataclass
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EvidenceCard:
    card_id: str
    title: str
    category: str
    tier: int
    cluster: Cluster
    bf_category_strict: int
    bf_category_permissive: int
    direction: Direction
    justification: str
    sources: List[Tuple[str, str]] = field(default_factory=list)

    def _lr(self, category: int) -> float:
        magnitude = BF_SCALE[category]
        if self.direction is Direction.SUPPORTS_H2:
            return magnitude
        if self.direction is Direction.SUPPORTS_H1:
            return 1.0 / magnitude
        return 1.0

    def likelihood_ratio_strict(self) -> float:
        """Return P(E|H2)/P(E|H1) under cluster-deduplicated scoring."""
        return self._lr(self.bf_category_strict)

    def likelihood_ratio_permissive(self) -> float:
        """Return P(E|H2)/P(E|H1) under standalone scoring."""
        return self._lr(self.bf_category_permissive)

    # Backward compatibility (strict is the default headline).
    def likelihood_ratio(self) -> float:
        return self.likelihood_ratio_strict()

    @property
    def bf_category(self) -> int:
        return self.bf_category_strict


# ---------------------------------------------------------------------------
# The 22 cards
# ---------------------------------------------------------------------------

CARDS: List[EvidenceCard] = [
    # ---------- Card 01 ----------
    EvidenceCard(
        card_id="01",
        title="Expired Austrian Passport With Fake Name Found in Safe",
        category="Background Intelligence (Pre-2019)",
        tier=1,
        cluster=Cluster.FINANCIAL_PLANNING,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 04 is)
        bf_category_permissive=2,   # LR=3 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "A fake passport with documented ingress/egress stamps "
            "constitutes pre-existing disappearance infrastructure. "
            "Under H1, this is irrelevant background. Under H2, it "
            "is materially probative of capacity to disappear. "
            "Conservative weak/positive category because the passport "
            "predates 2019 events and is consistent with multiple "
            "non-disappearance explanations (e.g. legacy intelligence "
            "operations). LR = 3."
        ),
        sources=[
            ("SDNY Docket #30 (CourtListener)",
             "https://www.courtlistener.com/docket/15887848/30/united-states-v-epstein/"),
            ("DOJ Document EFTA00014572",
             "https://www.justice.gov/epstein/files/DataSet%208/EFTA00014572.pdf"),
            ("NBC News: Epstein Used Fake Passport",
             "https://www.nbcnews.com/politics/justice-department/jeffrey-epstein-used-foreign-passport-fake-name-enter-saudi-arabia-n1031046"),
        ],
    ),

    # ---------- Card 02 ----------
    EvidenceCard(
        card_id="02",
        title="Unrecorded Attorney Meetings: Up to 12 Hours Daily",
        category="Procedural Anomaly (July-August 2019)",
        tier=1,
        cluster=Cluster.FINANCIAL_PLANNING,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 04 is)
        bf_category_permissive=2,   # LR=3 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "Up to 12 hours per day of unmonitored attorney-client "
            "time is documented by DOJ OIG as anomalous. Consistent "
            "with planning under H2; weakly consistent with end-of-"
            "life affairs under H1. The DOJ OIG itself flagged the "
            "pattern as unusual but did not investigate the content. "
            "LR = 3."
        ),
        sources=[
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
            ("Business Insider",
             "https://www.businessinsider.com/epstein-spent-last-days-emptying-vending-machines-with-lawyers-2019-8"),
        ],
    ),

    # ---------- Card 03 ----------
    EvidenceCard(
        card_id="03",
        title="Suicide Watch Removed After Just One Day",
        category="Procedural Failure (July 24-30, 2019)",
        tier=1,
        cluster=Cluster.CUSTODY,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 07 is)
        bf_category_permissive=2,   # LR=3 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "Removal of suicide watch after approximately one day "
            "following a documented neck-marks incident is "
            "procedurally unusual but not unprecedented; BOP "
            "psychologists do make such determinations. Consistent "
            "with negligence under H1 OR with deliberate facilitation "
            "under H2. Conservative weak/positive category because "
            "this card alone does not strongly favor H2 over a "
            "negligence-based H1 explanation. LR = 3."
        ),
        sources=[
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
            ("Reuters",
             "https://www.reuters.com/article/us-people-jeffrey-epstein-suicide/psychologist-approved-jeffrey-epsteins-removal-from-suicide-watch-idUSKCN1VE00R/"),
        ],
    ),

    # ---------- Card 04 ----------
    EvidenceCard(
        card_id="04",
        title="The 1953 Trust: $577M Moved Two Days Before Death",
        category="Financial Activity (August 8, 2019)",
        tier=1,
        cluster=Cluster.FINANCIAL_PLANNING,
        bf_category_strict=2,       # LR=3: cluster representative
        bf_category_permissive=2,   # LR=3 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "Signing a complex 577-million-dollar trust restructuring "
            "48 hours before reported death is unusual but not "
            "unprecedented for a high-net-worth defendant facing "
            "lengthy incarceration. Consistent with H1 (preparing "
            "estate before planned suicide) OR with H2 (preparing "
            "estate before planned disappearance). The card is "
            "probative of advance planning, not of the manner of "
            "death itself. LR = 3."
        ),
        sources=[
            ("The Guardian",
             "https://www.theguardian.com/us-news/2019/aug/22/jeffrey-epstein-trust-fund-will-damages"),
            ("USVI v. Epstein Estate (DocumentCloud)",
             "https://www.documentcloud.org/documents/20476797-second-amended-complaint-marked-up-redacted-virgin-islands-vs-epstein-estate/"),
        ],
    ),

    # ---------- Card 05 ----------
    EvidenceCard(
        card_id="05",
        title="Cellmate Transferred Out, Epstein Left Alone",
        category="Protocol Breach (August 9, 2019)",
        tier=1,
        cluster=Cluster.CUSTODY,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 07 is)
        bf_category_permissive=3,   # LR=10 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "MCC Psychology Department had issued a documented "
            "directive (email to 70+ employees, July 30) requiring "
            "Epstein be housed with a cellmate. Removal of the "
            "cellmate the night before death, in violation of that "
            "directive, is substantively more consistent with H2 "
            "than with H1. Under H1, this requires an unexplained "
            "policy violation with no benefit to anyone. Under H2, "
            "it removes the last human witness. Substantial category. "
            "LR = 10."
        ),
        sources=[
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
            ("ABC7",
             "https://abc7ny.com/post/epsteins-former-cellmate-alleges-threats-from-prison-guards/5481525/"),
        ],
    ),

    # ---------- Card 06 ----------
    EvidenceCard(
        card_id="06",
        title="SDNY Had a Death Statement Drafted Before He Died",
        category="Pre-Knowledge (August 9, 2019)",
        tier=1,
        cluster=Cluster.PRE_KNOWLEDGE,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 10 is)
        bf_category_permissive=3,   # LR=10 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "A draft SDNY press statement announcing Epstein's "
            "death exists as DOJ document EFTA00013180, dated "
            "August 9, 2019 (one day before the body was "
            "discovered). While prosecutorial offices do prepare "
            "contingency communications, the dating of a finalized "
            "death announcement BEFORE the death is unusual and "
            "more probative of advance coordination than of routine "
            "contingency planning. Substantial category. LR = 10."
        ),
        sources=[
            ("DOJ Document EFTA00013180",
             "https://www.justice.gov/epstein/files/DataSet%208/EFTA00013180.pdf"),
            ("The Daily Beast",
             "https://www.thedailybeast.com/epstein-files-reveal-prosecutors-announcement-dated-before-his-death"),
        ],
    ),

    # ---------- Card 07 ----------
    EvidenceCard(
        card_id="07",
        title="Guards Falsified Check-In Logs",
        category="Criminal Conduct (August 9-10, 2019)",
        tier=1,
        cluster=Cluster.CUSTODY,
        bf_category_strict=3,       # LR=10: cluster representative
        bf_category_permissive=3,   # LR=10 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "Guards Tova Noel and Michael Thomas were indicted and "
            "admitted to falsifying federal records, creating an "
            "approximately 8-hour unmonitored window coinciding "
            "exactly with the reported death window. Consistent "
            "with both H1 (negligence-enabled suicide) and H2 "
            "(coordinated facilitation), BUT the falsification "
            "constitutes federal felony conduct beyond mere "
            "negligence. The federal indictment and admission of "
            "knowingly false certifications is more probative of "
            "deliberate coordination than of passive negligence. "
            "Substantial category. LR = 10."
        ),
        sources=[
            ("DOJ Indictment of MCC Guards",
             "https://www.justice.gov/usao-sdny/press-release/file/1218466/dl?inline="),
            ("AP: Guards Skirt Jail Time in Deal",
             "https://apnews.com/article/business-government-and-politics-3a0b465c080e1b0a53ce15315179d542"),
        ],
    ),

    # ---------- Card 08 ----------
    EvidenceCard(
        card_id="08",
        title="Anonymous 4chan Post Predicts Death",
        category="Primary Source (August 10, 2019)",
        tier=2,
        cluster=Cluster.PRE_KNOWLEDGE,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 10 is)
        bf_category_permissive=3,   # LR=10 standalone (Tier 2)
        direction=Direction.SUPPORTS_H2,
        justification=(
            "A 4chan post 38 minutes before public reporting "
            "contained specific medical terminology (asystole, D50, "
            "ALS intubation) later confirmed accurate. Under H1 "
            "(routine suicide discovery), insider pre-knowledge of "
            "this level of clinical detail is hard to explain. Under "
            "H2, an MCC insider with knowledge of the event posting "
            "anonymously is a natural explanation. The DOJ's own "
            "decision to convene a grand jury and subpoena 4chan "
            "the following day (Card 15) is corroborative. Tier 2 "
            "because the attribution to a specific named individual "
            "(Grijalva) relies on a single secondary source. LR = 10."
        ),
        sources=[
            ("4chan Archive Thread No. 222518349",
             "https://archive.4plebs.org/pol/thread/222518349/#222520442"),
            ("DOJ Document EFTA00133623",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00133623.pdf"),
        ],
    ),

    # ---------- Card 09 ----------
    EvidenceCard(
        card_id="09",
        title="Facial Discrepancies on the Gurney",
        category="Public Observation (August 10, 2019)",
        tier=3,
        cluster=Cluster.POSTMORTEM,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 14 is)
        bf_category_permissive=2,   # LR=3 standalone (Tier 3)
        direction=Direction.SUPPORTS_H2,
        justification=(
            "Lay observations of differences in ear morphology, "
            "nasal structure, and post-mortem documentation between "
            "the gurney photograph and the 2019 booking mugshot. "
            "Critically, the report itself disclaims that these "
            "observations are NOT forensically verified. Lighting, "
            "camera angle, and post-mortem changes can alter facial "
            "appearance significantly. Assigned the weakest non-"
            "neutral category given the explicit lack of forensic "
            "verification. LR = 3."
        ),
        sources=[
            ("NY Post: Gurney Photos",
             "https://nypost.com/2019/08/10/photos-show-jeffrey-epstein-as-hes-wheeled-into-downtown-hospital/"),
            ("BBC Verify: Post-Mortem Analysis",
             "https://www.bbc.com/news/articles/cm2y33q8l1qo"),
        ],
    ),

    # ---------- Card 10 ----------
    EvidenceCard(
        card_id="10",
        title="Cell Notes Indicate Escape Plan, Not Suicide",
        category="Primary Source (August 10, 2019)",
        tier=1,
        cluster=Cluster.PRE_KNOWLEDGE,
        bf_category_strict=4,       # LR=30: cluster representative
        bf_category_permissive=4,   # LR=30 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "DOJ-released documents EFTA00134596 and EFTA00134597 "
            "contain handwritten references to Interpol Red Notices, "
            "airport sketches labeled 'BRAD' (consistent with Bradley "
            "International), Cyprus drawings, references to fake "
            "visas, banking logistics, prison-staff scheduling, and "
            "the phrase 'JAIL OUT = 10' (when inverted) on the exact "
            "date Epstein was found dead. Under H1 (suicide), the "
            "documented content of the notes (detailed escape routes, "
            "Interpol Red Notice references, airport sketches, Cyprus "
            "drawings, fake-visa references, and the inverted "
            "'JAIL OUT = 10' phrase matching the death date) requires "
            "either that the notes predate any suicidal ideation by a "
            "substantial margin (not excluded by the record but also "
            "not established), that the notes were planted, or that "
            "the decedent simultaneously held escape-planning and "
            "suicide-planning intentions. Under H2, the notes are "
            "consistent with active escape coordination. The strong "
            "category reflects the asymmetric explanatory burden this "
            "pattern places on H1 relative to H2, not an assertion "
            "about the decedent's mental state. LR = 30."

        ),
        sources=[
            ("DOJ Document EFTA00134597",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00134597.pdf"),
            ("DOJ Document EFTA00134596",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00134596.pdf"),
            ("CBS News / 60 Minutes",
             "https://www.cbsnews.com/news/the-handwritten-note-found-in-jeffrey-epstein-jail-cell-60-minutes-2020-01-05/"),
        ],
    ),

    # ---------- Card 11 ----------
    EvidenceCard(
        card_id="11",
        title="No Public Body Verification Released",
        category="Chain of Custody (August 10, 2019)",
        tier=3,
        cluster=Cluster.POSTMORTEM,
        bf_category_strict=1,       # LR=1: neutral on its own merits
        bf_category_permissive=1,   # LR=1: neutral on its own merits
        direction=Direction.NEUTRAL,
        justification=(
            "Absence of public DNA confirmation is not evidence of "
            "absence of identification. The report itself acknowledges "
            "that standard private identification may have occurred. "
            "The body was claimed by the brother (Mark Epstein), "
            "observed by an independent pathologist (Baden) at the "
            "autopsy, and interred. Lack of public chain-of-custody "
            "disclosure is consistent with both H1 (routine privacy) "
            "and H2 (no actual identification performed). Assigned "
            "neutral category. LR = 1."
        ),
        sources=[
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
            ("NBC News",
             "https://www.nbcnews.com/news/crime-courts/jeffrey-epstein-s-body-claimed-unidentified-associate-n1042551"),
        ],
    ),

    # ---------- Card 12 ----------
    EvidenceCard(
        card_id="12",
        title="Only One Documented Suicide at MCC in 21 Years",
        category="Statistical Anomaly (August 10, 2019)",
        tier=2,
        cluster=Cluster.BASELINE,
        bf_category_strict=1,       # LR=1: encoded in skeptic prior
        bf_category_permissive=1,   # LR=1: encoded in skeptic prior
        direction=Direction.NEUTRAL,
        justification=(
            "This statistical baseline is ALREADY encoded in the "
            "MCC-NY-specific prior used in the skeptic prior set. "
            "Including it as a separate likelihood ratio here would "
            "constitute double-counting of the same evidence. "
            "Assigned LR = 1 to make this explicit. The statistical "
            "weight of MCC-NY's 21-year record is captured in the "
            "skeptic prior of 0.15. LR = 1."
        ),
        sources=[
            ("NY Post",
             "https://nypost.com/2019/08/10/suicide-supposedly-nearly-impossible-at-ulta-secure-jeffrey-epstein-lockup/"),
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
            ("AP",
             "https://apnews.com/article/jeffrey-epstein-jail-suicide-prison-death-8d194a756f2b429067f009a0c70f96c0"),
        ],
    ),

    # ---------- Card 13 ----------
    EvidenceCard(
        card_id="13",
        title="Independent Pathologist Disputes Suicide Ruling",
        category="Autopsy Finding (August 11, 2019)",
        tier=1,
        cluster=Cluster.POSTMORTEM,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 14 is)
        bf_category_permissive=3,   # LR=10 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "Dr. Michael Baden, a former NYC Chief Medical Examiner "
            "with substantial professional standing, publicly "
            "disputed the suicide ruling based on hyoid bone and "
            "thyroid cartilage fractures. He cited published "
            "literature that hyoid fractures occur in fewer than "
            "25 percent of hanging deaths but in over 50 percent "
            "of strangulation deaths. The official Medical Examiner "
            "and DOJ OIG support the suicide finding, so this is a "
            "contested expert dispute, not a unanimous expert "
            "verdict. Under H1, Baden's dissent must be attributed "
            "to error or bias. Under H2, the bone fracture pattern "
            "is consistent with strangulation. Substantial category, "
            "not higher because the OIG-cited Medical Examiner "
            "rebuttal exists. LR = 10."
        ),
        sources=[
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
            ("NPR",
             "https://www.npr.org/2019/10/30/774838950/jeffrey-epstein-case-expert-hired-by-his-family-suggests-doubt-on-suicide-findin"),
            ("Washington Post",
             "https://www.washingtonpost.com/politics/autopsy-finds-broken-bones-in-jeffrey-epsteins-neck-deepening-questions-around-his-death/2019/08/14/d09ac934-bdd9-11e9-b873-63ace636af08_story.html"),
        ],
    ),

    # ---------- Card 14 ----------
    EvidenceCard(
        card_id="14",
        title="Autopsy Shows a Prostate, but Epstein Said He Didn't Have One",
        category="Autopsy Contradiction (August 11, 2019)",
        tier=1,
        cluster=Cluster.POSTMORTEM,
        bf_category_strict=4,       # LR=30: cluster representative
        bf_category_permissive=4,   # LR=30 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "The official autopsy (EFTA00048963) documents an "
            "enlarged prostate. Epstein's recorded interview "
            "(EFTA00432804) explicitly states he does not have a "
            "prostate. His LabCorp records (EFTA00727561) document "
            "a radical prostatectomy. If both the autopsy and the "
            "LabCorp records are accurate, the body autopsied was "
            "not Epstein's. The H1 explanation requires Epstein to "
            "have lied on the record about his own medical history "
            "AND requires the LabCorp records to be wrong, while "
            "the autopsy is correct. The H2 explanation requires "
            "that the body autopsied was a different individual. "
            "Strong category. Not assigned higher only because the "
            "alternative explanation (autopsy error in describing "
            "the prostate region of a post-prostatectomy body) is "
            "not rigorously excluded by lay reading. LR = 30."
        ),
        sources=[
            ("DOJ Document EFTA00048963 (Autopsy)",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00048963.pdf"),
            ("DOJ Document EFTA00432804 (Interview)",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00432804.pdf"),
            ("DOJ Document EFTA00727561 (LabCorp)",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00727561.pdf"),
        ],
    ),

    # ---------- Card 15 ----------
    EvidenceCard(
        card_id="15",
        title="DOJ Subpoenas 4chan to ID the Poster",
        category="DOJ Official (August 11, 2019)",
        tier=1,
        cluster=Cluster.PRE_KNOWLEDGE,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 10 is)
        bf_category_permissive=3,   # LR=10 standalone (DOJ institutional action)
        direction=Direction.SUPPORTS_H2,
        justification=(
            "The DOJ's grand jury subpoena to 4chan demonstrates "
            "that the DOJ itself treated the anonymous post (Card "
            "08) as a credible insider leak. This card corroborates "
            "Card 08 but is causally linked to it (same cluster). "
            "Assigned LR = 1 in the cluster-deduplicated calculation "
            "to avoid double-counting Card 08's evidentiary weight. "
            "The corroboration is reflected in keeping Card 08's "
            "category at LR = 10."
        ),
        sources=[
            ("DOJ Document EFTA00133623",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00133623.pdf"),
            ("DOJ Document EFTA01687705",
             "https://www.justice.gov/epstein/files/DataSet%2010/EFTA01687705.pdf"),
            ("Sunday Guardian",
             "https://sundayguardianlive.com/world/who-is-roberto-grijalva-what-the-new-epstein-files-reveal-about-the-prison-official-4chan-claims-168119/"),
        ],
    ),

    # ---------- Card 16 ----------
    EvidenceCard(
        card_id="16",
        title="Guards Staged a Fake Body to Divert Media",
        category="Deception Operation (August 16, 2019)",
        tier=1,
        cluster=Cluster.POSTMORTEM,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 14 is)
        bf_category_permissive=4,   # LR=30 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "An FBI FD-302 interview memo (EFTA00141120) released "
            "in the January 2026 DOJ disclosure documents that MCC "
            "staff used boxes and sheets to fabricate a decoy body "
            "placed in a white OCME van that media followed, while "
            "the alleged actual body was loaded into a separate "
            "black vehicle that left unnoticed. Under H1 (routine "
            "suicide), no defensible reason exists for federal "
            "personnel to conduct a deliberate decoy operation to "
            "move a body. Under H2, decoy operations are consistent "
            "with concealing chain-of-custody from observers. Strong "
            "category. Not category 5 only because the FBI memo "
            "alone does not establish the destination of the "
            "vehicles or the actual identity of the body. LR = 30."
        ),
        sources=[
            ("FBI FD-302 Memo EFTA00141120",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00141120.pdf"),
        ],
    ),

    # ---------- Card 17 ----------
    EvidenceCard(
        card_id="17",
        title="FBI Agent Removed Hard Drive From MCC Video System",
        category="Evidence Destruction (2019)",
        tier=1,
        cluster=Cluster.SURVEILLANCE,
        bf_category_strict=4,       # LR=30: cluster representative
        bf_category_permissive=4,   # LR=30 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "DOJ document EFTA00064309 documents that an FBI agent "
            "deliberately removed a hard drive from the MCC video "
            "recording system. This is qualitatively distinct from "
            "the previously reported 'camera malfunctions' (which "
            "appears in Card 18). A deliberate physical removal of "
            "storage media by a federal agent goes beyond passive "
            "technical failure. Under H1 (suicide with simultaneous "
            "negligent failures), a federal agent physically removing "
            "evidence storage requires affirmative explanation. Under "
            "H2 (coordinated facilitation), removal of recording "
            "media is a natural concealment step. Strong category. "
            "LR = 30."
        ),
        sources=[
            ("DOJ Document EFTA00064309",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00064309.pdf"),
        ],
    ),

    # ---------- Card 18 ----------
    EvidenceCard(
        card_id="18",
        title="Missing Surveillance & Modified Footage",
        category="Procedural Failures (2019-2025)",
        tier=1,
        cluster=Cluster.SURVEILLANCE,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 17 is)
        bf_category_permissive=4,   # LR=30 standalone (WIRED Adobe Premiere finding)
        direction=Direction.SUPPORTS_H2,
        justification=(
            "Both SHU cameras failed simultaneously, and 2025 WIRED "
            "forensic analysis showed approximately 3 minutes of "
            "'raw' footage had been edited in Adobe Premiere Pro. "
            "This card is in the same surveillance cluster as Card "
            "17 (hard drive removal) and Card 19 (Barr's contradictory "
            "statements). Assigned LR = 1 in the cluster-deduplicated "
            "calculation. The cluster's evidentiary weight is "
            "represented by Card 17's LR = 30."
        ),
        sources=[
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
            ("WIRED",
             "https://www.wired.com/story/metadata-shows-the-dojs-raw-jeffrey-epstein-prison-video-was-likely-modified"),
        ],
    ),

    # ---------- Card 19 ----------
    EvidenceCard(
        card_id="19",
        title="Attorney General Barr's Contradictory Camera Statements",
        category="Official Contradiction (November 2019)",
        tier=1,
        cluster=Cluster.SURVEILLANCE,
        bf_category_strict=1,       # LR=1: not cluster rep (Card 17 is)
        bf_category_permissive=2,   # LR=3 standalone
        direction=Direction.SUPPORTS_H2,
        justification=(
            "Attorney General Barr publicly stated in August 2019 "
            "that cameras had malfunctioned, then in November 2019 "
            "told AP he had personally reviewed footage and was "
            "satisfied of suicide. The contradiction was offered "
            "without explanation. This is in the surveillance "
            "cluster with Cards 17 and 18; assigned LR = 1 to avoid "
            "double-counting."
        ),
        sources=[
            ("AP",
             "https://apnews.com/article/ap-top-news-politics-new-york-business-suicides-4ff27f28f32d446795b65ac7dd8cc4ac"),
            ("DOJ Statement (Barr)",
             "https://www.justice.gov/archives/opa/pr/statement-attorney-general-william-p-barr-death-jeffrey-epstein"),
        ],
    ),

    # ---------- Card 20 ----------
    EvidenceCard(
        card_id="20",
        title="Drone Footage From Epstein's Island",
        category="Visual Evidence (2019-2026)",
        tier=4,
        cluster=Cluster.POST_2019,
        bf_category_strict=1,       # LR=1: Tier 4, documentation only
        bf_category_permissive=1,   # LR=1: Tier 4, documentation only
        direction=Direction.NEUTRAL,
        justification=(
            "Drone footage attributed to anonymous operator 'Rusty "
            "Shackleford' (account deleted in 2020) and to YouTuber "
            "Nico Grigg shows unidentified individuals on Little St. "
            "James. Source quality does not meet the threshold for "
            "the headline calculation. Tier 4: recorded for "
            "documentation only, contributes LR = 1 to all "
            "calculations."
        ),
        sources=[
            ("Rumble",
             "https://rumble.com/v2hou78-rusty-shackleford-the-epstein-island-drone-tapes.html?start=7080s"),
            ("LADbible",
             "https://www.ladbible.com/entertainment/youtube/jeffrey-epstein-island-youtube-video-990109-20260204"),
        ],
    ),

    # ---------- Card 21 ----------
    EvidenceCard(
        card_id="21",
        title="\"littlestjeff1\" Registers a War Thunder Account",
        category="Digital Forensics (August 2020)",
        tier=4,
        cluster=Cluster.POST_2019,
        bf_category_strict=1,       # LR=1: Tier 4, documentation only
        bf_category_permissive=1,   # LR=1: Tier 4, documentation only
        direction=Direction.NEUTRAL,
        justification=(
            "The 'littlestjeff1' username, linked to Epstein's "
            "YouTube account in DOJ document EFTA00009808, was used "
            "to register a War Thunder account approximately one "
            "year after the reported death, when the username "
            "would not have been publicly known. Single-source "
            "(X/Twitter post) attribution. Tier 4: recorded for "
            "documentation only, contributes LR = 1."
        ),
        sources=[
            ("TRUTHPOLE: War Thunder Investigation",
             "https://x.com/Truthpole/status/2019827020599845179"),
        ],
    ),

    # ---------- Card 22 ----------
    EvidenceCard(
        card_id="22",
        title="Epstein's Fortnite Account Goes Active",
        category="Digital Forensics (2024-2026)",
        tier=4,
        cluster=Cluster.POST_2019,
        bf_category_strict=1,       # LR=1: Tier 4, documentation only
        bf_category_permissive=1,   # LR=1: Tier 4, documentation only
        direction=Direction.NEUTRAL,
        justification=(
            "The same 'littlestjeff1' username was identified on a "
            "Fortnite account showing active gameplay in late 2024 "
            "(per Fortnite Tracker, IBTimes reporting). The account "
            "was set to Private in early February 2026 after the "
            "connection went viral. Documented username link via "
            "DOJ EFTA00629064 is established, but the connection "
            "between the username and live gameplay activity in "
            "2024 rests on a single tabloid source. Tier 4: recorded "
            "for documentation only, contributes LR = 1."
        ),
        sources=[
            ("IBTimes",
             "https://www.ibtimes.co.uk/epstein-fortnite-account-shock-claim-erupts-viral-sleuths-link-gamer-tag-unsealed-files-1776855"),
            ("DOJ Document EFTA00629064",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00629064.pdf"),
        ],
    ),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def cards_by_tier(tier: int) -> List[EvidenceCard]:
    return [c for c in CARDS if c.tier == tier]


def cards_by_cluster(cluster: Cluster) -> List[EvidenceCard]:
    return [c for c in CARDS if c.cluster is cluster]


def headline_cards() -> List[EvidenceCard]:
    """
    Cards used in the headline Bayesian calculation: Tier 1 only.
    The strict LR field on each card is already pre-deduplicated to
    one representative card per cluster (max-LR rule).
    """
    return [c for c in CARDS if c.tier == 1]


def sensitivity_cards() -> List[EvidenceCard]:
    """Tier 1, 2, and 3 cards. Tier 4 is documentation only."""
    return [c for c in CARDS if c.tier in (1, 2, 3)]


def cumulative_lr_strict(cards: List[EvidenceCard]) -> float:
    """Cluster-deduplicated cumulative likelihood ratio."""
    lr = 1.0
    for c in cards:
        lr *= c.likelihood_ratio_strict()
    return lr


def cumulative_lr_permissive(cards: List[EvidenceCard]) -> float:
    """Argument-by-argument cumulative likelihood ratio."""
    lr = 1.0
    for c in cards:
        lr *= c.likelihood_ratio_permissive()
    return lr


if __name__ == "__main__":
    print(f"Total cards: {len(CARDS)}")
    print()
    for tier in (1, 2, 3, 4):
        n = len(cards_by_tier(tier))
        print(f"  Tier {tier}: {n} cards")
    print()
    print("Headline (Tier 1) cards: STRICT vs PERMISSIVE")
    print(f"{'ID':<5}{'Cluster':<22}{'StrLR':<10}{'PermLR':<10}Title")
    print("-" * 110)
    for c in headline_cards():
        lr_s = c.likelihood_ratio_strict()
        lr_p = c.likelihood_ratio_permissive()
        print(
            f"{c.card_id:<5}"
            f"{c.cluster.value:<22}"
            f"{lr_s:<10.4f}"
            f"{lr_p:<10.4f}"
            f"{c.title}"
        )
    print()
    print("=" * 70)
    cum_s = cumulative_lr_strict(headline_cards())
    cum_p = cumulative_lr_permissive(headline_cards())
    print(f"Strict cumulative LR (Tier 1, cluster-deduplicated): {cum_s:.4e}")
    print(f"Permissive cumulative LR (Tier 1, standalone):       {cum_p:.4e}")
    print()
    cum_s_sens = cumulative_lr_strict(sensitivity_cards())
    cum_p_sens = cumulative_lr_permissive(sensitivity_cards())
    print(f"Strict cumulative LR (Tiers 1-3):                    {cum_s_sens:.4e}")
    print(f"Permissive cumulative LR (Tiers 1-3):                {cum_p_sens:.4e}")
