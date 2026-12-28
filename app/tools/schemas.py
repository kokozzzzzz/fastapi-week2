from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ToolArgs(BaseModel):

    model_config = ConfigDict(
        extra="forbid", # 禁止未定义参数
        strict=True,
        str_strip_whitespace=True, # 自动去除字符串首尾空格
    )


class CalculatorArgs(ToolArgs):

    expression: str = Field(
        min_length=1,
        max_length=200,
        description="需要计算的数学表达式，例如1000/25",
    )


class KnowledgeSearchArgs(ToolArgs):

    query: str = Field(
        min_length=1,
        max_length=500,
        description="需要在知识库中检索的问题",
    )


class TimeArgs(ToolArgs):

    timezone: Literal[
        "Asia/Shanghai",
        "Asia/Tokyo",
        "America/New_York",
        "UTC",
    ] = Field(
        default="Asia/Shanghai",
        description="需要查询的时区，默认北京时间",
    ) # 单选题