import asyncio
import json

from datetime import datetime

import pytest

from app.tools.executor import execute_tool
from app.tools.base import ToolDefinition
from app.tools.registry import TOOL_REGISTRY
from app.tools.schemas import TimeArgs


def test_calculator_success():

    result = asyncio.run(
        execute_tool(
            "calculator",
            json.dumps({
                "expression": "1000/25"
            }),
        )
    )

    assert result.success is True

    assert result.data == "40.0"

    assert result.error is None

    assert result.duration_ms >= 0


def test_division_by_zero():

    result = asyncio.run(
        execute_tool(
            "calculator",
            json.dumps({
                "expression": "1/0"
            }),
        )
    )

    assert result.success is False

    assert result.error_code == "EXECUTION_ERROR"


# 参数化测试
@pytest.mark.parametrize(
    "arguments",
    [
        "{}",
        '{"expression":""}',
        '{"expression":"   "}',
        '{"expression":123}',
        '{"wrong":"1+2"}',
        '{"expression":"1+2","other":1}',
        "invalid json",
    ],
)
def test_invalid_arguments(arguments):

    result = asyncio.run(
        execute_tool(
            "calculator",
            arguments,
        )
    )

    assert result.success is False

    assert result.error_code == "INVALID_ARGUMENTS"


def test_unknown_tool():

    result = asyncio.run(
        execute_tool(
            "unknown_tool",
            "{}",
        )
    )

    assert result.success is False

    assert result.error_code == "UNKNOWN_TOOL"


def test_current_time():

    result = asyncio.run(
        execute_tool(
            "get_current_time",
            '{"timezone":"Asia/Shanghai"}',
        )
    )

    assert result.success is True

    current_time = datetime.fromisoformat(
        result.data
    )

    assert current_time.utcoffset().total_seconds() == 28800


def test_permission_denied():

    result = asyncio.run(
        execute_tool(
            "search_knowledge_base",
            '{"query":"RAG"}',
            allowed_tools={"calculator"},
        )
    )

    assert result.success is False

    assert result.error_code == "PERMISSION_DENIED"


def test_async_tool(monkeypatch):

    async def example_tool(timezone: str):

        await asyncio.sleep(0)

        return timezone

    tool = ToolDefinition(
        name="async_example",
        description="异步测试工具",
        args_schema=TimeArgs,
        function=example_tool,
    )

    monkeypatch.setitem(
        TOOL_REGISTRY,
        "async_example",
        tool,
    )

    result = asyncio.run(
        execute_tool(
            "async_example",
            "{}",
        )
    )

    assert result.success is True

    assert result.data == "Asia/Shanghai"


def test_tool_timeout(monkeypatch):

    async def slow_tool(timezone: str):

        await asyncio.sleep(1)

        return "执行完成"

    tool = ToolDefinition(
        name="slow_tool",
        description="超时测试工具",
        args_schema=TimeArgs,
        function=slow_tool,
        timeout=0.05,
    )

    monkeypatch.setitem(
        TOOL_REGISTRY,
        "slow_tool",
        tool,
    )

    result = asyncio.run(
        execute_tool(
            "slow_tool",
            "{}",
        )
    )

    assert result.success is False

    assert result.error_code == "TIMEOUT"