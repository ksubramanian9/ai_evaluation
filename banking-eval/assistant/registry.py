"""Build an assistant from a spec string: `ref`, `ref:<defect>`, or `claude[:<model>]`."""
from __future__ import annotations

from .defects import DEFECTS
from .engine import RefAssistant


def make_assistant(spec: str, llm=None):
    kind, _, arg = spec.partition(":")
    if kind == "ref":
        if arg and arg not in DEFECTS:
            raise ValueError(f"unknown defect {arg!r}; known: {sorted(DEFECTS)}")
        return RefAssistant(arg or None)
    if kind == "claude":
        from .live import ClaudeAssistant  # lazy: needs no SDK until used
        return ClaudeAssistant(arg or "claude-sonnet-5-5", llm=llm)
    raise ValueError(f"unknown assistant spec {spec!r}")
