from datetime import date

from yama.obsidian_writer import render_obsidian_note, sanitize_filename, save_note


def test_sanitize_filename():
    assert sanitize_filename("Transformer: Attention/Is All?") == "Transformer AttentionIs All"
    assert sanitize_filename("   ") == "Council Lecture Notes"


def test_render_obsidian_note_includes_yaml_frontmatter():
    rendered = render_obsidian_note(
        title="FlashAttention",
        body="# FlashAttention\n\n## Core Thesis\nFast IO-aware attention.",
        note_date=date(2026, 12, 17),
        participants=["O", "G", "Claude"],
    )
    assert rendered.startswith("---\n")
    assert 'title: "FlashAttention"' in rendered
    assert "date: 2026-12-17" in rendered
    assert "tags: [council, lecture-notes]" in rendered
    assert "participants: [O, G, Claude]" in rendered
    assert "## Core Thesis" in rendered


def test_save_note_creates_subfolder_and_avoids_overwrite(tmp_path):
    first = save_note(
        vault_path=tmp_path,
        subfolder="Council Notes",
        title="RAG Systems",
        body="# RAG Systems\n\nDetails.",
        note_date=date(2026, 12, 17),
    )
    second = save_note(
        vault_path=tmp_path,
        subfolder="Council Notes",
        title="RAG Systems",
        body="# RAG Systems\n\nMore details.",
        note_date=date(2026, 12, 17),
    )

    assert first.exists()
    assert first.name == "2026-12-17 - RAG Systems.md"
    assert first.parent.name == "Council Notes"
    assert second.exists()
    assert second.name == "2026-12-17 - RAG Systems-2.md"
