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

class MockFunction:
    def __init__(self, name, arguments):
        self.name = name
        self.arguments = arguments

class MockToolCall:
    def __init__(self, id, function):
        self.id = id
        self.type = "function"
        self.function = function

def build_dump(tool_calls):
    if not tool_calls:
        return {"role": "assistant", "content": None}
    return {
        "role": "assistant", 
        "content": None, 
        "tool_calls": [{"id": t.id, "type": t.type, "function": {"name": t.function.name, "arguments": t.function.arguments}} for t in tool_calls]
    }


@pytest.mark.asyncio
async def test_agent_normal_greeting():
    """测试：普通问候（不调用工具）"""
    class MockMessage:
        content = "你好！我是AI助手，有什么可以帮你的？"
        tool_calls = None

    with patch.object(
        client.chat.completions, "create", 
        new_callable=AsyncMock, 
        return_value=MockResponse(MockMessage())
    ):
        answer = await run_agent("你好呀")
        assert "你好" in answer


@pytest.mark.asyncio
async def test_agent_tool_error_handling():
    """测试：模型调用工具，但工具执行失败（比如除零错误），Agent应能兜住"""
    class MockToolMessage:
        content = None
        tool_calls = [
            MockToolCall("call_1", MockFunction("calculator", '{"expression": "1/0"}'))
        ]
        def model_dump(self, **kwargs): 
            return build_dump(self.tool_calls)

    class MockFinalMessage:
        content = "抱歉，计算失败，因为除数不能为0。"
        tool_calls = None

    with patch.object(
        client.chat.completions, "create", 
        new_callable=AsyncMock,
        side_effect=[
            MockResponse(MockToolMessage()), 
            MockResponse(MockFinalMessage())
        ]
    ):
        answer = await run_agent("帮我算一下 1/0")
        assert "抱歉" in answer or "失败" in answer


@pytest.mark.asyncio
async def test_agent_infinite_loop_prevention():
    """测试：模型无限要求调用工具（死循环），Agent能否在达到最大次数时强行停止"""
    class MockLoopMessage:
        content = None
        tool_calls = [
            MockToolCall("call_loop", MockFunction("calculator", '{"expression": "1+1"}'))
        ]
        def model_dump(self, **kwargs): 
            return build_dump(self.tool_calls)

    with patch.object(
        client.chat.completions, "create", 
        new_callable=AsyncMock, 
        return_value=MockResponse(MockLoopMessage())
    ) as mock_create:
        answer = await run_agent("陷入死循环的问题")
        
        assert "次数超过限制" in answer
        assert mock_create.call_count == 5


@pytest.mark.asyncio
async def test_agent_api_crash():
    """测试：大模型 API 直接崩溃（网络断开、超时、欠费）"""
    with patch.object(
        client.chat.completions, "create", 
        new_callable=AsyncMock, 
        side_effect=Exception("Connection Timeout")
    ):
        with pytest.raises(Exception) as exc_info:
            await run_agent("你好")
        assert "Connection Timeout" in str(exc_info.value)