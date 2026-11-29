import pytest

from app.rag import rag_service


def test_ingest_document(tmp_path, monkeypatch):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "人工智能是计算机科学的重要分支。" * 50,
        encoding="utf-8",
    )

    captured = {}

    def fake_add_documents(chunks, source, document_id):
        captured["chunks"] = chunks
        captured["source"] = source
        captured["document_id"] = document_id

    monkeypatch.setattr(
        rag_service,
        "add_documents",
        fake_add_documents,
    )

    result = rag_service.ingest_document(str(file_path))

    assert result["filename"] == "sample.txt"
    assert result["chunk_count"] > 1
    assert result["chunk_count"] == len(captured["chunks"])
    assert captured["source"] == "sample.txt"
    assert len(captured["document_id"]) == 16


def test_ingest_empty_document_raises(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("   \n", encoding="utf-8")

    with pytest.raises(ValueError, match="文档没有可提取的文本"):
        rag_service.ingest_document(str(file_path))
