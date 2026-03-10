from sql.executor import execute_sql as real_execute_sql
from sql.schema import get_schema

EXECUTE_SQL_TOOL = {
    "name": "execute_sql",
    "description": "执行 SQL 查询语句并返回结果",
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "要执行的 SQL 查询语句"
            },
            "database": {
                "type": "string",
                "description": "要查询的数据库"
            }
        },
        "required": ["query", "database"]
    }
}

GET_SCHEMA_TOOL = {
    "name": "get_schema",
    "description": "获取指定数据库的表结构，包括所有表名和字段名",
    "input_schema": {
        "type": "object",
        "properties": {
            "database": {
                "type": "string",
                "description": "要查询结构的数据库名"
            }
        },
        "required": ["database"]
    }
}

def dispatch_tool(tool_name: str, tool_input: dict) -> str:
    if tool_name == "execute_sql":
        return real_execute_sql(tool_input["database"], tool_input["query"])
    if tool_name == "get_schema":
        return get_schema(tool_input["database"])
    return f"未知工具: {tool_name}"

