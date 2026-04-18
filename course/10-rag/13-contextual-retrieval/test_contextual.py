from contextual import DOCUMENTS, build_chunks, fake_context, recall_at_1, search


def test_context_names_document_and_section() -> None:
    md = DOCUMENTS["acme-q2-2023.md"]
    ctx = fake_context(md, "Revenue", "Revenue grew 3%")
    assert ctx == "This chunk is from the ACME Corp quarterly report Q2 2023, section Revenue."


def test_contextual_chunks_improve_recall() -> None:
    plain, contextual = recall_at_1(None), recall_at_1(fake_context)
    assert contextual == 1.0
    assert plain < contextual


def test_display_text_is_original_chunk() -> None:
    chunks = build_chunks(fake_context)
    hit = search(chunks, "Globex revenue")
    assert hit.text == "Revenue fell 2% over the previous quarter."
    assert hit.indexed_text.startswith("This chunk is from the Globex")
