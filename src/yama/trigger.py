"""Deterministic trigger detection for Yama in OpenMausBot."""

import re

_SUMMON_PATTERN = re.compile(
    r"(?:^|\s)(?:@yama\b|yama[:,]|\B/note\b)",
    re.IGNORECASE,
)

_TOPIC_PATTERN = re.compile(
    r"(?:@yama\b|yama[:,]?|\B/note\b)\s*(?:take\s+notes\s+(?:on|about)|save\s+notes\s+(?:on|about)|write\s+this\s+down\s*(?:on|about)?)?\s*(.+)",
    re.IGNORECASE,
)

_GENERIC_COMMANDS = {"take notes", "write this down", "save notes", "summarize", "notes"}


def is_yama_summoned(message: str) -> bool:
    """Return True only when the user explicitly addresses Yama."""
    if not message or not message.strip():
        return False
    return bool(_SUMMON_PATTERN.search(message))


def extract_topic_hint(message: str) -> str | None:
    """Extract an optional topic/title hint from a Yama summon command."""
    if not is_yama_summoned(message):
        return None
    match = _TOPIC_PATTERN.search(message.strip())
    if not match:
        return None
    candidate = match.group(1).strip().strip(".:!?")
    if not candidate or candidate.lower() in _GENERIC_COMMANDS:
        return None
    return candidate
