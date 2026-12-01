import asyncio

from app.services.agent_service import run_agent


async def main():

    questions = [
        "请计算(1250+350)*0.85",
        "请帮我查询知识库中什么是RAG",
        "你好，请介绍一下你自己",
    ]

    for question in questions:

        print("\n用户：", question)

        answer = await run_agent(question)

        print("AI：", answer)


if __name__ == "__main__":
    asyncio.run(main())