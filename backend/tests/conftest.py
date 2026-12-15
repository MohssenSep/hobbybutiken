import os
import tempfile

import pytest
from fastapi.testclient import TestClient

database_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
database_file.close()
os.environ["DATABASE_URL"] = f"sqlite+pysqlite:///{database_file.name}"

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def register_customer(client):
    def register(email="customer@example.com", password="Customer123!"):
        response = client.post("/api/auth/register", json={"email": email, "password": password})
        assert response.status_code == 201
        login = client.post("/api/auth/login", json={"email": email, "password": password})
        return {"Authorization": f"Bearer {login.json()['access_token']}"}
    return register
