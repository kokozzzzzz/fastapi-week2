from app.agent.state import AgentState


def create_agent_state(
    user_message: str,
    system_prompt: str,
    history: list[dict] | None = None,
    conversation_id: int | None = None,
    max_iterations: int = 5,
) -> AgentState:
    '''创建agent_state'''

    messages = [
        {
            "role": "system",
            "content": system_prompt,
        }
    ]

    # 恢复普通聊天历史
    if history:

        for item in history:

            if item.get("role") in {
                "user",
                "assistant",
            } and not item.get("tool_calls"):

                content = item.get("content")

                if isinstance(content, str):

                    messages.append({
                        "role": item["role"],
                        "content": content,
                    })


    # 添加本轮用户问题
    messages.append({
        "role": "user",
        "content": user_message,
    })

    return AgentState(
        conversation_id=conversation_id,
        messages=messages,
        max_iterations=max_iterations,
    )
