from pathlib import Path
import hashlib

from app.rag.document_loader import load_document
from app.rag.text_splitter import split_text
from app.rag.vector_store import add_documents,search_documents

from app.ai.client import generate_answer
from app.ai.prompts import RAG_SYSTEM_PROMPT


def ingest_document(file_path: str) -> dict:
    """
    添加文档到向量库
    """

    path = Path(file_path)

    # 1. 加载文档
    text = load_document(str(path))

    if not text.strip():
        raise ValueError("文档没有可提取的文本")

    # 2. 切分文档
    chunks = split_text(
        text,
        chunk_size=500,
        overlap=100,
    )

    if not chunks:
        raise ValueError("文档切分结果为空")

    # 3. 根据文件内容生成稳定ID
    document_hash = hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()

    document_id = document_hash[:16]

    # 4. 保存到向量数据库
    add_documents(
        chunks=chunks,
        source=path.name,
        document_id=document_id,
    )

    return {
        "filename": path.name,
        "document_id": document_id,
        "chunk_count": len(chunks),
    }


def retrieve_context(
    question: str,
    top_k: int = 3,
) -> list[dict]:
    """
    检索问题
    """

    return search_documents(
        query=question,
        top_k=top_k,
    )


async def rag_answer(
    question: str,
    top_k: int = 3,
) -> dict:
    """
    得到rag回复内容
    """

    # 1.检索相关文档
    results = retrieve_context(
        question,
        top_k=top_k,
    )

    # 2.组合参考资料
    contexts = []

    for index, result in enumerate(results, start=1):

        source = result["metadata"]["source"]
        content = result["content"]

        contexts.append(
            f"[资料{index}]\n"
            f"来源：{source}\n"
            f"内容：{content}"
        )

    context_text = "\n\n".join(contexts)

    # 3.构造Messages
    messages = [
        {
            "role": "system",
            "content": RAG_SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": (
                f"参考资料：\n{context_text}\n\n"
                f"用户问题：{question}"
            ),
        },
    ]
    

    # 4.调用DeepSeek
    answer = await generate_answer(messages)

    # 5.返回答案和来源
    return {
        "answer": answer,
        "sources": [
            {
                "source": result["metadata"]["source"],
                "chunk_index": result["metadata"]["chunk_index"],
                "content": result["content"],
                "distance": result["distance"],
            }
            for result in results
        ],
    }



