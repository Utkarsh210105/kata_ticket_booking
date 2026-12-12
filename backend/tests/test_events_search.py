"""Phase 4: GET /api/events/search."""
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from app.models import EventCategory

URL = "/api/events/search"


def at(year: int, month: int, day: int, hour: int = 18) -> datetime:
    return datetime(year, month, day, hour, tzinfo=timezone.utc)


@pytest.fixture()
def catalogue(make_event):
    make_event(
        name="Rock Night", venue="City Arena", category=EventCategory.CONCERT,
        starts_at=at(2031, 3, 10), ticket_price=Decimal("40.00"),
    )
    make_event(
        name="Python Summit", venue="Tech Park Hall", category=EventCategory.CONFERENCE,
        starts_at=at(2031, 4, 5, 0), ticket_price=Decimal("120.00"),
    )
    make_event(
        name="Cup Final", venue="National Stadium", category=EventCategory.SPORTS,
        starts_at=at(2031, 5, 20, 23), ticket_price=Decimal("75.00"),
    )
    make_event(
        name="100% Jazz", venue="Blue Room", category=EventCategory.CONCERT,
        starts_at=at(2031, 6, 1), ticket_price=Decimal("0.00"),
    )
    make_event(name="Old Rock Show", starts_at=at(2020, 1, 1))


@pytest.fixture()
def search(client, customer_headers, catalogue):
    def run(**params) -> list[str]:
        response = client.get(URL, params=params, headers=customer_headers)
        assert response.status_code == 200, response.text
        return [e["name"] for e in response.json()["items"]]

    return run


ALL_UPCOMING = ["Rock Night", "Python Summit", "Cup Final", "100% Jazz"]


def test_without_filters_returns_all_upcoming_events(search):
    assert search() == ALL_UPCOMING


def test_blank_filters_are_ignored(search):
    assert search(q="", venue="  ", category="", date_from="", min_price="") == ALL_UPCOMING


@pytest.mark.parametrize(
    "params,expected",
    [
        ({"q": "rock"}, ["Rock Night"]),  # case-insensitive; past events never match
        ({"q": "SUMMIT"}, ["Python Summit"]),
        ({"q": "%"}, ["100% Jazz"]),  # wildcard characters are literal
        ({"q": "_"}, []),
        ({"venue": "arena"}, ["Rock Night"]),
        ({"category": "concert"}, ["Rock Night", "100% Jazz"]),
        ({"date_from": "2031-04-05"}, ["Python Summit", "Cup Final", "100% Jazz"]),
        ({"date_to": "2031-05-20"}, ["Rock Night", "Python Summit", "Cup Final"]),
        ({"date_from": "2031-04-05", "date_to": "2031-04-05"}, ["Python Summit"]),
        ({"date_from": "2031-05-21T00:00:00+05:30"}, ["Cup Final", "100% Jazz"]),
        ({"min_price": "75"}, ["Python Summit", "Cup Final"]),
        ({"max_price": "40"}, ["Rock Night", "100% Jazz"]),
        ({"min_price": "0", "max_price": "0"}, ["100% Jazz"]),
        ({"category": "concert", "max_price": "10"}, ["100% Jazz"]),
        ({"q": "rock", "category": "sports"}, []),
    ],
)
def test_filters(search, params, expected):
    assert search(**params) == expected


def test_results_are_paginated_with_a_total(client, customer_headers, catalogue):
    body = client.get(f"{URL}?category=concert&limit=1", headers=customer_headers).json()

    assert body["total"] == 2
    assert [e["name"] for e in body["items"]] == ["Rock Night"]


@pytest.mark.parametrize(
    "query",
    [
        "category=opera",
        "min_price=-1",
        "max_price=abc",
        "min_price=50&max_price=10",
        "date_from=31-12-2031",
        "date_from=2031-01-01T10:00:00",  # time without a timezone
        "date_from=2031-05-01&date_to=2031-04-01",
    ],
)
def test_invalid_filters_are_rejected(client, customer_headers, query):
    response = client.get(f"{URL}?{query}", headers=customer_headers)

    assert response.status_code == 422
    assert response.json()["code"] == "VALIDATION_ERROR"
    # The complaint must be about the filter, not "search" being read as an event id.
    assert "event_id" not in response.json()["detail"]


def test_search_requires_login(client):
    assert client.get(URL).status_code == 401
