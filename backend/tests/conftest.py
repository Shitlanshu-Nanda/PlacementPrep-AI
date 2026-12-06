"""Pytest configuration and shared fixtures."""

import os
from typing import Generator
import pytest
from fastapi.testclient import TestClient

# Set testing environment variables
os.environ["APP_ENV"] = "testing"
os.environ["DATABASE_URL"] = "sqlite:///./test_placementprep.db"

from app.db.base import Base
from app.db.session import engine
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """Create test tables before suite runs and cleanly dispose after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("./test_placementprep.db"):
        try:
            os.remove("./test_placementprep.db")
        except OSError:
            pass


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Test client fixture."""
    with TestClient(app) as test_client:
        yield test_client
