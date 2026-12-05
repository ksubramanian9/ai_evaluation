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


def split_alts(group: str) -> list[str]:
    return [a.strip() for a in group.split("|") if a.strip()]
