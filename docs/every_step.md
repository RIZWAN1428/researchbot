Single LLM call = one method call. Input → output. Done.
Chain (LangChain) = a fixed pipeline. A → B → C, runs once, start to finish. Like a hardcoded sequence of service calls. The path never changes.
Graph (LangGraph) = a state machine with a runtime controller that decides the next step based on results.
State — one shared object that flows through everything (topic, queries, sources found, notes, summary).
Nodes — functions that do work: search, read, summarize. Each takes state, returns state changes.
Edges — the wiring. Normal edge = always A → B. Conditional edge = a routing function looks at state and returns the name of the next node — and that name can point backward. That return value is where the "agent decides its own control flow" happens. This is the brain.

created , github and intialized. make gitinore and reaadme md....
now **get** a running FastAPI server, 