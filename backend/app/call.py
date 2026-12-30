"""Call sessions. Plain code, not the LLM, decides who may hear loan data."""
import os
import secrets
import time
from app import mcp_client

ORG = os.getenv("ORG_NAME", "Demo Home Loans")
SESSIONS: dict[str, dict] = {}   # in memory: fine for a tutorial only
FAILS: dict[str, tuple[int, float]] = {}   # loan: (failures, time of last one)
MAX_ATTEMPTS = 3
LOCK_SECONDS = 300


def start() -> tuple[str, str]:
    token = secrets.token_urlsafe(16)
    SESSIONS[token] = {"loan_id": ""}
    return token, (f"Thank you for calling {ORG}. I am an AI assistant. "
                   "Please give your loan number and 4 digit phone code.")


def verify(token: str, loan_id: str, code: str) -> bool:
    session = SESSIONS[token]
    loan_id = loan_id.strip().upper()
    count, last = FAILS.get(loan_id, (0, 0.0))
    if time.time() - last > LOCK_SECONDS:
        count = 0   # old failures are forgotten
    if count >= MAX_ATTEMPTS:
        return False
    if not mcp_client.verify_caller(loan_id, code.strip()):
        FAILS[loan_id] = (count + 1, time.time())
        return False
    FAILS.pop(loan_id, None)
    session["loan_id"] = loan_id
    return True