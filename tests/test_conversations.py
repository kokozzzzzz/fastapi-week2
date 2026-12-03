from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_conversation_permission_denied(client, auth_headers):
    """
    测试越权：用户尝试访问别人的会话
    （这里假设你的 auth_headers 是用户A的凭证，而 ID 999 属于用户B）
    """
    # 假设数据库里 ID 999 是用户B的会话
    response = client.get("/ai/conversations/999/messages", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "会话不存在或无权访问"