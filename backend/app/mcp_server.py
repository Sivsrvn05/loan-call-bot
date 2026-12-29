"""MCP server: exposes the loan database as a tool any MCP client can call."""
import json
import os
from mcp.server.fastmcp import FastMCP
from sqlalchemy import create_engine, text

mcp = FastMCP("loan-tools")


def _row(loan_id: str) -> dict:
    engine = create_engine(os.environ["DATABASE_URL"])
    query = text("SELECT * FROM loans WHERE loan_id = :id")   # no SQL injection
    with engine.connect() as conn:
        row = conn.execute(query, {"id": loan_id.upper()}).mappings().first()
    return dict(row) if row else {}


@mcp.tool()
def verify_caller(loan_id: str, code: str) -> str:
    """Check the caller's 4 digit phone code. Returns yes or no."""
    return "yes" if code and _row(loan_id).get("phone_code") == code else "no"


@mcp.tool()
def get_loan(loan_id: str) -> str:
    """Look up one loan by id, for example LN-1002."""
    row = _row(loan_id)
    row.pop("phone_code", None)   # the secret never reaches the LLM
    return json.dumps(row or {"error": "loan not found"})


if __name__ == "__main__":
    mcp.run()   # stdio transport
