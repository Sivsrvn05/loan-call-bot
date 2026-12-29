# Trainer's tutorial

Work through one lesson at a time. Run the code, then answer the check question.

**The problem.** A customer calls and asks "What happens next with my loan?" The answer needs a *fact* (days past due, in a database) and a *rule* (the policy, in a document). A plain chatbot has neither.

## Lesson 1: Data and ETL (`etl.py`)
The sample CSV is dirty on purpose: lower-case id, mixed-case status, a duplicate, a missing balance. Pandas cleans it, then loads PostgreSQL.
- Try: `docker compose exec db psql -U postgres -d loans -c "select * from loans"`
- Check: why are there 3 rows and not 5? *(One duplicate and one missing balance were removed.)*

## Lesson 2: RAG (`rag.py`)
Documents are split into chunks, each chunk becomes a vector, and ChromaDB returns the chunks closest in meaning to the question.
- Try: change `chunk_size` to 80, delete the index (`docker compose up --build --force-recreate`) and compare answers.
- Check: why overlap chunks? *(So a sentence cut at a boundary keeps its context.)*

## Lesson 3: MCP (`mcp_server.py`, `mcp_client.py`)
MCP is a standard plug between AI apps and tools. The server publishes `get_loan`; any MCP client can use it. The SQL uses a bound parameter.
- Check: why not let the model write SQL? *(A narrow tool limits what can go wrong.)*

## Lesson 4: LangChain and LangGraph (`graph.py`)
LangChain joins the prompt to the model (`PROMPT | get_llm()`). LangGraph controls the steps: **state** is shared data, **nodes** are functions, **edges** decide what runs next.
- The graph receives the loan id from the verified call, so asking about another loan number gets nothing.
- The guardrail flags risky topics for a human. It only flags: it is not a full approval workflow.

## Lesson 5: API and React (`main.py`, `main.jsx`)
FastAPI validates input and runs the graph. React plays the phone: the browser turns speech to text and reads replies aloud.

## Lesson 5b: The call (`call.py`)
Greet, verify, then answer. Verification is plain code: the LLM never sees the phone code and cannot be talked into skipping it. Three wrong codes lock that loan until restart.
- For your organization: set `ORG_NAME` in `.env` and replace the files in `data/docs` with approved, non-confidential policy text.
- Not included: a real phone line (a telephony service would connect to these same endpoints), stronger identity checks, call recording consent and transfer to a human.

## Lesson 6: Testing (`tests/test_app.py`)
LLM output changes between runs, so unit tests use a fake model and test *your* logic: cleaning, routing, flow, validation. Real answer quality needs a separate evaluation set.
- Exercise: add a test that "late fee" alone does not need review.

## Lesson 7: Docker
`docker compose up --build` starts three containers: database, backend, frontend. Inside the network the database host is `db`, not `localhost`. This setup is for learning, not production.

## Lesson 8: Git and GitHub
Create an empty repository named `loan-servicing-ai-assistant` on github.com, then:

```bash
git init
git add .
git status        # .env must NOT be listed
git commit -m "Initial commit: loan servicing AI assistant"
git branch -M main
git remote add origin https://github.com/<your-username>/loan-servicing-ai-assistant.git
git push -u origin main
```
The **Actions** tab then runs Pytest on every push. For later changes, use a branch and a pull request.

## Assignment
1. Add an MCP tool, `get_payment_history`, for the verified loan only, with a test.
2. Return the policy chunks as sources and show them in the UI.
3. Write 10 question and expected-answer pairs and score the assistant.

Be ready to explain: why LangGraph instead of one prompt, RAG versus database lookup, and how you test an LLM app.
