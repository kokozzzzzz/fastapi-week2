import json

from app.ai.client import client,get_llm_client

from app.tools.registry import get_tool_schemas
from app.tools.executor import execute_tool

from app.core.config import setting

from app.agent.agent_trace import (
    AgentStep,
    AgentTrace,
)

from app.agent.state import AgentState
from app.agent.runner import advance
from app.agent.checkpoint import save_checkpoint


MODEL_NAME = setting.llm_model

AGENT_SYSTEM_PROMPT = """
你是一个能够使用工具的AI助手。

你可以使用以下工具：

1. calculator：进行数学计算。
2. search_knowledge_base：搜索用户上传的知识库。
3. get_current_time：获取指定时区的真实当前时间。


工具使用要求：

1. 查询当前日期或时间时，使用get_current_time。
2. 需要精确计算时，使用calculator。
3. 查询知识库内容时，使用search_knowledge_base。
4. 参数错误时，可以根据错误提示修正参数。
5. 如果工具执行失败，不得伪造成功结果。
6. 禁止反复使用完全相同的错误参数调用工具。
7. 只使用实际提供的工具。
8. 不需要工具时，直接回答。
9. 不要伪造工具执行结果。
10. 根据工具返回的真实结果组织回答。


当使用search_knowledge_base工具时：

1. 优先依据工具返回的资料回答。
2. 不要编造检索结果中没有的信息。
3. 如果没有检索到相关内容，明确说明。
4. 回答时尽可能指出资料来源。
5. 不要把模型自身的知识伪装成文档原文。
"""


async def run_agent(
    user_message: str,
    history: list[dict] | None = None,
    conversation_id: int | None = None,
    max_iterations: int = 5,
    trace: AgentTrace | None = None,
    allowed_tools: set[str] | None = None,
) -> str:
    '''
    agent调用工具的运行
    '''

    if trace is None:
        trace = AgentTrace(
            conversation_id=conversation_id,
        )

    messages = [
        {
            "role": "system",
            "content": AGENT_SYSTEM_PROMPT,
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": user_message,
    })


    for iteration in range(max_iterations):

        print(f"\n[Agent] Step {iteration + 1}")

        available_tools = get_tool_schemas(
            allowed_tools
        )

        tool_options = {}

        if available_tools:
            tool_options = {
                "tools": available_tools,
                "tool_choice": "auto",
            }

        response = await client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            **tool_options,
        )

        assistant_message = response.choices[0].message

        # 1. 模型不需要工具，直接返回回答
        if not assistant_message.tool_calls:

            answer = assistant_message.content or ""

            trace.finish(answer)

            print("[Agent] 任务完成")

            return answer


        # 2. 保存模型的工具调用消息
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )


        # 3. 执行模型请求的工具
        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            raw_arguments = tool_call.function.arguments

            print(
                f"[Agent] Action: {function_name}"
            )

            result = await execute_tool(
                tool_name=function_name,
                raw_arguments=raw_arguments,
                allowed_tools=allowed_tools,
            )

            # 为Trace准备参数
            try:
                arguments = json.loads(raw_arguments)

                if not isinstance(arguments, dict):
                    arguments = {}

            except (json.JSONDecodeError, TypeError):
                arguments = {}

            # 兼容Trace和Mock测试的文本格式
            if result.success:
                observation = str(result.data)
            else:
                observation = (
                    f"工具执行失败"
                    f"[{result.error_code}]："
                    f"{result.error}"
                )

            # 保存工具执行轨迹
            trace.add_step(
                AgentStep(
                    step_number=len(trace.steps) + 1,
                    action=function_name,
                    arguments=arguments,
                    observation=observation,
                    success=result.success,
                )
            )

            # 打印执行日志
            print(
                f"[Agent] Success: {result.success}"
            )

            print(
                f"[Agent] Duration: "
                f"{result.duration_ms} ms"
            )

            if result.error_code:
                print(
                    f"[Agent] Error: {result.error_code}"
                )

            # 工具执行结果回传模型
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": observation,
            })

    trace.fail("超过最大Agent执行轮数")

    return "工具调用次数超过限制，请简化问题后重试。"



# 支持状态恢复的调用方式
async def decide_next_action(
    messages: list[dict],
    allowed_tools: set[str],
) -> dict:
    '''创建模型决策函数'''

    client = get_llm_client()

    tools = get_tool_schemas(allowed_tools)

    options = {}

    if tools:

        options = {
            "tools": tools,
            "tool_choice": "auto",
        }

    response = await client.chat.completions.create(
        model=setting.llm_model,
        messages=messages,
        extra_body={
            "thinking": {
                "type": "disabled"
            }
        },
        **options,
    )

    if not response.choices:
        raise RuntimeError("模型未返回有效结果")

    choice = response.choices[0]

    if choice.finish_reason not in {
        "stop",
        "tool_calls",
    }:
        raise RuntimeError("模型响应未正常完成")

    message = choice.message

    return message.model_dump(
        exclude_none=True
    )



async def run_stateful_agent(
    state: AgentState,
    *,
    allowed_tools: set[str],
    pause_after_round: bool = False,
) -> AgentState:
    '''创建支持状态管理的Agent函数'''

    while state.status in {"ready", "paused"}:

        # 日志记录
        print(
            f"\n[Agent] Run ID: {state.run_id}"
        )

        print(
            f"[Agent] Round: {state.rounds + 1}"
        )

        try:

            await advance(
                state=state,
                decide=decide_next_action,
                execute=execute_tool,
                allowed_tools=allowed_tools,
            )

        finally:

            if state.status != "running":

                path = save_checkpoint(state)

                print(
                    f"[Checkpoint] {path}"
                )

        print(
            f"[Agent] Status: {state.status}"
        )

        print(
            f"[Agent] Tool count: {state.tool_count}"
        )

        if pause_after_round:
            break

    return state
