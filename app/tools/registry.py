from app.tools.base import ToolDefinition

from app.tools.calculator import (
    calculator,
    calculate_or_raise
)

from app.tools.knowledge_tool import search_knowledge_base

from app.tools.time_tool import get_current_time

from app.tools.schemas import (
    CalculatorArgs,
    KnowledgeSearchArgs,
    TimeArgs,
)


TOOL_REGISTRY: dict[str, ToolDefinition] = {}


def register_tool(tool: ToolDefinition) -> None:
    '''注册工具'''

    if tool.name in TOOL_REGISTRY:
        raise ValueError(
            f"工具重复注册：{tool.name}"
        )

    TOOL_REGISTRY[tool.name] = tool


register_tool(
    ToolDefinition(
        name="calculator",
        description=(
            "执行精确的数学表达式计算，"
            "支持加减乘除、括号和有限幂运算。"
            "需要进行数值计算时使用。"
        ),
        args_schema=CalculatorArgs,
        function=calculate_or_raise,
        timeout=3.0,
    )
)

register_tool(
    ToolDefinition(
        name="search_knowledge_base",
        description=(
            "检索知识库中已经上传的文档。"
            "用户要求根据知识库、通知、"
            "文档或学习资料回答时使用。"
        ),
        args_schema=KnowledgeSearchArgs,
        function=search_knowledge_base,
        timeout=30.0,
    )
)

register_tool(
    ToolDefinition(
        name="get_current_time",
        description=(
            "获取指定时区的真实当前日期和时间。"
            "当用户询问现在几点、当前日期时使用。"
        ),
        args_schema=TimeArgs,
        function=get_current_time,
        timeout=3.0,
    )
)


def get_tool_schemas(
    allowed_tools: set[str] | None = None,
) -> list[dict]:
    '''注册允许的工具'''

    tools = []

    for tool in TOOL_REGISTRY.values():

        if (
            allowed_tools is not None
            and tool.name not in allowed_tools
        ):
            continue

        tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": (
                    tool.args_schema.model_json_schema()
                ),
            },
        })

    return tools


# 兼容原有导入方式
TOOLS = get_tool_schemas()


TOOL_FUNCTIONS = {
    name: tool.function
    for name, tool in TOOL_REGISTRY.items()
}

# 原有直接调用仍使用返回错误字符串的版本
TOOL_FUNCTIONS["calculator"] = calculator