"""Split the UI tests across CI jobs (AGENTBREEDER_UI_SHARD=K/N)."""

from __future__ import annotations

import re


def select_shard(items: list, spec: str) -> list:
    """Every N-th item, starting at the K-th, for "K/N": shards 1/N to N/N hold each item once."""
    match = re.fullmatch(r"([1-9][0-9]*)/([1-9][0-9]*)", spec)
    if not match or int(match[1]) > int(match[2]):
        raise ValueError(f"AGENTBREEDER_UI_SHARD must be K/N with 1 <= K <= N, not {spec!r}")
    return items[int(match[1]) - 1 :: int(match[2])]
