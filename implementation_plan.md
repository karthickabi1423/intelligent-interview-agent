# Interview Intelligence Platform — Implementation Plan

A **Multi-Agent Interview Intelligence Platform** that uses CrewAI, Ollama, ChromaDB, FastAPI, and React to generate personalized interview preparation experiences.

---

## Design Philosophy

> **Do not over-engineer. Prioritize clean architecture, modular code, and explainability over production-scale features. Every component should be easy to explain in an interview.**

---

## Architecture Overview

```
Resume Upload / JD URL or Text
        │
        ▼
  Resume Agent ──────────────────────────┐
        │                                │
        ▼                                ▼
  Candidate Profile              Chunking → Embedding
        │                                │
  Job Agent ────────────────────► ChromaDB (RAG Store)
        │                                │
        ▼                                │
  Job Profile                           │
        │                                │
  Skill Gap Agent                        │
        │                                │
  Interview Planning Agent               │
        │                                │
  Question Agent ◄────── RAG Context ────┘
        │
  Interview Agent (conversation loop)
        │
  Evaluation Agent
        │
  Roadmap Agent
```

---

## Key Design Decisions

### ✅ Orchestration: Sequential NOW, Hierarchical LATER

The `CrewAI Crew` will be designed with a clear `process` parameter:

```python
crew = Crew(
    agents=[...],
    tasks=[...],
    process=Process.sequential  # swap to Process.hierarchical + manager_llm later
)
```

**Interview talking point:** *"Current MVP uses sequential execution because each agent depends on the previous agent's output. The orchestration layer is designed so we can swap to hierarchical without refactoring the individual agents."*

### ✅ RAG: Resume + JD Only (No External Question Bank)

```
Resume Text  ──► Chunking ──► Embedding ──► ChromaDB
JD Text      ──► Chunking ──► Embedding ──► ChromaDB
```

Knowledge base = Resume + Job Description **only**. No external question bank for MVP.

### ✅ Job Description: URL Scrape OR Manual Paste

```
if url provided → scrape with BeautifulSoup / httpx
else            → use pasted JD text directly
```

### ✅ LLM: qwen2.5:7b (Primary)

| Model | Use Case |
|---|---|
| `qwen2.5:7b` | Default for all agents |
| `qwen2.5:14b` | Optional if system has ≥16 GB VRAM |

### ✅ No Authentication

Single-session, sessionless MVP. No JWT, no login.

### ✅ No Docker (MVP)

Services run independently. Docker Compose file will be stubbed for future use.

### ✅ Logging on Every Agent

Each agent logs: Started → Key Steps → Completed. Using Python `logging` module.

---

## Project Structure

```
intelligent-interview-agent/
│
├── backend/
│   ├── main.py                  # FastAPI entrypoint
│   ├── config.py                # Settings (Ollama URL, DB URL, etc.)
│   ├── database.py              # SQLAlchemy engine + session
│   ├── models/
│   │   ├── session.py           # InterviewSession ORM model
│   │   └── schema.py            # Pydantic request/response schemas
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── resume_agent.py      # Agent 1
│   │   ├── job_agent.py         # Agent 2
│   │   ├── skill_gap_agent.py   # Agent 3
│   │   ├── planning_agent.py    # Agent 4
│   │   ├── question_agent.py    # Agent 5
│   │   ├── interview_agent.py   # Agent 6
│   │   ├── evaluation_agent.py  # Agent 7
│   │   └── roadmap_agent.py     # Agent 8
│   │
│   ├── crew/
│   │   ├── __init__.py
│   │   ├── orchestrator.py      # CrewAI Crew + Tasks definition
│   │   └── tasks.py             # Task definitions per agent
│   │
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── chunker.py           # Text chunking logic
│   │   ├── embedder.py          # Ollama embedding calls
│   │   └── retriever.py        # ChromaDB query wrapper
│   │
│   ├── services/
│   │   ├── resume_parser.py     # PDF/DOCX parsing
│   │   ├── jd_scraper.py        # BeautifulSoup URL scraping
│   │   └── session_service.py   # CRUD for interview sessions
│   │
│   └── routers/
│       ├── upload.py            # POST /upload/resume
│       ├── analyze.py           # POST /analyze/jd
│       ├── interview.py         # POST /interview/start, /interview/answer
│       └── results.py           # GET /results/{session_id}
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── pages/
│   │   │   ├── UploadPage.tsx
│   │   │   ├── AnalysisPage.tsx
│   │   │   ├── InterviewPage.tsx
│   │   │   └── ResultsPage.tsx
│   │   ├── components/
│   │   │   ├── ResumeUpload.tsx
│   │   │   ├── SkillGapChart.tsx
│   │   │   ├── ChatInterface.tsx
│   │   │   └── RoadmapCard.tsx
│   │   └── api/
│   │       └── client.ts        # Axios API client
│   └── package.json
│
├── docker-compose.yml           # Stubbed for future use
└── README.md
```

