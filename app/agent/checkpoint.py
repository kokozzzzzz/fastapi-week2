from pathlib import Path
from uuid import UUID, uuid4

from app.agent.state import AgentState


CHECKPOINT_DIR = Path("output/checkpoints")


# 保存checkpoint
def save_checkpoint(
    state: AgentState,
    directory: Path = CHECKPOINT_DIR,
) -> Path:
    '''Checkpoint持久化'''

    if state.status == "running":
        raise ValueError("不能保存尚未结束的执行轮次")

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    # 保存路径
    path = directory / f"{state.run_id}.json"

    temp_path = directory / (
        f"{state.run_id}.{uuid4().hex}.tmp"
    )

    try:

        temp_path.write_text(
            state.model_dump_json(indent=2),
            encoding="utf-8",
        )

        temp_path.replace(path)

    finally:

        temp_path.unlink(missing_ok=True)

    return path



# 解压checkpoint
def load_checkpoint(
    run_id: str | UUID,
    directory: Path = CHECKPOINT_DIR,
) -> AgentState:
    '''json字符串-->AgentState对象'''

    safe_id = UUID(str(run_id))

    path = directory / f"{safe_id}.json"

    if not path.exists():

        raise FileNotFoundError(
            "任务检查点不存在"
        )

    content = path.read_text(
        encoding="utf-8"
    )

    return AgentState.model_validate_json(
        content
    )