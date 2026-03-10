import pymysql
from config import Config

def execute_sql(database: str, query: str) -> str:
    print(f"------calling execute_sql-------")
    print(f"database: {database}, sql: {query}")

    connection = pymysql.connect(
        host=Config.DB_HOST,
        port=int(Config.DB_PORT),
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=database,
        charset="utf8mb4"
    )

    try:
        cursor = connection.cursor()
        try:
            cursor.execute(query)
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()

            header = " | ".join(columns)
            body = "\n".join([" | ".join(str(v) for v in row) for row in rows])

            return_str = f"查询返回 {len(rows)} 条记录：\n{header}\n{body}"
            print(return_str)
            
            return return_str
        except pymysql.Error as e:
            return f"SQL 执行错误：{e}"

    finally:
        connection.close()
