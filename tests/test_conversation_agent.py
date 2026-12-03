import pytest
from app.tools.calculator import calculator
from app.services.agent_service import run_agent
from unittest.mock import AsyncMock, patch
from app.ai.client import client

def test_calculator_defense():
    """测试计算器的安全边界"""
    # 1. 超长表达式
    long_expr = "1+" * 150 + "1"
    assert calculator(long_expr).startswith("计算失败：表达式过长")
    
    # 2. 超大指数（防止算力耗尽）
    assert calculator("9**999").startswith("计算失败：指数过大")
    
    # 3. 恶意代码注入
    assert calculator("__import__('os').system('rm -rf /')").startswith("计算失败")

@pytest.mark.asyncio
async def test_agent_llm_timeout():
    """模拟大模型 API 突然崩溃/超时"""
    with patch.object(
        client.chat.completions, 
        "create", 
        new_callable=AsyncMock, 
        side_effect=Exception("API Timeout")
    ):
        # 如果大模型报错，Agent 应该捕获异常，或者由 FastAPI 统一处理
        # 这里如果在 run_agent 里没写 try-except，就会抛出异常
        with pytest.raises(Exception) as exc_info:
            await run_agent("你好")
        assert "API Timeout" in str(exc_info.value)