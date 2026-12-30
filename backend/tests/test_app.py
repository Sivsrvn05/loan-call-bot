"""No API key or database needed: external calls are replaced with fakes."""
import pandas as pd
from fastapi.testclient import TestClient
from langchain_core.language_models import FakeListChatModel
from app import call, graph, mcp_client, rag
from app.etl import clean_loans
from app.main import app


def test_clean_loans():
    raw = pd.DataFrame({"loan_id": [" ln-1 ", "LN-1", "LN-2"],
                        "balance": [10, 10, None],
                        "status": ["Current", "current", "current"]})
    out = clean_loans(raw)
    assert out["loan_id"].tolist() == ["LN-1"]
    assert out["status"].tolist() == ["current"]


def test_routing():
    assert graph.route({"loan_id": "LN-1002"}) == "lookup"
    assert graph.route({"loan_id": ""}) == "retrieve"

def test_agent_flow(monkeypatch):
    monkeypatch.setattr(mcp_client, "get_loan", lambda _: '{"days_past_due": 120}')
    monkeypatch.setattr(rag, "search", lambda _: "90+ days: default review")
    monkeypatch.setattr(graph, "get_llm",
                        lambda: FakeListChatModel(responses=["Default review."]))
    out = graph.build_graph().invoke({"question": "What next?", "loan_id": "LN-1003"})
    assert out["answer"] == "Default review."
    assert out["needs_review"] is True


def test_verification_locks_after_three_failures(monkeypatch):
    monkeypatch.setattr(mcp_client, "verify_caller", lambda _, code: code == "1111")
    token, _ = call.start()
    for _i in range(3):
        assert call.verify(token, "LN-9", "0000") is False
    token, _ = call.start()   # hanging up does not reset the lock
    assert call.verify(token, "LN-9", "1111") is False


def test_ask_needs_a_call():
    body = {"token": "fake", "question": "What is my balance?"}
    assert TestClient(app).post("/api/ask", json=body).status_code == 401

def test_unknown_answer_is_replaced(monkeypatch):
    fake = FakeListChatModel(responses=["I don't know. Want a plan?"])
    monkeypatch.setattr(graph, "get_llm", lambda: fake)
    out = graph.answer({"question": "Can I change my due date?"})
    assert out["answer"] == ("I do not have that information. "
                             "Please speak to a servicing agent.")


def test_lock_expires(monkeypatch):
    monkeypatch.setattr(mcp_client, "verify_caller", lambda _, code: code == "1111")
    now = [1000.0]
    monkeypatch.setattr(call.time, "time", lambda: now[0])
    token, _ = call.start()
    for _i in range(3):
        call.verify(token, "LN-8", "0000")
    assert call.verify(token, "LN-8", "1111") is False
    now[0] += 301
    assert call.verify(token, "LN-8", "1111") is True