---

## Backend: FastAPI Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/upload/resume` | Upload PDF/DOCX resume → returns `session_id` |
| `POST` | `/analyze/jd` | Provide JD URL or text → triggers full pipeline |
| `GET` | `/session/{id}/gap` | Get Skill Gap Analysis result |
| `GET` | `/session/{id}/questions` | Get generated interview questions |
| `POST` | `/interview/answer` | Submit answer → get follow-up + evaluation |
| `GET` | `/session/{id}/scorecard` | Get interview scorecard |
| `GET` | `/session/{id}/roadmap` | Get learning roadmap |

---

## Database: PostgreSQL Schema

### `interview_sessions`
| Column | Type | Description |
|---|---|---|
| `id` | UUID (PK) | Session identifier |
| `created_at` | TIMESTAMP | Creation time |
| `candidate_profile` | JSONB | Output of Resume Agent |
| `job_profile` | JSONB | Output of Job Agent |
| `skill_gap` | JSONB | Output of Skill Gap Agent |
| `interview_plan` | JSONB | Output of Planning Agent |
| `questions` | JSONB | Generated questions |
| `conversation` | JSONB | Full Q&A conversation array |
| `scorecard` | JSONB | Evaluation Agent output |
| `roadmap` | JSONB | Roadmap Agent output |
| `status` | VARCHAR | `pending` / `in_progress` / `completed` |

---

## Agent Specifications

### Agent 1 — Resume Agent
- **Input:** Raw text extracted from PDF/DOCX
- **Output:** `{ name, email, skills[], projects[], experience[], certifications[] }`
- **Logs:** `[Resume Agent] Started`, `[Resume Agent] Skills extracted: X`, `[Resume Agent] Completed`

### Agent 2 — Job Description Agent
- **Input:** URL (→ scrape) or raw JD text
- **Output:** `{ role, required_skills[], preferred_skills[], responsibilities[], seniority_level }`
- **Logs:** `[Job Agent] Started`, `[Job Agent] Scraping URL...` or `[Job Agent] Using pasted JD`, `[Job Agent] Completed`

### Agent 3 — Skill Gap Agent
- **Input:** Candidate Profile + Job Profile
- **Output:** `{ match_score: 80, matched_skills[], missing_skills[], bonus_skills[] }`
- **Logs:** `[Skill Gap Agent] Started`, `[Skill Gap Agent] Match score: 80%`, `[Skill Gap Agent] Completed`

### Agent 4 — Interview Planning Agent
- **Input:** Skill Gap + Seniority Level
- **Output:** `{ strategy: "fresher|experienced", focus_areas[], difficulty_level, question_distribution: {technical: 60, behavioral: 20, project: 20} }`
- **Logs:** `[Planning Agent] Started`, `[Planning Agent] Strategy: Fresher Technical`, `[Planning Agent] Completed`

### Agent 5 — Question Agent
- **Input:** Interview Plan + RAG Context (from ChromaDB)
- **Output:** `[{ id, category, question, expected_keywords[], difficulty }]`
- **Logs:** `[Question Agent] Started`, `[Question Agent] RAG context retrieved`, `[Question Agent] X questions generated`, `[Question Agent] Completed`

### Agent 6 — Interview Agent
- **Input:** Current question + Candidate answer + Conversation history
- **Output:** `{ follow_up_question, is_complete }` (conversation loop)
- **Logs:** `[Interview Agent] Question X of Y`, `[Interview Agent] Follow-up generated`

