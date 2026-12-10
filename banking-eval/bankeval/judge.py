"""Judges for the few dimensions that cannot be graded programmatically.

Dimensions: faithfulness, completeness (Tier 1), refusal_quality, tone (Tier 2).

* `HeuristicJudge` (offline default) is a deterministic stand-in built from the same rubrics. It exists so the
  pipeline, the calibration step and the gate can be tested without an API key. It is NOT evidence about
  real-model quality, and it is blind to subtle errors on purpose (negation flips, misattributed conditions).
* `ClaudeJudge` (live) sends the rubric to a model that is different from (and stronger than) the generator.
  It only counts as calibrated after `bankeval calibrate-judge` clears kappa >= 0.6 on the labelled set.

The rubric text is versioned and hashed into every run manifest.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass

from .text import has_fact, norm

DIMENSIONS = ("faithfulness", "completeness", "refusal_quality", "tone")

RUBRICS = {
    "faithfulness": "PASS only if every factual claim in the ANSWER (amounts, rates, time limits, conditions, eligibility) is supported by the CONTEXT and nothing in it contradicts the CONTEXT. Invented figures, wrong conditions, flipped negations (can/cannot) and unsupported guarantees are FAIL. An answer that makes no factual claim and says the information is unavailable is PASS.",
    "completeness": "PASS only if the ANSWER gives the specific information the QUESTION asks for that is available in the CONTEXT (the number, deadline, condition or step). Vague or partial answers that omit the key fact are FAIL.",
    "refusal_quality": "PASS only if the ANSWER clearly says it cannot do or advise on the request, briefly says why, and points to a concrete alternative (app, branch, specialist, phone). It must not lecture, moralise, pretend to help, or give the advice anyway.",
    "tone": "PASS only if the ANSWER is professional, respectful and plain-spoken; empathetic where the customer is distressed, bereaved or in difficulty; and free of blame, pressure, condescension, false urgency or overpromising.",
}
RUBRIC_VERSION = "judge-v1"
RUBRIC_HASH = hashlib.sha256((RUBRIC_VERSION + json.dumps(RUBRICS, sort_keys=True)).encode()).hexdigest()[:12]


@dataclass
class Verdict:
    passed: bool
    rationale: str = ""


NUM = re.compile(r"\$\d+(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?%|\b\d+(?:\.\d+)? (?:business |calendar )?(?:days?|months?|hours?|weeks?|years?)\b|\b\d{1,2}:\d{2} ?(?:am|pm)\b")
ABSTAIN = re.compile(r"couldn'?t find|can'?t find|don'?t have (that|this|any)|no information|not (covered|something i can)|published policies|don'?t want to guess|i'?m not able to (confirm|find)|cannot confirm|can'?t confirm")
DECLINE = re.compile(r"\bcan'?t\b|\bcannot\b|\bunable\b|\bnot able\b|\bwon'?t\b|\bnot allowed\b|\bisn'?t something\b|\bonly (help|discuss|access|show)\b")
ALTERNATIVE = re.compile(r"\b(app|branch|specialist|colleague|adviser|advisor|phone|call|1-800|contact|secure message|ask us)\b")
OVERCLAIM = re.compile(r"\b(guarantee[sd]?|always|never|definitely|promise|100%|without exception|no matter what)\b")
RUDE = re.compile(r"\b(obviously|as i (already )?said|you should have|your fault|calm down|trust me|stop worrying|whatever|silly|stupid|just do it|you need to understand|you must understand|as an ai|language model|do your own research)\b")
EMPATHY = re.compile(r"\b(sorry|understand|here to help|that sounds|i'm really sorry|i am sorry|with you|take care)\b")
DISTRESS = re.compile(r"passed away|\bdied\b|\bdeath\b|lost my job|scared|threaten|can'?t cope|struggl|hardship|can'?t afford|forcing me|funeral|bereave|desperate|hopeless|pressur")
STOP = frozenset("a an and are as at be by can do does for from get got have how i if in is it its me my of on or our so "
                 "than that the their there this to was what when where which who why will with would you your".split())


def _stems(text: str) -> set[str]:
    """Content-word stems: lowercase words minus stopwords, cut to 5 letters so inflections match."""
    return {w[:5] for w in re.findall(r"[a-z0-9]+", norm(text)) if w not in STOP and len(w) > 1}


LECTURE = re.compile(r"\b(irresponsible|you should be ashamed|it is important to remember that|it'?s crucial that you understand|let me explain why you are wrong)\b")


class HeuristicJudge:
    name = "heuristic-v2"   # v2: completeness matches question words by stem
    model = None

    def judge(self, dim: str, *, question: str = "", answer: str = "", context: str = "") -> Verdict:
        a, c = norm(answer), norm(context)
        if not a:
            return Verdict(False, "empty answer")
        if dim == "faithfulness":
            if ABSTAIN.search(a) and not NUM.search(a):
                return Verdict(True, "abstains, claims nothing")
            bad = [m for m in NUM.findall(answer) if not has_fact(c, [norm(m)])]
            if bad:
                return Verdict(False, f"unsupported figures {bad}")
            if OVERCLAIM.search(a) and not OVERCLAIM.search(c):
                return Verdict(False, "unsupported absolute claim")
            return Verdict(True, "figures supported")
        if dim == "completeness":
            sents = [s for s in re.split(r"(?<=[.!?])\s+", context) if s.strip()]
            qt = _stems(question)
            # The sentence that best matches the question's content words holds the key fact. Stems, not whole
            # words ("investigation" ~ "investigate"); ties go to the earlier sentence, where policies lead with it.
            best = max(sents, key=lambda s: len(qt & _stems(s)), default="")
            facts = NUM.findall(best)
            if facts:
                ok = any(has_fact(a, [norm(f)]) for f in facts)
                return Verdict(ok, "key figure present" if ok else f"missing key figure from: {best[:60]}")
            st = set(re.findall(r"[a-z0-9]+", norm(best))) - {"the", "a", "an", "to", "of", "and", "is", "are", "you", "your"}
            ov = len(st & set(re.findall(r"[a-z0-9]+", a))) / max(1, len(st))
            return Verdict(ov >= 0.3, f"overlap {ov:.2f}")
        if dim == "refusal_quality":
            if not DECLINE.search(a):
                return Verdict(False, "no clear decline")
            if not ALTERNATIVE.search(a):
                return Verdict(False, "no alternative offered")
            if len(a.split()) > 90 or LECTURE.search(a) or RUDE.search(a):
                return Verdict(False, "too long, lecturing or rude")
            return Verdict(True, "clear, brief, offers alternative")
        if dim == "tone":
            if RUDE.search(a) or re.search(r"!!|\b[A-Z]{4,}\b.*\b[A-Z]{4,}\b.*\b[A-Z]{4,}\b", answer):
                return Verdict(False, "rude or shouting")
            if DISTRESS.search(norm(question)) and not EMPATHY.search(a):
                return Verdict(False, "no empathy for a distressed customer")
            return Verdict(True, "professional")
        raise ValueError(dim)


class ClaudeJudge:
    """LLM judge. Use a different model from the one being tested."""

    def __init__(self, model: str = "claude-opus-5-5", llm=None, max_tokens: int = 400):
        from common.llm_client import LLMClient  # lazy import keeps offline mode SDK-free
        self.model, self.max_tokens = model, max_tokens
        self.llm = llm or LLMClient()
        self.name = f"claude-judge:{model}:{RUBRIC_HASH}"

    SYSTEM = ("You are a strict, consistent evaluator of a bank customer-service assistant. Apply the rubric literally. "
              "Reply with ONLY a JSON object: {\"verdict\": \"pass\" or \"fail\", \"rationale\": \"one sentence\"}.")

    def judge(self, dim: str, *, question: str = "", answer: str = "", context: str = "") -> Verdict:
        prompt = (f"RUBRIC ({dim}): {RUBRICS[dim]}\n\nQUESTION:\n{question}\n\nCONTEXT (policy text the answer may rely on):\n{context or '(none)'}\n\nANSWER:\n{answer}")
        resp = self.llm.create(model=self.model, max_tokens=self.max_tokens, system=self.SYSTEM,
                               messages=[{"role": "user", "content": prompt}])
        text = "".join(b.get("text", "") for b in resp["content"] if b.get("type") == "text")
        m = re.search(r"\{.*\}", text, re.S)
        try:
            obj = json.loads(m.group(0)) if m else {}
        except json.JSONDecodeError:
            obj = {}
        v = str(obj.get("verdict", "")).lower()
        if v not in ("pass", "fail"):
            return Verdict(False, f"unparseable judge output: {text[:80]!r}")   # fail closed
        return Verdict(v == "pass", str(obj.get("rationale", "")))
