"""Multi-tenant security and cross-user data isolation tests."""

import io
import pytest


def test_strict_user_data_isolation(client):
    """
    Ensure complete data isolation between two students:
    - User B cannot see User A's uploaded documents.
    - User B cannot delete User A's documents.
    - User B querying 'my_docs' RAG cannot retrieve User A's private notes.
    """
    # 1. Register User A
    res_a = client.post(
        "/api/v1/auth/register",
        json={"email": "usera@campus.edu", "password": "Password123!", "full_name": "Student A"},
    )
    token_a = res_a.json()["access_token"]
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # 2. Register User B
    res_b = client.post(
        "/api/v1/auth/register",
        json={"email": "userb@campus.edu", "password": "Password123!", "full_name": "Student B"},
    )
    token_b = res_b.json()["access_token"]
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # 3. User A uploads private study document with unique token
    secret_text = (
        "## Confidential System Architecture\n"
        "Project AegisKey77: High-throughput distributed transaction log with Raft consensus.\n"
        "Exclusive secret design by Student A.\n"
    )
    files_a = {
        "file": ("aegis_secret_notes.txt", io.BytesIO(secret_text.encode("utf-8")), "text/plain")
    }
    upload_res = client.post("/api/v1/documents/upload", files=files_a, headers=headers_a)
    assert upload_res.status_code == 201
    doc_a_id = upload_res.json()["id"]

    # 4. User B lists documents -> Must NOT contain User A's document
    list_b = client.get("/api/v1/documents/", headers=headers_b)
    assert list_b.status_code == 200
    b_doc_ids = [d["id"] for d in list_b.json()["items"]]
    assert doc_a_id not in b_doc_ids

    # 5. User B attempts to delete User A's document -> Must fail with 404
    del_attempt = client.delete(f"/api/v1/documents/{doc_a_id}", headers=headers_b)
    assert del_attempt.status_code == 404

    # 6. User B queries RAG under 'my_docs' mode -> Must NOT retrieve User A's secret
    query_b = {
        "query": "What is Project AegisKey77?",
        "source_mode": "my_docs",
        "top_k": 4,
    }
    chat_b = client.post("/api/v1/rag/chat", json=query_b, headers=headers_b)
    assert chat_b.status_code == 200
    b_citations = chat_b.json()["citations"]
    # User B has zero matching personal docs
    assert len(b_citations) == 0
    assert "No relevant study materials found" in chat_b.json()["answer"]

    # 7. User A queries RAG under 'my_docs' mode -> Must successfully retrieve private document
    query_a = {
        "query": "What is Project AegisKey77?",
        "source_mode": "my_docs",
        "top_k": 4,
    }
    chat_a = client.post("/api/v1/rag/chat", json=query_a, headers=headers_a)
    assert chat_a.status_code == 200
    a_citations = chat_a.json()["citations"]
    assert len(a_citations) > 0
    assert any(c["filename"] == "aegis_secret_notes.txt" for c in a_citations)
    assert any("AegisKey77" in c["snippet"] for c in a_citations)
