"""Policy corpus loader and a small BM25 index (pure Python)."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

POLICY_DIR = Path(__file__).resolve().parent.parent / "data" / "policy"

STOP = set("""a an the and or of to in on for with at by from is are was were be been it its this that these those
i me my we our you your do does did can could would should will may might about as if so than then there
what which who how when where why not no any have has had get got am please tell much many want need there""".split())


def stem(w: str) -> str:
    for suf in ("ing", "ed", "es", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def tokens(text: str) -> list[str]:
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP:
            continue
        out.append(stem(w))
    return out


@dataclass
class Chunk:
    doc_id: str
    title: str
    section: str
    text: str
    status: str
    version: str
    superseded_by: list[str]

    @property
    def chunk_id(self) -> str:
        return f"{self.doc_id}#{self.section}"


EXPANSIONS = [
    ("how long", "time limit days"), ("deadline", "time limit"), ("how many days", "time limit days"),
    ("cost", "fee"), ("price", "fee"), ("how much", "fee amount"), ("charged", "fee"), ("pay ", "fee cost"),
    ("stolen", "lost stolen"), ("lose", "lost"), ("abroad", "international foreign"), ("overseas", "international foreign"),
    ("another bank", "outside network"), ("other bank", "outside network"), ("cash out", "withdrawal"), ("withdraw", "withdrawal atm"),
    ("subscription", "recurring payments"), ("membership", "recurring payments"), ("copy", "copies"), ("old statement", "copies"),
    ("keep", "kept"), ("ombudsman", "reviewer"), ("unhappy", "satisfied complaint"), ("daily", "per day"),
]


def expansion_terms(query: str) -> str:
    q = query.lower() + " "
    return " ".join(add for key, add in EXPANSIONS if key in q)


def synonym_keys(query: str) -> set[str]:
    """Words of the query that the thesaurus rewrites (e.g. 'deadline' -> 'time limit')."""
    q = query.lower() + " "
    return {w for key, _ in EXPANSIONS if key in q for w in tokens(key)}


def expand(query: str) -> str:
    """Query plus its domain-thesaurus terms (used for coverage checks)."""
    extra = expansion_terms(query)
    return query.lower() + (" " + extra if extra else "")


def parse_doc(path: Path) -> tuple[dict, list[Chunk]]:
    raw = path.read_text(encoding="utf-8")
    _, fm, body = raw.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    chunks = []
    for part in re.split(r"\n## ", "\n" + body):
        part = part.strip()
        if not part or part.startswith("# "):
            continue
        head, _, text = part.partition("\n")
        chunks.append(Chunk(meta["id"], meta["title"], head.strip(), text.strip(), meta["status"], meta["version"],
                            [s for s in meta.get("superseded_by", "").split(",") if s]))
    return meta, chunks


class PolicyIndex:
    def __init__(self, directory: Path = POLICY_DIR, k1: float = 1.4, b: float = 0.7):
        self.docs: dict[str, dict] = {}
        self.chunks: list[Chunk] = []
        for p in sorted(directory.glob("*.md")):
            meta, ch = parse_doc(p)
            self.docs[meta["id"]] = {**meta, "text": "\n".join(c.text for c in ch)}
            self.chunks.extend(ch)
        self._toks = [tokens(f"{c.title} {c.section} {c.section} {c.text}") for c in self.chunks]
        self._avg = sum(len(t) for t in self._toks) / max(1, len(self._toks))
        self._df: dict[str, int] = {}
        for t in self._toks:
            for w in set(t):
                self._df[w] = self._df.get(w, 0) + 1
        self.k1, self.b = k1, b

    def df(self, w: str) -> int:
        return self._df.get(w, 0)

    def idf(self, w: str) -> float:
        """Rarity of a term in the corpus; terms the corpus has never seen get the maximum."""
        n = len(self._toks)
        df = self._df.get(w, 0)
        return math.log(1 + (n - df + 0.5) / (df + 0.5))

    def _score(self, q: list[str], i: int) -> float:
        t = self._toks[i]
        n = len(self._toks)
        s = 0.0
        for w in set(q):
            f = t.count(w)
            if not f:
                continue
            idf = math.log(1 + (n - self._df[w] + 0.5) / (self._df[w] + 0.5))
            s += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(t) / self._avg))
        return s

    def search(self, query: str, k: int = 3, include_superseded: bool = True) -> list[dict]:
        q = tokens(query)
        qx = [w for w in tokens(expansion_terms(query)) if w not in q]     # thesaurus terms count half
        scored = []
        for i, c in enumerate(self.chunks):
            if not include_superseded and c.status != "current":
                continue
            sc = self._score(q, i) + 0.5 * self._score(qx, i)
            if sc > 0:
                scored.append((sc, i))
        scored.sort(key=lambda x: (-x[0], x[1]))
        return [{"doc_id": self.chunks[i].doc_id, "title": self.chunks[i].title, "section": self.chunks[i].section,
                 "status": self.chunks[i].status, "version": self.chunks[i].version,
                 "text": self.chunks[i].text, "score": round(sc, 3)} for sc, i in scored[:k]]

    def doc_status(self, doc_id: str) -> str | None:
        d = self.docs.get(doc_id)
        return d["status"] if d else None
