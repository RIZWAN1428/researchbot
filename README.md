# ResearchBot

An AI research agent. You give it a topic, it searches the web, reads what it
finds across multiple sources, and writes back a structured summary with
citations. You can then ask follow-up questions about that research — answered
from the same sources, without searching again.

This is a learning project — I'm building it step by step to understand how
agent frameworks (LangChain + LangGraph) actually work under the hood, rather
than just calling an LLM in a loop.

Every step of this build — the reasoning and the code — is logged in
[docs/every_step.md](docs/every_step.md), so you can follow along from scratch.

## How it works

The agent is built as a small state machine using LangGraph. Instead of one big
LLM call, the work is split into steps (nodes), and the data flows through a
shared state object:

1. **plan** — takes the topic and asks Groq to come up with a few good search
   queries.
2. **search** — runs each query through Tavily, which returns the actual page
   text, not just links.
3. **decide** — a conditional step: if there are fewer than 5 sources, it loops
   back to **plan** for new search queries. It searches at most 2 times, so it
   can't loop forever.
4. **summarize** — hands all the collected sources to Groq and asks for a clean,
   structured summary with the source URL cited after each claim.

Flow: `plan → search → (back to plan, or) → summarize`.

Every run is saved to PostgreSQL — the session (topic + summary) and all its
sources. A separate endpoint lets you ask follow-up questions against a saved
session's sources.

### API endpoints

- `GET /` — health check
- `GET /ui` — the web page: enter a topic, read the summary, ask follow-ups
- `POST /research` — run a full research pass on a topic; returns the summary
  and saves everything to the db
- `POST /research/{session_id}/ask` — ask a follow-up question about a saved
  research session

The API is also testable in Swagger at `/docs`.

## Tech stack

- **Backend / API:** Python, FastAPI
- **Agent orchestration:** LangGraph
- **LLM:** Groq (via langchain-groq)
- **Web search:** Tavily
- **Database:** PostgreSQL + SQLAlchemy (runs in Docker)
- **Frontend:** one plain HTML + JavaScript page, served by FastAPI
- **Evaluation:** RAGAS, with Groq as the judge and MiniLM embeddings

## What works so far

- FastAPI server with a health check and auto Swagger docs at `/docs`
- The full LangGraph pipeline: plan → search → summarize
- A conditional loop — the agent decides whether it has enough before summarizing
- Real AI-generated search queries (Groq)
- Real web search with page content (Tavily)
- Cited summaries returned through `POST /research`
- Research sessions and their sources saved to PostgreSQL
- Follow-up Q&A over a saved session (`POST /research/{id}/ask`)
- A simple web frontend at `/ui`
- RAGAS evaluation of a saved session (`evaluate.py`): faithfulness (is the
  summary grounded in the sources?) and response relevancy (does it answer the
  topic?)

## Still to come

- Letting the LLM (instead of a fixed source count) decide when research is
  "enough"

## Running it locally

```bash
# install dependencies
pip install -r requirements.txt

# make sure PostgreSQL is running (I use Docker with the pgvector image)

# add your keys and db URL to a .env file:
# GROQ_API_KEY=...
# TAVILY_API_KEY=...
# DATABASE_URL=postgresql+psycopg://postgres:PASSWORD@localhost:5432/researchbot

# create the tables (first time only)
python database.py

# run the API
uvicorn main:app --reload
```

Then open http://127.0.0.1:8000/ui and enter a topic, or try the endpoints at
http://127.0.0.1:8000/docs.

To evaluate a saved research session, set `SESSION_ID` in `evaluate.py` to its
id, then run:

```bash
python evaluate.py
```
