from pathlib import Path

from app.rag.document_loader import load_document


def test_load_txt():

    path = Path("data/documents/AI学习资料.txt")

    text = load_document(str(path))

    assert len(text) > 0
    assert "人工智能" in text
    print(text[:500])


def test_load_pdf():
    path = Path("data/documents/实验3任务书.pdf")
    
    if not path.exists():
        import pytest
        pytest.skip("该 pdf 不存在，跳过测试")
        
    text = load_document(str(path))

    assert len(text) > 0

    print(text[:500])