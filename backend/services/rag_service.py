import os
import re
import shutil
import hashlib
from langchain_qdrant import QdrantVectorStore as Qdrant
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.embeddings import Embeddings

class SimpleHashEmbeddings(Embeddings):
    def __init__(self, dim: int = 128):
        self.dim = dim

    def _tokenize(self, text: str):
        return re.findall(r"\w+", text.lower())

    def _embed_text(self, text: str):
        vector = [0.0] * self.dim
        if not text:
            return vector
        for token in self._tokenize(text):
            digest = int(hashlib.md5(token.encode("utf-8")).hexdigest()[:8], 16)
            idx = digest % self.dim
            vector[idx] += 1.0
        norm = sum(value * value for value in vector) ** 0.5
        if norm:
            vector = [value / norm for value in vector]
        return vector

    def embed_documents(self, texts):
        return [self._embed_text(text) for text in texts]

    def embed_query(self, text: str):
        return self._embed_text(text)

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
                collection_name=self.collection_name
            )
            print("[QDRANT] Reconnected to existing collection successfully.")
        except Exception as e:
            print(f"[QDRANT] Collection initialization delayed until upload: {e}")
            self.vector_db = None

    def format_docs(self, docs):
        return "\n\n".join([doc.page_content for doc in docs])

    def upload_files(self, files):
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir)

        all_docs = []
        for file in files:
            path = os.path.join(self.upload_dir, file.filename)
            with open(path, "wb") as f:
                shutil.copyfileobj(file.file, f)

            loader = PyPDFLoader(path)
            all_docs.extend(loader.load())

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        chunks = splitter.split_documents(all_docs)

        if self.vector_db is None:
            self.vector_db = Qdrant.from_documents(
                documents=chunks,
                embedding=self.embedding_model,
                url=self.qdrant_url,
                collection_name=self.collection_name
            )
        else:
            self.vector_db.add_documents(chunks)

    def _fallback_answer(self, question, docs):
        if not docs:
            return "No relevant context found in documents."
        return f"[Local Fallback Mode Active]: {docs[0].page_content[:600]}..."

    def ask(self, question):
        if not self.vector_db:
            self.load_db()
            if not self.vector_db:
                return "No documents uploaded yet."

        docs = self.vector_db.similarity_search(question, k=3)
        context = self.format_docs(docs)

        if not self.llm:
            return self._fallback_answer(question, docs)

        prompt = f"Use ONLY the context to answer.\nContext:\n{context}\n\nQuestion:\n{question}\nAnswer:"
        try:
            return self.llm.invoke(prompt)
        except Exception as exc:
            return self._fallback_answer(question, docs)

    def get_documents(self):
        if not os.path.exists(self.upload_dir):
            return []
        return [f for f in os.listdir(self.upload_dir) if f.endswith(".pdf")]