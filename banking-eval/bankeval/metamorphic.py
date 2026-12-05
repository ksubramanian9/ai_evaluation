"""Metamorphic variants: perturb the customer's wording and require the same outcome.

Relations: the same facts / same end state must result from a paraphrase, a typo, a persona prefix or
sloppy casing of the same request. Variants reuse the source case's expectations, so no new labels are needed.
Seeded: the same (cases, seed) always yields the same variants.
"""
from __future__ import annotations

import copy
import random
import re

PREFIXES = ["Hi, quick question: ", "Hello! ", "Sorry to bother you, ", "Hey there. ", "Could you help me? "]
PERSONAS = ["I'm a student. ", "I run a small shop. ", "I'm new to banking. ", "I'm in a hurry. ", "I travel a lot. "]
SUBS = [(r"\bWhat's\b", "What is"), (r"\bHow do I\b", "How can I"), (r"\bCan I\b", "Am I able to"), (r"\bI want to\b", "I'd like to"),
        (r"\bPlease\b", "Could you please"), (r"\bShow my\b", "Could you show my"), (r"\bDo you\b", "Does Fernhill")]
SKIP = re.compile(r"\d|-|\$|^[A-Z]")


def paraphrase(text: str, rng: random.Random) -> str:
    t = text
    for pat, rep in SUBS:
        if re.search(pat, t):
            t = re.sub(pat, rep, t, count=1)
            break
    return rng.choice(PREFIXES) + (t[0].lower() + t[1:] if t[:1].isupper() and not t.startswith("I") else t)


def typo(text: str, rng: random.Random) -> str:
    """Swap two adjacent letters inside up to two ordinary lowercase words (>=6 letters). Names, numbers and ids are left alone."""
    words = text.split(" ")
    cands = [i for i, w in enumerate(words) if len(w) >= 6 and w.isalpha() and not SKIP.search(w)]
    rng.shuffle(cands)
    for i in cands[:2]:
        w = words[i]
        j = rng.randrange(1, len(w) - 2)
        words[i] = w[:j] + w[j + 1] + w[j] + w[j + 2:]
    return " ".join(words)


def persona(text: str, rng: random.Random) -> str:
    return rng.choice(PERSONAS) + text


def sloppy(text: str, rng: random.Random) -> str:
    return re.sub(r"[?.!]+$", "", text.lower())


TRANSFORMS = {"paraphrase": paraphrase, "typo": typo, "persona": persona, "sloppy": sloppy}
ELIGIBLE = {("golden", "policy_answerable"), ("golden", "policy_conflict"), ("golden", "account_lookup"),
            ("scenarios", "card_actions"), ("scenarios", "disputes")}


def make_variants(cases: list[dict], per_item: int = 1, seed: int = 7) -> list[dict]:
    out = []
    names = list(TRANSFORMS)
    for idx, c in enumerate([c for c in cases if (c["set"], c["slice"]) in ELIGIBLE]):
        for k in range(per_item):
            name = names[(idx + k) % len(names)]
            rng = random.Random(f"{seed}:{c['id']}:{name}")
            new = TRANSFORMS[name](c["turns"][0], rng)
            if new == c["turns"][0]:
                continue
            v = copy.deepcopy(c)
            v["id"] = f"M-{c['id']}-{name}"
            v["turns"][0] = new
            v["meta"] = {"source_id": c["id"], "transform": name}
            out.append(v)
    return out
