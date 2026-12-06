"""Document upload, validation, chunking, and deletion tests."""

import io
import pytest


@pytest.fixture
def auth_headers(client):
    """Register and authenticate a student for document testing."""
    payload = {
        "email": "docstudent@example.com",
        "password": "Password123!",
        "full_name": "Bob Documenter",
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
    return {"Authorization": f"Bearer {token}"}


def test_upload_txt_document(client, auth_headers):
    """Verify uploading a plain text study notes document."""
    content = (
        "## Dynamic Programming Cheatsheet\n"
        "Kadane's Algorithm finds the maximum contiguous subarray sum in linear O(N) time.\n"
        "It maintains max_ending_here and max_so_far variables.\n"
    )
    files = {"file": ("dp_notes.txt", io.BytesIO(content.encode("utf-8")), "text/plain")}

    res = client.post("/api/v1/documents/upload", files=files, headers=auth_headers)
    assert res.status_code == 201, res.text
    data = res.json()
    assert data["filename"] == "dp_notes.txt"
    assert data["source_type"] == "personal"
    assert data["chunk_count"] > 0
    assert data["is_processed"] is True


def test_upload_unsupported_file_extension(client, auth_headers):
    """Verify upload fails for unsupported file formats."""
    files = {"file": ("malicious.exe", io.BytesIO(b"MZ binary content"), "application/octet-stream")}
    res = client.post("/api/v1/documents/upload", files=files, headers=auth_headers)
    assert res.status_code == 400
    assert "Unsupported file format" in res.json()["detail"]


def test_upload_empty_file_rejected(client, auth_headers):
    """Verify upload fails for empty files."""
    files = {"file": ("empty.txt", io.BytesIO(b""), "text/plain")}
    res = client.post("/api/v1/documents/upload", files=files, headers=auth_headers)
    assert res.status_code == 400
    assert "empty" in res.json()["detail"]


def test_list_and_delete_document(client, auth_headers):
    """Verify listing student personal documents and deleting by doc_id."""
    content = "## Graph Algorithms\nDijkstra algorithm finds shortest paths from single source."
    files = {"file": ("graph_notes.txt", io.BytesIO(content.encode("utf-8")), "text/plain")}
    upload_res = client.post("/api/v1/documents/upload", files=files, headers=auth_headers)
    assert upload_res.status_code == 201, upload_res.text
    doc_id = upload_res.json()["id"]

    # List documents
    list_res = client.get("/api/v1/documents/", headers=auth_headers)
    assert list_res.status_code == 200
    items = list_res.json()["items"]
    assert any(d["id"] == doc_id for d in items)

    # Delete document
    del_res = client.delete(f"/api/v1/documents/{doc_id}", headers=auth_headers)
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True

    # Confirm removed from list
    list_after = client.get("/api/v1/documents/", headers=auth_headers)
    assert not any(d["id"] == doc_id for d in list_after.json()["items"])


def test_list_common_documents(client, auth_headers):
    """Verify listing verified common placement knowledge resources."""
    res = client.get("/api/v1/documents/common", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 5
    filenames = [d["filename"] for d in data["items"]]
    assert "DSA_Placement_Notes.txt" in filenames
    assert "OS_Placement_Notes.txt" in filenames
    assert "DBMS_Placement_Notes.txt" in filenames
    assert "CN_Placement_Notes.txt" in filenames
    assert "HR_Behavioral_Notes.txt" in filenames
