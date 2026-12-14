from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# The shared state that flows through the graph
class ResearchState(TypedDict):
    topic: str
    queries: list[str]

# A node: reads state, returns ONLY what it changes
def plan(state: ResearchState) -> dict:
    topic = state["topic"]
    #placeholder logic — we'll replace this with a Groq call next step
    queries = [f"{topic} overview", f"{topic} latest developments"]
    return {"queries": queries}

#Build the graph
builder = StateGraph(ResearchState)

builder.add_node("plan", plan)
builder.add_edge(START, "plan")   # entry
builder.add_edge("plan", END)     # exit

graph = builder.compile()

# Run it directly to test
if __name__ == "__main__":
    result = graph.invoke({"topic": "LangGraph agents"})
    print(result)