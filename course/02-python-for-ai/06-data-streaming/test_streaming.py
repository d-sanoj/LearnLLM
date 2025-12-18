import pytest

from streaming import in_batches, read_file, read_jsonl, where, write_jsonl


def test_read_skips_blank_lines():
    assert list(read_jsonl(['{"a": 1}', "", "  ", '{"a": 2}'])) == [{"a": 1}, {"a": 2}]


def test_bad_json_reports_line_number():
    with pytest.raises(ValueError, match="line 2"):
        list(read_jsonl(['{"a": 1}', "{oops"]))


def test_reading_is_lazy():
    lines = iter(['{"a": 1}', "{this would fail"])
    first = next(read_jsonl(lines))
    assert first == {"a": 1}  # the invalid second line was never parsed


def test_filter_and_batch():
    records = [{"n": i} for i in range(7)]
    even = where(records, lambda r: r["n"] % 2 == 0)
    assert list(in_batches(even, 3)) == [[{"n": 0}, {"n": 2}, {"n": 4}], [{"n": 6}]]
    with pytest.raises(ValueError):
        list(in_batches(records, 0))


def test_file_round_trip_with_unicode(tmp_path):
    path = tmp_path / "data.jsonl"
    assert write_jsonl(path, [{"text": "café"}, {"text": "naïve"}]) == 2
    assert "café" in path.read_text(encoding="utf-8")
    assert [r["text"] for r in read_file(path)] == ["café", "naïve"]
