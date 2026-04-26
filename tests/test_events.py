import pytest


@pytest.mark.asyncio
async def test_post_event_returns_201(client):
    res = await client.post(
        "/access-events",
        json={"page": "/", "device": "desktop", "lang": "es", "referrer": None, "tz": "Europe/Madrid"},
    )
    assert res.status_code == 201
    assert res.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_post_event_invalid_device(client):
    res = await client.post("/access-events", json={"page": "/", "device": "tablet"})
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_public_summary_empty(client):
    res = await client.get("/public/summary")
    assert res.status_code == 200
    data = res.json()
    assert data["total_7d"] == 0
    assert data["daily_visits"] == []
    assert data["top_pages"] == []
