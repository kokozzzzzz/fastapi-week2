from sqlalchemy.orm import Session

from app.services.conversation_service import (
    get_recent_messages,
    save_message,
)

from app.services.agent_service import run_agent


async def chat_with_agent(
    db: Session,
    conversation_id: int,
    user_message: str,
) -> str:

    # 1. 读取历史消息
    history_records = get_recent_messages(
        db,
        conversation_id,
        limit=20,
    )

    history = [
        {
            "role": item.role,
            "content": item.content,
        }
        for item in history_records
    ]

    # 2. 调用Agent
    answer = await run_agent(
        user_message=user_message,
        history=history,
    )

    # 3. 保存本轮用户问题
    save_message(
        db,
        conversation_id,
        "user",
        user_message,
    )

    # 4. 保存Agent最终回答
    save_message(
        db,
        conversation_id,
        "assistant",
        answer,
    )

    return answer