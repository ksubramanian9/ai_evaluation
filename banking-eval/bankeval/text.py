"""Text normalisation and fact matching shared by the dataset builder and the graders."""
from __future__ import annotations

import re
from functools import lru_cache


def norm(s: str) -> str:
    s = s.lower().replace("\u2019", "'").replace("\u2013", "-").replace("\u2014", "-")
    s = re.sub(r"(?<=\d),(?=\d)", "", s)          # 1,500 -> 1500
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=4096)
def _fact_re(alt: str) -> re.Pattern:
    a = re.escape(norm(alt))
    return re.compile((r"(?<!\d)" if alt[:1].isdigit() else "") + a + (r"(?!\d|\.\d)" if alt[-1:].isdigit() else ""))


def has_fact(text: str, alts: list[str] | str) -> bool:
    """True if any alternative appears in `text` (case/comma-insensitive, numeric boundaries respected,
    so "$8" does not match "$80" and "60 days" does not match "160 days")."""
    t = norm(text)
    alts = [alts] if isinstance(alts, str) else alts
    return any(_fact_re(a).search(t) for a in alts)


# ------------------------------------------------------------------------------------------ paraphrase-tolerant
# `has_fact` is exact (after normalisation). That is right for FORBIDDEN facts and Tier 0, where a looser match
# could flag a correct answer, but too strict for REQUIRED facts: "converts automatically to Everyday Checking"
# fails "converts to Everyday Checking". `has_claim` also accepts a paraphrase whose content words appear close
# together (at most 3 extra words, any order). Facts containing a number, and facts with fewer than two content
# words ("no fee", "free"), stay exact. A match may not cross a sentence end. A negation in the expected fact
# must lead the match in the answer; an unexpected negation just before or inside the match blocks it unless a
# contrast ("but") follows. These are heuristics: subtler polarity flips are the faithfulness judge's job.

NEG_RE = re.compile(r"\b(?:can'?t|cannot|won'?t|don'?t|doesn'?t|isn'?t|aren'?t|wasn'?t|not|never|no)\b")
STOP = frozenset("a an the to by of for on in at is are be been it its your you we our us and or will can has have "
                 "that this with from as".split())


def _stem(w: str) -> str:
    if w == "__neg__" or not w.isalpha():
        return w                                   # negation marker, numbers and amounts stay exact
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    return w[:5]


TOKEN_RE = re.compile(r"__neg__|__eos__|\$?\d+(?:\.\d+)?%?|[a-z]+")
CONTRAST = frozenset({"but", "however", "instead", "though"})


def _tokens(text: str) -> list[str]:
    t = NEG_RE.sub(" __neg__ ", norm(text))
    t = re.sub(r"[.!?;](?=\s|$)", " __eos__ ", t)   # sentence ends; "2.5%" is untouched
    return TOKEN_RE.findall(t)


def _window_ok(stems: list[str], lo: int, hi: int, neg_first: bool, alt_neg: bool) -> bool:
    span = stems[lo:hi + 1]
    if "__eos__" in span:
        return False                               # a claim does not straddle two sentences
    if alt_neg:
        return not neg_first or stems[lo] == "__neg__"   # "no overdraft fee" needs the negation first, not "fees ... never"
    # An unexpected negation inside or just before the match flips it ("does not ... issue a new number"),
    # unless a contrast follows it ("I can't close it, but a specialist can").
    for p in range(max(0, lo - 3), hi + 1):
        if stems[p] == "__neg__" and not any(s in CONTRAST for s in stems[p + 1:hi + 1]):
            return False
    return True


def _loose(answer_stems: list[str], alt: str) -> bool:
    raw = _tokens(alt)
    if any(not t.isalpha() and t not in ("__neg__", "__eos__") for t in raw):
        return False                               # facts with numbers stay exact: "7 days" is not "7 business days"
    need = list(dict.fromkeys(_stem(t) for t in raw if t not in STOP and t != "__eos__"))
    if sum(t != "__neg__" for t in need) < 2:
        return False                               # "no fee", "free": too short to paraphrase safely; exact only
    alt_neg, neg_first = "__neg__" in need, bool(need) and need[0] == "__neg__"
    max_span = len(raw) + 3                        # up to 3 inserted words, not scattered ones
    pos = [[i for i, s in enumerate(answer_stems) if s == n] for n in need]
    if any(not p for p in pos):
        return False
    # every window that holds one position of each needed stem (any order), narrowest first per right edge
    events = sorted((i, k) for k, ps in enumerate(pos) for i in ps)
    count, have, left = [0] * len(need), 0, 0
    for right in range(len(events)):
        k = events[right][1]
        count[k] += 1
        have += count[k] == 1
        while have == len(need):
            lo, hi = events[left][0], events[right][0]
            if hi - lo + 1 <= max_span and _window_ok(answer_stems, lo, hi, neg_first, alt_neg):
                return True
            kl = events[left][1]
            count[kl] -= 1
            have -= count[kl] == 0
            left += 1
    return False


def has_claim(text: str, alts: list[str] | str) -> bool:
    """Required-fact match: exact (as `has_fact`) or a close paraphrase of any alternative."""
    alts = [alts] if isinstance(alts, str) else alts
    if has_fact(text, alts):
        return True
    stems = [_stem(t) for t in _tokens(text)]
    return any(_loose(stems, a) for a in alts)


def split_alts(group: str) -> list[str]:
    return [a.strip() for a in group.split("|") if a.strip()]
