"""Health check and routing integration tests."""

def test_root_endpoint(client):
    """Test root endpoint returns healthy response."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert "version" in data


def test_api_v1_health(client):
    """Test /api/v1/health returns 200."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_submodule_statuses(client):
    """Test all module stub routes are connected and respond."""
    modules = ["auth", "users", "documents", "rag", "resume", "interview", "coding", "quiz"]
    for mod in modules:
        res = client.get(f"/api/v1/{mod}/status")
        assert res.status_code == 200, f"Module {mod} route failed"
        assert res.json().get("ready") is True
