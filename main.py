from fastapi import FastAPI
from pydantic import BaseModel
from agent import graph          # bring in your compiled graph

app = FastAPI(title="ResearchBot")

# shape of the incoming request
#BaseModel (Pydantic) = defines the shape of incoming data — like a DTO in Spring
class ResearchRequest(BaseModel):
    topic: str

@app.get("/")
def health():
    return {"status": "ok", "service": "ResearchBot"}

@app.post("/research")
def research(request: ResearchRequest):
    result = graph.invoke({"topic": request.topic})
    return {"topic": request.topic, "summary": result["summary"]}