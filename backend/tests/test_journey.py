"""Regression: one customer's whole journey, through the public API only."""


def test_register_search_book_and_cancel(client, admin_headers):
    event = client.post(
        "/api/events",
        headers=admin_headers,
        json={
            "event_code": "trip-1", "name": "Journey Jam", "venue": "Harbour Hall",
            "category": "concert", "starts_at": "2031-06-01T19:00:00+05:30",
            "ticket_price": "450.50", "seats_available": 2,
        },
    ).json()

    account = {"name": "Jo", "email": "jo@example.com", "password": "journey-pass-1"}
    assert client.post("/api/auth/register", json=account).status_code == 201
    login = client.post("/api/auth/login", json=account).json()
    jo = {"Authorization": f"Bearer {login['access_token']}"}

    found = client.get("/api/events/search?q=journey&category=concert", headers=jo).json()
    assert [e["id"] for e in found["items"]] == [event["id"]]

    booking = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=jo).json()
    assert booking["total_price"] == "901.00"
    sold_out = client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}, headers=jo)
    assert sold_out.json()["code"] == "SEATS_UNAVAILABLE"
    blocked = client.delete(f"/api/events/{event['id']}", headers=admin_headers)
    assert blocked.json()["code"] == "EVENT_HAS_BOOKINGS"

    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=jo).status_code == 200
    assert client.get(f"/api/events/{event['id']}", headers=jo).json()["seats_available"] == 2
    history = client.get("/api/bookings/me", headers=jo).json()
    assert [(b["status"], b["can_cancel"]) for b in history] == [("cancelled", False)]
