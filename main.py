from fastapi import FastAPI

app = FastAPI(title="ResearchBot")

@app.get("/")
def health():
    return {"status": "ok", "service": "ResearchBot"}