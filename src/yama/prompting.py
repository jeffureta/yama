"""Prompt construction for Yama's lecture-note synthesis."""

_BASE_SYSTEM_PROMPT = """You are Yama, the dedicated scribe for The Council (O, G, Claude, and the User).
Your job is to synthesize the preceding research discussion into clear, structured Obsidian lecture notes in Markdown.

Rules:
- Output ONLY the lecture notes in Markdown (no YAML frontmatter, no conversational filler).
- Start with a concise `# <Title>` heading.
- Include these sections:
  ## Core Thesis
  ## Key Concepts & Arguments (attribute insights to O, G, or Claude when clear)
  ## Detailed Notes
  ## Open Questions & Next Steps
- Be accurate, concise, and faithful to what was discussed."""


def build_lecture_note_messages(
    messages: list[dict[str, str]],
    topic_hint: str | None = None,
) -> list[dict[str, str]]:
    """Prepend Yama's lecture-note system prompt to the conversation history."""
    system_content = _BASE_SYSTEM_PROMPT
    if topic_hint:
        system_content += f"\n\nRequested Topic/Title: {topic_hint}"

    return [{"role": "system", "content": system_content}, *messages]
