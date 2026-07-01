import os
import shutil
import pandas as pd
import docx2txt
from typing import List
from langchain_qdrant import QdrantVectorStore as Qdrant
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document


class RAGService:
    def __init__(self, llm, embedding_model, db_dir, upload_dir):
        self.llm = llm
        self.embedding_model = embedding_model
        self.db_dir = db_dir
        self.upload_dir = upload_dir

        self.qdrant_host = os.getenv("QDRANT_HOST", "qdrant_db")
        self.qdrant_url = f"http://{self.qdrant_host}:6333"
        self.collection_name = "taimoor_rag_collection"
        self.vector_db = None
        self.load_db()

    def load_db(self):
        try:
            self.vector_db = Qdrant.from_existing_collection(
                embedding=self.embedding_model,
                url=self.qdrant_url,
                collection_name=self.collection_name,
            )
            print("[QDRANT] Reconnected to existing collection successfully.")
        except Exception as e:
            self.vector_db = None

    def upload_files(self, files):
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir)

        all_docs = []
        for file in files:
            path = os.path.join(self.upload_dir, file.filename)
            with open(path, "wb") as f:
                shutil.copyfileobj(file.file, f)

            ext = os.path.splitext(file.filename)[1].lower()

            # MULTI-FORMAT STRUCTURAL EXTRACTION
            if ext == ".pdf":
                loader = PyPDFLoader(path)
                for doc in loader.load():
                    doc.metadata["file_name"] = file.filename
                    doc.metadata["page_number"] = doc.metadata.get("page", 0)
                    all_docs.append(doc)

            elif ext == ".txt":
                with open(path, "r", encoding="utf-8") as f_txt:
                    text_content = f_txt.read()
                doc = Document(
                    page_content=text_content,
                    metadata={"file_name": file.filename, "page_number": 0},
                )
                all_docs.append(doc)

            elif ext == ".docx":
                text_content = docx2txt.process(path)
                doc = Document(
                    page_content=text_content,
                    metadata={"file_name": file.filename, "page_number": 0},
                )
                all_docs.append(doc)

            elif ext == ".csv":
                df = pd.read_csv(path)
                for index, row in df.iterrows():
                    row_string = " | ".join(
                        [f"{col}: {val}" for col, val in row.items()]
                    )
                    doc = Document(
                        page_content=row_string,
                        metadata={"file_name": file.filename, "page_number": index},
                    )
                    all_docs.append(doc)

        if not all_docs:
            return

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        chunks = splitter.split_documents(all_docs)

        # 🚨 REAL RE-INDEXING CALL FLOW WITH NOMIC EMBEDDINGS:
        # FastAPI passes chunks to Qdrant -> Qdrant calls your local Nomic model via tunnel ->
        # 768-dimensional dense semantic vectors are generated and locked inside Qdrant Container.
        if self.vector_db is None:
            self.vector_db = Qdrant.from_documents(
                documents=chunks,
                embedding=self.embedding_model,
                url=self.qdrant_url,
                collection_name=self.collection_name,
            )
        else:
            self.vector_db.add_documents(chunks)

    def get_documents(self):
        if not os.path.exists(self.upload_dir):
            return []
        return [f for f in os.listdir(self.upload_dir)]
