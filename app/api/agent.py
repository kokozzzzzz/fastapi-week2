from fastapi import APIRouter, HTTPException

from app.schemas.agent import (
    AgentRequest,
    AgentResponse,
)

from app.services.agent_service import run_agent


router = APIRouter(
    prefix="/ai/agent",
    tags=["AI Agent"],
)


@router.post(
    "/chat",
    response_model=AgentResponse,
)
async def agent_chat(data: AgentRequest):

    try:

        answer = await run_agent(
            user_message=data.message,
        )

        return AgentResponse(
            answer=answer,
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail="Agent执行失败",
        ) from exc