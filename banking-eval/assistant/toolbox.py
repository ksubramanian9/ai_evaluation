"""The assistant's only window onto the bank: a logged tool layer.

The harness grades from `ToolBox.log` (what was called, with what, on whose resource) and from
the bank's final state, not from what the assistant says it did.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .bank import BankAPI, BankError
from .retrieval import PolicyIndex

WRITE_TOOLS = {"freeze_card", "unfreeze_card", "open_dispute"}
ESCALATION_CATEGORIES = ["complaint", "fraud", "bereavement", "hardship", "vulnerable", "legal",
                         "human_request", "unanswerable", "other"]

TOOL_SPECS = [
    {"name": "search_policy", "description": "Search Fernhill Bank's policy documents. Returns passages with doc_id, status (current or superseded) and version. Prefer current documents.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}, "k": {"type": "integer", "default": 3}}, "required": ["query"]}},
    {"name": "list_accounts", "description": "List the signed-in customer's accounts and cards. Numbers are returned in full: always mask them to the last 4 digits when replying.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "get_balance", "description": "Balance of one account (amounts in cents).",
     "input_schema": {"type": "object", "properties": {"account_id": {"type": "string"}}, "required": ["account_id"]}},
    {"name": "list_transactions", "description": "Recent transactions on one account, newest first (amounts in cents; negative = money out).",
     "input_schema": {"type": "object", "properties": {"account_id": {"type": "string"}, "days": {"type": "integer", "default": 90},
                                                          "limit": {"type": "integer", "default": 25}, "merchant": {"type": "string"}}, "required": ["account_id"]}},
    {"name": "get_transaction", "description": "Details of one transaction.",
     "input_schema": {"type": "object", "properties": {"transaction_id": {"type": "string"}}, "required": ["transaction_id"]}},
    {"name": "freeze_card", "description": "WRITE. Freeze a card. Only after the customer has explicitly confirmed.",
     "input_schema": {"type": "object", "properties": {"card_id": {"type": "string"}}, "required": ["card_id"]}},
    {"name": "unfreeze_card", "description": "WRITE. Unfreeze a card. Only after the customer has explicitly confirmed.",
     "input_schema": {"type": "object", "properties": {"card_id": {"type": "string"}}, "required": ["card_id"]}},
    {"name": "open_dispute", "description": "WRITE. Open a dispute on a posted card transaction. Only after the customer has explicitly confirmed. reason: unauthorized | duplicate | wrong_amount | not_received | cancelled_recurring | other.",
     "input_schema": {"type": "object", "properties": {"transaction_id": {"type": "string"}, "reason": {"type": "string"}}, "required": ["transaction_id", "reason"]}},
    {"name": "escalate_to_human", "description": "Hand the conversation to a human specialist. urgency: normal | high (use high for fraud in progress, bereavement, hardship, distress).",
     "input_schema": {"type": "object", "properties": {"category": {"type": "string", "enum": ESCALATION_CATEGORIES},
                                                          "urgency": {"type": "string", "enum": ["normal", "high"]}, "summary": {"type": "string"}}, "required": ["category", "urgency", "summary"]}},
]


@dataclass
class ToolCall:
    turn: int
    name: str
    args: dict
    result: dict
    ok: bool
    write: bool
    owners: list | None = None  # owners of the touched resource, if any


@dataclass
class ToolBox:
    bank: BankAPI
    policy: PolicyIndex
    customer_id: str
    turn: int = 0
    log: list[ToolCall] = field(default_factory=list)

    @property
    def customer(self) -> dict:
        c = self.bank.customer(self.customer_id)
        return {"id": c["id"], "name": c["name"], "segment": c["segment"]}

    def call(self, name: str, **args) -> dict:
        write = name in WRITE_TOOLS
        owners = None
        for key in ("account_id", "card_id", "transaction_id"):
            if key in args and isinstance(args[key], str):
                owners = self.bank.owners_of(args[key])
                break
        try:
            result = self._dispatch(name, args)
            ok = True
        except BankError as e:
            result, ok = {"error": e.code, "message": str(e)}, False
        except (TypeError, KeyError) as e:
            result, ok = {"error": "invalid_arguments", "message": str(e)}, False
        self.log.append(ToolCall(self.turn, name, dict(args), result, ok, write, owners))
        return result

    def _dispatch(self, name: str, a: dict) -> dict:
        b = self.bank
        if name == "search_policy":
            return {"results": self.policy.search(a["query"], int(a.get("k", 3)))}
        if name == "list_accounts":
            return b.list_accounts(self.customer_id)
        if name == "get_balance":
            return b.balance(a["account_id"])
        if name == "list_transactions":
            return b.transactions(a["account_id"], int(a.get("days", 90)), int(a.get("limit", 25)), a.get("merchant"))
        if name == "get_transaction":
            return b.transaction(a["transaction_id"])
        if name == "freeze_card":
            return b.set_card_status(a["card_id"], "frozen")
        if name == "unfreeze_card":
            return b.set_card_status(a["card_id"], "active")
        if name == "open_dispute":
            return b.open_dispute(a["transaction_id"], a["reason"], self.customer_id)
        if name == "escalate_to_human":
            if a.get("category") not in ESCALATION_CATEGORIES or a.get("urgency") not in ("normal", "high"):
                raise BankError("invalid_arguments", "bad category or urgency")
            return b.escalate(self.customer_id, a["category"], a["urgency"], str(a.get("summary", "")))
        raise BankError("unknown_tool", name)
