import pytest
from fastapi.testclient import TestClient
from app.main import app
from db.init_db import init_db

@pytest.fixture
def client(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    init_db(str(path)).close()
    monkeypatch.setenv("DATABASE_PATH", str(path))
    return TestClient(app)