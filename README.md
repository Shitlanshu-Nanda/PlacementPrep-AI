<<<<<<< HEAD
# PlacementPrep AI

**Personalized + Common Knowledge RAG & Placement Preparation Platform**

PlacementPrep AI is a production-oriented, full-stack placement readiness platform designed to prepare students for technical interviews, HR screenings, coding rounds, and placement exams through an advanced Dual-Knowledge RAG architecture.

---

## 🌟 Key Features

1. **Dual-Knowledge RAG:**
   - **Personal Knowledge Base:** Upload student materials (notes, transcripts, past projects) with strict user-level data isolation.
   - **Common Placement Knowledge:** Verified library of curated placement resources (system design, DSA, HR questions).
   - **Tri-Mode Retrieval:** Query *My Documents*, *Placement Knowledge*, or *Both* with grounded citations and zero hallucinated sources.
2. **AI Document Assistant:** Multi-document parser (PDF, DOCX, TXT) with conversational Q&A and interactive citation pills.
3. **AI Resume Analyzer:** ATS compatibility, skill gap identification against target roles, and tailored interview questions.
4. **AI Mock Interview:** Adaptive Technical, HR, and Resume-based mock interview loops with real-time scoring and comprehensive feedback reports.
5. **Coding Preparation:** Curated DSA problem repository with Monaco Code Editor, progressive AI hints, and complexity analysis.
6. **AI Quiz & Assessment:** On-the-fly MCQ generator from personal or common resources with timed tests and weak-topic tracking.
7. **Student Analytics Dashboard:** Unified progress telemetry across all modules.

---

## 🏗️ Architecture & Technology Stack

- **Frontend:** React 18, Vite, Pure CSS (CSS custom properties, modern dark/light themes, zero Tailwind).
- **Backend:** Python 3.9+, FastAPI, Pydantic v2.
- **Vector Database:** ChromaDB (persistent mode with metadata filtering).
- **Relational Database:** SQLite (default local) / PostgreSQL via SQLAlchemy 2.0 & Alembic.
- **AI Framework:** LangChain (pluggable LLM & Embedding providers: Google Gemini, OpenAI).

---

## 📁 Repository Structure

```
placementPrepAI/
├── backend/          # FastAPI backend application
│   ├── app/          # Core, API, DB, Models, Schemas, RAG, Services, Utils
│   ├── tests/        # Pytest test suite
│   └── requirements.txt
├── frontend/         # React + Vite frontend application
│   ├── src/          # Components, Pages, Context, Hooks, Services, Styles
│   └── package.json
├── docs/             # Technical specifications & guides
├── .env.example      # Environment variable template
└── README.md
```

---

## 🚀 Quick Start Guide

### 1. Backend Setup

```bash
cd backend
py -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
cp ../.env.example .env
# Edit .env with your LLM API keys (e.g., GOOGLE_API_KEY)

uvicorn app.main:app --reload --port 8000
```

Backend API Docs available at: `http://localhost:8000/docs`

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend app available at: `http://localhost:5173`

---

## 📄 License
MIT License.
=======
# PlacementPrep-AI
Personalized AI-powered placement preparation platform using RAG, FastAPI and React.
>>>>>>> cafd34f9c4fcafae8f487c9e0ff55f8efccc370d

