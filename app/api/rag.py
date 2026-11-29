from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.schemas.rag import (
    RAGQueryRequest,
    RAGQueryResponse,
)

from app.rag.rag_service import (
    ingest_document,
    rag_answer,
)


router = APIRouter(
    prefix="/rag",
    tags=["RAG Knowledge Base"],
)


UPLOAD_DIR = Path("data/documents")

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


@router.post("/ingest")
async def upload_document(
    file: UploadFile = File(...),
):

    suffix = Path(file.filename or "").suffix.lower()

    if suffix not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="仅支持PDF和TXT文件",
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="文件不能为空",
        )

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="文件不能超过10MB",
        )

    filename = f"{uuid4().hex}{suffix}"

    file_path = UPLOAD_DIR / filename

    try:
        file_path.write_bytes(content)

        result = ingest_document(
            str(file_path)
        )

        return result

    except Exception as exc:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="文档处理失败",
        ) from exc


@router.post(
    "/query",
    response_model=RAGQueryResponse,
)
async def query_knowledge_base(
    data: RAGQueryRequest,
):

    try:
        result = await rag_answer(
            question=data.question,
            top_k=data.top_k,
        )

        return result

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="知识库问答失败",
        ) from exc