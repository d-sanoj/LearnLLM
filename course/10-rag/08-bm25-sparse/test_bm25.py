import math

import pytest
from rank_bm25 import BM25Okapi

from bm25 import BM25, tokenize

DOCS = [
    "the printer shows error e1047 when the tray is empty",
    "printer paper jams are usually caused by humidity",
    "reset the router to fix most network errors",
    "the coffee machine needs descaling every month",
]


def test_exact_score_by_hand() -> None:
    bm = BM25(["a b", "b c c"], k1=1.5, b=0.75)
    idf_c = math.log((2 - 1 + 0.5) / (1 + 0.5) + 1)
    norm = 1.5 * (1 - 0.75 + 0.75 * 3 / 2.5)
    assert bm.score("c", 1) == pytest.approx(idf_c * 2 * 2.5 / (2 + norm))
    assert bm.score("c", 0) == 0.0


def test_ranking_matches_rank_bm25() -> None:
    ours = BM25(DOCS)
    ref = BM25Okapi([tokenize(d) for d in DOCS], k1=1.5, b=0.75)
    for q in ["printer error", "network router", "coffee descaling monthly", "paper jams"]:
        ref_scores = ref.get_scores(tokenize(q))
        ours_top = ours.search(q, k=1)[0][0]
        assert ours_top == int(ref_scores.argmax())


def test_exact_identifier_found() -> None:
    assert BM25(DOCS).search("E1047")[0][0] == 0


def test_saturation() -> None:
    bm = BM25(["x", "x x", "x x x x x x x x", "y"])
    s1, s2, s8 = (bm.score("x", i) for i in range(3))
    assert s1 < s2 < s8
    assert (s8 - s2) < 3 * (s2 - s1) * 6