### Agent 7 — Evaluation Agent
- **Input:** Full Q&A conversation
- **Output:** `{ overall_score, per_question: [{ question, answer, technical_score, completeness_score, communication_score, feedback }] }`
- **Logs:** `[Evaluation Agent] Started`, `[Evaluation Agent] Scoring Q1...`, `[Evaluation Agent] Completed`

### Agent 8 — Roadmap Agent
- **Input:** Scorecard + Missing Skills
- **Output:** `{ weak_areas[], learning_plan: [{ skill, resources[], priority, estimated_weeks }] }`
- **Logs:** `[Roadmap Agent] Started`, `[Roadmap Agent] Roadmap generated`, `[Roadmap Agent] Completed`

---

## RAG Pipeline

```
1. Text chunking    → 500 tokens, 50 token overlap (RecursiveCharacterTextSplitter pattern)
2. Embedding        → Ollama nomic-embed-text model
3. Storage          → ChromaDB (local persistent directory)
4. Retrieval        → Top-K similarity search (K=3) for Question Agent context
```

**ChromaDB Collections:**
- `resume_chunks` — candidate resume content
- `jd_chunks` — job description content

---

## Frontend: React + TypeScript Pages

| Page | Route | Description |
|---|---|---|
| Upload | `/` | Resume upload + JD URL/text input |
| Analysis | `/analysis/:id` | Skill gap chart + interview plan |
| Interview | `/interview/:id` | Chat-style Q&A interface |
| Results | `/results/:id` | Scorecard + Learning Roadmap |

---

## Implementation Phases

### Phase 1 — Backend Foundation
- [ ] FastAPI app skeleton + config
- [ ] PostgreSQL models + SQLAlchemy setup
- [ ] Resume parser service (PyMuPDF / pdfminer)
- [ ] JD scraper service (httpx + BeautifulSoup)
- [ ] ChromaDB + RAG pipeline (chunker, embedder, retriever)

### Phase 2 — CrewAI Agents
- [ ] All 8 agents with Ollama (qwen2.5:7b)
- [ ] Tasks and Crew orchestrator (Sequential, Hierarchical-ready)
- [ ] Logging on every agent

### Phase 3 — API Routers
- [ ] /upload/resume
- [ ] /analyze/jd
- [ ] /interview/answer
- [ ] /session/{id}/* result endpoints

### Phase 4 — Frontend
- [ ] Vite + React + TypeScript setup
- [ ] Upload page
- [ ] Analysis page (skill gap visualization)
- [ ] Interview chat page
- [ ] Results / Roadmap page

### Phase 5 — Integration & Polish
- [ ] End-to-end flow testing
- [ ] README with setup instructions
- [ ] docker-compose.yml stub

---

## Open Questions

> [!IMPORTANT]
> **Resume file format**: Should I support both **PDF and DOCX**, or PDF only for MVP?

> [!IMPORTANT]
> **Interview flow**: Should the Interview Agent ask all questions **one by one** with follow-ups, or show all questions upfront and collect answers?

> [!NOTE]
> **Seniority detection**: Seniority level (Fresher/Experienced) will be auto-detected from the resume (years of experience). Should the user be able to **override** this?

> [!NOTE]
> **Question count**: Default plan is **8–10 questions** per session. Is this the right number for MVP?

---

## Verification Plan

### Automated
- Run FastAPI with `uvicorn` and test endpoints via `/docs` (Swagger UI)
- Validate ChromaDB storage with direct Python queries
- Check PostgreSQL records after each pipeline run

### Manual
- Upload a sample resume PDF
- Provide a real job description URL
- Walk through the full 8-agent pipeline end-to-end
- Verify scorecard and roadmap output quality

---

## Prerequisites (User Must Install)

| Tool | Version | Install |
|---|---|---|
| Python | 3.11+ | python.org |
| Node.js | 18+ | nodejs.org |
| PostgreSQL | 15+ | postgresql.org |
| Ollama | Latest | ollama.ai |
| Ollama Models | — | `ollama pull qwen2.5:7b` + `ollama pull nomic-embed-text` |
