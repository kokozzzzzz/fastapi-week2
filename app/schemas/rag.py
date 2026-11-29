from pydantic import BaseModel, Field


# RAG 请求类
class RAGQueryRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=4000,
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
    )


# RAG 响应类
class RAGQueryResponse(BaseModel):
    answer: str
    sources: list[dict]