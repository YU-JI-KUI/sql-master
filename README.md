# SQL Master

用自然语言生成 SQL 语句。描述你的查询需求，AI 会在 DEV 数据库验证 SQL 的语法和逻辑，最终将可用的 SQL 返回给你，在生产环境执行获取真实数据。

## 环境要求

- Python 3.11+
- 能访问公司内网（DEV 数据库 + Anthropic 代理）

## 快速开始

**1. 创建虚拟环境并安装依赖**

```bash
python3 -m venv venv311
source venv311/bin/activate
pip3 install -r requirements.txt
```

**2. 配置环境变量**

```bash
cp .env.example .env
```

编辑 `.env`，填入数据库连接信息和 API Key（找项目负责人获取）。

**3. 启动服务**

```bash
./start.sh
```

默认监听 `0.0.0.0:8000`，局域网内其他同事可通过 `http://你的IP:8000` 访问。

如需指定 IP 和端口：

```bash
HOST=10.100.0.140 PORT=8000 ./start.sh
```

## 注意事项

- 此工具连接的是 **DEV 环境**数据库，查询结果仅供 SQL 验证，不反映生产数据
- 只支持 SELECT 查询，无法执行写操作
- 每个用户的对话历史在服务重启前会一直保留
