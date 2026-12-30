from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class AgentState(BaseModel):

    # 每次Agent运行的唯一标识
    run_id: UUID = Field(default_factory=uuid4)

    # 所属聊天会话
    conversation_id: int | None = None

    # 当前任务使用的完整模型消息
    messages: list[dict]

    # 已经调用模型的轮数
    rounds: int = 0

    # 最大模型调用轮数
    max_iterations: int = Field(
        default=5,
        ge=1,
    )

    # 已执行工具数量
    tool_count: int = 0

    # 当前任务状态
    status: Literal[
        "ready",
        "running",
        "paused",
        "completed",
        "failed",
    ] = "ready"

    # 最终回答
    final_answer: str | None = None

    # 错误信息
    error: str | None = None