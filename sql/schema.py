import pymysql
from config import Config

def get_single_database_info(connection: pymysql.Connection, database: str) -> str:
    cursor = connection.cursor()
    connection.select_db(database)
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()

    db_info = f"数据库: {database}\n"

    # print(db_info)

    for table in tables:
        table_name = table[0]
        cursor.execute(f"DESCRIBE {table_name}")
        columns = cursor.fetchall()
        # columns 每行: (字段名, 类型, 是否null, key, default, extra)
        column_names = [col[0] for col in columns]
        db_info += f"  表: {table_name} ({', '.join(column_names)})\n"

    return db_info


def get_schema(database: str) -> str:
    print(f"------calling get_schema({database})-------")

    connection = pymysql.connect(
        host=Config.DB_HOST,
        port=int(Config.DB_PORT),
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        charset="utf8mb4"
    )

    try:
        return get_single_database_info(connection=connection, database=database)
    finally:
        connection.close()


def get_database_names() -> list:
    print(f"------calling get_database_names()-------")

    connection = pymysql.connect(
        host=Config.DB_HOST,
        port=int(Config.DB_PORT),
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        charset="utf8mb4"
    )
    try:
        cursor = connection.cursor()
        cursor.execute("SHOW DATABASES")
        dbs = cursor.fetchall()
        return [db[0] for db in dbs if db[0] not in Config.EXCLUDE_DBS]
    finally:
        connection.close()

