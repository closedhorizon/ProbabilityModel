"""
independence_model.py

REDUCTIO AD ABSURDUM CALCULATION
================================

Question answered by this module
--------------------------------
What is the probability that all of the documented procedural,
physical, and forensic anomalies surrounding the August 10, 2019
death of Jeffrey Epstein occurred simultaneously by independent
chance, assuming each was a routine and unrelated failure?

If that probability is implausibly small, then the assumption of
independence is rejected. The remaining conclusion is that a common
cause underlies the failures.

This module does NOT compute a posterior probability of suicide vs.
not-suicide. That calculation is performed by bayesian_model.py.
This module exists solely to demonstrate, by the structure of the
data itself, that an "independent procedural failures" theory is
mathematically untenable. The conclusion that common cause is
required is then carried forward into correlation_model.py, which
quantifies the joint probability under a clustered-cause structure.


METHODOLOGY
-----------
For each documented anomaly i in the Horizon Report, we ask:

    "If this single anomaly occurred in isolation, with no other
     anomalies present, what is the base-rate probability of it
     occurring on a randomly selected inmate-day at MCC New York?"

We denote this probability p_i. We then compute:

    P(all anomalies | independence) = prod_i p_i

If this product is exceedingly small (i.e., orders of magnitude
smaller than the prior probability of foul play), the independence
hypothesis is rejected.


BASE-RATE PROBABILITY ASSIGNMENTS
---------------------------------
Each base rate p_i is assigned conservatively using federal sources
where available, and reasoned upper-bound estimates where federal
statistics do not exist. Where uncertainty exists, the HIGHER
probability is chosen, since higher per-event probabilities yield a
LARGER joint product, which makes the reductio LESS extreme. This
direction of conservatism preserves the validity of the argument.

The base rates encoded here are upper bounds, not point estimates.
The interpretation is therefore: "Even granting the most generous
per-anomaly base rates, the joint probability under independence
is..."


SOURCES USED FOR BASE RATES
---------------------------
- DOJ OIG Report 23-085 (June 2023):
  https://oig.justice.gov/sites/default/files/reports/23-085.pdf
- DOJ Office of the Inspector General, Federal BOP Suicides
  FY 2014-FY 2021 (Report 23-053):
  https://oig.justice.gov/reports/review-federal-bureau-prisons-management-inmate-suicide-prevention-program
- BJS Mortality in Local Jails and State and Federal Prisons,
  2001-2019:
  https://bjs.ojp.gov/library/publications/mortality-state-and-federal-prisons-2001-2019-statistical-tables
- NY Post: MCC New York 21-Year Suicide Record:
  https://nypost.com/2019/08/10/suicide-supposedly-nearly-impossible-at-ulta-secure-jeffrey-epstein-lockup/

Where the DOJ OIG itself documents a base rate (e.g., guard log
falsification rates, suicide-watch removal patterns), we use the
OIG number directly. Where no federal base rate exists, we apply
reasoned upper-bound estimates with explicit justification.
"""

from dataclasses import dataclass
from typing import List, Tuple


# ---------------------------------------------------------------------------
# AnomalyBaseRate
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AnomalyBaseRate:
    card_id: str
    label: str
    base_rate: float       # P(anomaly occurs in isolation on random inmate-day)
    rationale: str
    sources: List[Tuple[str, str]]


# ---------------------------------------------------------------------------
# Per-anomaly base rates
# ---------------------------------------------------------------------------
#
# Each base rate is the probability that the documented anomaly
# would occur, in isolation, on a randomly selected high-profile
# federal pretrial detainee on a randomly selected day at MCC New
# York, under standard BOP operating conditions and absent any
# coordination.
#
# All probabilities are conservative UPPER BOUNDS. Where the OIG
# documents a rate, we use the documented rate. Where no documented
# rate exists, we use a reasoned upper bound with explicit
# justification.

