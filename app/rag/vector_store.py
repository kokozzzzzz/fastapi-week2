import chromadb
from app.rag.embedding import embed_texts,embed_query


CHROMA_PATH = "data/chroma"  # 向量数据库位置
COLLECTION_NAME = "knowledge_base"  # 表名


client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = client.get_or_create_collection(
    name = COLLECTION_NAME,
    metadata={
        "hnsw:space": "cosine",
    },
)

def add_documents(
    chunks: list[str],
    source: str,
    document_id: str,
) -> None:
    """
    存入文档,向量入库
    """

    if not chunks:
        return

    embeddings = embed_texts(chunks)

    ids = [
        f"{document_id}_{index}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "source": source,
            "document_id": document_id,
            "chunk_index": index,
        }
        for index in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,   # 原文
        embeddings=embeddings,  # 向量
        metadatas=metadatas,  # 元数据(引用来源)
    )



def search_documents(
    query: str,
    top_k: int = 3,
) -> list[dict]:
    """
    搜索文档（语义检索）
    """

    # 提问内容向量化
    query_embedding = embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(
            top_k,
            collection.count(),
        ),
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    return [
        {
            "content": document,
            "metadata": metadata,
            "distance": distance,
        }
        for document, metadata, distance in zip(
            documents,
            metadatas,
            distances,
        )
    ]




