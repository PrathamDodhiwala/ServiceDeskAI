import os
import re
import psycopg

from pathlib import Path
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv(Path(__file__).resolve().parent / ".env")

mcp = FastMCP("Employee records")


@mcp.tool()
def leave_balance(employee_id: str) -> dict:
    """Retrieve remaining leave days for a synthetic employee."""

    if not re.fullmatch(r"E\d{3}", employee_id):
        return {"error": "Invalid ID"}

    with psycopg.connect(
        host="127.0.0.1",
        hostaddr="127.0.0.1",
        port=5432,
        dbname="helpdesk",
        user="helpdesk",
        password=os.getenv("POSTGRES_PASSWORD", "demo"),
        connect_timeout=5
    ) as conn:

        with conn.cursor() as cur:
            cur.execute(
                "SELECT leave_days FROM employees WHERE id = %s",
                (employee_id,)
            )
            row = cur.fetchone()

    if row:
        return {"leave_days": row[0]}

    return {"error": "Not found"}


if __name__ == "__main__":
    mcp.run(transport="stdio")