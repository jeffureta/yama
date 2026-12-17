"""Obsidian Markdown note formatting and collision-safe file writing."""

from datetime import date
from pathlib import Path
import re

_UNSAFE_CHARS = re.compile(r'[\\/:*?"<>|]')


def sanitize_filename(title: str) -> str:
    """Remove filesystem-unsafe characters and normalize whitespace."""
    cleaned = _UNSAFE_CHARS.sub("", title)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:100] if cleaned else "Council Lecture Notes"


def render_obsidian_note(
    title: str,
    body: str,
    note_date: date,
    participants: list[str] | None = None,
) -> str:
    """Render a Markdown note with Obsidian YAML frontmatter."""
    who = ", ".join(participants or ["O", "G", "Claude"])
    escaped_title = title.replace('"', '\\"')
    frontmatter = (
        "---\n"
        f'title: "{escaped_title}"\n'
        f"date: {note_date.isoformat()}\n"
        "tags: [council, lecture-notes]\n"
        f"participants: [{who}]\n"
        "---\n\n"
    )
    return frontmatter + body.lstrip()


def save_note(
    vault_path: Path,
    subfolder: str,
    title: str,
    body: str,
    note_date: date | None = None,
    participants: list[str] | None = None,
) -> Path:
    """Save a structured lecture note into the Obsidian vault without overwriting."""
    target_date = note_date or date.today()
    target_dir = vault_path / subfolder if subfolder else vault_path
    target_dir.mkdir(parents=True, exist_ok=True)

    safe_title = sanitize_filename(title)
    base_name = f"{target_date.isoformat()} - {safe_title}"
    candidate = target_dir / f"{base_name}.md"
    counter = 2
    while candidate.exists():
        candidate = target_dir / f"{base_name}-{counter}.md"
        counter += 1

    content = render_obsidian_note(
        title=safe_title,
        body=body,
        note_date=target_date,
        participants=participants,
    )
    candidate.write_text(content, encoding="utf-8")
    return candidate
