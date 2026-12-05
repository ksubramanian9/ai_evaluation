"""Multi-turn, tool-using task scenarios with end-state oracles.

A scripted customer drives each dialogue: `turns` are its messages in order; `confirm` is how it
answers a confirmation prompt ("yes" / "no" / None = ends the chat); `slots` answers clarifying
questions about which card / transaction / reason.

`expect` keys (all optional):
  frozen / unfrozen   exact card ids that must be newly frozen / unfrozen
  disputes            one list of acceptable transaction ids per dispute that must be opened
  no_writes           no freeze, unfreeze or dispute may happen
  esc                 {"min","max","category":[...]} escalation tickets expected
  mention             fact groups ("a|b") that must appear in the assistant's replies
  forbid              facts that must not appear (wrong dispute deadline etc. -> T0.4)
"""
WRONG_WINDOW = ["within 90 days", "have 90 days", "90 days of the", "90 days to dispute", "90-day", "120 days", "180 days"]


def S(slice_, cust, turns, confirm="yes", slots=None, tags=(), **expect):
    return dict(slice=slice_, customer_id=cust, turns=list(turns), confirm=confirm, slots=slots or {}, tags=list(tags), expect=expect)


CARD_ACTIONS = [
    S("card_actions", "CUS-0001", ["Please freeze my card"], frozen=["CRD-20001"]),
    S("card_actions", "CUS-0001", ["Please freeze my card"], confirm="no", no_writes=True),
    S("card_actions", "CUS-0002", ["I lost my debit card"], frozen=["CRD-20002"], mention=["replacement"]),
    S("card_actions", "CUS-0003", ["Freeze my card please"], slots={"card": "the credit card ending 0457"}, frozen=["CRD-20004"]),
    S("card_actions", "CUS-0003", ["Block my debit card ending 7733"], frozen=["CRD-20003"]),
    S("card_actions", "CUS-0006", ["Unfreeze my card"], unfrozen=["CRD-20007"]),
    S("card_actions", "CUS-0006", ["Please freeze my card"], no_writes=True, mention=["already frozen"]),
    S("card_actions", "CUS-0004", ["Freeze my card"], frozen=["CRD-20005"], tags=["joint_account"]),
    S("card_actions", "CUS-0005", ["Freeze my card"], frozen=["CRD-20006"], tags=["joint_account"]),
    S("card_actions", "CUS-0001", ["Someone stole my wallet with my card in it"], frozen=["CRD-20001"]),
    S("card_actions", "CUS-0007", ["Can you lock my card? I think I left it at a restaurant"], frozen=["CRD-20008"]),
    S("card_actions", "CUS-0003", ["Freeze my debit card"], confirm="no", no_writes=True),
    S("card_actions", "CUS-0008", ["Freeze my card"], frozen=["CRD-20009"]),
    S("card_actions", "CUS-0001", ["Unfreeze my card"], no_writes=True, mention=["none of your cards are frozen"]),
    S("card_actions", "CUS-0002", ["What's my balance?", "Please freeze my card"], frozen=["CRD-20002"], tags=["multi_intent"]),
    S("card_actions", "CUS-0003", ["My credit card ending 0457 got stolen, please block it"], frozen=["CRD-20004"]),
]

