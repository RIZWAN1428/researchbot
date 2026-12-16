from fastapi import FastAPI
from pydantic import BaseModel
from agent import graph, llm         # bring in our compiled graph
from database import SessionLocal, ResearchSession, Source
from fastapi.responses import FileResponse


app = FastAPI(title="ResearchBot")

# shape of the incoming request
#BaseModel (Pydantic) = defines the shape of incoming data — like a DTO in Spring
class ResearchRequest(BaseModel):
    topic: str
class FollowupRequest(BaseModel):
    question: str

@app.get("/")
def health():
    return {"status": "ok", "service": "ResearchBot"}

@app.get("/ui")
def ui():
    #FastAPI hands the browser our HTML page (instead of JSON).
    return FileResponse("static/index.html")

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

@app.post("/research/{session_id}/ask")
def ask(session_id: int, request: FollowupRequest):
    db = SessionLocal()
    #Get all sources where session_id matches." Same as a repository/JPQL query.
    sources = db.query(Source).filter(Source.session_id == session_id).all()
    db.close()

    if not sources:
        return {"error": "No research found for that id."}

    # rebuild context from the SAVED sources
    context = ""
    for s in sources:
        context += f"Source: {s.url}\n{s.content}\n\n"

    prompt = (
        f"Answer the question using only the research below.\n\n"
        f"Question: {request.question}\n\n"
        f"Research:\n{context}"
    )
    answer = llm.invoke(prompt).content

    return {
        "session_id": session_id,
        "question": request.question,
        "answer": answer,
    }