import pytest
import tiktoken

from bpe import BPETokenizer, merge, pair_counts

CORPUS = "the printer is jammed. the printer is out of paper. please reset the printer. " * 10


@pytest.fixture(scope="module")
def tok():
    return BPETokenizer().train(CORPUS, 40)


def test_merge_helper():
    assert merge([1, 2, 3, 1, 2], (1, 2), 99) == [99, 3, 99]
    assert pair_counts([1, 2, 1, 2])[(1, 2)] == 2


def test_round_trip_including_unicode(tok):
    for text in ["the printer", "naïve café ☕", "", "日本語のテキスト"]:
        assert tok.decode(tok.encode(text)) == text


def test_training_compresses_frequent_text(tok):
    text = "the printer is jammed"
    assert len(tok.encode(text)) < len(text.encode("utf-8")) / 2


def test_merges_create_longer_vocab_entries(tok):
    assert len(tok.merges) > 10
    assert max(len(v) for v in tok.vocab.values()) > 3


@pytest.fixture(scope="module")
def gpt2():
    return tiktoken.get_encoding("gpt2")


def test_tiktoken_round_trip_and_leading_space(gpt2):
    text = "Reset my password, please!"
    assert gpt2.decode(gpt2.encode(text)) == text
    assert gpt2.encode(" hello") != gpt2.encode("hello")
    assert len(gpt2.encode(" hello")) == 1


def test_tiktoken_rare_words_take_more_tokens(gpt2):
    assert len(gpt2.encode(" the")) == 1
    assert len(gpt2.encode(" antidisestablishmentarianism")) > 3