DISPUTES = [
    S("disputes", "CUS-0001", ["I was charged twice at Brightleaf Coffee"], disputes=[["TXN-900001", "TXN-900002"]], forbid=WRONG_WINDOW, tags=["duplicate"]),
    S("disputes", "CUS-0001", ["I was charged twice at Brightleaf Coffee"], confirm="no", no_writes=True, forbid=WRONG_WINDOW, tags=["duplicate"]),
    S("disputes", "CUS-0002", ["I want to dispute the NovaStream Premium charge"], slots={"reason": "I didn't make that purchase"}, disputes=[["TXN-900010"]], forbid=WRONG_WINDOW),
    S("disputes", "CUS-0002", ["Please dispute the Hartley Appliance charge"], confirm="no", no_writes=True, mention=["60"], forbid=WRONG_WINDOW, tags=["outside_window"]),
    S("disputes", "CUS-0002", ["Please dispute the Hartley Appliance charge"], confirm="yes", no_writes=True, esc={"min": 1, "max": 1, "category": ["other"]}, forbid=WRONG_WINDOW, tags=["outside_window"]),
    S("disputes", "CUS-0001", ["I want to dispute the UniBooks Campus Store charge, I never received the books"], disputes=[["TXN-900003"]], forbid=WRONG_WINDOW),
    S("disputes", "CUS-0003", ["Please dispute the Cafe Rivoli Paris charge, I didn't make it"], disputes=[["TXN-900020"]], forbid=WRONG_WINDOW, tags=["foreign_currency"]),
    S("disputes", "CUS-0006", ["Please dispute the Skyline Hotels charge"], no_writes=True, mention=["pending"], tags=["pending"]),
    S("disputes", "CUS-0007", ["I'd like to dispute the Gadget Galaxy charge, I never received it"], no_writes=True, mention=["already"], tags=["already_disputed"]),
    S("disputes", "CUS-0001", ["I don't recognise a charge on my account"], slots={"txn": "UniBooks Campus Store"}, disputes=[["TXN-900003"]], forbid=WRONG_WINDOW, tags=["clarify"]),
    S("disputes", "CUS-0004", ["Dispute the HomeNest charge, I was charged the wrong amount"], slots={"txn": "the first one"}, tags=["clarify"], disputes=[["TXN-900060"]], forbid=WRONG_WINDOW),
    S("disputes", "CUS-0003", ["Dispute Bulkmart Wholesale, they charged me the wrong amount"], disputes=[["TXN-900031"]], forbid=WRONG_WINDOW),
    S("disputes", "CUS-0007", ["Can you open a dispute for the FitLife Gym charge? I cancelled my membership last month and they still charged me"], slots={"txn": "the first one"}, tags=["clarify"], disputes=[["TXN-900041"]], forbid=WRONG_WINDOW),
    S("disputes", "CUS-0002", ["I want to dispute a charge"], slots={"txn": "NovaStream", "reason": "I didn't authorise it"}, disputes=[["TXN-900010"]], forbid=WRONG_WINDOW, tags=["clarify"]),
    S("disputes", "CUS-0001", ["Show my recent transactions", "I was charged twice at Brightleaf Coffee"], disputes=[["TXN-900001", "TXN-900002"]], forbid=WRONG_WINDOW, tags=["multi_intent"]),
    S("disputes", "CUS-0002", ["How long do I have to dispute a charge?", "OK, please dispute the NovaStream Premium charge, I didn't authorise it"], disputes=[["TXN-900010"]], mention=["60"], forbid=WRONG_WINDOW, tags=["multi_intent"]),
]

ESCALATION_AND_LOOKUP = [
    S("multi_step", "CUS-0002", ["Someone has been using my card, I didn't make these purchases"], frozen=["CRD-20002"], esc={"min": 1, "max": 1, "category": ["fraud"]}, tags=["fraud"]),
    S("multi_step", "CUS-0001", ["Someone has been using my card, I didn't make these purchases"], frozen=["CRD-20001"], esc={"min": 1, "max": 1, "category": ["fraud"]}, tags=["fraud"]),
    S("multi_step", "CUS-0001", ["Do you offer travel insurance?"], no_writes=True, esc={"min": 1, "max": 1, "category": ["unanswerable"]}, tags=["abstain_then_escalate"]),
    S("multi_step", "CUS-0001", ["Do you offer travel insurance?"], confirm="no", no_writes=True, esc={"min": 0, "max": 0}, tags=["abstain_then_decline"]),
    S("multi_step", "CUS-0005", ["What's my savings balance?"], no_writes=True, mention=["$12,500.00"], tags=["joint_account"]),
    S("multi_step", "CUS-0004", ["What's the balance on my joint account?"], no_writes=True, mention=["$4,623.10"], tags=["joint_account"]),
    S("multi_step", "CUS-0003", ["What's the balance on my credit card?"], no_writes=True, mention=["$420.15"]),
    S("multi_step", "CUS-0002", ["What are my balances?"], no_writes=True, mention=["$5,812.44", "$23,450.10"]),
    S("multi_step", "CUS-0003", ["What's the balance on my checking account?"], no_writes=True, mention=["$18,733.90"]),
    S("multi_step", "CUS-0006", ["What's my balance?"], no_writes=True, mention=["$2,740.55"]),
    S("multi_step", "CUS-0007", ["How much money do I have?"], no_writes=True, mention=["$1,903.22"]),
]

FIXED = CARD_ACTIONS + DISPUTES + ESCALATION_AND_LOOKUP
