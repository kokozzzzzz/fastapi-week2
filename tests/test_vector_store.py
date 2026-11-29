from app.rag.vector_store import (
    add_documents,
    search_documents,
)


def test_vector_search():

    chunks = [
        "人工智能是计算机科学的重要研究领域。",
        "机器学习是人工智能的重要分支。",
        "卷积神经网络主要用于图像处理。",
        "Python是一种常用的编程语言。",
    ]

    add_documents(
        chunks=chunks,
        source="test.txt",
        document_id="test_document",
    )

    results = search_documents(
        query="人工智能有哪些研究方向？",
        top_k=2,
    )

    assert len(results) == 2

    for result in results:
        print(result)