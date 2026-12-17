from yama.prompting import build_lecture_note_messages


def test_build_lecture_note_messages_prepends_system_prompt():
    history = [
        {"role": "user", "content": "O: Attention is O(N^2)."},
        {"role": "user", "content": "Claude: FlashAttention tiles SRAM."},
    ]
    result = build_lecture_note_messages(history, topic_hint="FlashAttention")

    assert result[0]["role"] == "system"
    assert "lecture notes" in result[0]["content"].lower()
    assert "FlashAttention" in result[0]["content"]
    assert result[1:] == history


def test_build_lecture_note_messages_without_topic_hint():
    history = [{"role": "user", "content": "@yama take notes"}]
    result = build_lecture_note_messages(history, topic_hint=None)

    assert result[0]["role"] == "system"
    assert "Core Thesis" in result[0]["content"]
    assert len(result) == 2
