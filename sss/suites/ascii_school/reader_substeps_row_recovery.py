"""Registered continuation of the two layout branches beyond 196,608 updates."""

from .reader_substeps_row_order import ARMS, ENDS, INITIAL_WINDOW, STEP, Window, check

PLAN = "deaeace00feed5720354e11f3552bfe199077c13bc71562adaa612d6288761a7"
RECOVERY = Window(ENDS[-1], tuple(ENDS[-1]+i*STEP for i in range(1, 5)), PLAN)
BLOCKS = ENDS+RECOVERY.ends

# Checkpoint and model identities in the six verified rows-*-196608 reports.
ANCHORS = {
    (7612, "fixed"): (
        "985ebc92b6863c975323be2cc07dba6f264517f3ef4b22dec23d45738bdc6505",
        "4d8e9744e047bee3378581f3a7f037c279391899bc901fcd809068ed6947a7be",
    ),
    (7612, "varying"): (
        "f50b1df333ec7b8b0c4d5c8b5a7e5638c6aa3eda9fecfbc15100516299f73b46",
        "7ec0d1d4f0f5bbfd4196322969621393a48ee7e29bffeb4091d0abbec076a2cc",
    ),
    (7613, "fixed"): (
        "e02c6b4dc0f423972642b27ace2dfe90e3a93150bcf74c87f3aebfacf11abf36",
        "6a096378cdf5c97e8aee62b8bbd24d691a57d59a7317571dffa0e5ba0ee74789",
    ),
    (7613, "varying"): (
        "e4b983f6296421ba81753edf1d6697cc0f156b700ba6501846211bdd651642df",
        "ee1577c8ea3f93f63ba59c32a42faec438ef3c98c8b736c76f2abd74d525a605",
    ),
    (7614, "fixed"): (
        "23b060c0a98ab2e9ee95ce8b2835f99c489ee88ca86d7ebb0ab46ce7c37ac901",
        "889b5327b4ff3e1a44a19c95a9e09147430aa3322088f32df1b6a975192b84b4",
    ),
    (7614, "varying"): (
        "4be0e1566fef6a1bca42cd658a8f2af1965d95da0257e9060d9818263b672db7",
        "08873ead24ff1f53613194030483775960de182b9b86516552701eb235211832",
    ),
}


def window(end):
    check(type(end) is int and end in BLOCKS, "Unknown row-order block")
    return INITIAL_WINDOW if end in ENDS else RECOVERY


def manifest(seed, arm, end):
    return window(end).manifest(seed, arm, end)


def require_anchor(seed, arm, end, parent):
    """Bind later resumes too, even when their direct parent is beyond the fork."""
    check(arm in ARMS[1:] and end in RECOVERY.ends, "Unknown recovery branch")
    pin, model = ANCHORS[seed, arm]
    history = parent["design"]["lag_parents"]+[parent["sha256"]]
    depth = RECOVERY.ends.index(end)+1
    check(len(history) >= depth and history[-depth] == pin, "Different 196608 checkpoint")
    if depth == 1:
        check(parent["rows"][-1]["model"] == model, "Different 196608 model")
