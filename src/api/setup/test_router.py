import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import status
from sqlalchemy import delete, select

from main import app
from setup.models.setting import Setting


class FakePipeline:
    def __init__(self, redis):
        self.redis = redis
        self.ops = []

    def delete(self, key):
        self.ops.append(("delete", key))

    def set(self, key, value, ex=None):
        self.ops.append(("set", key, value, ex))

    async def execute(self):
        for op in self.ops:
            if op[0] == "delete":
                self.redis.store.pop(op[1], None)
            elif op[0] == "set":
                _, key, value, ex = op
                self.redis.store[key] = value
                if ex is not None:
                    self.redis.ttl[key] = datetime.now(UTC) + timedelta(seconds=ex)


class FakeRedis:
    def __init__(self):
        self.store = {}
        self.ttl = {}

    async def get(self, key):
        return self.store.get(key)

    async def set(self, key, value, ex=None):
        self.store[key] = value
        if ex is not None:
            self.ttl[key] = datetime.now(UTC) + timedelta(seconds=ex)

    async def delete(self, key):
        self.store.pop(key, None)

    async def expire(self, key, seconds):
        self.ttl[key] = datetime.now(UTC) + timedelta(seconds=seconds)

    def pipeline(self):
        return FakePipeline(self)


@pytest.fixture(autouse=True)
def attach_fake_redis():
    app.state.redis = FakeRedis()
    yield
    app.state.redis = None


@pytest.mark.anyio
async def test_setup_get_not_configured_returns_false(async_session, async_client):
    await async_session.execute(delete(Setting))
    await async_session.commit()

    resp = await async_client.get("/setup")
    assert resp.status_code == status.HTTP_200_OK
    body = resp.json()
    assert isinstance(body.get("settings"), dict)


@pytest.mark.anyio
async def test_setup_get_configured_returns_true(async_session, async_client):
    await async_session.execute(delete(Setting))
    await async_session.commit()

    s1 = Setting(key="name", value="CTF Name")
    s2 = Setting(key="description", value="Some description")
    s3 = Setting(key="mode", value="user")
    s4 = Setting(key="slogan", value="An slogan")

    async_session.add_all([s1, s2, s3, s4])
    await async_session.commit()

    resp = await async_client.get("/setup")
    assert resp.status_code == status.HTTP_200_OK


@pytest.mark.anyio
async def test_setup_post_rejects_non_user_mode(async_session, async_client):
    await async_session.execute(delete(Setting))
    await async_session.commit()

    payload = {
        "name": "My CTF",
        "description": "Desc",
        "slogan": "An slogan",
        "username": f"admin_{uuid.uuid4().hex[:6]}",
        "password": "supersecret123",
        "mode": "team",
    }

    resp = await async_client.post("/setup", json=payload)
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    assert "Le mode peut juste être user" in resp.json().get("detail", "")

    result = await async_session.execute(select(Setting))
    assert result.scalars().all() == []
