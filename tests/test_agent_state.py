import asyncio

import pytest

from unittest.mock import AsyncMock

from pydantic import ValidationError

from app.agent.state import AgentState
from app.agent.memory import create_agent_state
from app.agent.runner import advance

from app.tools.base import ToolResult


def test_initial_state():

    state = AgentState(messages=[])

    assert state.status == "ready"

    assert state.rounds == 0

    assert state.tool_count == 0

    assert state.final_answer is None


def test_unique_run_id():

    state1 = AgentState(messages=[])

    state2 = AgentState(messages=[])

    assert state1.run_id != state2.run_id


def test_invalid_status():

    with pytest.raises(ValidationError):

        AgentState(
            messages=[],
            status="unknown",
        )


def test_create_agent_state():

    state = create_agent_state(
        user_message="计算1+2",
        system_prompt="你是AI助手",
        conversation_id=1001,
    )

    assert state.conversation_id == 1001

    assert len(state.messages) == 2

    assert state.messages[0]["role"] == "system"

    assert state.messages[1]["content"] == "计算1+2"


def test_agent_completed():

    state = AgentState(messages=[])

    decide = AsyncMock(
        return_value={
            "role": "assistant",
            "content": "你好！",
        }
    )

    execute = AsyncMock()

    asyncio.run(
        advance(
            state,
            decide,
            execute,
            {"calculator"},
        )
    )

    assert state.status == "completed"

    assert state.final_answer == "你好！"

    assert state.rounds == 1

    execute.assert_not_awaited()


def test_completed_state_cannot_run():

    state = AgentState(
        messages=[],
        status="completed",
        final_answer="任务已完成",
    )

    with pytest.raises(ValueError):

        asyncio.run(
            advance(
                state,
                AsyncMock(),
                AsyncMock(),
                set(),
            )
        )


def test_max_iterations():

    state = AgentState(
        messages=[],
        max_iterations=1,
    )

    decide = AsyncMock(
        return_value={
            "role": "assistant",
            "tool_calls": [
                {
                    "id": "call_001",
                    "type": "function",
                    "function": {
                        "name": "calculator",
                        "arguments": '{"expression":"1+2"}',
                    },
                }
            ],
        }
    )

    execute = AsyncMock(
        return_value=ToolResult(
            tool_name="calculator",
            success=True,
            data="3",
        )
    )

    asyncio.run(
        advance(
            state,
            decide,
            execute,
            {"calculator"},
        )
    )

    assert state.status == "failed"

    assert state.error == "MAX_ITERATIONS"

    assert state.rounds == 1

    assert state.tool_count == 1