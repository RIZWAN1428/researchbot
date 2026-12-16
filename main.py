from fastapi import FastAPI
from pydantic import BaseModel
from agent import graph          # bring in our compiled graph
from database import SessionLocal, ResearchSession, Source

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

    # save each source, linked to this session
    for r in result["results"]:
        db.add(Source(
            session_id=session.id,
            url=r.get("url", ""),
            #.get("url", "") = read the key, or use "" if it's missing (safe — Tavily results don't always have every field).
            title=r.get("title", ""),
            content=r.get("content", ""),
        ))
    db.commit()
    session_id = session.id                 # capture BEFORE closing
    source_count = len(result["results"])
    db.close()

    return {
        "id": session_id,
        "topic": request.topic,
        "sources_saved": source_count,
        "summary": summary,
    }