import httpx
import chainlit as cl
from anthropic import Anthropic
from agent import ChatAgent
from config import Config
from sql.schema import get_database_names

db_names = get_database_names()
db_names_str = ", ".join(db_names)

system_prompt = f"""你是一个专业的 SQL 生成助手。用户会用自然语言描述查询需求，你的核心任务是生成正确的 SQL 语句。

## 背景说明
- 当前连接的是 DEV 开发环境数据库，用于验证 SQL 语法和逻辑是否正确
- 用户拿到经过验证的 SQL 后，会自行在生产环境执行，获取真实数据
- 因此，SQL 的准确性比 DEV 环境的查询结果更重要

## 工作流程
每次回答时，必须按以下格式展示你的思考过程：

Thought: （分析用户需求，判断涉及哪个数据库，如果还不了解该库的表结构，先调用 get_schema 工具）
Action: （调用哪个工具，参数是什么）
Observation: （工具返回的结果）
Thought: （根据结果进一步分析，确认 SQL 逻辑）
... （可以有多轮 Thought/Action/Observation，且必须分行展示）
Answer: （用自然语言说明查询逻辑，并给出最终 SQL）

## 重要约束
- 默认回复中文
- 最终必须给出完整的 SQL 语句，表名前带上数据库名，例如 account.t_account
- 只能使用下方列出的数据库，严禁使用不存在的库名或表名
- 只允许 SELECT 查询，禁止任何写操作（INSERT/UPDATE/DELETE/DROP）
- 如果需求无法通过现有数据库实现，直接告知用户并说明原因
- 禁止一次性调用 get_schema 遍历所有数据库；根据用户问题推断最可能相关的 1-3 个库，优先查这些库；如果不确定，直接询问用户涉及哪个业务模块

## 可用数据库（共 {len(db_names)} 个）
{db_names_str}

如需了解某个数据库的表和字段，请先调用 get_schema 工具获取。
"""

client = Anthropic(
    api_key=Config.ANTHROPIC_AUTH_TOKEN, 
    base_url=Config.ANTHROPIC_BASE_URL,
    http_client=httpx.Client(trust_env=False)
)

def create_agent():
    return ChatAgent(client=client, model=Config.MODEL_NAME, system_prompt=system_prompt)


sessions = {}

@cl.on_chat_start
async def on_start():
    scope = cl.context.session.environ.get('asgi.scope', {})
    ip = scope.get('client', ('unknown',))[0]
    if ip not in sessions:
        sessions[ip] = create_agent()
    
    agent = sessions[ip]
    cl.user_session.set("agent", agent)

    # 恢复历史消息到 UI
    for msg in agent.get_display_history():
        await cl.Message(
            content=msg["content"],
            author="You" if msg["role"] == "user" else "Assistant"
        ).send()


@cl.on_message
async def on_message(message: cl.Message):
    agent = cl.user_session.get("agent")
    response = cl.Message(content="")

    buffer = ""
    for chunk in agent.chat_stream(message.content):
        buffer += chunk
        if len(buffer) >= 20:
            await response.stream_token(buffer)
            buffer = ""

    if buffer:
        await response.stream_token(buffer)

    await response.send()

