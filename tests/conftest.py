import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from auth_app import setup_db

@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine(
        f"sqlite+pysqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    monkeypatch.setattr(setup_db, "engine", engine)
    setup_db.SessionLocal.configure(bind=engine)

    from auth_app.main import app

    setup_db.init_db()
    with TestClient(app) as test_client:
        yield test_client

    setup_db.SessionLocal.configure(bind=setup_db.get_engine())
    engine.dispose()


def login(client, username, password):
    return client.post("/login", json={"username": username, "password": password})


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client):
    response = login(client, setup_db.ADMIN_USERNAME, setup_db.ADMIN_PASSWORD)
    assert response.status_code == 200
    return bearer(response.json()["access_token"])


@pytest.fixture
def user_headers(client, admin_headers):
    data = {"username": "jan", "email": "jan@example.com", "password": "haslo12345"}
    assert client.post("/users", json=data, headers=admin_headers).status_code == 201
    response = login(client, "jan", "haslo12345")
    assert response.status_code == 200
    return bearer(response.json()["access_token"])
