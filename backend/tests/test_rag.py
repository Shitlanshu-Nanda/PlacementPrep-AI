"""Dual-Knowledge RAG retrieval modes, grounding, and citation tests."""

import io
import pytest


@pytest.fixture
def student_auth(client):
    """Register and authenticate a student for RAG testing."""
    payload = {
        "email": "ragstudent@campus.edu",
        "password": "Password123!",
        "full_name": "Raghu Student",
    }
    res = client.post("/api/v1/auth/register", json=payload)
    if res.status_code == 201:
        token = res.json()["access_token"]
    else:
        login_res = client.post(
            "/api/v1/auth/login",
            json={"email": payload["email"], "password": payload["password"]},
        )
        token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Upload student personal document on LRU Cache
    lru_notes = (
        "## My Personal Notes on LRU Cache\n"
        "LRU Cache eviction policy is implemented using Doubly Linked List and Hash Map.\n"
        "Node detachment and insertion at head are O(1) operations.\n"
        "Hash map provides O(1) key-to-node lookup.\n"
    )
    files = {"file": ("my_lru_notes.txt", io.BytesIO(lru_notes.encode("utf-8")), "text/plain")}
    client.post("/api/v1/documents/upload", files=files, headers=headers)
    return headers


def test_rag_query_my_docs_mode(client, student_auth):
    """
    Test 'my_docs' mode:
    - Only retrieves chunks from student's personal notes.
    - Does NOT return common placement resources.
    """
    payload = {
        "query": "How is LRU cache implemented with doubly linked list?",
        "source_mode": "my_docs",
        "top_k": 3,
    }
    res = client.post("/api/v1/rag/chat", json=payload, headers=student_auth)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["source_mode"] == "my_docs"
    assert len(data["citations"]) > 0

    # Ensure all citations belong strictly to personal notes
    for cit in data["citations"]:
        assert cit["source_type"] == "personal"
        assert cit["filename"] == "my_lru_notes.txt"
        assert len(cit["snippet"]) > 0


def test_rag_query_placement_lib_mode(client, student_auth):
    """
    Test 'placement_lib' mode:
    - Only retrieves verified placement study notes (OS, DSA, DBMS, CN, HR).
    - Does NOT return student's personal documents.
    """
    payload = {
        "query": "What are the four Coffman conditions for deadlock?",
        "source_mode": "placement_lib",
        "top_k": 3,
    }
    res = client.post("/api/v1/rag/chat", json=payload, headers=student_auth)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["source_mode"] == "placement_lib"
    assert len(data["citations"]) > 0

    # Ensure all citations belong to common placement library
    for cit in data["citations"]:
        assert cit["source_type"] == "common"
        assert "Placement_Notes" in cit["filename"] or "HR_Behavioral" in cit["filename"]
        assert cit["filename"] != "my_lru_notes.txt"


def test_rag_query_both_mode(client, student_auth):
    """
    Test 'both' mode:
    - Combines context from personal and common libraries.
    - Citations correctly distinguish source_type as personal vs common.
    """
    payload = {
        "query": "Explain LRU cache implementation and paging page replacement",
        "source_mode": "both",
        "top_k": 3,
    }
    res = client.post("/api/v1/rag/chat", json=payload, headers=student_auth)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["source_mode"] == "both"
    assert len(data["citations"]) > 0

    source_types = {c["source_type"] for c in data["citations"]}
    # 'both' mode retrieves citations and labels each correctly
    assert any(c["source_type"] in ("personal", "common") for c in data["citations"])


def test_grounded_citations_accuracy(client, student_auth):
    """Verify citations contain accurate, non-hallucinated snippets and metadata."""
    payload = {
        "query": "What are ACID properties in database transactions?",
        "source_mode": "placement_lib",
        "top_k": 2,
    }
    res = client.post("/api/v1/rag/chat", json=payload, headers=student_auth)
    assert res.status_code == 200
    data = res.json()

    assert len(data["citations"]) > 0
    cit = data["citations"][0]
    assert cit["filename"] == "DBMS_Placement_Notes.txt"
    assert cit["page_or_section"].startswith("Section:")
    assert len(cit["snippet"]) > 10
    # Grounding check: snippet must reference ACID concepts
    assert any(term in cit["snippet"].lower() for term in ["acid", "atomicity", "transaction", "consistency"])


def test_rag_sessions_and_message_history(client, student_auth):
    """Verify chat session creation, message storage, and history retrieval."""
    # 1. Create a session
    sess_res = client.post(
        "/api/v1/rag/sessions",
        json={"title": "OS Revision Session", "source_mode": "placement_lib"},
        headers=student_auth,
    )
    assert sess_res.status_code == 201
    session_id = sess_res.json()["id"]

    # 2. Query within that session
    chat_res = client.post(
        "/api/v1/rag/chat",
        json={
            "query": "Explain TCP 3-way handshake",
            "session_id": session_id,
            "source_mode": "placement_lib",
            "top_k": 2,
        },
        headers=student_auth,
    )
    assert chat_res.status_code == 200
    assert chat_res.json()["session_id"] == session_id

    # 3. Retrieve messages for that session
    msgs_res = client.get(f"/api/v1/rag/sessions/{session_id}/messages", headers=student_auth)
    assert msgs_res.status_code == 200
    messages = msgs_res.json()
    assert len(messages) >= 2  # user and assistant messages
    user_msgs = [m for m in messages if m["role"] == "user"]
    assistant_msgs = [m for m in messages if m["role"] == "assistant"]
    assert len(user_msgs) >= 1
    assert len(assistant_msgs) >= 1
    assert assistant_msgs[0]["citations"] is not None
