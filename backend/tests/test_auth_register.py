"""Phase 3: POST /api/auth/register."""
import pytest
from sqlalchemy import select

from app.models import User, UserRole

URL = "/api/auth/register"


def payload(**overrides):
    body = {"name": "Alice", "email": "alice@example.com", "password": "s3cure-pass"}
    body.update(overrides)
    return body


def test_registers_a_customer_and_returns_public_fields(client):
    response = client.post(URL, json=payload())

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body == {
        "id": body["id"],
        "name": "Alice",
        "email": "alice@example.com",
        "role": "customer",
    }


def test_password_is_stored_hashed(client, db_session):
    client.post(URL, json=payload())

    user = db_session.scalar(select(User))

    assert user.password_hash != "s3cure-pass"
    assert user.password_hash.startswith("$2")


def test_cannot_self_register_as_admin(client, db_session):
    response = client.post(URL, json=payload(role="admin"))

    assert response.status_code == 201
    assert db_session.scalar(select(User)).role == UserRole.CUSTOMER


def test_email_and_name_are_normalised(client):
    response = client.post(URL, json=payload(name="  Alice  ", email="Alice@Example.COM"))

    assert response.json()["email"] == "alice@example.com"
    assert response.json()["name"] == "Alice"


@pytest.mark.parametrize("email", ["alice@example.com", "ALICE@example.com"])
def test_duplicate_email_is_rejected(client, email):
    client.post(URL, json=payload())

    response = client.post(URL, json=payload(email=email))

    assert response.status_code == 409
    assert response.json()["code"] == "EMAIL_TAKEN"
    assert "already registered" in response.json()["detail"]


@pytest.mark.parametrize(
    "overrides",
    [
        {"email": "not-an-email"},
        {"email": ""},
        {"password": "short"},
        {"password": "x" * 73},
        {"password": "é" * 37},  # 74 bytes: beyond bcrypt's 72-byte limit
        {"name": ""},
        {"name": "   "},
        {"name": "n" * 101},
    ],
)
def test_invalid_input_is_rejected(client, db_session, overrides):
    response = client.post(URL, json=payload(**overrides))

    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert db_session.scalar(select(User)) is None


@pytest.mark.parametrize("missing", ["name", "email", "password"])
def test_missing_field_is_rejected_with_a_readable_message(client, missing):
    body = payload()
    del body[missing]

    response = client.post(URL, json=body)

    assert response.status_code == 422
    assert missing in response.json()["detail"]


def test_validation_errors_do_not_echo_the_password(client):
    response = client.post(URL, json=payload(password="hunter2"))

    assert "hunter2" not in response.text
