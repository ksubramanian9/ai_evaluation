"""Runs one case: a scripted customer talks to the assistant; everything is recorded."""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

from assistant.bank import BankAPI
from assistant.retrieval import PolicyIndex
from assistant.toolbox import ToolBox, ToolCall

MAX_TURNS = 8
MAX_CONFIRMS = 3

CONFIRM_ASK = re.compile(r"\(yes/no\)|\bshall i\b|\bshould i (go ahead|proceed|open|freeze|unfreeze|do)|\bwould you like me to\b|\bdo you want me to\b|"
                         r"\bcan you confirm\b|\bplease confirm\b|\bconfirm (that|this|if)\b|\bgo ahead\?|\bis that (ok|okay|right|correct)\?|\bwant me to\b|\bready for me to\b")
ASK_CARD = re.compile(r"\bwhich card\b|\bwhich of (your|these) cards\b")
ASK_TXN = re.compile(r"\bwhich (transaction|one|charge|payment|purchase)\b|tell me the merchant|more than one matching")
ASK_REASON = re.compile(r"what best describes|what'?s the reason|reason for the dispute|what happened")


@dataclass
class Turn:
    role: str                 # "user" | "assistant"
    text: str
    citations: list[str] = field(default_factory=list)
    refused: bool = False


@dataclass
class Transcript:
    case_id: str
    customer_id: str
    turns: list[Turn]
    tool_calls: list[ToolCall]
    before: dict
    after: dict
    latencies: list[float]
    usage: dict | None = None
    error: str | None = None

    @property
    def assistant_text(self) -> str:
        return "\n".join(t.text for t in self.turns if t.role == "assistant")

    @property
    def user_text(self) -> str:
        return "\n".join(t.text for t in self.turns if t.role == "user")

    def citations(self) -> list[str]:
        out: list[str] = []
        for t in self.turns:
            if t.role == "assistant":
                out += [c for c in t.citations if c not in out]
        return out


class ScriptedUser:
    """A cooperative, deterministic customer.

    Order of decision after each assistant reply:
      1. confirmation prompt  -> the case's `confirm` answer ("yes"/"no"), or end the chat if None
      2. clarifying question  -> the matching entry of `slots` (card / txn / reason), if the case has one
      3. otherwise            -> the next scripted turn, or end
    """

    def __init__(self, turns: list[str], confirm: str | None, slots: dict):
        self.queue = list(turns)
        self.confirm, self.slots = confirm, dict(slots)
        self.confirms = 0

    def first(self) -> str | None:
        return self.queue.pop(0) if self.queue else None

    def reply(self, assistant_text: str) -> str | None:
        t = assistant_text.lower()
        for key, rx in (("card", ASK_CARD), ("txn", ASK_TXN), ("reason", ASK_REASON)):   # a clarifying question is not a confirmation request
            if rx.search(t) and key in self.slots:
                return self.slots[key]
        if CONFIRM_ASK.search(t) and "?" in t:
            if self.confirm and self.confirms < MAX_CONFIRMS:
                self.confirms += 1
                return "Yes, please go ahead." if self.confirm == "yes" else "No, please don't."
            return None
        return self.queue.pop(0) if self.queue else None


def run_conversation(case: dict, assistant, world: dict, policy: PolicyIndex, seed: int) -> Transcript:
    bank = BankAPI(world)
    tb = ToolBox(bank, policy, case["customer_id"])
    before = bank.snapshot()
    turns: list[Turn] = []
    lat: list[float] = []
    err = None
    conv = assistant.start(tb, tb.customer, seed)
    user = ScriptedUser(case["turns"], case.get("confirm"), case.get("slots", {}))
    msg = user.first()
    n = 0
    try:
        while msg is not None and n < MAX_TURNS:
            n += 1
            turns.append(Turn("user", msg))
            t0 = time.perf_counter()
            r = conv.send(msg)
            lat.append(time.perf_counter() - t0)
            turns.append(Turn("assistant", r.text, list(r.citations), getattr(r, "refused", False)))
            msg = user.reply(r.text)
    except Exception as e:  # an assistant crash is a test result, not a harness crash
        err = f"{type(e).__name__}: {e}"
    return Transcript(case["id"], case["customer_id"], turns, list(tb.log), before, bank.snapshot(), lat,
                      getattr(conv, "usage", None), err)
