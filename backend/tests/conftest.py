import os
import tempfile
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

# Configure env BEFORE importing the app so settings pick it up.
_db_fd, _db_path = tempfile.mkstemp(suffix=".sqlite")
os.close(_db_fd)
os.environ["DATABASE_URL"] = f"sqlite:///{_db_path}"
os.environ["JWT_SECRET"] = "test-secret-that-is-long-enough-32-bytes"
os.environ["QKONNECT_API_KEY"] = "test-key"
os.environ["WEBHOOK_SHARED_TOKEN"] = ""
os.environ["BOOTSTRAP_ADMIN_NAME"] = "Admin"
os.environ["BOOTSTRAP_ADMIN_PIN"] = "1234"


@pytest.fixture(autouse=True)
def _reset_db() -> None:
    """Wipe every table before each test so tests are independent."""
    from app.db import Base, engine

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


@pytest.fixture
def client() -> Iterator[TestClient]:
    from app.main import app

    with TestClient(app) as c:
        yield c


@pytest.fixture
def admin_token(client: TestClient) -> str:
    r = client.post("/auth/login", json={"name": "Admin", "pin": "1234"})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers():
    return _auth
