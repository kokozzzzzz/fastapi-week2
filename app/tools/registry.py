from app.tools.calculator import calculator
from app.tools.knowledge_tool import search_knowledge_base


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": (
                "执行基础数学计算。"
                "当用户要求计算数学表达式、"
                "加减乘除或数值运算时使用。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式，例如(1250+350)*0.85",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": (
                "搜索用户已经上传到知识库的文档。"
                "当用户询问知识库中的内容时使用。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "需要检索的知识库问题",
                    }
                },
                "required": ["query"],
            },
        },
    },
]


TOOL_FUNCTIONS = {
    "calculator": calculator,
    "search_knowledge_base": search_knowledge_base,
}