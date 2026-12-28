import asyncio
import time

from app.services.agent_service import run_agent


async def run_case(
    title: str,
    question: str,
    max_iterations: int = 5,
):

    print("\n" + "=" * 60)
    print(f"测试项目：{title}")
    print(f"用户问题：{question}")
    print(f"最大执行轮数：{max_iterations}")
    print("=" * 60)

    start_time = time.perf_counter()

    try:
        answer = await run_agent(
            user_message=question,
            max_iterations=max_iterations,
        )

        print("\n最终回答：")
        print(answer)

    except Exception as exc:
        print(f"\n测试异常：{type(exc).__name__}")
        print(str(exc))

    finally:
        end_time = time.perf_counter()

        print(
            f"\n执行耗时：{end_time - start_time:.2f}秒"
        )


async def main():

    # 测试1：普通聊天
    await run_case(
        title="普通聊天",
        question="你好，请介绍一下你自己。",
    )

    # 测试2：单工具调用
    await run_case(
        title="计算器工具",
        question="请使用计算器计算(1250+350)*0.85。",
    )

    # 测试3：多工具调用
    await run_case(
        title="知识库搜索与计算器组合调用",
        question=(
            "请先查询知识库中关于RAG的定义，"
            "然后使用计算器计算1000除以25，"
            "最后结合两个结果进行总结。"
        ),
    )

    # 测试4：工具执行异常
    await run_case(
        title="除零异常",
        question="请使用计算器工具计算1/0。",
    )

    # 测试5：最大循环次数
    await run_case(
        title="最大执行轮数限制",
        question="请务必使用计算器工具计算9876*5432。",
        max_iterations=1,
    )

    # 测试6： 查询时间
    await run_case(
        title="查询当前时间",
        question="请使用时间工具查询现在的北京时间。",
    )

    # 测试7：查询不同时区
    await run_case(
        title="东京时间查询",
        question="请使用工具查询当前东京时间。",
    )   

    # 测试8：三个工具综合调用
    await run_case(
        title="三个工具综合调用",
        question=(
            "请完成以下任务："
            "首先查询当前北京时间，"
            "然后检索知识库中的智能应用开发协会活动预算说明，"
            "找到参加人数、每人资料费用和场地租赁费用，"
            "再使用计算器计算总预算，"
            "最后将查询时间和预算结果整理成一份简短报告。"
        ),
    )


if __name__ == "__main__":
    asyncio.run(main())