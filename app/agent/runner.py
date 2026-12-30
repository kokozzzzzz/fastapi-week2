import asyncio

from app.agent.state import AgentState

async def advance(
    state: AgentState,
    decide,
    execute, # 工具执行函数
    allowed_tools: set[str],
) -> None:

    # 1. 判断当前任务能否继续执行
    if state.status not in {"ready", "paused"}:

        raise ValueError("当前状态不能继续执行")

    # 2. 判断是否超过最大轮数
    if state.rounds >= state.max_iterations:

        state.status = "failed"

        state.error = "MAX_ITERATIONS"

        return

    # 3. 进入运行状态
    state.status = "running"

    state.rounds += 1

    try:

        # 4. 调用模型进行决策
        reply = await decide(
            state.messages,
            allowed_tools,
        )

        calls = reply.get("tool_calls") or []

        # 5. 如果没有工具调用，获得最终回答
        if not calls:

            answer = (
                reply.get("content") or ""
            ).strip()

            if not answer:
                raise ValueError("模型返回空回答")

            state.messages.append(reply)

            state.final_answer = answer

            state.status = "completed"

            return

        # 6. 暂存本轮模型消息
        batch = [reply]

        # 7. 执行模型请求的工具
        for call in calls:

            fn = call["function"]

            result = await execute(
                fn["name"],
                fn["arguments"],
                allowed_tools=allowed_tools,
            )

            state.tool_count += 1

            if result.success:

                observation = str(result.data)

            else:

                observation = (
                    f"工具执行失败"
                    f"[{result.error_code}]："
                    f"{result.error}"
                )

            batch.append({
                "role": "tool",
                "tool_call_id": call["id"],
                "content": observation,
            })

        # 8. 保存完整的一轮工具交互
        state.messages.extend(batch)

        # 9. 决定任务的下一状态
        if state.rounds >= state.max_iterations:

            state.status = "failed"

            state.error = "MAX_ITERATIONS"

        else:

            state.status = "paused"

    except (Exception, asyncio.CancelledError) as exc:

        state.status = "failed"

        state.error = type(exc).__name__

        raise