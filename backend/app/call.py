"""Call sessions. Plain code, not the LLM, decides who may hear loan data."""
import os
import secrets
from app import mcp_client

ORG = os.getenv("ORG_NAME", "Demo Home Loans")
SESSIONS: dict[str, dict] = {}   # in memory: fine for a tutorial only
FAILS: dict[str, int] = {}       # failed attempts per loan, across calls
MAX_ATTEMPTS = 3


def start() -> tuple[str, str]:
    token = secrets.token_urlsafe(16)
    SESSIONS[token] = {"loan_id": ""}
    return token, (f"Thank you for calling {ORG}. I am an AI assistant. "
                   "Please give your loan number and 4 digit phone code.")


def verify(token: str, loan_id: str, code: str) -> bool:
    session = SESSIONS[token]
    loan_id = loan_id.strip().upper()
    if FAILS.get(loan_id, 0) >= MAX_ATTEMPTS:
        return False
    if not mcp_client.verify_caller(loan_id, code.strip()):
        FAILS[loan_id] = FAILS.get(loan_id, 0) + 1
        return False
    session["loan_id"] = loan_id
    return True
