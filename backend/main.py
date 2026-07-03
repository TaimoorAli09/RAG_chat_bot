import os
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from typing import List
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from services.rag_service import RAGService
from core.config import UPLOAD_DIR, DB_DIR

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Host machine par chalne wale Ollama ka connection layer
llm = Ollama(base_url="http://host.docker.internal:11434", model="qwen2.5:0.5b")

# 100% Local Nomic Embeddings initialization
embedding_model = OllamaEmbeddings(
    base_url="http://host.docker.internal:11434", model="nomic-embed-text"
)

rag = RAGService(
    llm=llm, embedding_model=embedding_model, db_dir=DB_DIR, upload_dir=UPLOAD_DIR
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
    """
    User sawal bhejta hai -> Qdrant se scores ke sath contexts aate hain -> Math percentage banti hai.
    """
    try:
        if not rag.vector_db:
            rag.load_db()
            if not rag.vector_db:
                return {
                    "answer": "No reference documentation uploaded yet.",
                    "citations": [],
                }

        # Qdrant similarity search executing with distance metrics
        docs_with_scores = rag.vector_db.similarity_search_with_score(
            payload.question, k=3
        )

        citations = []
        context_chunks = []

        for doc, distance_score in docs_with_scores:
            context_chunks.append(doc.page_content)

            # Metadata variables extraction
            file_name = doc.metadata.get("file_name", "Unknown Document")
            page_info = doc.metadata.get("page_number", 0)

            # User ke dekhne ke liye pyara sa text label setup
            if file_name.lower().endswith(".csv"):
                source_label = f"{file_name} (Row {page_info})"
                ui_page = page_info  # Rows are 0-indexed
            elif file_name.lower().endswith(".pdf"):
                source_label = f"{file_name} (Page {page_info + 1})"
                ui_page = page_info + 1  # Standard browser layout starts at page 1
            else:
                source_label = f"{file_name}"
                ui_page = 1

            # Match Percentage Calculation formula mapping
            raw_match = max(0.0, min(1.0, 1.0 - (float(distance_score) / 2.0)))
            match_percentage = round(raw_match * 100, 2)

            # 🚨 ASAN IMPLEMENTATION CHANGE:
            # Frontend ki aasani ke liye plain object keys pass kar rahe hain
            citations.append(
                {
                    "source_label": source_label,
                    "file_name": file_name,
                    "page_number": ui_page,
                    "match_percentage": match_percentage,
                }
            )

        context = "\n\n".join(context_chunks)
        prompt = f"Use ONLY the following context to answer the question.\n\nContext:\n{context}\n\nQuestion:\n{payload.question}\n\nAnswer:"

        if rag.llm:
            response = rag.llm.invoke(prompt)
            answer_text = str(
                response.content if hasattr(response, "content") else response
            )
        else:
            answer_text = f"[Fallback Context]: {context[:300]}"

        return {"answer": answer_text, "citations": citations}

    except Exception as exc:
        return JSONResponse(status_code=500, content={"detail": str(exc)})


#  NEW DEEP-LINKING FILE ENDPOINT:
# User link par click karega, browser yahan se real file stream download ya open karega
@app.get("/api/documents/{file_name}")
@app.get("/documents/{file_name}")
async def get_actual_document(file_name: str):
    file_path = os.path.join(UPLOAD_DIR, file_name)

    if not os.path.exists(file_path):
        return JSONResponse(status_code=404, content={"detail": "Document not found."})

    # Extension check karo taake sahi header set ho sake
    ext = os.path.splitext(file_name)[1].lower()

    # Default type stream hai (for txt, docx)
    mimetype = "application/octet-stream"
    if ext == ".pdf":
        mimetype = "application/pdf"
    elif ext == ".csv":
        mimetype = "text/csv"
    elif ext == ".txt":
        mimetype = "text/plain"

    # 🚨 CRITICAL INTERVIEW LOGIC:
    # 'inline' header lagane se browser file download karne ke bajaye naye tab mein render karega
    headers = {"Content-Disposition": f'inline; filename="{file_name}"'}

    return FileResponse(file_path, media_type=mimetype, headers=headers)


@app.get("/api/documents")
@app.get("/documents")
def documents():
    return rag.get_documents()
