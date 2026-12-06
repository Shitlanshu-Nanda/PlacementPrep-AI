# Deployment Guide: PlacementPrep AI

## 1. Prerequisites
- Python 3.9+
- Node.js 18+ and npm 9+
- SQLite (built-in) or PostgreSQL 14+
- LLM API key (Google Gemini or OpenAI)

## 2. Local Environment Setup

### 2.1 Backend Setup
1. Navigate to `backend`:
   ```bash
   cd backend
   ```
2. Create virtual environment and install packages:
   ```bash
   py -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Create `.env` file from `.env.example`:
   ```bash
   cp ../.env.example .env
   ```
4. Start the backend development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

### 2.2 Frontend Setup
1. Navigate to `frontend`:
   ```bash
   cd frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```

## 3. Production Deployment Notes
- Use PostgreSQL by changing `DATABASE_URL=postgresql+psycopg2://user:password@host:5432/dbname`.
- Run migrations: `alembic upgrade head`.
- Mount persistent volumes for `UPLOAD_DIR` and `CHROMA_PERSIST_DIR`.
