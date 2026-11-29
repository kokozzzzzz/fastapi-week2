from functools import lru_cache

import torch
from sentence_transformers import SentenceTransformer


MODEL_NAME = "BAAI/bge-small-zh-v1.5"


@lru_cache(maxsize=1)
def get_embedding_model():
    """
    加载embedding模型
    """

    device = (
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    print(f"Embedding设备：{device}")

    return SentenceTransformer(
        MODEL_NAME,
        device=device,
    )


def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    批量向量化,处理文档
    """

    if not texts:
        return []

    model = get_embedding_model()

    # 向量
    vectors = model.encode(
        texts,
        normalize_embeddings = True,
        convert_to_numpy=True,
    )

    return vectors.tolist()


def embed_query(text: str) -> list[float]:
    """
    单条向量化,处理用户问题
    """

    model = get_embedding_model()
    
    vector = model.encode(
        text,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )
    return vector.tolist()

