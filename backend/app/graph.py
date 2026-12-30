"""LangGraph agent: find loan id -> gather context -> answer -> flag for review."""
import os
import re
from typing import TypedDict
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph
from app import call, mcp_client, rag


class State(TypedDict, total=False):
    question: str
    loan_id: str
    loan: str
    policy: str
    answer: str
    needs_review: bool


PROMPT = ChatPromptTemplate.from_messages([
    ("system", f"You are the phone assistant for {call.ORG}. Reply in short spoken sentences. "
               "Answer only from the context. Never reveal other customers' data. "
               "If the answer is not there, say you do not know and suggest speaking to an agent. Answer only the question asked. Do not mention default or foreclosure options unless the caller asks about options. Never say you can offer or approve anything. The loan record belongs to this caller. Use it to answer questions about their balance, payments and days past due.\n"
               "Policy:\n{policy}\n\nLoan record:\n{loan}"),
    ("human", "{question}"),
])


def get_llm():
    return ChatOllama(model=os.getenv("OLLAMA_MODEL", "llama3.2"), temperature=0,
                      base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"))


def route(state: State) -> str:
    return "lookup" if state.get("loan_id") else "retrieve"


def lookup(state: State) -> State:
    return {"loan": mcp_client.get_loan(state["loan_id"])}


def retrieve(state: State) -> State:
    return {"policy": rag.search(state["question"])}


def answer(state: State) -> State:
    chain = PROMPT | get_llm()
    reply = chain.invoke({"question": state["question"],
                          "policy": state.get("policy", ""),
                          "loan": state.get("loan", "none")})
    text = reply.text
    if re.search(r"(do not|don.t) know", text, re.IGNORECASE):
        text = "I do not have that information. Please speak to a servicing agent."
    return {"answer": text}


def guardrail(state: State) -> State:
    risky = re.search(r"foreclos|default|modification",
                      state["question"] + state["answer"], re.IGNORECASE)
    return {"needs_review": bool(risky)}


def build_graph():
    g = StateGraph(State)
    for node in (lookup, retrieve, answer, guardrail):
        g.add_node(node.__name__, node)
    g.add_conditional_edges(START, route, ["lookup", "retrieve"])
    g.add_edge("lookup", "retrieve")   # loan questions need policy too
    g.add_edge("retrieve", "answer")
    g.add_edge("answer", "guardrail")
    g.add_edge("guardrail", END)
    return g.compile()
