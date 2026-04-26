import bcrypt
import pytest

from app.config import settings


def _make_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


@pytest.fixture(autouse=True)
def patch_admin_credentials(monkeypatch):
    monkeypatch.setattr(settings, "admin_username", "testadmin")
    monkeypatch.setattr(settings, "admin_password_hash", _make_hash("testpass"))


@pytest.mark.asyncio
async def test_login_success(client):
    res = await client.post("/admin/token", json={"username": "testadmin", "password": "testpass"})
    assert res.status_code == 200
    assert "access_token" in res.json()


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    res = await client.post("/admin/token", json={"username": "testadmin", "password": "wrong"})
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_admin_summary_unauthorized(client):
    res = await client.get("/admin/summary")
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_admin_summary_authorized(client):
    login = await client.post("/admin/token", json={"username": "testadmin", "password": "testpass"})
    token = login.json()["access_token"]
    res = await client.get("/admin/summary", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert "total_7d" in res.json()


@pytest.mark.asyncio
async def test_admin_events_authorized(client):
    login = await client.post("/admin/token", json={"username": "testadmin", "password": "testpass"})
    token = login.json()["access_token"]
    res = await client.get("/admin/events", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 0
    assert data["items"] == []
