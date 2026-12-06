# PlacementPrep AI: API Specification Summary

All endpoints are prefixed with `/api/v1`.

## Endpoints Overview

### Health
- `GET /health` - Health check.

### Authentication (`/auth`)
- `POST /register` - Register a new user.
- `POST /login` - OAuth2 password login, returns access and refresh tokens.
- `POST /refresh` - Exchange refresh token for fresh access token.
- `GET /me` - Get current user profile.

### Users & Dashboard (`/users`)
- `GET /profile` - Retrieve full user details.
- `PUT /profile` - Update user target role, college, profile details.
- `GET /dashboard` - Aggregated metrics across quizzes, coding, mock interviews, and documents.

### Documents (`/documents`)
- `POST /upload` - Upload personal study document (PDF, DOCX, TXT).
- `GET /` - List user uploaded documents.
- `DELETE /{id}` - Delete document and its vector embeddings.
- `GET /common` - List verified common placement resources.
- `POST /common/upload` - Admin endpoint to upload common placement resource.

### RAG & Chat (`/rag`)
- `POST /sessions` - Create chat session with a designated retrieval mode (`personal`, `common`, `both`).
- `GET /sessions` - List chat sessions.
- `GET /sessions/{id}/messages` - Get conversation history with citation metadata.
- `POST /chat` - Query RAG with streaming response support and citation pills.

### Resume Analyzer (`/resume`)
- `POST /upload` - Upload resume.
- `POST /analyze` - Run ATS skill gap analysis and improvement report.
- `POST /generate-questions` - Generate tailored interview questions from resume.

### Mock Interview (`/interview`)
- `POST /start` - Start mock interview session (`technical`, `hr`, `resume`).
- `POST /{id}/answer` - Submit answer, receive evaluation and next question.
- `POST /{id}/conclude` - Complete interview and get final scoring report.

### Coding Preparation (`/coding`)
- `GET /problems` - List DSA problems with filters (topic, difficulty).
- `GET /problems/{slug}` - Problem details and starter code.
- `POST /hint` - Request progressive AI hint.
- `POST /analyze` - AI code complexity and edge case analysis.
- `POST /submit` - Record problem solution.

### Quiz & Assessment (`/quiz`)
- `POST /generate` - Generate MCQs from personal or common knowledge.
- `GET /{id}` - Get quiz questions.
- `POST /{id}/submit` - Submit answers and evaluate weak topics.
- `GET /weak-topics` - Aggregated student knowledge gaps.
