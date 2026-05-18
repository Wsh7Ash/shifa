from httpx import AsyncClient
from beacon-api.main import app

async def test_beacon():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.get("/api/beacon")
    assert resp.status_code == 200
    data = resp.json()
    assert "exists" in data

async def test_query():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.post("/api/query", json={
            "referenceName": "17", "start": 7570000, "end": 7590000,
            "datasetIds": ["gcc-1000"]
        })
    assert resp.status_code == 200
