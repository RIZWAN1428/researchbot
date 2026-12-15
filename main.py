from fastapi import FastAPI
from pydantic import BaseModel
from agent import graph          # bring in our compiled graph
from database import SessionLocal, ResearchSession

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
    summary = result["summary"]
     # save to the database
    db = SessionLocal() #open a db session (one transaction).
    session = ResearchSession(topic=request.topic, summary=summary)
    db.add(session) #stage a new row to insert. Like persist().
    db.commit()
    db.refresh(session)        # reload to get the db-generated id
    db.close()

    return {"id": session.id, "topic": request.topic, "summary": summary}