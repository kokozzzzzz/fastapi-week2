import asyncio

import pytest

from uuid import uuid4

from unittest.mock import AsyncMock

from app.agent.state import AgentState

from app.agent.checkpoint import (
    save_checkpoint,
    load_checkpoint,
)

from app.agent.runner import advance

from app.tools.base import ToolResult


def test_save_and_load(tmp_path):

    state = AgentState(
        messages=[
            {
                "role": "user",
                "content": "测试状态保存",
            }
        ],
        conversation_id=1001,
    )

    path = save_checkpoint(
        state,
        directory=tmp_path,
    )

    assert path.exists()

    restored = load_checkpoint(
        state.run_id,
        directory=tmp_path,
    )

    assert restored == state


def test_missing_checkpoint(tmp_path):

    with pytest.raises(FileNotFoundError):

        load_checkpoint(
            uuid4(),
            directory=tmp_path,
        )


def test_running_state_rejected(tmp_path):

    state = AgentState(
        messages=[],
        status="running",
    )

    with pytest.raises(ValueError):

        save_checkpoint(
            state,
            directory=tmp_path,
        )


def test_resume_without_duplicate_tool(tmp_path):

    state = AgentState(
        messages=[
            {
                "role": "user",
                "content": "计算1000/25",
            }
        ]
    )

    decide = AsyncMock()

    decide.side_effect = [

        {
            "role": "assistant",
            "tool_calls": [
                {
                    "id": "call_001",
                    "type": "function",
                    "function": {
                        "name": "calculator",
                        "arguments": (
                            '{"expression":"1000/25"}'
                        ),
                    },
                }
            ],
        },

        {
            "role": "assistant",
            "content": "计算结果是40。",
        },

    ]

    execute = AsyncMock(
        return_value=ToolResult(
            tool_name="calculator",
            success=True,
            data="40.0",
        )
    )

    # 第一次执行
    asyncio.run(
        advance(
            state,
            decide,
            execute,
            {"calculator"},
        )
    )

    assert state.status == "paused"

    assert state.rounds == 1

    assert state.tool_count == 1

    # 保存检查点
    save_checkpoint(
        state,
        directory=tmp_path,
    )

    # 从磁盘重新读取
    restored = load_checkpoint(
        state.run_id,
        directory=tmp_path,
    )

    assert restored.messages[-1]["role"] == "tool"

    assert restored.messages[-1]["content"] == "40.0"

    # 恢复执行
    asyncio.run(
        advance(
            restored,
            decide,
            execute,
            {"calculator"},
        )
    )

    assert restored.status == "completed"

    assert restored.final_answer == "计算结果是40。"

    assert restored.rounds == 2

    assert restored.tool_count == 1

    # 最重要的断言
    assert execute.await_count == 1

    assert decide.await_count == 2