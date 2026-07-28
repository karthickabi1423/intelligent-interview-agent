# 🎯 Interview Intelligence Platform

A **Multi-Agent AI Interview Preparation Platform** that analyzes your resume, compares it against a job description, conducts a personalized interview, and generates a learning roadmap.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend Framework | FastAPI |
| Agent Orchestration | CrewAI |
| LLM | Ollama (`qwen2.5:7b`) |
| Vector Database | ChromaDB |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Frontend | React + TypeScript (Vite) |

---

## Architecture — 8 Agents

```
Resume Upload / JD URL or Text
        │
        ▼
  [1] Resume Agent        → Candidate Profile
        │
  [2] Job Agent           → Job Profile
        │
  [3] Skill Gap Agent     → Match Score + Missing Skills
        │
  [4] Planning Agent      → Interview Strategy
        │
  [5] Question Agent ←── ChromaDB RAG Context
        │
  [6] Interview Agent     → Live Q&A (one question at a time)
        │
  [7] Evaluation Agent    → Scorecard
        │
  [8] Roadmap Agent       → Learning Plan
```

---

## Prerequisites

Before running, install:

1. **Python 3.11+** — [python.org](https://python.org)
2. **Node.js 18+** — [nodejs.org](https://nodejs.org)
3. **PostgreSQL 15+** — [postgresql.org](https://postgresql.org)
4. **Ollama** — [ollama.ai](https://ollama.ai)

### Pull required Ollama models

```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```

---

## Setup & Run

### 1. PostgreSQL — Create database

```sql
CREATE DATABASE interview_agent;
```

### 2. Backend

```bash
cd backend

# Copy and edit environment variables
copy .env.example .env

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate    # Windows
# source venv/bin/activate # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --reload --port 8000
```

Backend runs at: **http://localhost:8000**  
API Docs: **http://localhost:8000/docs**

### 3. Frontend

```bash
cd frontend

npm install
npm run dev
```

Frontend runs at: **http://localhost:5173**

---

## User Flow

1. **Upload** — Upload resume (PDF/DOCX) + paste or scrape JD URL
2. **Analysis** — Watch 5 agents run in real-time, view skill gap results
3. **Interview** — AI conducts a 8-question personalized interview (chat style)
4. **Results** — View scorecard + personalized learning roadmap

---

## Project Structure

```
├── backend/
│   ├── main.py               # FastAPI app
│   ├── config.py             # Settings
│   ├── database.py           # SQLAlchemy
│   ├── agents/               # 8 CrewAI agents
│   ├── crew/
│   │   ├── tasks.py          # Task definitions
│   │   └── orchestrator.py   # Crew runner
│   ├── rag/
│   │   ├── chunker.py        # Text chunking
│   │   └── store.py          # ChromaDB
│   ├── services/
│   │   ├── resume_parser.py  # PDF/DOCX
│   │   └── jd_scraper.py     # URL scraping
│   ├── routers/              # API endpoints
│   └── models/               # ORM + Pydantic
└── frontend/
    └── src/
        ├── pages/            # 4 page components
        ├── components/       # Navbar
        └── api/client.ts     # API calls
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/upload/resume` | Upload PDF/DOCX resume |
| POST | `/analyze/jd` | Submit JD, start pipeline |
| GET | `/analyze/status/{id}` | Poll pipeline status |
| POST | `/interview/start` | Get first question |
| POST | `/interview/answer` | Submit answer |
| GET | `/results/{id}/full` | Complete session data |
| GET | `/results/{id}/gap` | Skill gap analysis |
| GET | `/results/{id}/scorecard` | Interview scorecard |
| GET | `/results/{id}/roadmap` | Learning roadmap |

---

## Key Design Decisions

### Sequential → Hierarchical ready
CrewAI uses `Process.sequential` for MVP. Swap to `Process.hierarchical` in `crew/orchestrator.py` to upgrade without refactoring agents.

### RAG Pipeline
```
Resume/JD Text → Chunking (1000 chars, 100 overlap) → nomic-embed-text → ChromaDB → Top-3 Retrieval → Question Agent
```

### No Authentication
Single-session, UUID-based. No JWT for MVP.

### Logging
Every agent logs: `[Agent Name] Started` → key milestones → `[Agent Name] Completed`

---

## Interview Talking Points

- **8 CrewAI agents** with clear single responsibilities (SRP)
- **Sequential execution** because each agent depends on the previous agent's output
- **RAG** for context-aware question generation — not a generic question bank
- **ChromaDB** as vector store with session-based metadata filtering
- **qwen2.5:7b** via Ollama — local LLM, no API keys needed
- **Future-ready**: swap `Process.sequential` → `Process.hierarchical` in one line
