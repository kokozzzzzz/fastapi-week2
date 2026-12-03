import json

from app.ai.client import client
from app.tools.registry import TOOLS, TOOL_FUNCTIONS

from app.core.config import setting


MODEL_NAME = setting.llm_model

AGENT_SYSTEM_PROMPT = """
你是一个能够使用工具的AI助手。

你可以使用以下工具：

1. calculator：进行数学计算。
2. search_knowledge_base：搜索用户上传的知识库。

使用规则：

1. 用户要求进行精确数学计算时，优先调用calculator。
2. 用户询问知识库中的内容时，调用search_knowledge_base。
3. 不需要工具时，直接回答。
4. 不要伪造工具执行结果。
5. 根据工具返回的真实结果组织回答。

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
) -> str:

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

    max_iterations = 5

    for _ in range(max_iterations):

        response = await client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )

        assistant_message = response.choices[0].message

        # 1. 模型不需要工具，直接返回回答
        if not assistant_message.tool_calls:

            return assistant_message.content or ""

        # 2. 保存模型的工具调用消息
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )


        # 3. 执行模型请求的工具
        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            print(f"[Agent] 调用工具：{function_name}")
            print(f"[Agent] 工具参数：{arguments}")

            function = TOOL_FUNCTIONS.get(function_name)

            if function is None:

                result = "错误：不存在该工具。"

            else:

                try:
                    result = function(**arguments)

                    print(f"[Agent] 工具结果：{result}")

                except Exception as exc:
                    result = f"工具执行失败：{exc}"

            # 4. 将工具结果交还模型
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result),
                "name": function_name,
            })

    return "工具调用次数超过限制，请简化问题后重试。"






