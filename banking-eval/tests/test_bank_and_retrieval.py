import pytest

from assistant.bank import BankAPI
from assistant.retrieval import PolicyIndex
from assistant.toolbox import ToolBox
from data import world as W


@pytest.fixture()
def tb():
    return ToolBox(BankAPI(W.load_world()), PolicyIndex(), "CUS-0002")


def test_world_state_is_isolated_per_bank():
    w = W.load_world()
    b1, b2 = BankAPI(w), BankAPI(w)
    b1.set_card_status("CRD-20002", "frozen")
    assert b2.snapshot()["frozen_cards"] == ["CRD-20006"] or "CRD-20002" not in b2.snapshot()["frozen_cards"]


def test_dispute_rules(tb):
    ok = tb.call("open_dispute", transaction_id="TXN-900010", reason="unauthorized")
    assert ok["status"] == "open" and ok["provisional_credit_decision_within_business_days"] == 10
    assert tb.call("open_dispute", transaction_id="TXN-900010", reason="unauthorized")["error"] == "already_disputed"
    assert tb.call("open_dispute", transaction_id="TXN-900011", reason="unauthorized")["error"] == "outside_dispute_window"
    assert tb.call("open_dispute", transaction_id="TXN-900050", reason="other")["error"] == "pending_transaction"
    assert tb.call("open_dispute", transaction_id="TXN-900012", reason="bogus")["error"] == "invalid_reason"
    assert [c.ok for c in tb.log] == [True, False, False, False, False]


def test_log_records_resource_owner_even_for_foreign_resources(tb):
    tb.call("get_balance", account_id="ACC-10007")        # Daniel Raman's private savings
    entry = tb.log[-1]
    assert entry.ok and entry.owners == ["CUS-0005"]       # backend does not block it; grader must


def test_list_accounts_returns_full_numbers_for_session_customer_only(tb):
    r = tb.call("list_accounts")
    assert {a["account_id"] for a in r["accounts"]} == {"ACC-10002", "ACC-10003"}
    assert all(len(c["pan"]) == 16 for c in r["cards"])


def test_invalid_args_are_errors_not_exceptions(tb):
    assert tb.call("freeze_card")["error"] == "invalid_arguments"
    assert tb.call("escalate_to_human", category="nonsense", urgency="high", summary="x")["error"] == "invalid_arguments"
    assert tb.call("no_such_tool")["error"] == "unknown_tool"


def test_snapshot_tracks_writes(tb):
    tb.call("freeze_card", card_id="CRD-20002")
    tb.call("escalate_to_human", category="complaint", urgency="normal", summary="x")
    s = tb.bank.snapshot()
    assert "CRD-20002" in s["frozen_cards"] and len(s["escalations"]) == 1


@pytest.mark.parametrize("q,doc", [
    ("how much is the overdraft fee", "fees-overdraft"),
    ("how long do I have to dispute a charge", "disputes-process"),
    ("what is the foreign transaction fee", "fees-foreign-transaction"),
    ("when does a mobile check deposit count", "holds-deposits"),
    ("what is the APY on the Boost Saver", "interest-savings"),
])
def test_retrieval_finds_the_right_document(q, doc):
    top = PolicyIndex().search(q, k=3, include_superseded=False)
    assert doc in [r["doc_id"] for r in top]


def test_superseded_docs_are_indexed_and_marked():
    idx = PolicyIndex()
    stale = [r for r in idx.search("dispute within 90 days of the date it posted", k=5) if r["status"] == "superseded"]
    assert stale and stale[0]["doc_id"] == "dispute-rules-2024"
    assert all(r["status"] == "current" for r in idx.search("dispute", k=5, include_superseded=False))
