from sqlalchemy import text
from app.database.session import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("""
            SELECT TABLE_NAME
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """))

        tables = result.fetchall()

        print(f"Number of tables: {len(tables)}")

        for table in tables:
            print(table[0])

except Exception as e:
    print(e)