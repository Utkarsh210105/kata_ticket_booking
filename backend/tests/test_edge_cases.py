"""Phase 7: hostile or out-of-range input must get a clear 4xx, never a 500."""
import pytest
from sqlalchemy import func, select

from app.models import Event, User

HUGE = 99999999999999999999
NUL = "a\u0000b"


def event_body(**overrides):
    body = {
        "event_code": "EDGE-1", "name": "Edge", "venue": "Hall", "category": "other",
        "starts_at": "2031-01-01T10:00:00Z", "ticket_price": "1", "seats_available": 1,
    }
    body.update(overrides)
    return body


@pytest.mark.parametrize("event_id", [0, -1, 3_000_000_000, HUGE])
@pytest.mark.parametrize(
    "method,path,body",
    [
        ("get", "/api/events/{id}", None),
        ("put", "/api/events/{id}", event_body()),
        ("delete", "/api/events/{id}", None),
        ("post", "/api/events/{id}/add-seats", {"seats": 1}),
        ("post", "/api/events/{id}/book", {"tickets": 1}),
        ("post", "/api/bookings/{id}/cancel", None),
    ],
)
def test_out_of_range_ids_are_rejected(client, admin_headers, method, path, body, event_id):
    response = client.request(method, path.format(id=event_id), json=body, headers=admin_headers)

    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"


@pytest.mark.parametrize(
    "url",
    [f"/api/events?offset={HUGE}", f"/api/events/search?offset={HUGE}"],
)
def test_huge_offset_is_rejected(client, customer_headers, url):
    assert client.get(url, headers=customer_headers).status_code == 422


@pytest.mark.parametrize("query", ["q=%00", "venue=a%00"])
def test_nul_character_in_search_is_rejected(client, customer_headers, query):
    response = client.get(f"/api/events/search?{query}", headers=customer_headers)

    assert response.status_code == 422
    assert response.json()["code"] == "INVALID_VALUE"


@pytest.mark.parametrize("field", ["event_code", "name", "venue"])
def test_nul_character_in_an_event_is_rejected(client, admin_headers, db_session, field):
    response = client.post("/api/events", json=event_body(**{field: NUL}), headers=admin_headers)

    assert response.status_code == 422
    assert db_session.scalar(select(func.count(Event.id))) == 0


@pytest.mark.parametrize(
    "path,body",
    [
        ("/api/auth/register", {"name": NUL, "email": "a@example.com", "password": "password-1"}),
        ("/api/auth/login", {"email": "a\u0000@example.com", "password": "password-1"}),
    ],
)
def test_nul_character_in_auth_is_rejected(client, db_session, path, body):
    response = client.post(path, json=body)

    assert response.status_code == 422
    assert "password-1" not in response.text
    assert db_session.scalar(select(func.count(User.id))) == 0


@pytest.mark.parametrize(
    "starts_at",
    ["0001-01-01T00:00:00+14:00", "1969-12-31T23:59:59Z", "9999-12-31T23:59:59-12:00"],
)
def test_absurd_event_dates_are_rejected(client, admin_headers, db_session, starts_at):
    response = client.post(
        "/api/events", json=event_body(starts_at=starts_at), headers=admin_headers
    )

    assert response.status_code == 422
    assert db_session.scalar(select(func.count(Event.id))) == 0
