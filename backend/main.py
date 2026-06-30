import os
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from typing import List
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# Local Ollama LLM use karenge
from langchain_community.llms import Ollama
from services.rag_service import RAGService, SimpleHashEmbeddings
from core.config import UPLOAD_DIR, DB_DIR

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🚨 LOCKING IT LOCAL: Super-light model (Sirf 500MB RAM)
# Iska faida ye hai ke isay host "host.docker.internal" ke raaste se direct tumhaari Windows machine wala Ollama mil jayega
llm = Ollama(
    base_url="http://host.docker.internal:11434",
    model="qwen2.5:0.5b"
)

# Local Hash Embeddings (Zero RAM usage, no cloud dependency)
embedding_model = SimpleHashEmbeddings(dim=128)

print("[SERVER] 🚀 100% Local Lightweight Model Cluster Active.")

rag = RAGService(
    llm=llm,
    embedding_model=embedding_model,
    db_dir=DB_DIR,
    upload_dir=UPLOAD_DIR
)

class ChatInput(BaseModel):
    question: str

@app.post("/api/upload")
@app.post("/upload")
async def upload(files: List[UploadFile] = File(...)):
    try:
        rag.upload_files(files)
        return {"status": "success", "message": f"{len(files)} files uploaded"}
    except Exception as exc:
        return JSONResponse(status_code=500, content={"detail": str(exc)})

@app.post("/api/chat")
@app.post("/chat")
async def chat(payload: ChatInput):
    try:
        answer = rag.ask(payload.question)
        return {"answer": str(answer.content if hasattr(answer, "content") else answer)}
    except Exception as exc:
        return JSONResponse(status_code=500, content={"detail": str(exc)})

@app.get("/api/documents")
@app.get("/documents")
def documents():
    return rag.get_documents()