from app.rag.embedding import embed_texts, embed_query


def test_embedding():

    texts = [
        "人工智能是计算机科学的重要分支。",
        "机器学习是人工智能的重要方向。",
    ]

    vectors = embed_texts(texts)

    assert len(vectors) == 2
    assert len(vectors[0]) == 512

    query_vector = embed_query("什么是人工智能？")

    assert len(query_vector) == 512