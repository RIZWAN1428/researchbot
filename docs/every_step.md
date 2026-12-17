Single LLM call = one method call. Input → output. Done.
Chain (LangChain) = a fixed pipeline. A → B → C, runs once, start to finish. Like a hardcoded sequence of service calls. The path never changes.
Graph (LangGraph) = a state machine with a runtime controller that decides the next step based on results.
State — one shared object that flows through everything (topic, queries, sources found, notes, summary).
Nodes — functions that do work: search, read, summarize. Each takes state, returns state changes.
Edges — the wiring. Normal edge = always A → B. Conditional edge = a routing function looks at state and returns the name of the next node — and that name can point backward. That return value is where the "agent decides its own control flow" happens. This is the brain.

created , github and intialized. make gitinore and reaadme md....
now **get** a running FastAPI server, we write main.py and check health server.
now langgraph:- LangGraph state + our first node, State = the shared object that flows through the graph. Define it once as a TypedDict.
Node = a plain function: takes the state, returns only the keys it changed. LangGraph merges that back into the state for us. We'll build a one-node graph that doesn't call the LLM yet — just to see state flow end to end. Next step we swap in Groq. 
 now created agent.py toimplement state and node. now update the agent.py, include groq. in agent.py, Why langchain_groq, not langgraph_groq:-  They're two sister libraries with different jobs:-
LangGraph = builds the flow — the steps and arrows. It does not talk to AI models.
LangChain = the connectors — the part that actually talks to AI models and tools.
the search node — take those queries and actually search the web with them. That's the next node in our graph. the search node , First piece: get a search tool. We'll use Tavily — a web search made for AI agents. Tavily searches the web just like Google — but instead of a page of blue links, it hands back clean text the agent can read. our agent sends each query to Tavily and gets results back. now we will build the summarize node....!
connect the agent to FastAPI. Right now we run it from the terminal. We'll add an endpoint so we can send a topic through Swagger (/docs) and get the summary back. That's main.py and agent.py finally working together.
Until now our graph goes in a straight line. Now we let it decide: after searching, is the info enough? If yes → summarize. If no → go back and search again. To decide, we use a routing function — a function that looks at the state and returns the name of the next node. We also add a small counter so it can't loop forever.
Now will install the database libraries and set the connection string. SQLAlchemy = the tool that lets Python talk to the database using objects instead of raw SQL. Same role as Hibernate/JPA in Spring — we define classes, it maps them to tables. psycopg = the actual Postgres driver underneath (like the JDBC driver).  now will define the first table and create it, by writing the database.py 
Now that sessions save, let's also store the sources behind each summary — we'll need them for follow-up Q&A later. One research session has many sources. That's a one-to-many link (like @OneToMany in JPA), done with a foreign key.
follow-up Q&A
The payoff of saving sources: the user can now ask deeper questions about a past research run, and we answer from the stored sources — no new web search.
for thi will update main.py ...now add the frontend part for that i write index.html in static folder. then add in main.py ui api. 
Now will build RAGAS evaluation.