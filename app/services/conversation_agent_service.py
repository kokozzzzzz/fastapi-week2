from sqlalchemy.orm import Session
from redis.asyncio import Redis

from app.services.conversation_service import (
    get_recent_messages,
    save_message,
)

from app.services.agent_service import run_agent

from app.services.context_service import (
    build_conversation_messages,
)

from app.cache.chat_cache import save_cached_message

async def chat_with_agent(
    db: Session,
    redis: Redis,
    conversation_id: int,
    user_message: str,
) -> str:

    # 1. 构造历史上下文
    messages = await build_conversation_messages(
        db,
        redis,
        conversation_id,
        user_message,
    )

    # 2.分离历史消息和当前问题
    history = messages[:-1]

    # 3. 调用Agent
    answer = await run_agent(
        user_message=user_message,
        history=history,
    )

    # 4. 保存本轮用户问题
    save_message(
        db,
        conversation_id,
        "user",
        user_message,
    )

    # 5. 保存Agent最终回答
    save_message(
        db,
        conversation_id,
        "assistant",
        answer,
    )

    # 6. 更新Redis
    await save_cached_message(
        redis,
        conversation_id,
        "user",
        user_message,
    )

    await save_cached_message(
        redis,
        conversation_id,
        "assistant",
        answer,
    )

    return answer