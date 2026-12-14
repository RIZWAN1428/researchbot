# ResearchBot

An AI research agent. You give it a topic, it searches the web, reads what it
finds across multiple sources, and writes back a structured summary with
citations. The plan is to also let you ask follow-up questions about the
research afterwards.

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
3. **summarize** — hands all the collected sources to Groq and asks for a clean,
   structured summary with the source URL cited after each claim.

Flow right now: `plan → search → summarize`.

A FastAPI endpoint (`POST /research`) wraps the whole thing, so you can send a
topic and get the summary back as JSON.

## Tech stack

- **Backend / API:** Python, FastAPI
- **Agent orchestration:** LangGraph
- **LLM:** Groq (via langchain-groq)
- **Web search:** Tavily
- **Database:** PostgreSQL (planned — for saving sessions, sources, summaries)
- **Evaluation:** RAGAS (planned — to measure how well the summary is grounded
  in the sources)

## What works so far

- FastAPI server with a health check and auto Swagger docs at `/docs`
- The full LangGraph pipeline: plan → search → summarize
- Real AI-generated search queries (Groq)
- Real web search with page content (Tavily)
- Cited summaries returned through the `/research` endpoint

## Still to come

- A conditional loop — let the agent decide "do I have enough, or should I
  search again?"
- Saving research sessions to PostgreSQL
- Follow-up Q&A over a saved research session
- A simple web frontend
- RAGAS evaluation

## Running it locally

```bash
# install dependencies
pip install -r requirements.txt

# add your keys to a .env file:
# GROQ_API_KEY=...
# TAVILY_API_KEY=...

# run the API
uvicorn main:app --reload
```

Then open http://127.0.0.1:8000/docs and try the `POST /research` endpoint.