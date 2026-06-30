# 🤖 AI-Powered Local RAG Chatbot

A fully dockerized Retrieval-Augmented Generation (RAG) chatbot built with **FastAPI**, **Qdrant**, **Nginx**, and **Ollama**. The application enables users to upload PDF documents, stores vector embeddings in Qdrant, and answers questions using Retrieval-Augmented Generation with a local Large Language Model.

---

## ✨ Features

- 📄 Upload multiple PDF documents
- 🔍 Semantic search using vector embeddings
- 🤖 AI-powered question answering (RAG)
- 💾 Persistent Qdrant vector database
- ⚡ FastAPI asynchronous backend
- 🌐 Nginx reverse proxy frontend
- 🐳 Fully Dockerized architecture
- 📁 Persistent PDF storage
- 🔄 Automatic API proxy routing
- 🧩 Modular and scalable project structure

---

# 🏗️ Architecture

```
                +----------------------+
                |      Browser         |
                +----------+-----------+
                           |
                           |
                      Port 80 (HTTP)
                           |
                +----------v-----------+
                |       Nginx          |
                |  Reverse Proxy       |
                +----------+-----------+
                           |
                      /api requests
                           |
                +----------v-----------+
                |      FastAPI         |
                |   Backend Service    |
                +----------+-----------+
                           |
          +----------------+----------------+
          |                                 |
          |                                 |
+---------v---------+              +--------v---------+
|      Ollama       |              |     Qdrant       |
| Local LLM Engine  |              | Vector Database  |
+-------------------+              +------------------+
```

---

# 🛠️ Tech Stack

| Category | Technology |
|----------|------------|
| Backend | Python 3.11 |
| API Framework | FastAPI |
| Vector Database | Qdrant |
| Frontend | HTML, CSS, JavaScript |
| Web Server | Nginx |
| LLM | Ollama |
| AI Framework | LangChain |
| Containerization | Docker |
| Orchestration | Docker Compose |

---

# 📂 Project Structure

```text
RAG_chat_bot/
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py
│   ├── core/
│   │   └── config.py
│   ├── services/
│   │   ├── rag_service.py
│   │   ├── embedding_service.py
│   │   └── llm_service.py
│   └── data/
│       └── uploads/
│
├── frontend/
│   ├── Dockerfile
│   ├── default.conf
│   ├── index.html
│   ├── script.js
│   └── style.css
│
├── docker-compose.yml
├── .env
├── .gitignore
└── README.md
```

---

# 🚀 Getting Started

## 1. Clone Repository

```bash
git clone https://github.com/yourusername/RAG_chat_bot.git

cd RAG_chat_bot
```

---

## 2. Install Ollama

Download Ollama from:

https://ollama.com

Pull the model:

```bash
ollama pull qwen2.5:0.5b
```

---

## 3. Create `.env`

### U can also use api key if u donot want to use local LLM
```env
QDRANT_HOST=qdrant_db
QDRANT_PORT=6333

GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

---

## 4. Build Containers

```bash
docker compose down

docker compose up --build -d
```

---

## 5. Verify Containers

```bash
docker ps
```

Expected services:

```
rag_frontend
rag_backend
rag_qdrant
```

---

# 🌐 Application URLs

| Service | URL |
|----------|-----|
| Frontend | http://localhost |
| FastAPI | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Qdrant Dashboard | http://localhost:6333/dashboard |

---

# 🔄 How It Works

1. User uploads one or more PDF files.
2. FastAPI extracts document text.
3. Documents are split into chunks.
4. Embeddings are generated.
5. Embeddings are stored in Qdrant.
6. User asks a question.
7. Relevant chunks are retrieved.
8. Retrieved context is sent to Ollama.
9. Final AI response is returned to the user.

---

# 🐳 Docker Services

| Container | Purpose |
|------------|---------|
| frontend | Nginx Reverse Proxy |
| backend | FastAPI Application |
| qdrant_db | Vector Database |

---



# 🚨 Troubleshooting

### Rebuild everything

```bash
docker compose down -v

docker compose up --build -d
```

---

### View Backend Logs

```bash
docker logs rag_backend --tail 100
```

---

### View Qdrant Logs

```bash
docker logs rag_qdrant --tail 100
```

---

### Force Browser Refresh

```
Ctrl + Shift + R
```

or

```
Ctrl + F5
```

---

# 📈 Future Improvements

- User Authentication
- Chat History
- Multiple Collections
- Streaming Responses
- Citation Support
- Multi-User Workspace
- Conversation Memory
- Hybrid Search
- Docker Production Deployment
- Kubernetes Support

---






# 👨‍💻 Author

**Taimoor Ali**

BS Computer Science

University of Engineering and Technology (UET), Lahore

---

⭐ If you found this project useful, consider giving it a Star on GitHub.