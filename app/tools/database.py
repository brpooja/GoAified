
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv


# Load environment variables from project root
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


def get_db_connection():
    """Create a PostgreSQL database connection."""

    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        row_factory=dict_row,
        connect_timeout=5
    )


def get_employee_by_id(employee_id: str):
    """Fetch an employee record using their employee ID."""

    with get_db_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT employee_id, full_name, email,
                       department, job_title, leave_balance, manager
                FROM employees
                WHERE employee_id = %s
                """,
                (employee_id,)
            )

            return cursor.fetchone()


if __name__ == "__main__":

    employee = get_employee_by_id("EMP001")

    if employee:
        print("Database connection successful!")
        print("Employee details:")
        print(employee)
    else:
        print("Employee not found.")
