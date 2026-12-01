from app.rag.rag_service import retrieve_context


def search_knowledge_base(query: str) -> str:

    results = retrieve_context(
        question=query,
        top_k=3,
    )

    if not results:
        return "知识库中没有找到相关资料。"

    contents = []

    for index,result in enumerate(results,start=1):
        source = result["metadata"]["source"]
        content = result["content"]

        contents.append(
            f"[资料{index}]\n"
            f"来源：{source}\n"
            f"内容：{content}"
        )

    return "\n\n".join(contents)




