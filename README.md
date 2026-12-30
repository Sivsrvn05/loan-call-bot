# Loan Call Bot

A customer calls (simulated in the browser), is verified, and hears answers about their own loan. Built using LangGraph, LangChain, MCP, Ollama, ChromaDB, PostgreSQL, Pandas, React and Docker. All data is fictional.

```
React -> FastAPI -> LangGraph: [MCP lookup -> PostgreSQL] -> ChromaDB -> the local model -> review flag
```

## Run
1. `cp .env.example .env` and no API key is needed.
2. `docker compose up --build`
3. Open http://localhost:5173

Demo caller: loan `LN-1003`, code `1564`. The Speak button needs a browser with speech recognition, such as Chrome.

## Test
`cd backend && pip install -r requirements.txt && pytest -v`

See [TUTORIAL.md](TUTORIAL.md) to learn how it is built.

## Known limitations
- The options reply may omit that a human must approve a referral, and may offer follow-ups it cannot remember.
