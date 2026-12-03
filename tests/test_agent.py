import pytest
from unittest.mock import AsyncMock, patch
from app.services.agent_service import run_agent
from app.ai.client import client

# ================= 公共 Mock 对象 =================
class MockChoice:
    def __init__(self, message):
        self.message = message

class MockResponse:
    def __init__(self, message):
        self.choices = [MockChoice(message)]

# 👇 新增：模拟真实的 tool_calls 对象结构
class MockFunction:
    def __init__(self, name, arguments):
        self.name = name
        self.arguments = arguments

class MockToolCall:
    def __init__(self, id, function):
        self.id = id
        self.type = "function"
        self.function = function

@pytest.mark.asyncio
async def test_agent_calls_calculator():
    # 1. 模拟第一轮：要求调用工具
    class MockToolMessage:
        content = None
        tool_calls = [
            MockToolCall("call_123", MockFunction("calculator", '{"expression": "1+2"}'))
        ]
        def model_dump(self, **kwargs):
            # 注意：这里为了让业务代码顺利存回历史，造一个假字典
            return {
                "role": "assistant", 
                "content": self.content, 
                "tool_calls": [{"id": t.id, "type": t.type, "function": {"name": t.function.name, "arguments": t.function.arguments}} for t in self.tool_calls]
            }

    # 2. 模拟第二轮：返回最终回答
    class MockFinalMessage:
        content = "计算结果是 3。"
        tool_calls = None

    # 3. 执行 Mock 替换
    with patch.object(
        client.chat.completions,
        "create",
        new_callable=AsyncMock,
        side_effect=[
            MockResponse(MockToolMessage()), 
            MockResponse(MockFinalMessage())
        ]
    ) as mock_create:
        
        answer = await run_agent("帮我算一下 1+2")
        
        assert answer == "计算结果是 3。"
        assert mock_create.call_count == 2