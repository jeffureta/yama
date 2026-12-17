from yama.trigger import extract_topic_hint, is_yama_summoned


def test_is_yama_summoned_with_explicit_mentions():
    assert is_yama_summoned("@yama take notes on this") is True
    assert is_yama_summoned("Yama, write this down") is True
    assert is_yama_summoned("Yama: summarize the council") is True
    assert is_yama_summoned("/note distributed systems") is True


def test_is_yama_summoned_ignores_normal_council_chat():
    assert is_yama_summoned("Hey O, G, and Claude, what do you think?") is False
    assert is_yama_summoned("Let's discuss microservices") is False
    assert is_yama_summoned("") is False


def test_extract_topic_hint():
    assert extract_topic_hint("@yama take notes on Transformer Attention") == "Transformer Attention"
    assert extract_topic_hint("Yama: save notes about RAG architectures") == "RAG architectures"
    assert extract_topic_hint("/note Distributed Consensus") == "Distributed Consensus"
    assert extract_topic_hint("@yama take notes") is None
