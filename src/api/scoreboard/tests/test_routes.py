import pytest
from fastapi import status
from fastapi.testclient import TestClient
from httpx import AsyncClient

from main import app

client = TestClient(app)


@pytest.mark.anyio
async def test_create_and_list_entries(async_client: AsyncClient):
    r = await async_client.get("/api/scoreboards/")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert len(listed) != 0
