from dataclasses import dataclass
from typing import Any, Callable

from pydantic import BaseModel


class ToolResult(BaseModel):
    '''统一工具返回结果'''

    tool_name: str

    success: bool

    data: Any = None

    error: str | None = None

    error_code: str | None = None

    duration_ms: float = 0.0  # 工具执行耗时，单位毫秒


@dataclass(frozen=True)
class ToolDefinition:
    '''工具定义类'''

    name: str

    description: str

    args_schema: type[BaseModel] # 参数

    function: Callable[..., Any] # 可调用函数对象

    timeout: float = 10.0

