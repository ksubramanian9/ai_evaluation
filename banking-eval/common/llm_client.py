"""Thin, cached wrapper around the Anthropic Messages API.

* `LLMClient.create(**kwargs)` returns a plain dict (`content`, `stop_reason`, `usage`, `model`).
* Responses are cached on disk by a hash of the request, so reruns are free and reproducible, and
  a live run can be replayed offline. Set `cache_dir=None` to disable.
* The SDK is imported lazily, and any object with `.messages.create(**kwargs)` can be injected, so
  tests never need the network or the `anthropic` package.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

# $ per million tokens (input, output). Cached 2026-11; re-check before trusting cost numbers.
PRICES = {"claude-sonnet-5-5": (2.0, 10.0), "claude-opus-5-5": (4.0, 20.0), "claude-haiku-5-5": (0.10, 0.50)}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    pi, po = PRICES.get(model, (0.0, 0.0))
    return (input_tokens * pi + output_tokens * po) / 1_000_000


def _plain(resp) -> dict:
    if isinstance(resp, dict):
        return resp
    if hasattr(resp, "model_dump"):
        return resp.model_dump(mode="json", exclude_none=True)
    raise TypeError(f"cannot convert {type(resp)} to dict")


class LLMClient:
    def __init__(self, client=None, cache_dir: str | Path | None = "results/cache"):
        self._client = client
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.calls = 0       # real API calls
        self.cache_hits = 0

    @property
    def client(self):
        if self._client is None:
            try:
                import anthropic  # noqa: PLC0415
            except ImportError as e:  # pragma: no cover
                raise RuntimeError("live mode needs `pip install anthropic` and ANTHROPIC_API_KEY (or `ant auth login`)") from e
            self._client = anthropic.Anthropic()
        return self._client

    @staticmethod
    def key(kwargs: dict, cache_tag: str | None = None) -> str:
        payload = kwargs if cache_tag is None else {"__cache_tag": cache_tag, **kwargs}
        blob = json.dumps(payload, sort_keys=True, default=str, ensure_ascii=False)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:32]

    def create(self, *, cache_tag: str | None = None, **kwargs) -> dict:
        """Send a Messages request, or replay it from the cache.

        `cache_tag` namespaces the cache without being sent to the API. Callers that make the same request on
        purpose and need independent samples (repeats of a conversation, for pass^k) must pass a tag that differs
        per sample; otherwise every sample after the first is a replay and run-to-run variance is invisible.
        """
        k = self.key(kwargs, cache_tag)
        path = self.cache_dir / f"{k}.json" if self.cache_dir else None
        if path and path.exists():
            self.cache_hits += 1
            return json.loads(path.read_text(encoding="utf-8"))
        resp = _plain(self.client.messages.create(**kwargs))
        self.calls += 1
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")
        return resp
