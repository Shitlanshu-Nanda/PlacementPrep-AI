# PlacementPrep AI: Architecture Document

## 1. System Overview
PlacementPrep AI is an interview and placement preparation platform with a dual-knowledge RAG engine. It enables students to prepare by cross-referencing their personal study materials with curated common placement knowledge.

## 2. Core Architectural Components

### 2.1 Backend Layer (FastAPI)
- **API Router Layer (`app/api`):** Exposes REST and SSE endpoints for all 6 preparation modules.
- **Service Layer (`app/services`):** Implements business logic including file ingestion, interview scoring, and quiz generation.
- **RAG Subsystem (`app/rag`):** Contains vector store interfaces, dual retrieval mechanics, and citation validation.
- **Database Layer (`app/db` & `app/models`):** Relational state management (SQLAlchemy) and migrations (Alembic).

### 2.2 Frontend Layer (React + Vite + Pure CSS)
- **Modular Views:** Responsive views for Dashboard, Document Assistant, Resume Analyzer, Mock Interview, Coding Preparation, and Quiz.
- **Pure CSS System:** Custom variables for color tokens, typography, spacing, and dark/light mode switching.
- **State & Streaming:** Real-time conversational updates with interactive citation drawers.

### 2.3 Storage Layer
- **ChromaDB:** Vector persistence for both `personal_documents` and `common_documents`.
- **Relational Storage:** SQLite for rapid local testing; PostgreSQL for production.
- **File Storage:** Local disk / cloud bucket for original source files.
