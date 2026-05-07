"""Extract @username handles from comment body text."""

import re

_MENTION_PATTERN = re.compile(r"@([a-zA-Z0-9_-]+)")


def extract_mention_handles(text: str) -> list[str]:
    """Return unique handles in first-occurrence order (case-insensitive dedupe)."""
    seen: set[str] = set()
    ordered: list[str] = []
    for match in _MENTION_PATTERN.finditer(text):
        raw = match.group(1)
        key = raw.lower()
        if key not in seen:
            seen.add(key)
            ordered.append(raw)
    return ordered
