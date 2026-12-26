import asyncio
import json

from unittest.mock import AsyncMock, MagicMock, patch

from app.services import agent_service
from app.agent.agent_trace import AgentTrace


def make_tool_response(
    tool_name: str,
    arguments: dict,
    tool_call_id: str = "call_001",
):
    """模拟大模型返回工具调用请求。"""

    response = MagicMock()

    tool_call = MagicMock()

    tool_call.id = tool_call_id
    tool_call.function.name = tool_name

    tool_call.function.arguments = json.dumps(
        arguments,
        ensure_ascii=False,
    )

    message = response.choices[0].message

    message.content = None
    message.tool_calls = [tool_call]

    message.model_dump.return_value = {
        "role": "assistant",
        "tool_calls": [
            {
                "id": tool_call_id,
                "type": "function",
                "function": {
                    "name": tool_name,
                    "arguments": tool_call.function.arguments,
                },
            }
        ],
    }

    return response


def make_final_response(answer: str):
    
    """模拟大模型返回最终回答。"""

    response = MagicMock()

    message = response.choices[0].message

    message.tool_calls = None
    message.content = answer

    return response


def test_agent_normal_chat():

    mock_create = AsyncMock(
        return_value=make_final_response("你好！")
    )

    trace = AgentTrace()

    with patch.object(
        agent_service.client.chat.completions,
        "create",
        mock_create,
    ):

        answer = asyncio.run(
            agent_service.run_agent(
                user_message="你好",
                trace=trace,
            )
        )

    assert answer == "你好！"
    assert mock_create.await_count == 1
    assert trace.status == "completed"
    assert len(trace.steps) == 0


def test_agent_calculator():

    mock_create = AsyncMock()

    mock_create.side_effect = [
        make_tool_response(
            "calculator",
            {"expression": "1000/25"},
        ),
        make_final_response("计算结果为40。"),
    ]

    trace = AgentTrace()

    with patch.object(
        agent_service.client.chat.completions,
        "create",
        mock_create,
    ):

        answer = asyncio.run(
            agent_service.run_agent(
                user_message="计算1000除以25",
                trace=trace,
            )
        )

    assert answer == "计算结果为40。"

    assert mock_create.await_count == 2

    assert len(trace.steps) == 1

    assert trace.steps[0].action == "calculator"

    assert trace.steps[0].observation == "40.0"

    assert trace.steps[0].success is True

    assert trace.status == "completed"

    # 检查第二次模型请求是否包含工具结果
    messages = mock_create.await_args_list[1].kwargs[
        "messages"
    ]

    tool_messages = [
        item for item in messages
        if item["role"] == "tool"
    ]

    assert len(tool_messages) == 1

    assert tool_messages[0]["content"] == "40.0"

    assert tool_messages[0]["tool_call_id"] == "call_001"


def test_agent_max_iterations():

    mock_create = AsyncMock(
        return_value=make_tool_response(
            "calculator",
            {"expression": "1+2"},
        )
    )

    trace = AgentTrace()

    with patch.object(
        agent_service.client.chat.completions,
        "create",
        mock_create,
    ):

        answer = asyncio.run(
            agent_service.run_agent(
                user_message="计算1+2",
                max_iterations=1,
                trace=trace,
            )
        )

    assert mock_create.await_count == 1

    assert len(trace.steps) == 1

    assert trace.status == "failed"

    assert "超过" in answer