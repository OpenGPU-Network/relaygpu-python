"""Helpers for a Responses object (``run(model, input, endpoint="responses")``; port of src/responses.ts ``outputText``)."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

__all__ = ["output_text"]


def output_text(response: Mapping[str, Any]) -> str:
    """The text of a Responses object: every ``output_text`` part of its ``message`` items, joined in order (``""`` when
    there is none). Reasoning, tool calls and refusals are not text and are skipped."""
    parts: list[str] = []
    for item in response.get("output") or []:
        if not isinstance(item, Mapping) or item.get("type") != "message":
            continue
        for part in item.get("content") or []:
            if isinstance(part, Mapping) and part.get("type") == "output_text" and isinstance(part.get("text"), str):
                parts.append(part["text"])
    return "".join(parts)
