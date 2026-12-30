# 基于 FastAPI 的智能 AI 助手与 RAG 知识库系统

> 后端仓库（本仓库）｜前端仓库：[AI-frontend](https://github.com/kokozzzzzz/AI-frontend)

## 1. 项目介绍

本项目是一个面向 AI 应用开发与 Agent 开发实践的 FastAPI 后端系统，集成大语言模型接入、多轮对话上下文管理、RAG 知识库检索和基于 Function Calling 的 Agent 工具调用能力。

系统使用 DeepSeek API 作为大语言模型服务，通过 MySQL 持久化用户、会话与聊天记录，使用 Redis 缓存近期对话上下文，并通过 ChromaDB 存储文档向量、实现语义检索。前端使用 Vue3 单独维护在 [AI-frontend](https://github.com/kokozzzzzz/AI-frontend) 仓库，本仓库只包含后端服务。

### 项目亮点

- **Agent 执行闭环**：模型自主选择工具 → 统一执行器校验并执行 Python 函数 → 工具结果回传模型 → 生成最终回答，全过程记录在 `AgentTrace` 中。
- **有状态 Agent 与检查点恢复**：Agent 执行过程抽象为 `AgentState` 状态机（`ready` / `running` / `paused` / `completed` / `failed`），每轮结束后把状态原子写入 `output/checkpoints/{run_id}.json`，任务可在暂停后从检查点恢复，已执行的工具不会重复调用。
- **RAG 与工具调用结合**：知识库检索被封装为 Agent 工具，模型可以在同一次对话中按需检索文档。
- **MySQL + Redis 协同**：消息持久化到 MySQL，近期上下文缓存在 Redis，缓存缺失时自动从 MySQL 回填。
- **分层架构**：路由、Schema、Service、RAG、Agent 基础设施、Tool 分层，模型调用、上下文管理、文档检索、工具注册与执行相互独立。
- **可扩展的工具系统**：通过 `ToolDefinition` + Pydantic 参数模型注册工具，统一执行器负责参数校验、权限过滤、超时与异常映射，返回结构化 `ToolResult`。
- **工程化能力**：JWT 认证、pytest 自动化测试、Dockerfile、Docker Compose 一键启动。

项目最初用于系统学习 FastAPI，随后逐步扩展为一个可运行、可测试的 AI 后端应用。当前版本覆盖以下完整链路：

1. 用户注册 / 登录，JWT 保护会话等私有接口。
2. 调用 DeepSeek 完成普通问答、文本总结、信息提取和 SSE 流式输出。
3. 将多轮对话写入 MySQL，并用 Redis 缓存最近上下文。
4. 上传 PDF / TXT 文档，切分、向量化后写入 ChromaDB，支持知识库问答。
5. 通过 Function Calling 让模型自主调用计算器、知识库检索和当前时间工具，统一执行器负责参数校验、权限控制、超时与错误处理，并记录 Agent 执行轨迹；会话历史可与 Agent 结合。
6. 基于 `AgentState` 与 checkpoint 实现有状态 Agent：单步推进状态机，每轮落盘检查点，支持暂停后按 `run_id` 恢复续跑（当前通过脚本演示，尚未接入 HTTP 接口）。

## 2. 项目功能

| 模块 | 已实现能力 |
| --- | --- |
| 大模型接入 | `POST /ai/chat` 问答、`POST /ai/summarize` 文本总结、`POST /ai/extract` 信息提取（支持少样本）、`POST /ai/chat/stream` SSE 流式问答；统一提示词管理与错误映射 |
| 多轮对话 | 会话 / 消息持久化到 MySQL；Redis 缓存最近 20 条消息；上下文按 12000 字符预算裁剪；按用户隔离会话，越权返回 404 |
| RAG 知识库 | PDF / TXT 上传解析；500 字符切分、100 字符重叠；bge-small-zh-v1.5 向量化；ChromaDB 余弦检索；返回答案与引用片段 |
| Agent 工具调用 | 基于 DeepSeek Function Calling；工具注册表 + 统一执行器；内置 `calculator`、`search_knowledge_base`、`get_current_time`；Pydantic 参数校验、`allowed_tools` 权限控制、单工具超时、结构化 `ToolResult` 与错误码；`AgentTrace` 记录执行步骤；最多 5 轮工具调用；支持无状态 Agent 和会话内 Agent；`AgentState` 状态机 + `advance()` 单步推进，每轮 checkpoint 持久化到 `output/checkpoints/{run_id}.json`，支持暂停后恢复续跑（`run_stateful_agent`，暂无 API） |
| 用户与认证 | 注册、登录、当前用户；Argon2 密码哈希；JWT；用户 CRUD 与分页 |
| 缓存 | Redis 读写 / TTL 演示；用户详情 Cache-Aside（`X-Cache: HIT/MISS`）；更新或删除后失效 |
| 文件与外部 API | `.txt` / `.md` / `.pdf` 上传（5MB 限制）；GitHub 用户信息查询与错误映射 |
| 工程化 | Swagger / ReDoc；请求耗时中间件；CORS；pytest；Docker / Docker Compose |

> 前端界面（聊天、会话列表、知识库交互）在独立仓库 [AI-frontend](https://github.com/kokozzzzzz/AI-frontend) 中维护。

## 3. 技术栈

| 分类 | 技术 |
| --- | --- |
| 语言 | Python 3.12+ |
| Web 框架 | FastAPI、Starlette、Uvicorn |
| 数据校验 / 配置 | Pydantic 2、pydantic-settings |
| ORM / 数据库 | SQLAlchemy 2.x、MySQL 8、PyMySQL |
| 缓存 | Redis 7、redis.asyncio |
| 认证 | JWT（PyJWT）、Argon2 密码哈希（pwdlib） |
| 大模型 | OpenAI Python SDK（AsyncOpenAI）、DeepSeek API |
| RAG | ChromaDB、sentence-transformers、BAAI/bge-small-zh-v1.5、PyMuPDF |
| 流式输出 | SSE（`EventSourceResponse`） |
| 部署 | Docker、Docker Compose |
| 测试 | pytest、pytest-asyncio、unittest.mock |

## 4. 系统架构

```mermaid
flowchart LR
    UI["Vue3 前端<br/>AI-frontend 仓库"] -->|"HTTP / SSE"| API["FastAPI 路由层"]

    API --> AUTH["JWT 认证"]
    API --> CONV["会话服务"]
    API --> AGENT["Agent 服务"]
    API --> RAG["RAG 服务"]

    AUTH --> MYSQL[(MySQL)]
    CONV --> MYSQL
    CONV --> REDIS[(Redis)]

    AGENT --> LLM["DeepSeek API"]
    AGENT --> EXEC["Tool Executor"]
    AGENT --> STATE["AgentState / advance()"]
    STATE --> CKPT[(output/checkpoints)]
    EXEC --> TOOLS["Tool Registry"]
    TOOLS --> CALC["calculator"]
    TOOLS --> SEARCH["search_knowledge_base"]
    TOOLS --> TIME["get_current_time"]

    RAG --> PIPE["文档解析 / 切分"]
    PIPE --> EMB["bge-small-zh-v1.5"]
    EMB --> CHROMA[(ChromaDB)]
    SEARCH --> CHROMA
    RAG --> LLM
```

一次请求的典型路径：

| 场景 | 路径 |
| --- | --- |
| 普通问答 | 前端 → `/ai/chat` 或 `/ai/chat/stream` → `ai_service` → DeepSeek → 返回 / SSE |
| 多轮会话 | 前端 → `/ai/conversations/{id}/chat/stream` → 上下文服务（Redis / MySQL）→ DeepSeek → 消息落库 |
| 知识库问答 | 前端 → `/rag/ingest` 入库；`/rag/query` → 检索 ChromaDB → 拼接参考资料 → DeepSeek |
| Agent | 前端 → `/ai/agent/chat` 或 `/ai/conversations/{id}/agent` → 模型选择工具 → `execute_tool` 校验并执行 → 结果回传模型（记录 `AgentTrace`） |
| 有状态 Agent | 脚本 `tests/demo_agent_state.py` → `create_agent_state` → `run_stateful_agent` → `advance` 单步推进 → 每轮结束保存 checkpoint；`--resume <run_id>` 从检查点恢复 |

## 5. 项目目录结构

```text
FastAPI-week2/
├── app/
│   ├── main.py                     # 应用入口：创建 FastAPI 实例、注册中间件 / CORS / 路由、自动建表
│   ├── agent/                      # Agent 基础设施
│   │   ├── agent_trace.py          # AgentStep / AgentTrace：记录工具调用步骤、状态与最终回答
│   │   ├── state.py                # AgentState：有状态 Agent 的运行状态（run_id / messages / rounds / status 等）
│   │   ├── memory.py               # create_agent_state()：组装 system 提示词、普通历史与用户问题的初始状态
│   │   ├── runner.py               # advance()：单步推进状态机（模型决策 → 执行工具 → 更新状态）
│   │   └── checkpoint.py           # save_checkpoint() / load_checkpoint()：状态原子写入 JSON 与恢复
│   ├── ai/                         # 大模型接入层
│   │   ├── client.py               # AsyncOpenAI 客户端复用、generate_answer()、stream_answer()
│   │   ├── prompts.py              # chat / summary / extract / rag 系统提示词与消息构造
│   │   ├── prompt_experiment.py    # temperature 对比实验脚本（独立运行）
│   │   └── llm_test.py             # DeepSeek 同步调用练习脚本（独立运行）
│   ├── api/                        # 路由层：只处理 HTTP 请求与响应
│   │   ├── agent.py                # /ai/agent 无状态 Agent 对话
│   │   ├── ai.py                   # /ai 问答、总结、信息提取与 SSE 流式问答
│   │   ├── auth.py                 # /auth 注册、登录、当前用户
│   │   ├── cache.py                # /cache 缓存读写与 Cache-Aside 演示
│   │   ├── conversations.py        # /ai/conversations 会话、历史消息、流式对话、会话内 Agent
│   │   ├── external.py             # /external 调用 GitHub API
│   │   ├── files.py                # /files 文件上传
│   │   ├── health.py               # /health 健康检查
│   │   ├── rag.py                  # /rag 文档入库与知识库问答
│   │   └── users.py                # /users 用户 CRUD（整体需要登录）
│   ├── cache/                      # 缓存层
│   │   ├── chat_cache.py           # 会话消息缓存（key = chat:conversation:{id}）
│   │   ├── client.py               # 全局 redis.asyncio 客户端与 get_redis 依赖
│   │   └── user_cache.py           # 用户详情缓存（key = user:{id}）
│   ├── core/                       # 基础设施层
│   │   ├── config.py               # Settings：从 .env 读取配置
│   │   ├── dependencies.py         # OAuth2PasswordBearer + get_current_user
│   │   ├── middleware.py           # 请求耗时中间件
│   │   └── security.py             # 密码哈希与 JWT 签发 / 校验
│   ├── db/                         # 数据库连接层
│   │   ├── base.py                 # 声明基类 Base
│   │   └── session.py              # engine / SessionLocal / get_db
│   ├── models/
│   │   ├── conversation.py         # Conversation / ChatMessage ORM 模型
│   │   └── user.py                 # User ORM 模型
│   ├── rag/                        # RAG 流水线
│   │   ├── document_loader.py      # TXT / PDF 解析（PDF 逐页提取并标注页码）
│   │   ├── text_splitter.py        # 固定长度切分（500 字符，重叠 100）
│   │   ├── embedding.py            # bge-small-zh-v1.5 向量化（优先 CUDA）
│   │   ├── vector_store.py         # ChromaDB 持久化集合 knowledge_base（余弦距离）
│   │   └── rag_service.py          # 文档入库、语义检索、拼接参考资料并调用大模型
│   ├── schemas/                    # Pydantic 请求 / 响应模型
│   ├── services/                   # 业务逻辑层
│   │   ├── agent_service.py        # run_agent 无状态循环；run_stateful_agent / decide_next_action 有状态循环
│   │   ├── ai_service.py           # chat / stream / summarize / extract 业务
│   │   ├── auth_service.py         # 注册与登录校验
│   │   ├── context_service.py      # 会话上下文组装：Redis 优先、MySQL 回填、字符预算裁剪
│   │   ├── conversation_agent_service.py  # 会话内 Agent：历史 + run_agent + 消息落库
│   │   ├── conversation_chat_service.py   # 会话内流式对话：上下文、落库、写缓存
│   │   ├── conversation_service.py # 会话与消息的数据库读写
│   │   └── user_service.py         # 用户增删改查
│   └── tools/                      # Agent 工具
│       ├── base.py                 # ToolDefinition（工具定义）与 ToolResult（统一返回结果）
│       ├── calculator.py           # 基于 AST 的安全数学计算
│       ├── executor.py             # 统一执行器：参数校验、权限、超时与异常映射
│       ├── knowledge_tool.py       # 检索知识库 top 3 片段
│       ├── registry.py             # 工具注册表、register_tool 与 tools Schema 生成
│       ├── schemas.py              # 工具参数 Pydantic 模型（严格校验）
│       └── time_tool.py            # 按指定时区返回当前 ISO 8601 时间
│
├── tests/                          # pytest 自动化测试
│   ├── conftest.py                 # 测试数据库、TestClient、auth_headers fixture
│   ├── demo_agent_state.py         # 手动运行脚本：有状态 Agent 创建、暂停（--pause）与恢复（--resume）
│   ├── test_agent.py               # Agent 工具调用（mock 大模型）
│   ├── test_agent_loop.py          # 手动联调脚本：多场景 Agent 调用（调用真实模型）
│   ├── test_agent_robust.py        # Agent 边界：闲聊、工具异常、循环上限、模型异常
│   ├── test_agent_state.py         # AgentState 初始值、状态迁移、最大轮数与 create_agent_state
│   ├── test_agent_trace.py         # AgentTrace / AgentStep 记录与状态切换
│   ├── test_checkpoint.py          # checkpoint 保存 / 读取、缺失报错与恢复后不重复执行工具
│   ├── test_conversation_agent.py  # 计算器安全边界与模型超时
│   ├── test_conversations.py       # 会话越权访问返回 404
│   ├── test_ai_prompts.py          # 提示词消息构造（不调用真实模型）
│   ├── test_auth.py                # 注册 / 登录 / 当前用户
│   ├── test_calculator.py          # 计算器正常表达式与非法输入
│   ├── test_document_loader.py     # TXT / PDF 解析（依赖本地文件）
│   ├── test_embedding.py           # 向量化维度（会加载真实模型）
│   ├── test_files.py               # 文件上传
│   ├── test_health.py              # 健康检查
│   ├── test_rag_ingest.py          # 入库流程（临时文件 + monkeypatch 向量写入）
│   ├── test_react_agent.py         # 手动联调脚本：真实模型下的 Agent 多场景验证
│   ├── test_text_splitter.py       # 固定长度切分与重叠
│   ├── test_tool_executor.py       # 统一执行器：参数校验、权限、超时、异常映射
│   ├── test_tool_registry.py       # 工具注册、Schema 生成与 allowed_tools 过滤
│   ├── test_users.py               # 用户接口认证与查询
│   └── test_vector_store.py        # Chroma 写入与语义检索
│
├── data/                           # RAG 运行时数据（已加入 .gitignore）
│   ├── documents/                  # 上传的原始文档
│   └── chroma/                     # ChromaDB 持久化目录
├── uploads/                        # /files 上传目录（运行时自动创建，已忽略）
├── output/                         # 运行时输出（已加入 .gitignore）
│   └── checkpoints/                # 有状态 Agent 的检查点 JSON（{run_id}.json）
├── examples/
│   └── redis_demo.py               # Redis 基础操作练习脚本（独立运行）
├── conftest.py                     # 让 pytest 把项目根加入 sys.path
├── pytest.ini                      # pytest 配置（asyncio_mode = auto）
├── requirements.txt                # 本地完整依赖（含 CUDA 版 torch）
├── requirements-docker.txt         # Docker 构建依赖（torch 由 Dockerfile 单独安装）
├── Dockerfile
├── compose.yaml                    # MySQL + Redis + API 编排
├── .dockerignore
├── .env_example                    # 环境变量模板
├── .env                            # 本地私有配置（不提交）
└── README.md
```

## 6. 环境配置

### 6.1 环境要求

- Python 3.12+
- MySQL 8.0+
- Redis 7+
- Git
- Docker + Docker Compose（可选）
- RAG 首次运行需要联网下载 `BAAI/bge-small-zh-v1.5`，请为 torch、ChromaDB 和模型预留数 GB 磁盘空间

### 6.2 克隆项目并安装依赖

```bash
git clone https://github.com/kokozzzzzz/fastapi-week2.git
cd fastapi-week2
```

创建并激活虚拟环境：

```bash
python -m venv .venv
```

Windows（CMD）：

```bash
.venv\Scripts\activate.bat
```

Windows（PowerShell）：

```powershell
.venv\Scripts\Activate.ps1
```

Windows（Git Bash）：

```bash
source .venv/Scripts/activate
```

macOS / Linux：

```bash
source .venv/bin/activate
```

安装依赖：

```bash
pip install -r requirements.txt
```

> `requirements.txt` 固定了 CUDA 12.4 版本的 `torch` / `torchvision` / `torchaudio`（`+cu124`），适合 NVIDIA GPU 环境。纯 CPU 或 macOS 环境请先安装对应平台的 torch，再安装其余依赖；否则 `pip install -r requirements.txt` 可能失败。
>
> Docker 构建使用 `requirements-docker.txt`，其中不包含 torch，由 Dockerfile 单独安装 CPU 版本。
>
> 当前 `requirements.txt` 为 UTF-16 LE 编码（PowerShell 重定向产物）。如果 `pip` 解析报错，请先将文件转换为 UTF-8。

### 6.3 配置环境变量

复制模板并填入真实值：

```bash
cp .env_example .env
```

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `GITHUB_TOKEN` | 是 | 调用 GitHub API 的 Token；`app/api/external.py` 在模块导入时读取，缺失会导致应用启动失败 |
| `APP_NAME` | 否 | 应用名称，显示在 Swagger 标题中，默认 `FastAPI Week 2` |
| `DEBUG` | 否 | 调试开关，默认 `true`；不要留空 |
| `DATABASE_URL` | 是 | 主数据库连接串 |
| `TEST_DATABASE_URL` | 运行测试时必填 | 测试数据库连接串，必须与主数据库分开 |
| `SECRET_KEY` | 是 | JWT 签名密钥，建议使用足够长的随机字符串 |
| `ALGORITHM` | 否 | JWT 签名算法，默认 `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 否 | Token 有效期（分钟），默认 `30` |
| `REDIS_HOST` | 否 | Redis 主机，默认 `localhost` |
| `REDIS_PORT` | 否 | Redis 端口，默认 `6379` |
| `REDIS_DB` | 否 | Redis 逻辑数据库编号，默认 `0` |
| `USER_CACHE_TTL` | 否 | 用户详情缓存过期时间（秒），默认 `60` |
| `DEEPSEEK_API_KEY` | 是 | DeepSeek API Key；`app/ai/client.py` 在模块导入时创建客户端，缺失会导致应用启动失败 |
| `LLM_BASE_URL` | 否 | OpenAI 兼容接口地址，默认 `https://api.deepseek.com` |
| `LLM_MODEL` | 否 | 调用的模型名称，默认 `deepseek-flash` |
| `LLM_TIMEOUT` | 否 | 调用大模型的超时时间（秒），默认 `60` |
| `MYSQL_ROOT_PASSWORD` | Docker Compose 时必填 | MySQL root 密码 |
| `MYSQL_DATABASE` | Docker Compose 时必填 | Compose 启动时自动创建的数据库名 |
| `MYSQL_USER` | Docker Compose 时必填 | Compose 创建的 MySQL 用户 |
| `MYSQL_PASSWORD` | Docker Compose 时必填 | 上述 MySQL 用户的密码 |

生成随机 `SECRET_KEY`：

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

> 复制模板后不要保留空值。`DEBUG=` 留空时 pydantic 无法把空字符串解析为布尔值，应用会直接启动失败；不需要的可选字段请删除对应行。`GITHUB_TOKEN`、`DATABASE_URL`、`SECRET_KEY`、`DEEPSEEK_API_KEY` 必须填写。
>
> `.env` 中的 Token、数据库密码和 `SECRET_KEY` 等同于密码，不要提交到 Git。仓库的 `.gitignore` 已包含 `.env`。

### 6.4 初始化数据库与 Redis

创建主数据库和测试数据库：

```sql
CREATE DATABASE fastapi_week2 DEFAULT CHARACTER SET utf8mb4;
CREATE DATABASE fastapi_week2_test DEFAULT CHARACTER SET utf8mb4;
```

在 `.env` 中填写连接串（按实际用户名、密码、主机和端口修改）：

```env
DATABASE_URL=mysql+pymysql://root:your_password@127.0.0.1:3306/fastapi_week2
TEST_DATABASE_URL=mysql+pymysql://root:your_password@127.0.0.1:3306/fastapi_week2_test
```

应用启动时会执行 `Base.metadata.create_all(bind=engine)`，自动创建缺失的表，不需要手写建表 SQL。

> `create_all()` 只创建缺失的表，不会修改已存在的表。项目目前尚未接入 Alembic，表结构变更需要手动执行 SQL 或重建数据库。

启动 Redis：

```bash
docker run -d --name redis-dev -p 6379:6379 redis:7
```

## 7. 启动方式

### 7.1 本地启动

在**项目根目录**启动主应用：

```bash
uvicorn app.main:app --reload
```

如果 `uvicorn` 命令不可用，可以改用：

```bash
python -m uvicorn app.main:app --reload
```

默认监听 `http://127.0.0.1:8000`：

- Swagger UI：<http://127.0.0.1:8000/docs>
- ReDoc：<http://127.0.0.1:8000/redoc>

### 7.2 Docker Compose 一键启动

`compose.yaml` 定义 `mysql`、`redis`、`api` 三个服务：

| 服务 | 镜像 / 构建 | 端口映射 | 说明 |
| --- | --- | --- | --- |
| `mysql` | `mysql:8.0` | `3307:3306` | 宿主机 3307 映射容器 3306，避免与本机 MySQL 冲突；数据保存在命名卷 `mysql_data` |
| `redis` | `redis:7-alpine` | `6380:6379` | 开启 AOF 持久化；数据保存在命名卷 `redis_data` |
| `api` | 由 `Dockerfile` 构建 | `8000:8000` | `depends_on` 等待 MySQL / Redis 健康检查通过后启动；`./uploads` 挂载到 `/app/uploads` |

```bash
# 构建镜像并后台启动全部服务
docker compose up -d --build

# 查看状态与日志
docker compose ps
docker compose logs -f api

# 停止并删除容器（保留数据卷）
docker compose down

# 停止并删除容器与数据卷（会清空 MySQL / Redis 数据）
docker compose down -v
```

启动后访问 <http://127.0.0.1:8000/docs>。从宿主机直连服务时，MySQL 使用 `127.0.0.1:3307`，Redis 使用 `127.0.0.1:6380`。

### 7.3 单独构建镜像

```bash
docker build -t fastapi-week2 .
docker run -d --name fastapi-week2 -p 8000:8000 --env-file .env fastapi-week2
```

> `.dockerignore` 排除了 `.env`，镜像内没有配置文件，必须在运行时通过 `--env-file` 或 `-e` 传入环境变量。
>
> 如果 MySQL / Redis 跑在宿主机上，容器内的 `localhost` 不是宿主机，需要把 `DATABASE_URL` 和 `REDIS_HOST` 改为 `host.docker.internal`（Windows / macOS 的 Docker Desktop 支持）。

Dockerfile 基于 `python:3.12-slim`：

1. 先从 PyTorch CPU 源安装 `torch==2.6.0`；
2. 再安装 `requirements-docker.txt`；
3. 使用 `uvicorn app.main:app --host 0.0.0.0 --port 8000` 启动。

## 8. API 接口说明

### 8.1 认证方式

1. 调用 `POST /auth/register` 注册用户（JSON 请求体）。
2. 调用 `POST /auth/login` 登录。注意使用**表单**数据（`application/x-www-form-urlencoded`），不是 JSON。
3. 登录成功后拿到 `access_token`，后续请求携带：

```text
Authorization: Bearer <access_token>
```

在 Swagger UI 中也可以点击右上角的 **Authorize**，填入用户名和密码，Swagger 会自动登录并保存 token。

### 8.2 接口总览

**认证**

| Method | Endpoint | 功能 | 认证 |
| --- | --- | --- | --- |
| POST | `/auth/register` | 注册 | 否 |
| POST | `/auth/login` | 登录（表单） | 否 |
| GET | `/auth/me` | 当前用户 | 是 |

**用户**

| Method | Endpoint | 功能 | 认证 |
| --- | --- | --- | --- |
| POST | `/users/` | 创建用户 | 是 |
| GET | `/users/` | 用户列表（分页） | 是 |
| GET | `/users/{user_id}` | 用户详情（Cache-Aside） | 是 |
| PUT | `/users/{user_id}` | 更新用户 | 是 |
| DELETE | `/users/{user_id}` | 删除用户 | 是 |

**AI 能力**

| Method | Endpoint | 功能 | 认证 |
| --- | --- | --- | --- |
| POST | `/ai/chat` | AI 问答 | 否 |
| POST | `/ai/summarize` | 文本总结 | 否 |
| POST | `/ai/extract` | 信息提取（可切换少样本） | 否 |
| POST | `/ai/chat/stream` | SSE 流式问答 | 否 |

**多轮会话**

| Method | Endpoint | 功能 | 认证 |
| --- | --- | --- | --- |
| POST | `/ai/conversations` | 创建会话 | 是 |
| GET | `/ai/conversations` | 当前用户的会话列表 | 是 |
| GET | `/ai/conversations/{conversation_id}/messages` | 会话历史消息 | 是 |
| POST | `/ai/conversations/{conversation_id}/chat/stream` | 会话内流式对话（SSE） | 是 |
| POST | `/ai/conversations/{conversation_id}/agent` | 会话内 Agent 对话（工具调用） | 是 |

> 会话内流式对话的 `message` 限制 1–8000 字符；会话内 Agent 使用 `ChatRequest`，`message` 限制 1–4000 字符。

**Agent 与 RAG**

| Method | Endpoint | 功能 | 认证 |
| --- | --- | --- | --- |
| POST | `/ai/agent/chat` | 无状态 Agent 对话（工具调用） | 否 |
| POST | `/rag/ingest` | 上传 PDF / TXT 并写入知识库 | 否 |
| POST | `/rag/query` | 知识库语义检索 + 问答 | 否 |

**其他**

| Method | Endpoint | 功能 | 认证 |
| --- | --- | --- | --- |
| POST | `/files/` | 文件上传 | 否 |
| GET | `/external/github/{username}` | GitHub 用户信息 | 否 |
| POST / GET / DELETE | `/cache/test/{key}` | 缓存写入 / 读取 / 删除 | 否 |
| GET | `/cache/test/{key}/ttl` | 查看缓存剩余 TTL | 否 |
| GET | `/cache/demo` | Cache-Aside 演示 | 否 |
| GET | `/health/` | 健康检查 | 否 |
| GET | `/` | 根路径 | 否 |

> `/users/`、`/files/`、`/health/` 带结尾斜杠；`/auth/...`、`/external/...`、`/cache/...`、`/ai/...`、`/rag/...` 不带结尾斜杠。

### 8.3 请求示例

```bash
# 注册
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"koko","password":"secret123","age":20}'

# 登录：表单数据
curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=koko&password=secret123"

# 创建会话
curl -X POST http://127.0.0.1:8000/ai/conversations \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Python学习"}'

# 会话内流式对话
curl -N -X POST http://127.0.0.1:8000/ai/conversations/1/chat/stream \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"message":"我正在学习 Python，目前已经掌握基础语法。"}'

# 会话内 Agent：模型可调用 calculator / search_knowledge_base / get_current_time
curl -X POST http://127.0.0.1:8000/ai/conversations/1/agent \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"message":"请计算(1250+350)*0.85，然后告诉我知识库里什么是RAG"}'

# 无状态 Agent
curl -X POST http://127.0.0.1:8000/ai/agent/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"请计算(1250+350)*0.85，然后告诉我知识库里什么是RAG"}'

# RAG 入库：只支持 PDF / TXT，最大 10MB
curl -X POST http://127.0.0.1:8000/rag/ingest \
  -F "file=@your_document.txt"

# RAG 问答：返回 answer 与 sources
curl -X POST http://127.0.0.1:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question":"人工智能有哪些研究方向？","top_k":3}'

# SSE 流式问答：-N 关闭 curl 缓冲
curl -N -X POST http://127.0.0.1:8000/ai/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message":"用一句话解释什么是 FastAPI"}'
```

### 8.4 SSE 事件协议

`POST /ai/chat/stream` 与 `POST /ai/conversations/{id}/chat/stream` 返回 `text/event-stream`，事件格式一致：

| event | data | 说明 |
| --- | --- | --- |
| `delta` | `{"type":"delta","content":"..."}` | 模型输出的增量文本，可能连续多次 |
| `done` | `{"type":"done"}` | 正常结束标记 |
| `error` | `{"type":"error","message":"..."}` | 模型或缓存异常 |

```text
event: delta
data: {"type":"delta","content":"FastAPI 是一个"}

event: delta
data: {"type":"delta","content":"现代 Python Web 框架。"}

event: done
data: {"type":"done"}
```

- 流式响应开始后 HTTP 状态码固定为 200，模型异常只能通过 `error` 事件返回。
- 服务端在每段输出前检查 `request.is_disconnected()`，客户端断开后停止生成。
- 浏览器原生 `EventSource` 只支持 GET，请求 POST 流式接口需要使用 `fetch()` 读取响应流。

### 8.5 常见状态码

| 状态码 | 场景 |
| --- | --- |
| 201 | 创建成功（注册、创建用户、上传文件） |
| 204 | 删除成功 |
| 400 | 用户名已存在、文件格式不支持、RAG 上传文件为空 |
| 401 | 未登录、Token 无效 / 过期、账号或密码错误 |
| 404 | 用户不存在、GitHub 用户不存在、会话不存在或无权访问 |
| 413 | 上传文件超过 5MB（`/files/`）或 10MB（`/rag/ingest`） |
| 422 | 请求参数 / 请求体校验失败 |
| 500 | Redis 连接失败、RAG 文档处理 / 问答失败、Agent 执行失败 |
| 502 | 外部 API 请求失败；大模型认证失败、连接失败或返回错误状态码 |
| 503 | 大模型返回空回答，或请求受限 / 账户额度不足 |
| 504 | 请求大模型超时 |

## 9. 核心功能实现

### 9.1 大模型接入与 Prompt 工程

- **客户端复用**：`app/ai/client.py` 用 `lru_cache(maxsize=1)` 复用 `AsyncOpenAI` 客户端，`base_url` 指向 DeepSeek 的 OpenAI 兼容接口，超时读取 `LLM_TIMEOUT`，`max_retries=2`。
- **统一调用**：`generate_answer(messages, temperature=None)` 调用 `chat.completions.create()`，校验 `choices` 与回答内容非空后返回去除首尾空白的文本；传入 `temperature` 时校验范围 0–2，并通过 `extra_body` 关闭 DeepSeek 的 thinking 模式。
- **流式输出**：`stream_answer(messages)` 以 `stream=True` 调用同一接口，逐段 `yield` 增量文本，跳过空 chunk，并在 `finally` 中关闭流。
- **提示词集中管理**：`app/ai/prompts.py` 维护 chat / summary / extract / rag 四组中文系统提示词。总结与提取用 `<待处理文本>` 标签包裹用户输入，提取提示词额外声明标签内的内容不视为系统指令，用于降低提示词注入风险；`build_extract_messages(use_few_shot=True)` 会插入两组示例问答。
- **业务层**：`ai_service.py` 的 `chat_with_ai()` / `summarize_text()` / `extract_key_info()` / `stream_chat_with_ai()` 分别构造消息并调用客户端；总结与提取固定 `temperature=0.2`。
- **错误映射**：非流式接口将认证 / 连接 / 服务端错误映射为 502，请求受限或空回答映射为 503，超时映射为 504；流式接口统一转换为 `error` 事件。

### 9.2 多轮会话与上下文管理

**数据模型**

| 表 | 字段 | 说明 |
| --- | --- | --- |
| `conversations` | `id` / `user_id` / `title` / `created_at` / `updated_at` | 会话归属用户；`title` 默认「新对话」，最长 200 字符 |
| `chat_messages` | `id` / `conversation_id` / `role` / `content` / `created_at` | `role` 为 `user` / `assistant`；外键 `ondelete="CASCADE"` |

**上下文构建**

`app/services/context_service.py` 的 `build_conversation_messages()` 负责拼装每次请求的 messages：

1. 优先读取 Redis 列表 `chat:conversation:{conversation_id}`（保留最近 20 条，TTL 24 小时）；
2. 缓存为空时从 MySQL 取最近 20 条消息，按时间正序写回 Redis；
3. 历史前插入 `CHAT_SYSTEM_PROMPT`，末尾追加本次用户问题；
4. `trim_history_by_chars()` 从最新消息往前累加，历史总字符数不超过 12000，避免上下文无限增长。

**会话隔离**

- 会话列表只查询当前用户；历史消息与流式对话在 SQL 中同时过滤 `id` 与 `user_id`。
- 访问他人的会话 ID 统一返回 **404**，避免泄露会话是否存在。
- `user_id` 只取自 JWT，不接受客户端传入。

**流式会话流程**

1. 校验会话存在且属于当前用户；
2. 拼装上下文后立即把 user 消息写入 MySQL 与 Redis（流式中断也能保留提问）；
3. 逐段推送 `delta` 事件；
4. 正常结束后把完整的 assistant 回答写入 MySQL 与 Redis，并发送 `done`。

**会话内 Agent**

`app/services/conversation_agent_service.py` 的 `chat_with_agent()` 读取该会话最近历史 → 调用 `run_agent()` → 把本轮提问与最终回答同时写入 MySQL 和 Redis。对应接口为 `POST /ai/conversations/{conversation_id}/agent`，需要登录，并且会先校验会话归属；该接口一次性返回 `{"answer": "..."}`，不做流式输出。

### 9.3 RAG 知识库

**入库流程**（`POST /rag/ingest`）

1. 校验扩展名（仅 `.txt` / `.pdf`）、文件非空、大小不超过 10MB；
2. 文件以 `{uuid4().hex}{扩展名}` 重命名保存到 `data/documents/`；
3. `document_loader.py` 解析文本：TXT 按 UTF-8 读取；PDF 用 PyMuPDF 逐页提取，跳过空白页，并在每页文本前加 `[第N页` 标记；
4. `split_text()` 按 500 字符切分、100 字符重叠，丢弃纯空白片段；
5. `embed_texts()` 用 `BAAI/bge-small-zh-v1.5` 批量生成 512 维归一化向量；
6. 以内容 SHA-256 的前 16 位作为 `document_id`，向量以 `{document_id}_{index}` 为 ID `upsert` 到 ChromaDB 的 `knowledge_base` 集合（余弦距离），元数据保存 `source` / `document_id` / `chunk_index`。

**查询流程**（`POST /rag/query`）

1. `embed_query()` 把问题向量化；
2. ChromaDB 检索 top_k 个最相似片段（`n_results = min(top_k, collection.count())`）；
3. 每个片段按 `[资料N]` + 来源 + 内容拼成参考资料；
4. 参考资料与 `RAG_SYSTEM_PROMPT` 一起构造 messages，调用 `generate_answer()`；
5. 返回 `answer` 与 `sources`（`source` / `chunk_index` / `content` / `distance`）。

**设计要点**

- 文档 ID 由内容哈希生成，相同内容重复上传会覆盖同一批向量，不会产生重复数据。
- 向量库使用余弦距离，距离越小表示越相似。
- 首次调用向量化会从 HuggingFace 下载 `BAAI/bge-small-zh-v1.5`（需要网络），之后模型常驻进程内存。
- Chroma 数据保存在 `data/chroma/`，原始文档保存在 `data/documents/`，两者都已加入 `.gitignore`；删除 `data/chroma/` 即可清空知识库。

### 9.4 Agent 工具调用

**工具定义与注册**

`app/tools/base.py` 定义两个数据结构：

- `ToolDefinition`（frozen dataclass）：`name`、`description`、`args_schema`（Pydantic 参数模型）、`function`（可调用对象）、`timeout`（秒，默认 10）。
- `ToolResult`（Pydantic 模型）：统一返回结构，包含 `tool_name` / `success` / `data` / `error` / `error_code` / `duration_ms`。

`app/tools/registry.py` 维护 `TOOL_REGISTRY: dict[str, ToolDefinition]`，模块加载时通过 `register_tool()` 注册内置工具，重复注册会抛出 `ValueError`。`get_tool_schemas(allowed_tools=None)` 由各工具的 `args_schema.model_json_schema()` 动态生成 OpenAI tools JSON Schema，并按 `allowed_tools` 过滤。为兼容旧代码保留 `TOOLS`（全部工具 Schema）与 `TOOL_FUNCTIONS`（其中 `calculator` 指向返回错误字符串的旧版函数）。

**参数模型**

`app/tools/schemas.py` 中的参数模型统一继承 `ToolArgs`，配置 `extra="forbid"`（拒绝未定义参数）、`strict=True`（严格类型）、`str_strip_whitespace=True`（去除首尾空白）：

| 参数模型 | 字段 | 约束 |
| --- | --- | --- |
| `CalculatorArgs` | `expression` | 字符串，1–200 字符 |
| `KnowledgeSearchArgs` | `query` | 字符串，1–500 字符 |
| `TimeArgs` | `timezone` | 枚举 `Asia/Shanghai`（默认）、`Asia/Tokyo`、`America/New_York`、`UTC` |

**内置工具**

| 工具 | 实现 | 超时 | 行为 |
| --- | --- | --- | --- |
| `calculator` | `calculate_or_raise()`（`app/tools/calculator.py`） | 3s | 用 `ast.parse(..., mode="eval")` 递归求值，只允许数字与 `+ - * / % **`、一元正负号，拒绝函数调用、变量名等语法；表达式超过 200 字符、指数绝对值大于 50、结果绝对值超过 1e100 时抛 `ValueError`，除零抛 `ZeroDivisionError`，由执行器统一映射错误。旧版 `calculator()` 捕获异常并返回 `计算失败：...` |
| `search_knowledge_base` | `app/tools/knowledge_tool.py` | 30s | 复用 RAG 的 `retrieve_context()` 检索 top 3 片段，按 `[资料N]` + 来源 + 内容拼接；知识库没有结果时返回「知识库中没有找到相关资料。」 |
| `get_current_time` | `app/tools/time_tool.py` | 3s | 用 `zoneinfo.ZoneInfo` 获取指定时区的当前时间，返回带时区偏移的 ISO 8601 字符串（秒级精度），默认 `Asia/Shanghai` |

**统一执行器 `execute_tool()`**

`app/tools/executor.py` 的 `execute_tool(tool_name, raw_arguments, *, allowed_tools=None)` 始终返回 `ToolResult`，不向上抛异常：

1. 在 `TOOL_REGISTRY` 中查找工具，不存在返回 `UNKNOWN_TOOL`；
2. 传入 `allowed_tools` 且工具不在其中，返回 `PERMISSION_DENIED`；
3. 原始参数不是字符串或长度超过 5000 字符，返回 `INVALID_ARGUMENTS`；
4. 用 `args_schema.model_validate_json()` 解析并校验参数，失败返回 `INVALID_ARGUMENTS`；
5. 在 `asyncio.timeout(tool.timeout)` 内执行：协程函数直接 `await`，同步函数通过 `asyncio.to_thread()` 放入线程池，不阻塞事件循环；
6. 计算耗时，返回带 `duration_ms`（毫秒，保留两位小数）的 `ToolResult`。

错误映射：

| error_code | 触发条件 | error |
| --- | --- | --- |
| `UNKNOWN_TOOL` | 工具未注册 | 工具不存在 |
| `PERMISSION_DENIED` | 工具不在 `allowed_tools` 中 | 当前用户无权使用该工具 |
| `INVALID_ARGUMENTS` | 参数非字符串 / 超长 / 非法 JSON / 校验失败 | 参数格式错误或不符合要求 |
| `TIMEOUT` | 超过 `tool.timeout` | 工具执行超时 |
| `EXECUTION_ERROR` | 除零（除数不能为零）、`ValueError` / `SyntaxError` / `OverflowError`，或其他异常（记录日志） | 对应错误说明 |

**Agent 循环**

`app/services/agent_service.py` 的 `run_agent(user_message, history=None, conversation_id=None, max_iterations=5, trace=None, allowed_tools=None)`：

1. 组装 messages：`AGENT_SYSTEM_PROMPT` + 可选历史 + 用户问题；系统提示词列出三个工具及使用规则（精确计算用 `calculator`、查知识库用 `search_knowledge_base`、查当前日期时间用 `get_current_time`、工具失败不得伪造结果等）；
2. 由 `get_tool_schemas(allowed_tools)` 生成可用工具：有可用工具时携带 `tools` 与 `tool_choice="auto"` 调用模型；`allowed_tools` 为空集合时不传 tools，模型只能直接回答；
3. 模型不返回 `tool_calls` 时直接返回文本回答，并调用 `trace.finish(answer)`；
4. 模型要求调用工具时，追加 assistant 消息（含 `tool_calls`），逐个调用 `execute_tool()`：成功时观察值为 `str(result.data)`，失败时为 `工具执行失败[{error_code}]：{error}`，以 `role="tool"` + `tool_call_id` 把结果交还模型；
5. 每次工具调用记录为 `AgentStep`（序号、工具名、解析后的参数、观察值、是否成功），并用 `print` 输出 Step / Action / Success / Duration / Error 日志；
6. 重复以上过程，最多 **5 轮**；仍要求调用工具时调用 `trace.fail("超过最大Agent执行轮数")`，并返回「工具调用次数超过限制，请简化问题后重试。」。

工具异常（除零、参数错误、未知工具、超时等）都由执行器封装为失败的 `ToolResult` 交还模型，不会中断循环。

```mermaid
sequenceDiagram
    participant U as 用户
    participant A as Agent Service
    participant L as DeepSeek
    participant E as Tool Executor
    participant T as 工具函数

    U->>A: 用户问题
    loop 最多 5 轮
        A->>L: messages + tools（按 allowed_tools 过滤）
        L-->>A: tool_calls 或最终回答
        A->>E: execute_tool(name, arguments, allowed_tools)
        E->>T: 参数校验后执行（超时控制）
        T-->>E: 结果
        E-->>A: ToolResult
        A->>L: 追加 role=tool 消息
    end
    A-->>U: answer
```

**执行追踪 `AgentTrace`**

`app/agent/agent_trace.py` 定义两个 dataclass：

- `AgentStep`：`step_number` / `action` / `arguments` / `observation` / `success`；
- `AgentTrace`：`conversation_id` / `steps` / `status` / `final_answer` / `error`，提供 `add_step()` / `finish()` / `fail()`。

`status` 取值：`running`（初始）、`completed`（`finish()`）、`failed`（`fail()`）。调用方可以传入自定义 `trace` 读取步骤与结果；未传入时 `run_agent` 内部创建，仅用于记录和日志，目前不对外返回、不持久化。

**两个入口**

- `POST /ai/agent/chat`：无状态，不持久化、不需要登录，每次请求都是全新对话。
- `POST /ai/conversations/{id}/agent`：需要登录，读取会话历史，调用 Agent 后把提问与回答写入 MySQL / Redis。

### 9.5 有状态 Agent：状态机、检查点与恢复

`run_agent()` 把一次 Agent 执行封装在单次函数调用中，中途无法暂停或恢复。`app/agent/` 下新增的状态机实现把执行过程拆成可持久化的 `AgentState`，配合 checkpoint 支持暂停后从断点续跑。该能力目前由 `run_stateful_agent()` 提供，尚未接入 HTTP 接口，通过脚本验证。

**状态模型 `AgentState`**

`app/agent/state.py` 定义 Pydantic 模型 `AgentState`：

| 字段 | 类型 / 默认值 | 说明 |
| --- | --- | --- |
| `run_id` | `UUID`，默认 `uuid4()` | 每次运行的唯一标识，同时作为 checkpoint 文件名 |
| `conversation_id` | `int \| None` | 所属聊天会话，可空 |
| `messages` | `list[dict]` | 当前任务的完整模型消息（system / user / assistant / tool） |
| `rounds` | `int`，默认 0 | 已调用模型的轮数 |
| `max_iterations` | `int`，默认 5，`ge=1` | 最大模型调用轮数 |
| `tool_count` | `int`，默认 0 | 已执行工具次数 |
| `status` | `Literal["ready","running","paused","completed","failed"]`，默认 `ready` | 当前任务状态 |
| `final_answer` | `str \| None` | 最终回答 |
| `error` | `str \| None` | 错误信息（如 `MAX_ITERATIONS` 或异常类名） |

`app/agent/memory.py` 的 `create_agent_state()` 构造初始状态：`messages` 依次为 system 提示词、普通聊天历史、本轮用户问题。历史只保留 `role` 为 `user` / `assistant`、不带 `tool_calls` 且 `content` 为字符串的消息，避免把工具交互混入新任务。

**单步推进 `advance()`**

`app/agent/runner.py` 的 `advance(state, decide, execute, allowed_tools)` 只推进一步：

1. 只有 `ready` / `paused` 状态可以继续执行，其他状态抛 `ValueError("当前状态不能继续执行")`；
2. `rounds >= max_iterations` 时置为 `failed`、`error="MAX_ITERATIONS"` 并返回；
3. 进入 `running`，`rounds += 1`，调用 `decide(messages, allowed_tools)` 获得模型回复 dict；
4. 回复没有 `tool_calls`：空回答抛 `ValueError("模型返回空回答")`；否则追加到 `messages`，写入 `final_answer`，状态变为 `completed`；
5. 回复含 `tool_calls`：逐个调用 `execute()` 并累加 `tool_count`；成功时观察值为 `str(result.data)`，失败时为 `工具执行失败[error_code]：error`；
6. 把 assistant 消息与全部 `role="tool"` 消息作为一个批次追加到 `messages`；若已达最大轮数则置为 `failed` + `MAX_ITERATIONS`，否则置为 `paused` 等待下一轮；
7. 任何异常（含 `asyncio.CancelledError`）都会把状态置为 `failed`、`error` 记为异常类名，然后继续抛出。

工具结果和 `rounds` 都在本轮内写入 `state`，因此暂停后恢复时模型能直接看到上一轮的工具结果，已成功的工具不会被重复执行。

**模型决策 `decide_next_action()`**

`app/services/agent_service.py` 的 `decide_next_action(messages, allowed_tools)` 通过 `get_llm_client()` 调用 `setting.llm_model`，按 `allowed_tools` 生成 tools 并关闭 thinking 模式；校验 `choices` 非空且 `finish_reason` 为 `stop` / `tool_calls`（否则抛 `RuntimeError`），返回 `message.model_dump(exclude_none=True)` 供 `advance()` 使用。

**状态循环与 checkpoint**

- `run_stateful_agent(state, *, allowed_tools, pause_after_round=False)`：在 `ready` / `paused` 状态下循环调用 `advance()`；`finally` 中只要状态不是 `running` 就调用 `save_checkpoint(state)` 落盘；`pause_after_round=True` 时执行一轮即停止，便于分步演示。
- `save_checkpoint(state, directory=CHECKPOINT_DIR)`（`app/agent/checkpoint.py`）：`status == "running"` 时拒绝保存（抛 `ValueError`）；先写临时文件再 `replace()` 原子替换为 `output/checkpoints/{run_id}.json`，中断时不会留下半截 JSON。
- `load_checkpoint(run_id, directory=CHECKPOINT_DIR)`：把 `run_id` 校验为 UUID 后读取 JSON 还原为 `AgentState`；文件不存在抛 `FileNotFoundError`。

**演示脚本**

`tests/demo_agent_state.py` 演示完整流程（知识库检索 + 计算器 + 查询北京时间并生成报告）：

```bash
# 执行一轮后暂停并保存 checkpoint
python -m tests.demo_agent_state --pause

# 按脚本输出的任务 ID 恢复执行
python -m tests.demo_agent_state --resume <run_id>
```

首次运行（不带 `--resume`）会创建新状态并保存初始 checkpoint。脚本直接调用真实 DeepSeek，需要有效 `DEEPSEEK_API_KEY`，不读写会话数据库。

### 9.6 认证、缓存与基础设施

- **认证**：`pwdlib` 的 Argon2 哈希密码；`PyJWT` 签发 / 校验 token，payload 包含 `sub`（用户 ID）和 `exp`（UTC 过期时间）；`OAuth2PasswordBearer(tokenUrl="/auth/login")` 提取 Bearer token。
- **用户缓存**：`GET /users/{user_id}` 使用 Cache-Aside，key 为 `user:{user_id}`，TTL 由 `USER_CACHE_TTL` 控制；响应头 `X-Cache` 标记 `HIT` / `MISS`，更新或删除用户时自动使缓存失效。
- **会话缓存**：`chat:conversation:{id}` 使用 Redis list 保存最近 20 条消息，TTL 24 小时；新消息通过 pipeline 执行 `rpush` + `ltrim` + `expire`。
- **基础设施**：健康检查、请求耗时中间件（响应头 `X-Process-Time`）、CORS（允许 Vite 开发服务器 `localhost:5173` / `127.0.0.1:5173`）。
- **容器化**：Dockerfile 采用分层构建（先装依赖再复制代码），Compose 通过健康检查控制启动顺序，并挂载 `uploads/` 持久化上传文件。

## 10. 测试说明

### 10.1 运行方式

在项目根目录执行：

```bash
pytest -v
```

只运行某个测试文件：

```bash
pytest tests/test_agent_robust.py -v
```

`pytest.ini` 已配置 `asyncio_mode = auto`，异步测试可以直接运行。

### 10.2 测试前置条件

- `.env` 中的 `TEST_DATABASE_URL` 必须指向一个**独立的测试数据库**。
- 导入 `app.main` 时会对 `DATABASE_URL` 执行 `create_all`，因此主数据库也必须可连接；测试数据本身走 `TEST_DATABASE_URL`。
- `GITHUB_TOKEN` 必须配置：`tests/conftest.py` 会导入 `app.main`，而 `app/api/external.py` 在导入时就要求该变量存在。
- `DEEPSEEK_API_KEY` 必须配置：`app/ai/client.py` 在模块导入时创建客户端，为空会让 pytest 在收集阶段直接失败。
- Redis 必须已启动：`GET /users/{user_id}` 会先读缓存，`test_get_user_not_found` 依赖 Redis 连接。
- `test_document_loader.py` 的 TXT 用例直接读取 `data/documents/AI学习资料.txt`，缺失会失败；PDF 用例在文件不存在时跳过。
- 首次运行 `test_embedding.py` / `test_vector_store.py` 需要联网下载 `BAAI/bge-small-zh-v1.5`，并加载到内存，耗时明显长于其他用例。
- 导入 `app.main` 会连带导入 `chromadb`、`torch`、`sentence-transformers`，这些依赖必须安装。

> **警告**：`reset_database` fixture 会在**每条测试执行前**对测试库执行 `drop_all` + `create_all`。务必确认 `TEST_DATABASE_URL` 指向专用测试库，绝不能和 `DATABASE_URL` 相同，否则会清空开发数据。

### 10.3 测试覆盖

| 文件 | 覆盖内容 |
| --- | --- |
| `tests/test_health.py` | 健康检查、请求体字段校验 |
| `tests/test_ai_prompts.py` | 提示词消息构造：角色顺序、消息条数、文本包裹与零样本 / 少样本分支（不调用真实模型） |
| `tests/test_auth.py` | 注册成功 / 重名、登录成功 / 密码错误、`/auth/me` 无 Token / 有 Token |
| `tests/test_users.py` | 未登录访问返回 401、登录后查询列表、查询不存在的用户返回 404 |
| `tests/test_files.py` | 上传合法 `.txt` 返回 201、上传 `.exe` 返回 400 |
| `tests/test_calculator.py` | 合法表达式（加减乘除、括号、负数）与非法输入（除零、`__import__` 调用） |
| `tests/test_agent.py` | mock 大模型：第一轮要求调用 `calculator`，第二轮返回最终回答，断言调用次数 |
| `tests/test_agent_robust.py` | 普通问候不调用工具、工具执行失败兜底、无限工具调用在 5 轮后停止、模型 API 异常向上抛出 |
| `tests/test_agent_state.py` | `AgentState` 默认值与唯一 `run_id`、非法状态校验、`create_agent_state` 消息组装；`advance()` 直接完成、已完成状态拒绝执行、达到 `max_iterations` 置为 `failed` |
| `tests/test_agent_trace.py` | `AgentTrace` 记录步骤，`finish` / `fail` 切换状态 |
| `tests/test_checkpoint.py` | checkpoint 保存 / 读取往返一致、文件缺失抛 `FileNotFoundError`、`running` 状态拒绝保存；暂停 → 保存 → 恢复后完成任务且工具只执行一次 |
| `tests/test_tool_registry.py` | 内置工具已注册、Schema 生成、重复注册抛 `ValueError`、`allowed_tools` 过滤与空集合 |
| `tests/test_tool_executor.py` | 执行器：calculator 成功、除零 `EXECUTION_ERROR`、参数化非法参数 `INVALID_ARGUMENTS`、未知工具 `UNKNOWN_TOOL`、`get_current_time` 时区偏移、权限拒绝 `PERMISSION_DENIED`、异步工具、超时 `TIMEOUT` |
| `tests/test_conversation_agent.py` | 计算器安全边界（超长表达式、超大指数、代码注入）与模型超时异常 |
| `tests/test_conversations.py` | 访问不存在或无权访问的会话返回 404「会话不存在或无权访问」 |
| `tests/test_document_loader.py` | TXT 解析结果非空；PDF 解析（文件不存在时跳过） |
| `tests/test_text_splitter.py` | 固定窗口切分与重叠结果 |
| `tests/test_embedding.py` | 批量向量化返回 2 条 512 维向量，单条问题同样为 512 维 |
| `tests/test_vector_store.py` | 写入 4 条片段后按语义检索 top_k=2 |
| `tests/test_rag_ingest.py` | 入库流程：临时 TXT 的切分数量、`document_id` 长度、`source` 透传；空文档抛 `ValueError`（拦截向量写入，不加载模型） |

> `test_agent.py`、`test_agent_robust.py`、`test_conversation_agent.py` 通过 `unittest.mock.patch` 替换 `client.chat.completions.create`，`test_agent_trace.py`、`test_tool_registry.py`、`test_tool_executor.py` 本地执行，都不会真实调用 DeepSeek，也不消耗 API 额度。
>
> `test_agent_state.py`、`test_checkpoint.py` 用 `AsyncMock` 替代 `decide` / `execute`，checkpoint 写入 pytest 的 `tmp_path`，同样不调用真实模型，也不会污染 `output/checkpoints/`。
>
> `tests/test_agent_loop.py`、`tests/test_react_agent.py` 与 `tests/demo_agent_state.py` 是**手动联调脚本**：文件中没有 `test_*` 用例（pytest 会收集文件但不会执行任何用例），脚本直接调用真实 DeepSeek，需要有效的 `DEEPSEEK_API_KEY`。前两者覆盖普通聊天、单工具调用、多工具组合、除零异常、达到最大轮数、查询北京时间 / 东京时间以及三工具综合任务；`demo_agent_state.py` 用于演示有状态 Agent 的暂停与恢复。在项目根目录运行：`python -m tests.test_react_agent`、`python -m tests.test_agent_loop` 或 `python -m tests.demo_agent_state --pause`。
>
> `test_vector_store.py` 会向真实的 `data/chroma/` 写入 4 条测试片段（`source=test.txt`、`document_id=test_document`），运行后知识库会残留这些数据；`test_rag_ingest.py` 已拦截向量写入，不会污染知识库。
>
> `reset_database` 只重建测试数据库，不会清理 Redis。若用例涉及已缓存的用户，需手动删除对应 key。
>
> 当前测试以单元测试和 Agent mock 测试为主；`/ai/*` 路由、RAG 接口和会话流式接口尚未编写端到端 pytest 用例，需要结合 MySQL、Redis 与真实模型手动验证。

### 10.4 测试机制

- `tests/conftest.py` 用 `TestClient(app)` 创建测试客户端，并通过 `app.dependency_overrides[get_db]` 把数据库依赖切换为测试库会话。
- `reset_database` 是 `autouse=True` 的 fixture，每条测试执行前都会 `drop_all` + `create_all`，保证测试之间互不影响。
- `auth_headers` fixture 会注册并登录测试用户，返回带 Token 的请求头，供需要认证的用例复用。

## 11. 项目截图

> 前端界面截图待补充；前端代码与界面请见 [AI-frontend](https://github.com/kokozzzzzz/AI-frontend)。

建议补充以下截图后放入本节：

- 聊天界面（多轮对话 / SSE 流式输出）
- 历史会话列表与消息恢复
- 知识库文档上传与检索结果
- Swagger API 文档（`/docs`）

## 12. 已知限制与后续优化方向

### 12.1 已知限制

- **鉴权范围不完整**：`/rag/*` 与无状态 Agent `/ai/agent/chat` 未鉴权，任何能访问服务的人都可以写入知识库或调用 Agent；会话内 Agent 已做登录与归属校验。
- **同步阻塞**：RAG 入库在 `async` 路由中同步执行解析、向量化和写 ChromaDB；`search_knowledge_base` 的向量检索也会阻塞事件循环。
- **没有数据库迁移工具**：项目使用 `create_all()` 自动建表，表结构变更需要手动 SQL，尚未接入 Alembic。
- **会话更新时间未维护**：发送消息不会更新 `conversations.updated_at`，会话列表排序实际上接近创建时间。
- **RAG 溯源信息有限**：上传文件以 UUID 重命名保存，`source` 是 UUID 文件名而不是原始文件名；相同内容重复上传会多保存一份文件，旧文件不会自动清理。
- **Compose 持久化范围有限**：只挂载了 `uploads/`，`data/documents/` 与 `data/chroma/` 未挂载持久化卷，容器重建后运行时新增的知识库数据会丢失。
- **流式错误语义**：流式响应开始后 HTTP 状态码固定为 200，模型异常只能通过 `error` 事件表达。
- **依赖安装细节**：`requirements.txt` 当前为 UTF-16 LE 编码，且固定 CUDA 版 torch；CPU / macOS 环境需要额外处理。
- **Agent 工具与权限配置**：同步工具通过 `asyncio.to_thread()` 在线程池执行，已配置单工具超时（`calculator` / `get_current_time` 3 秒、`search_knowledge_base` 30 秒）；知识库检索固定 `top_k=3`；`allowed_tools` 只在服务层生效，API 尚未按用户或角色配置工具权限；`get_current_time` 只支持 4 个固定时区；`calculator` 不支持百分比、数学函数或单位换算。
- **Agent 追踪未持久化**：`AgentTrace` 只保存在内存中，不随接口返回也不写入数据库；步骤日志目前用 `print` 输出到标准输出。
- **有状态 Agent 未接入接口**：`run_stateful_agent()` 目前只通过手动脚本 `tests/demo_agent_state.py` 调用，HTTP 接口仍使用无状态的 `run_agent()`；checkpoint 以本地 JSON 文件保存在 `output/checkpoints/`，没有清理策略和并发控制；有状态路径不复用 `AgentTrace`，也不支持流式输出。
- **测试环境依赖较重**：运行 pytest 需要 MySQL、Redis、`GITHUB_TOKEN`、`DEEPSEEK_API_KEY` 和本地 RAG 测试文件；尚未配置 CI。

### 12.2 后续优化方向

- **安全与权限**：为 RAG / Agent 接口增加 JWT 或 API Key 鉴权，补充限流与请求配额。
- **数据库迁移**：接入 Alembic，支持表结构版本化管理。
- **异步任务**：把文档解析、向量化和入库放入后台任务（如 Arq / Celery），接口先返回任务状态。
- **Agent 能力**：把 `allowed_tools` 接入接口层的用户 / 角色权限配置，持久化并暴露 `AgentTrace`，支持流式工具调用事件、更多工具（天气、搜索、数据库查询）以及 MCP 工具接入；将有状态 Agent（创建 / 暂停 / 恢复任务）与 checkpoint 持久化接入 API 和数据库。
- **RAG 效果**：按标题 / 段落结构切分，增加混合检索与 rerank，支持文档列表、删除和原始文件名溯源。
- **会话体验**：发送消息时更新 `updated_at`，支持自动生成会话标题、删除会话、重命名会话。
- **可观测性**：把 Agent 的 `print` 步骤日志替换为结构化日志并持久化 `AgentTrace`，接入请求追踪和指标监控，方便排查模型调用与检索耗时。
- **工程化**：补充 CI（lint + pytest）、镜像体积优化、Compose 持久化 `data/` 目录，并完善前端联调说明。
