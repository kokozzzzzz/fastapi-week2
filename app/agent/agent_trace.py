from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentStep:
    ''' Agent执行中的一个步骤 '''
    step_number: int
    action: str
    arguments: dict[str, Any]
    observation: str
    success: bool


@dataclass
class AgentTrace:
    ''' 一次完整Agent任务的执行记录 '''

    conversation_id: int | None = None

    steps: list[AgentStep] = field(
        default_factory=list
    )

    status: str = "running"

    final_answer: str | None = None

    error: str | None = None

    def add_step(self, step: AgentStep):
        self.steps.append(step)

    def finish(self, answer: str):
        self.status = "completed"
        self.final_answer = answer

    def fail(self, error: str):
        self.status = "failed"
        self.error = error