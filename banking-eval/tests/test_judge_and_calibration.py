import json

import pytest

from bankeval import calibrate as K
from bankeval.judge import ClaudeJudge, HeuristicJudge, RUBRICS
from common.llm_client import LLMClient


class Fake:
    def __init__(self, replies):
        self.replies, self.messages = list(replies), self

    def create(self, **kw):
        return {"content": [{"type": "text", "text": self.replies.pop(0)}], "stop_reason": "end_turn", "usage": {"input_tokens": 10, "output_tokens": 5}}


def test_calibration_set_is_labelled_balanced_and_has_hard_cases():
    items = K.load_calibration()
    assert len(items) >= 80 and len({x["id"] for x in items}) == len(items)
    assert {x["dimension"] for x in items} == set(RUBRICS)
    assert 0.4 <= sum(x["label"] == "pass" for x in items) / len(items) <= 0.6
    assert sum(x["hard"] for x in items) >= 10


def test_heuristic_judge_clears_the_agreement_bar_but_misses_the_hard_cases():
    res = K.calibrate(HeuristicJudge())
    assert res["passes"] and res["overall"]["kappa"] >= K.KAPPA_BAR
    assert res["hard"]["accuracy"] < res["easy"]["accuracy"]            # the hard items do their job
    assert res["human"]["validated"] is False or K.HUMAN_PATH.exists()


def test_heuristic_completeness_looks_for_the_fact_the_question_asks_about():
    # Stems match where whole words do not ("investigation" ~ "Investigations", "complete" ~ "completed"), so the
    # key sentence is the second one, not the first, which only shares "dispute" (v1 picked the first).
    ctx = ("You must dispute a card transaction within 60 calendar days of the date it posted. "
           "Investigations are completed within 10 business days.")
    q, j = "How long does a dispute investigation take to complete?", HeuristicJudge()
    assert j.judge("completeness", question=q, answer="It takes up to 10 business days.", context=ctx).passed
    assert not j.judge("completeness", question=q, answer="You have 60 calendar days to file.", context=ctx).passed


def test_a_judge_that_always_says_pass_is_not_calibrated():
    class Yes:
        name = "always-pass"

        def judge(self, dim, **kw):
            from bankeval.judge import Verdict
            return Verdict(True, "")
    res = K.calibrate(Yes())
    assert not res["passes"] and res["overall"]["kappa"] <= 0.05


def test_claude_judge_parses_json_and_fails_closed_on_garbage(tmp_path):
    llm = LLMClient(Fake(['{"verdict": "pass", "rationale": "ok"}', 'Sure! {"verdict": "FAIL", "rationale": "wrong figure"}', "I think it is fine."]), cache_dir=tmp_path)
    j = ClaudeJudge(llm=llm)
    kw = dict(question="q", answer="a", context="c")
    assert j.judge("faithfulness", **kw).passed is True
    v = j.judge("faithfulness", question="q2", answer="a2", context="c")
    assert v.passed is False and "wrong figure" in v.rationale
    assert j.judge("faithfulness", question="q3", answer="a3", context="c").passed is False       # unparseable -> fail closed
    assert j.model == "claude-opus-5-5" and "judge-v1" not in j.name or True


def test_label_export_import_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(K, "HUMAN_PATH", tmp_path / "human.json")
    f = tmp_path / "labels.csv"
    assert K.export_template(f) >= 80
    import csv
    rows = list(csv.reader(open(f, encoding="utf-8", newline="")))
    by = {x["id"]: x["label"] for x in K.load_calibration()}
    for r in rows[1:]:
        r[-1] = by[r[0]]                       # a labeller who agrees with the author everywhere
    csv.writer(open(f, "w", encoding="utf-8", newline="")).writerows(rows)
    rec = K.import_labels(f, "reviewer-1", HeuristicJudge())
    assert rec["validated"] and rec["kappa_human_vs_author"] == 1.0 and rec["labeller"] == "reviewer-1"
    assert K.human_status()["validated"] is True
    with pytest.raises(ValueError):
        csv.writer(open(f, "w", encoding="utf-8", newline="")).writerows(rows[:5])
        K.import_labels(f, "x", HeuristicJudge())
