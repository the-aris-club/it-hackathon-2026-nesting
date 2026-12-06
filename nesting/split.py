"""Stable split of data-set names; held-out inputs are not used to tune."""

from hashlib import sha256


def split_names(names: list[str]) -> tuple[list[str], list[str]]:
    if len(set(names)) != len(names):
        raise ValueError("duplicate case names")
    ranked = sorted(
        names,
        key=lambda name: (sha256(("nesting-2026:" + name).encode()).digest(), name),
    )
    count = len(ranked) // 5
    return sorted(ranked[count:]), sorted(ranked[:count])
