from datetime import datetime
from zoneinfo import ZoneInfo


def get_current_time(
    timezone: str = "Asia/Shanghai",
) -> str:

    zone = ZoneInfo(timezone)

    current_time = datetime.now(zone)

    return current_time.isoformat(
        timespec="seconds"
    )