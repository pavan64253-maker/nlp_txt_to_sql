from decimal import Decimal
import mysql.connector


def get_connection():
    # Connect using the SELECT-only MySQL user for safety
    return mysql.connector.connect(
        host="localhost",
        user="ai_reader",
        password="Reader@123",
        database="company_db",
    )


def run_select_query(sql):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(sql)
    columns = [col[0] for col in cursor.description]
    raw_rows = cursor.fetchall()

    # Convert Decimal values (like salary) to float so JSON works easily
    rows = []
    for row in raw_rows:
        clean_row = []
        for value in row:
            if isinstance(value, Decimal):
                clean_row.append(float(value))
            else:
                clean_row.append(value)
        rows.append(clean_row)

    cursor.close()
    conn.close()
    return columns, rows
