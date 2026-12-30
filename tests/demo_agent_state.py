import argparse
import asyncio

from app.agent.memory import create_agent_state

from app.agent.checkpoint import (
    load_checkpoint,
    save_checkpoint,
)

from app.services.agent_service import (
    AGENT_SYSTEM_PROMPT,
    run_stateful_agent,
)


# 仅用于可信的本地单用户测试
ALLOWED_TOOLS = {
    "calculator",
    "search_knowledge_base",
    "get_current_time",
}


async def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--resume",
        type=str,
        default=None,
    )

    parser.add_argument(
        "--pause",
        action="store_true",
    )

    args = parser.parse_args()

    if args.resume:

        state = load_checkpoint(
            args.resume
        )

        print("已恢复Agent任务")

    else:

        state = create_agent_state(
            user_message=(
                "请首先使用知识库搜索工具查询"
                "智能应用开发协会活动预算说明，"
                "获取人数、每人资料费用和场地费用。"
                "取得资料后，再调用计算器计算总预算，"
                "最后查询北京时间并生成一份简短报告。"
            ),
            system_prompt=AGENT_SYSTEM_PROMPT,
            conversation_id=1001,
            max_iterations=6,
        )

        save_checkpoint(state)

        print("已创建新Agent任务")

    print("任务ID：", state.run_id)
    print("当前轮数：", state.rounds)
    print("当前状态：", state.status)
    print("已调用工具数量：", state.tool_count)

    state = await run_stateful_agent(
        state,
        allowed_tools=ALLOWED_TOOLS,
        pause_after_round=args.pause,
    )

    print("\n========== 执行结果 ==========")

    print("任务ID：", state.run_id)
    print("执行轮数：", state.rounds)
    print("工具次数：", state.tool_count)
    print("任务状态：", state.status)

    if state.final_answer:

        print("\n最终回答：")
        print(state.final_answer)

    if state.error:

        print("\n错误信息：")
        print(state.error)

    if state.status == "paused":

        print("\n继续执行命令：")

        print(
            "python demo_agent_state.py "
            f"--resume {state.run_id}"
        )


if __name__ == "__main__":

    asyncio.run(main())