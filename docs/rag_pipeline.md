# Dual-Knowledge RAG Pipeline Specification

## 1. Concept & Multi-Tenancy Design
The RAG pipeline operates over two distinct knowledge collections:

1. **`personal_documents`**: Stores private documents uploaded by students (PDF, DOCX, TXT). Each chunk is tagged with `user_id`, `doc_id`, `filename`, `page`, and `chunk_index`. Backend queries enforce `where={"user_id": current_user.id}`.
2. **`common_documents`**: Stores verified placement materials curated by administrators (System Design Primer, DSA Patterns, HR questions). Accessible to all authenticated users.

## 2. Ingestion Pipeline
1. **Upload & Validation:** MIME type check and size limit validation.
2. **Text Extraction:** Page-level extraction using PyPDF/PDFPlumber, section extraction for DOCX, and direct extraction for TXT.
3. **Chunking:** `RecursiveCharacterTextSplitter` with 800-character chunk size and 150-character overlap.
4. **Embedding Generation:** Configurable via environment variables (Google Gemini `text-embedding-004` or OpenAI `text-embedding-3-small`).
5. **Vector Storage:** Persisted to ChromaDB with metadata.

## 3. Retrieval Modes
- **`My Documents`:** Retrieves top-k matches exclusively from `personal_documents` where `user_id` matches.
- **`Placement Knowledge`:** Retrieves top-k matches from `common_documents`.
- **`Both`:** Retrieves matches from both collections in parallel, merges context, and annotates each chunk with its origin type (`[Personal]` vs `[Placement Resource]`).

## 4. Citation & Grounding Guard
Prompts instruct the LLM to only answer based on provided facts and to emit structured citations `[Doc: filename, Page: X]`. An output validator checks snippet presence in retrieved chunks before delivering citation pills to the UI.
