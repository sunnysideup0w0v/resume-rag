from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Query
from app.rag.ingest import ingest_pdf
from app.rag.query import query_resume
from app.rag.search import search_resume
from app.rag.insight import insight_resume
from app.rag.normalize import normalize_resumes
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI();

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# @app.post("/ingest")
# async def ingest():
#   ingest_pdf()
#   return {"status": "ok"}

@app.post("/ingest")
def ingest():
  normalize_resumes()
  ingest_pdf()
  return {"status": "ok"}

@app.post("/query")
async def query(q: str):
  return query_resume(q)

@app.get("/search")
def search(q: str = Query(..., description = "검색 질문")):
  result = search_resume(q)
  return {
    "answer": result["result"],
    "sources": [
      doc.metadata for doc in result["source_documents"]
    ]
  }

from pydantic import BaseModel

class InsightRequest(BaseModel):
    q: str

@app.post("/insight")
async def insight(req: InsightRequest):
    return insight_resume(req.q)