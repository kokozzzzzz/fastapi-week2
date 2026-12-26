from app.agent.agent_trace import (
    AgentStep,
    AgentTrace,
)


def test_agent_trace():

    trace = AgentTrace()

    step = AgentStep(
        step_number=1,
        action="calculator",
        arguments={"expression": "1000/25"},
        observation="40.0",
        success=True,
    )

    trace.add_step(step)

    assert len(trace.steps) == 1

    assert trace.steps[0].action == "calculator"

    trace.finish("计算结果为40。")

    assert trace.status == "completed"

    assert trace.final_answer == "计算结果为40。"


def test_agent_trace_failure():

    trace = AgentTrace()

    trace.fail("工具执行失败")

    assert trace.status == "failed"

    assert trace.error == "工具执行失败"