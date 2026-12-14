#the file that holds the agent's "thinking." The steps it runs and the data they pass around live here.
import os
from typing import TypedDict
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END


load_dotenv()                                   # read .env

llm = ChatGroq(model="openai/gpt-oss-20b")  # the Groq model


# The shared state that flows through the graph
class ResearchState(TypedDict):
    topic: str
    queries: list[str]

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
    return {"queries": queries}

#Build the graph
#we tell it "every node in this graph reads and writes this state shape."
#the tool you use to put the graph together. 
# we tell it: add this step, connect it here. 
builder = StateGraph(ResearchState)

builder.add_node("plan", plan)
builder.add_edge(START, "plan")   # entry
builder.add_edge("plan", END)     # exit
#Then compile() turns our plan into something you can actually run
graph = builder.compile()

# Run it directly to test
if __name__ == "__main__":
    result = graph.invoke({"topic": "LangGraph agents"})
    print(result)