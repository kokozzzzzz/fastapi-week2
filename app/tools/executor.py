import asyncio
import inspect
import logging
import time

from pydantic import ValidationError

from app.tools.base import ToolResult

from app.tools.registry import TOOL_REGISTRY


logger = logging.getLogger(__name__)


async def execute_tool(
    tool_name: str,
    raw_arguments: str,
    *,
    allowed_tools: set[str] | None = None,
) -> ToolResult:

    start_time = time.perf_counter()

    def finish(
        success: bool,
        data=None,
        error: str | None = None,
        error_code: str | None = None,
    ) -> ToolResult:

        duration = (
            time.perf_counter() - start_time
        ) * 1000

        return ToolResult(
            tool_name=tool_name,
            success=success,
            data=data,
            error=error,
            error_code=error_code,
            duration_ms=round(duration, 2),
        )

    # 1. 查找工具
    tool = TOOL_REGISTRY.get(tool_name)

    if tool is None:
        return finish(
            success=False,
            error="工具不存在",
            error_code="UNKNOWN_TOOL",
        )

    # 2. 检查工具权限
    if (
        allowed_tools is not None
        and tool_name not in allowed_tools
    ):
        return finish(
            success=False,
            error="当前用户无权使用该工具",
            error_code="PERMISSION_DENIED",
        )

    # 3. 限制原始参数长度
    if (
        not isinstance(raw_arguments, str)
        or len(raw_arguments) > 5000
    ):
        return finish(
            success=False,
            error="工具参数格式错误或长度超限",
            error_code="INVALID_ARGUMENTS",
        )

    # 4. Pydantic解析及校验
    try:
        validated_args = (
            tool.args_schema.model_validate_json(
                raw_arguments
            )
        )

        arguments = validated_args.model_dump()

    except ValidationError:
        return finish(
            success=False,
            error="工具参数不符合要求，请检查参数",
            error_code="INVALID_ARGUMENTS",
        )

    # 5. 执行工具
    try:
        async with asyncio.timeout(tool.timeout):

            if inspect.iscoroutinefunction(
                tool.function
            ):
                result = await tool.function(
                    **arguments
                )

            else:
                result = await asyncio.to_thread(
                    tool.function,
                    **arguments,
                )

        return finish(
            success=True,
            data=result,
        )

    except TimeoutError:
        return finish(
            success=False,
            error="工具执行超时",
            error_code="TIMEOUT",
        )

    except ZeroDivisionError:
        return finish(
            success=False,
            error="除数不能为零",
            error_code="EXECUTION_ERROR",
        )

    except (ValueError, SyntaxError, OverflowError):
        return finish(
            success=False,
            error="工具无法处理当前输入",
            error_code="EXECUTION_ERROR",
        )

    except Exception:

        logger.exception(
            "工具执行异常：%s",
            tool_name,
        )

        return finish(
            success=False,
            error="工具执行失败",
            error_code="EXECUTION_ERROR",
        )
