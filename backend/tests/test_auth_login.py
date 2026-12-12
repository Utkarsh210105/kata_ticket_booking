"""Phase 3: login, JWT validation and role guards."""
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi import Depends

from app.core.security import hash_password
from app.models import User, UserRole
from tests.conftest import TEST_JWT_SECRET

LOGIN = "/api/auth/login"
ME = "/api/auth/me"
PASSWORD = "s3cure-pass"


@pytest.fixture()
def make_user(db_session):
    def factory(email="alice@example.com", role=UserRole.CUSTOMER):
        user = User(name="Alice", email=email, password_hash=hash_password(PASSWORD), role=role)
        db_session.add(user)
        db_session.commit()
        return user

    return factory


def login(client, email="alice@example.com", password=PASSWORD):
    return client.post(LOGIN, json={"email": email, "password": password})


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def token_for(user_id, secret=TEST_JWT_SECRET, expires_in=timedelta(minutes=5), **claims):
    payload = {"sub": str(user_id), "exp": datetime.now(timezone.utc) + expires_in, **claims}
    return jwt.encode(payload, secret, algorithm="HS256")


class TestLogin:
    def test_returns_token_and_user(self, client, make_user):
        user = make_user()

        response = login(client)

        assert response.status_code == 200
        body = response.json()
        assert body["token_type"] == "bearer"
        assert body["user"] == {
            "id": user.id, "name": "Alice", "email": "alice@example.com", "role": "customer",
        }
        claims = jwt.decode(body["access_token"], TEST_JWT_SECRET, algorithms=["HS256"])
        assert claims["sub"] == str(user.id)
        assert claims["exp"] - claims["iat"] == 30 * 60

    def test_email_is_case_insensitive(self, client, make_user):
        make_user()

        assert login(client, email="ALICE@Example.com").status_code == 200

    def test_wrong_password_and_unknown_email_are_indistinguishable(self, client, make_user):
        make_user()

        wrong_password = login(client, password="wrong-pass")
        unknown_email = login(client, email="nobody@example.com")

        for response in (wrong_password, unknown_email):
            assert response.status_code == 401
            assert response.json()["code"] == "INVALID_CREDENTIALS"
        assert wrong_password.json() == unknown_email.json()

    def test_over_long_password_is_just_a_failed_login(self, client, make_user):
        make_user()

        assert login(client, password="x" * 100).status_code == 401

    @pytest.mark.parametrize("body", [{}, {"email": "alice@example.com"}, {"password": PASSWORD}])
    def test_missing_credentials_are_rejected(self, client, body):
        assert client.post(LOGIN, json=body).status_code == 422


class TestAuthentication:
    def test_token_from_login_grants_access(self, client, make_user):
        make_user()
        token = login(client).json()["access_token"]

        response = client.get(ME, headers=bearer(token))

        assert response.status_code == 200
        assert response.json()["email"] == "alice@example.com"

    def test_request_without_token_is_unauthorized(self, client):
        response = client.get(ME)

        assert response.status_code == 401
        assert response.json()["code"] == "NOT_AUTHENTICATED"
        assert response.headers["WWW-Authenticate"] == "Bearer"

    @pytest.mark.parametrize(
        "make_token",
        [
            lambda uid: "not-a-jwt",
            lambda uid: token_for(uid, secret="a-different-secret-of-sufficient-length!"),
            lambda uid: token_for(uid, expires_in=timedelta(seconds=-1)),
            lambda uid: token_for("abc"),
            lambda uid: token_for(uid + 999),
            lambda uid: jwt.encode({"sub": str(uid)}, TEST_JWT_SECRET, algorithm="HS256"),
            lambda uid: jwt.encode({"sub": str(uid), "exp": 9999999999}, None, algorithm="none"),
        ],
        ids=["garbage", "wrong-signature", "expired", "bad-subject", "unknown-user",
             "no-expiry", "alg-none"],
    )
    def test_invalid_tokens_are_rejected(self, client, make_user, make_token):
        user = make_user()

        response = client.get(ME, headers=bearer(make_token(user.id)))

        assert response.status_code == 401
        assert response.json()["code"] == "NOT_AUTHENTICATED"


class TestAdminGuard:
    @pytest.fixture(autouse=True)
    def admin_only_route(self, app):
        """A throwaway route so the guard is testable before admin endpoints exist."""
        from app.core.deps import require_admin

        @app.get("/test-only/admin", dependencies=[Depends(require_admin)])
        def admin_only():
            return {"ok": True}

    def test_admin_is_allowed(self, client, make_user):
        admin = make_user(role=UserRole.ADMIN)

        assert client.get("/test-only/admin", headers=bearer(token_for(admin.id))).status_code == 200

    def test_customer_is_forbidden(self, client, make_user):
        customer = make_user()

        response = client.get("/test-only/admin", headers=bearer(token_for(customer.id)))

        assert response.status_code == 403
        assert response.json()["code"] == "FORBIDDEN"

    def test_role_comes_from_the_database_not_the_token(self, client, make_user):
        customer = make_user()
        forged = token_for(customer.id, role="admin")

        assert client.get("/test-only/admin", headers=bearer(forged)).status_code == 403

    def test_anonymous_is_unauthorized(self, client):
        assert client.get("/test-only/admin").status_code == 401
