from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app import call
from app.graph import build_graph

app = FastAPI(title="Loan Call Bot")
graph = build_graph()


class Verify(BaseModel):
    token: str
    loan_id: str = Field(max_length=20)
    code: str = Field(pattern=r"^\d{4}$")


class Ask(BaseModel):
    token: str
    question: str = Field(min_length=3, max_length=500)


def session(token: str) -> dict:
    if token not in call.SESSIONS:
        raise HTTPException(401, "Start a call first")
    return call.SESSIONS[token]


@app.post("/api/call/start")
def start():
    token, greeting = call.start()
    return {"token": token, "greeting": greeting}


@app.post("/api/call/verify")
def verify(body: Verify):
    session(body.token)
    return {"verified": call.verify(body.token, body.loan_id, body.code)}


@app.post("/api/ask")
def ask(body: Ask):
    # The loan id comes from the verified session, never from the question.
    loan_id = session(body.token)["loan_id"]
    result = graph.invoke({"question": body.question, "loan_id": loan_id})
    return {"answer": result["answer"], "needs_review": result["needs_review"]}
