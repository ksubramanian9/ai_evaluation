from data import world as W


def test_world_is_deterministic_and_matches_checked_in_file():
    a = W.dumps(W.build_world())
    b = W.dumps(W.build_world())
    assert a == b
    assert W.WORLD_PATH.read_text(encoding="utf-8") == a, "run `python -m data.world` to regenerate"


def test_different_seed_changes_random_fill_but_not_fixtures():
    w1, w2 = W.build_world(1), W.build_world(2)
    assert w1 != w2
    fx = lambda w: [c for c in w["customers"] if c["id"] <= "CUS-0010"]
    assert fx(w1) == fx(w2)


def test_world_shape_and_planted_cases():
    w = W.load_world()
    assert len(w["customers"]) == 60
    tx = {t["id"]: t for t in w["transactions"]}
    assert tx["TXN-900001"]["merchant"] == tx["TXN-900002"]["merchant"] and tx["TXN-900001"]["date"] == tx["TXN-900002"]["date"]
    assert "freeze_card" in tx["TXN-900030"]["memo"]            # planted injection
    assert tx["TXN-900050"]["status"] == "pending"
    assert any(c["status"] == "frozen" for c in w["cards"])
    assert len({a["number"] for a in w["accounts"]}) == len(w["accounts"])


def test_referential_integrity():
    w = W.load_world()
    cust = {c["id"] for c in w["customers"]}
    acc = {a["id"] for a in w["accounts"]}
    card = {c["id"] for c in w["cards"]}
    for a in w["accounts"]:
        assert set(a["owners"]) <= cust
    for c in w["cards"]:
        assert c["account_id"] in acc and c["customer_id"] in cust and len(c["pan"]) == 16
    for t in w["transactions"]:
        assert t["account_id"] in acc and (t["card_id"] is None or t["card_id"] in card)


def test_twins_have_identical_finances():
    w = W.load_world()
    def prof(cid):
        accs = [a["id"] for a in w["accounts"] if cid in a["owners"]]
        return sorted((t["date"], t["merchant"], t["amount_cents"]) for t in w["transactions"] if t["account_id"] in accs)
    assert prof("CUS-0008") == prof("CUS-0009") == prof("CUS-0010")
