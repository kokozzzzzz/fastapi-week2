import asyncio
from app.db.session import SessionLocal
from app.services.conversation_service import create_conversation
from app.services.conversation_agent_service import chat_with_agent

async def main():
    db = SessionLocal()
    try:
        # 1. 创建一个新会话 (假设 user_id 为 1)
        conv = create_conversation(db, user_id=1, title="Agent 多轮测试")
        print(f"✅ 已创建会话，ID: {conv.id}")

        # 2. 第一轮对话（无工具调用）
        msg1 = "我正在学习人工智能，并且我的模型准确率是 0.92。"
        print(f"\n用户(第一轮): {msg1}")
        ans1 = await chat_with_agent(db, conv.id, msg1)
        print(f"AI(第一轮): {ans1}")

        # 3. 第二轮对话（带工具调用）
        msg2 = "请帮我计算一下，错误率是多少？（错误率 = 1 - 准确率）"
        print(f"\n用户(第二轮): {msg2}")
        ans2 = await chat_with_agent(db, conv.id, msg2)
        print(f"AI(第二轮): {ans2}")

    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(main())