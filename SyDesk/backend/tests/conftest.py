import os
import tempfile

import pytest

_TMP = tempfile.mkdtemp(prefix="sydesk-test-")
os.environ["SECRET_KEY"] = "chave-de-teste-suficientemente-longa-123"
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP}/test.db"
os.environ["ADMIN_EMAIL"] = "admin@sydesk.com"
os.environ["ADMIN_PASSWORD"] = "admin-teste-123"
os.environ["MASTER_KEY"] = ""
os.environ["AI_ENABLED"] = "false"
os.environ["SMTP_HOST"] = ""

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


def _login(client: TestClient, email: str, senha: str) -> dict:
    r = client.post("/auth/login", json={"email": email, "senha": senha})
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    client.cookies.clear()
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def admin_headers(client):
    return _login(client, "admin@sydesk.com", "admin-teste-123")


@pytest.fixture(scope="session")
def usuario_headers(client):
    r = client.post(
        "/auth/register",
        json={"nome": "Usuário Teste", "email": "usuario@teste.com", "senha": "senha123"},
    )
    assert r.status_code in (201, 409), r.text
    return _login(client, "usuario@teste.com", "senha123")
