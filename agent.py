#the file that holds the agent's "thinking." The steps it runs and the data they pass around live here.
import os
from typing import TypedDict
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langchain_tavily import TavilySearch


load_dotenv()                                   # read .env

llm = ChatGroq(model="openai/gpt-oss-20b")  # the Groq model
search_tool = TavilySearch(max_results=3)   # web search, 3 results per query

# The shared state that flows through the graph
class ResearchState(TypedDict):
    topic: str
    queries: list[str]
    results: list[dict]      # search results land here
    summary: str  
    attempts: int            # How many times we've searched

# A node: reads state, returns ONLY what it changes
#plan takes the box, adds the queries, gives it back.
#topic = what the user wants to research. The input. Example: "LangGraph agents"
#queries = the actual search phrases we send to the web to find info on that topic.
#  Example: "LangGraph agents overview", "LangGraph agents latest developments"
#user gives a topic → the plan step turns it into queries
def plan(state: ResearchState) -> dict:
    topic = state["topic"]
    prompt = f"Give 3 web search queries to research this topic. One per line, no numbers:\n{topic}"
    response = llm.invoke(prompt)  # ask Groq
    queries = [line.strip() for line in response.content.split("\n") if line.strip()]
    attempts = state.get("attempts", 0) + 1 #Count attempts
    return {"queries": queries, "attempts": attempts}

#Tavily search
def search(state: ResearchState) -> dict:
    all_results = []
    for query in state["queries"]:
        hits = search_tool.invoke({"query": query})   # search Tavily
        all_results.extend(hits["results"])
    return {"results": all_results}

def summarize(state: ResearchState) -> dict:
    # glue all source texts into one block
    sources_text = ""
    for r in state["results"]:
        sources_text += f"Source: {r['url']}\n{r['content']}\n\n"

    prompt = (
        f"Topic: {state['topic']}\n\n"
        f"Using only the sources below, write a clear structured summary. "
        f"Cite the source URL in brackets after each claim.\n\n"
        f"{sources_text}"
    )
    response = llm.invoke(prompt)
    return {"summary": response.content}

#routing function
def route_after_search(state: ResearchState) -> str:
    attempts = state.get("attempts", 0)          # safe: defaults to 0 if missing
    enough = len(state["results"]) >= 5   ## "if we have 5+ sources, that's enough to summarize"
    maxed_out = attempts >= 2      # "never search more than 2 times"
    print(f"[route] results={len(state['results'])} attempts={state['attempts']} -> "
          f"{'summarize' if enough or maxed_out else 'plan (loop)'}")
    if enough or maxed_out:
        return "summarize"
    return "plan"            # not enough -> loop back

#Build the graph
#we tell it "every node in this graph reads and writes this state shape."
#the tool you use to put the graph together. 
# we tell it: add this step, connect it here. 
builder = StateGraph(ResearchState)

builder.add_node("plan", plan) #entry
builder.add_node("search", search) 
builder.add_node("summarize", summarize)       
builder.add_edge(START, "plan")  
builder.add_edge("plan", "search")    # plan → search
#builder.add_edge("search", "summarize")         # search → summarize
builder.add_conditional_edges(          #the decision point
    "search",
    route_after_search,
    {"plan": "plan", "summarize": "summarize"},
)
builder.add_edge("search", END)     # exit
#Then compile() turns our plan into something you can actually run
graph = builder.compile()

# Run it directly to test
if __name__ == "__main__":
    result = graph.invoke({"topic": "LangGraph agents"})
    print(result["summary"])