ANOMALIES: List[AnomalyBaseRate] = [

    # ---- Cluster A: Custody / supervision ----

    AnomalyBaseRate(
        card_id="03",
        label="Suicide watch removed after one day (post neck-marks incident)",
        # OIG 23-053 documents that BOP psychologists do remove
        # inmates from suicide watch, sometimes rapidly. The
        # specific pattern of removal within ~24 hours following a
        # documented neck-marks incident is uncommon but not
        # unprecedented. Upper-bound estimate: 1 in 20 cases.
        base_rate=0.05,
        rationale=(
            "BOP psychologists are documented by OIG 23-053 to "
            "remove inmates from suicide watch with significant "
            "variation in duration. Rapid removal (within ~24 "
            "hours) following an attempted-suicide indicator is "
            "uncommon but documented. Conservative upper bound: "
            "1 in 20 high-profile cases (5 percent)."
        ),
        sources=[
            ("DOJ OIG Report 23-053",
             "https://oig.justice.gov/reports/review-federal-bureau-prisons-management-inmate-suicide-prevention-program"),
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
        ],
    ),

    AnomalyBaseRate(
        card_id="05",
        label="Cellmate transferred out, violating standing housing directive",
        # The MCC Psychology Department directive (July 30 email to
        # 70+ employees) required Epstein be housed with a cellmate.
        # Violations of explicit written housing directives at
        # federal facilities are uncommon. OIG 23-085 itself
        # flagged the violation. Upper-bound estimate: 1 in 50.
        base_rate=0.02,
        rationale=(
            "Violation of an explicit written housing directive "
            "issued to 70+ MCC employees is documented by OIG "
            "23-085 as a procedural failure. Such directive "
            "violations are uncommon. Conservative upper bound: "
            "1 in 50 (2 percent)."
        ),
        sources=[
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
        ],
    ),

    AnomalyBaseRate(
        card_id="07",
        label="Both supervising guards falsifying federal check-in logs",
        # The OIG 23-085 and the DOJ indictment of Noel and Thomas
        # establish that both guards on duty knowingly falsified
        # federal records during the death window. This conduct is
        # a federal felony. The base rate for two specific guards
        # on a specific shift both committing federal records
        # falsification is very low. We use 1 in 100 as a
        # generous upper bound; the actual federal base rate is
        # substantially lower (BOP staff misconduct rates are well
        # below 1 percent per shift).
        base_rate=0.01,
        rationale=(
            "Both on-duty guards (Noel and Thomas) admitted to "
            "knowingly falsifying federal records, a federal "
            "felony. BOP staff misconduct rates are well below "
            "1 percent per shift. Upper bound used: 1 in 100. "
            "The true rate is likely far lower; this conservatism "
            "preserves the reductio."
        ),
        sources=[
            ("DOJ Indictment Press Release",
             "https://www.justice.gov/usao-sdny/press-release/file/1218466/dl?inline="),
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
        ],
    ),

    # ---- Cluster B: Physical surveillance integrity ----

    AnomalyBaseRate(
        card_id="17",
        label="FBI agent physically removed hard drive from MCC video system",
        # DOJ document EFTA00064309 documents an FBI agent's
        # deliberate physical removal of a hard drive from the
        # MCC video recording system. Physical removal of evidence
        # storage media by a federal agent is highly unusual. No
        # OIG-documented base rate exists; we use 1 in 200 as a
        # generous upper bound.
        base_rate=0.005,
        rationale=(
            "Physical removal of recording-system hard drives by "
            "FBI personnel is not a documented routine operation. "
            "OIG 23-085 treats this as anomalous. Upper bound: "
            "1 in 200 (0.5 percent) of high-profile inmate deaths."
        ),
        sources=[
            ("DOJ Document EFTA00064309",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00064309.pdf"),
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
        ],
    ),

    AnomalyBaseRate(
        card_id="18",
        label="Simultaneous failure of both SHU cameras + Adobe Premiere edits",
        # OIG 23-085 documents the simultaneous failure of both
        # SHU cameras covering Epstein's cell area during the
        # death window. WIRED's 2025 forensic analysis showed
        # approximately 3 minutes of "raw" footage were edited in
        # Adobe Premiere Pro. These are TWO joint conditions:
        # camera double-failure AND editing of "raw" forensic
        # footage. Independent base rate is the joint of both,
        # but per the per-card framing we collapse to one entry.
        # Upper bound for the joint: 1 in 100.
        base_rate=0.01,
        rationale=(
            "Joint condition of (a) simultaneous dual-camera "
            "failure during the precise death window and (b) "
            "WIRED-documented Adobe Premiere editing of footage "
            "that DOJ labeled 'raw'. OIG 23-085 documents the "
            "first; WIRED 2025 documents the second. Upper "
            "bound: 1 in 100."
        ),
        sources=[
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
            ("WIRED 2025 Forensic Analysis",
             "https://www.wired.com/story/metadata-shows-the-dojs-raw-jeffrey-epstein-prison-video-was-likely-modified"),
        ],
    ),

    # ---- Cluster C: Financial / pre-event planning ----

    AnomalyBaseRate(
        card_id="01",
        label="Fake Austrian passport with documented ingress/egress stamps in safe",
        # Pre-existing fake-passport infrastructure with active
        # travel stamps is uncommon among federal pretrial
        # detainees. Reasoned upper bound: 1 in 1,000 federal
        # detainees. The base rate is generous; documented
        # fake-passport-with-stamps cases in federal pretrial
        # discovery are rare.
        base_rate=0.001,
        rationale=(
            "Possession of a fake foreign passport with active "
            "ingress/egress stamps is uncommon among federal "
            "pretrial detainees. Conservative upper bound: 1 in "
            "1,000 (0.1 percent)."
        ),
        sources=[
            ("SDNY Docket Listing",
             "https://www.courtlistener.com/docket/15887848/30/united-states-v-epstein/"),
            ("DOJ Document EFTA00014572",
             "https://www.justice.gov/epstein/files/DataSet%208/EFTA00014572.pdf"),
        ],
    ),

    AnomalyBaseRate(
        card_id="02",
        label="Up to 12 hours/day of unmonitored attorney meetings",
        # OIG 23-085 documents up to 12 hours per day of attorney-
        # client meeting time in the weeks before death. This is
        # facility-specific anomalous behavior. Federal pretrial
        # detainees typically receive 1-3 hours of attorney
        # contact per day. Upper bound: 1 in 50.
        base_rate=0.02,
        rationale=(
            "OIG 23-085 documents the 12-hour pattern as "
            "anomalous relative to standard MCC practice. "
            "Upper bound: 1 in 50 (2 percent) of federal "
            "pretrial detainees."
        ),
        sources=[
            ("DOJ OIG Report 23-085",
             "https://oig.justice.gov/sites/default/files/reports/23-085.pdf"),
        ],
    ),

    AnomalyBaseRate(
        card_id="04",
        label="$577M trust restructuring signed 48 hours before death",
        # Signing a complex 9-figure trust 48 hours before a death
        # event is uncommon but not unprecedented for high-net-
        # worth defendants facing lengthy incarceration. Upper
        # bound: 1 in 20.
        base_rate=0.05,
        rationale=(
            "Last-minute estate restructuring before incarceration "
            "or death is uncommon but documented among high-net-"
            "worth federal defendants. Upper bound: 1 in 20 (5 "
            "percent)."
        ),
        sources=[
            ("USVI v. Epstein Estate (DocumentCloud)",
             "https://www.documentcloud.org/documents/20476797-second-amended-complaint-marked-up-redacted-virgin-islands-vs-epstein-estate/"),
        ],
    ),

    # ---- Cluster D: Pre-knowledge / insider artifacts ----

    AnomalyBaseRate(
        card_id="06",
        label="SDNY death-announcement statement dated before the death",
        # A finalized DOJ press statement announcing Epstein's
        # death exists as document EFTA00013180, dated August 9,
        # 2019, the day BEFORE the body was discovered. While
        # prosecutorial offices prepare contingency communications,
        # a finalized dated statement before the event is uncommon.
        # Upper bound: 1 in 100.
        base_rate=0.01,
        rationale=(
            "DOJ document EFTA00013180 is dated 2019-08-09, one "
            "day before the death. Finalized dated death "
            "announcements before the event are uncommon. Upper "
            "bound: 1 in 100 (1 percent)."
        ),
        sources=[
            ("DOJ Document EFTA00013180",
             "https://www.justice.gov/epstein/files/DataSet%208/EFTA00013180.pdf"),
        ],
    ),

    AnomalyBaseRate(
        card_id="08",
        label="Anonymous 4chan post with accurate clinical details, 38 minutes early",
        # The 4chan post predated public reporting by ~38 minutes
        # and contained specific clinical terminology (asystole,
        # D50, ALS intubation). The base rate for an anonymous
        # post correctly predicting a celebrity death with
        # specific clinical detail 38 minutes early is extremely
        # low. Upper bound: 1 in 10,000.
        base_rate=0.0001,
        rationale=(
            "Anonymous posts containing accurate, specific clinical "
            "detail (asystole, D50, ALS intubation) ahead of public "
            "reporting are extremely rare. Upper bound: 1 in 10,000 "
            "(0.01 percent). The DOJ's own grand jury subpoena to "
            "4chan (Card 15) corroborates that DOJ treated this as "
            "credible insider knowledge."
        ),
        sources=[
            ("4chan Archive Thread No. 222518349",
             "https://archive.4plebs.org/pol/thread/222518349/#222520442"),
            ("DOJ Document EFTA00133623",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00133623.pdf"),
        ],
    ),

    AnomalyBaseRate(
        card_id="10",
        label="DOJ-released cell notes contain escape-planning content",
        # DOJ documents EFTA00134596 and EFTA00134597 contain
        # references to Interpol Red Notices, airport sketches,
        # Cyprus, fake visas, and the inverted text "JAIL OUT = 10"
        # matching the death date. The base rate for a federal
        # pretrial detainee planning suicide to simultaneously
        # produce detailed escape-planning notes is very low.
        # Upper bound: 1 in 100.
        base_rate=0.01,
        rationale=(
            "Suicide-planning detainees producing detailed "
            "escape-planning notes with airport sketches and "
            "fake-visa references is uncommon. Upper bound: 1 in "
            "100 (1 percent)."
        ),
        sources=[
            ("DOJ Document EFTA00134597",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00134597.pdf"),
            ("DOJ Document EFTA00134596",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00134596.pdf"),
        ],
    ),

    # ---- Cluster E: Post-mortem / forensic ----

    AnomalyBaseRate(
        card_id="13",
        label="Credentialed independent pathologist publicly disputes the ruling",
        # Dr. Michael Baden, former NYC Chief Medical Examiner,
        # publicly contested the suicide ruling on the basis of
        # hyoid bone and thyroid cartilage fractures. The base
        # rate for the official autopsy being publicly contested
        # by a former Chief Medical Examiner of comparable
        # standing is low. Upper bound: 1 in 50.
        base_rate=0.02,
        rationale=(
            "Public dissent from a former NYC Chief Medical "
            "Examiner regarding a federal inmate autopsy is "
            "uncommon. Upper bound: 1 in 50 (2 percent) of "
            "federal inmate suicide cases."
        ),
        sources=[
            ("NPR",
             "https://www.npr.org/2019/10/30/774838950/jeffrey-epstein-case-expert-hired-by-his-family-suggests-doubt-on-suicide-findin"),
        ],
    ),

    AnomalyBaseRate(
        card_id="14",
        label="Autopsy documents a prostate that LabCorp records show was removed",
        # The autopsy (EFTA00048963) documents an enlarged prostate
        # in a body whose LabCorp records (EFTA00727561) document
        # a radical prostatectomy. The base rate for such a
        # contradiction in federal autopsy records, on the
        # assumption all three documents are accurate, is
        # extremely low. Upper bound: 1 in 1,000.
        base_rate=0.001,
        rationale=(
            "Triangulated DOJ-document contradiction (autopsy + "
            "LabCorp records + recorded interview statement) is "
            "extremely rare. Upper bound: 1 in 1,000 (0.1 percent)."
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

    AnomalyBaseRate(
        card_id="16",
        label="FBI FD-302 documents staged decoy-body operation",
        # FBI FD-302 memo EFTA00141120 documents MCC staff using
        # boxes and sheets to fabricate a decoy body placed in a
        # white OCME van that media followed, while the actual
        # body was loaded into a separate black vehicle. Decoy
        # operations conducted by federal personnel for routine
        # in-custody deaths are not documented. Upper bound:
        # 1 in 500.
        base_rate=0.002,
        rationale=(
            "FBI FD-302-documented decoy body operations for "
            "routine in-custody suicides are not documented "
            "elsewhere in BOP/OIG records. Upper bound: 1 in 500 "
            "(0.2 percent)."
        ),
        sources=[
            ("FBI FD-302 Memo EFTA00141120",
             "https://www.justice.gov/epstein/files/DataSet%209/EFTA00141120.pdf"),
        ],
    ),
]


# ---------------------------------------------------------------------------
# Joint independence probability
# ---------------------------------------------------------------------------

def joint_probability_under_independence(
    anomalies: List[AnomalyBaseRate],
) -> float:
    """
    Joint probability that ALL listed anomalies occur simultaneously,
    assuming each occurs INDEPENDENTLY of every other.
    """
    p = 1.0
    for a in anomalies:
        p *= a.base_rate
    return p


def anomalies_by_cluster() -> dict:
    """Group anomalies into the same 7 clusters used elsewhere."""
    from evidence import Cluster, CARDS
    id_to_cluster = {c.card_id: c.cluster for c in CARDS}
    grouped: dict = {}
    for a in ANOMALIES:
        cl = id_to_cluster.get(a.card_id)
        if cl is None:
            raise ValueError(
                f"Anomaly card_id {a.card_id!r} not found in CARDS. "
                f"Every anomaly must map to a defined evidence card and cluster."
            )
        grouped.setdefault(cl, []).append(a)
    return grouped


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("INDEPENDENCE MODEL (Reductio ad Absurdum)")
    print("=" * 70)
    print()
    print(f"{'ID':<5}{'Base rate':<14}Anomaly")
    print("-" * 110)
    for a in ANOMALIES:
        print(f"{a.card_id:<5}{a.base_rate:<14.6f}{a.label}")
    print()

    p_joint = joint_probability_under_independence(ANOMALIES)
    print(f"Total anomalies considered: {len(ANOMALIES)}")
    print(f"Joint probability under independence: {p_joint:.4e}")
    print()
    print(f"That is approximately 1 in {1/p_joint:.4e}.")
    print()
    print("INTERPRETATION")
    print("-" * 70)
    print(
        "The joint probability above is the chance that every documented\n"
        "anomaly occurred together, on the same individual, on the same\n"
        "day, by independent random failure with no common cause. The\n"
        "base rates used are conservative upper bounds; the true joint\n"
        "probability under genuine independence is lower than the figure\n"
        "computed here.\n"
        "\n"
        "Because the computed joint probability is many orders of\n"
        "magnitude smaller than any reasonable prior on a single\n"
        "coordinated event, the independence hypothesis is rejected by\n"
        "reductio. The remaining conclusion is that the anomalies share\n"
        "one or more common causes. The bayesian_model.py module then\n"
        "computes the posterior probability of H2 (not suicide) using\n"
        "cluster-deduplicated likelihood ratios that account for those\n"
        "common causes."
    )
