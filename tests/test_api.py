from datetime import datetime, timedelta, timezone

import jwt
import pytest

from auth_app import setup_db
from auth_app.security import ALGORITHM, SECRET_KEY

NEW_USER = {"username": "ola", "email": "ola@example.com", "password": "haslo12345"}


# --- /login ---

def test_login_success(client):
    response = client.post(
        "/login",
        json={"username": setup_db.ADMIN_USERNAME, "password": setup_db.ADMIN_PASSWORD},
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    payload = jwt.decode(response.json()["access_token"], SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["sub"] == "admin"
    assert payload["roles"] == ["ROLE_ADMIN"]


@pytest.mark.parametrize(
    "username, password",
    [("admin", "zle_haslo"), ("nieistniejacy", "admin12345")],
)
def test_login_invalid_credentials(client, username, password):
    response = client.post("/login", json={"username": username, "password": password})

    assert response.status_code == 401
    assert "access_token" not in response.json()


# --- /users ---

def test_admin_can_create_user(client, admin_headers):
    response = client.post("/users", json=NEW_USER, headers=admin_headers)

    assert response.status_code == 201
    assert response.json()["username"] == "ola"
    assert response.json()["roles"] == ["ROLE_USER"]
    assert "password" not in response.json()

    login = client.post("/login", json={"username": "ola", "password": "haslo12345"})
    assert login.status_code == 200


def test_duplicate_username_is_rejected(client, admin_headers):
    client.post("/users", json=NEW_USER, headers=admin_headers)
    response = client.post("/users", json=NEW_USER, headers=admin_headers)

    assert response.status_code == 409


def test_regular_user_cannot_create_user(client, user_headers):
    response = client.post("/users", json=NEW_USER, headers=user_headers)

    assert response.status_code == 403


def test_create_user_without_token(client):
    response = client.post("/users", json=NEW_USER)

    assert response.status_code == 401


# --- /user_details ---

def test_user_details(client, user_headers):
    response = client.get("/user_details", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["username"] == "jan"
    assert response.json()["email"] == "jan@example.com"
    assert response.json()["roles"] == ["ROLE_USER"]


def test_user_details_without_token(client):
    response = client.get("/user_details")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "key, lifetime",
    [
        ("another_secret_key_that_is_long_enough_123", timedelta(hours=1)),  # zły podpis
        (SECRET_KEY, timedelta(hours=-1)),  # token wygasł
    ],
    ids=["bad_signature", "expired"],
)
def test_user_details_rejects_bad_token(client, key, lifetime):
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {"sub": "admin", "iat": now - timedelta(hours=2), "exp": now + lifetime},
        key,
        algorithm=ALGORITHM,
    )

    response = client.get("/user_details", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401
