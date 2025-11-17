import json
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from httpx import ASGITransport, AsyncClient

from auth.session import RedisSessionMiddleware, _session_key
from core.settings import settings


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
        self.expire_calls = []

    async def get(self, key):
        return self.store.get(key)

    async def set(self, key, value, ex=None):
        self.store[key] = value
        if ex is not None:
            self.ttl[key] = datetime.now(UTC) + timedelta(seconds=ex)

    async def delete(self, key):
        self.store.pop(key, None)

    async def expire(self, key, seconds):
        self.expire_calls.append((key, seconds))
        self.ttl[key] = datetime.now(UTC) + timedelta(seconds=seconds)

    def pipeline(self):
        return FakePipeline(self)


@pytest.mark.anyio
async def test_middleware_no_redis_is_noop():
    app = FastAPI()
    app.add_middleware(RedisSessionMiddleware)

    @app.get("/ping")
    async def ping(request: Request):
        has_session = hasattr(request.state, "session")
        return JSONResponse({"has_session": has_session})

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/ping")

    assert resp.status_code == 200
    assert resp.json() == {"has_session": False}


@pytest.mark.anyio
async def test_new_session_created_and_cookie_set():
    app = FastAPI()
    app.add_middleware(RedisSessionMiddleware)
    fake_redis = FakeRedis()
    app.state.redis = fake_redis

    @app.get("/set")
    async def set_session(request: Request):
        request.state.session["user_id"] = 123
        request.state.mark_session_dirty()
        return JSONResponse({"ok": True})

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/set")

    assert resp.status_code == 200
    cookie_name = settings.session_cookie_name
    assert cookie_name in resp.cookies
    sid = resp.cookies[cookie_name]
    key = _session_key(sid)
    assert key in fake_redis.store
    stored = json.loads(fake_redis.store[key])
    assert stored == {"user_id": 123}


@pytest.mark.anyio
async def test_existing_session_loaded_and_ttl_extended():
    app = FastAPI()
    app.add_middleware(RedisSessionMiddleware)
    fake_redis = FakeRedis()
    app.state.redis = fake_redis

    sid = "abc123"
    key = _session_key(sid)
    fake_redis.store[key] = json.dumps({"user_id": 99})

    @app.get("/get")
    async def get_session(request: Request):
        return JSONResponse({"session": request.state.session})

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get(
            "/get",
            cookies={settings.session_cookie_name: sid},
        )

    assert resp.status_code == 200
    assert resp.json() == {"session": {"user_id": 99}}
    assert fake_redis.expire_calls
    exp_key, exp_seconds = fake_redis.expire_calls[-1]
    assert exp_key == key
    assert exp_seconds == settings.session_ttl_seconds


@pytest.mark.anyio
async def test_rotate_sid_moves_session_and_sets_cookie():
    app = FastAPI()
    app.add_middleware(RedisSessionMiddleware)
    fake_redis = FakeRedis()
    app.state.redis = fake_redis

    old_sid = "oldsid"
    old_key = _session_key(old_sid)
    fake_redis.store[old_key] = json.dumps({"user_id": 1})

    @app.get("/rotate")
    async def rotate(request: Request):
        request.state.session["user_id"] = 1
        await request.state.rotate_sid()
        return JSONResponse({"ok": True})

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get(
            "/rotate",
            cookies={settings.session_cookie_name: old_sid},
        )

    assert resp.status_code == 200
    cookie_name = settings.session_cookie_name
    assert cookie_name in resp.cookies
    new_sid = resp.cookies[cookie_name]
    assert new_sid != old_sid
    new_key = _session_key(new_sid)
    assert old_key not in fake_redis.store
    assert new_key in fake_redis.store
    stored = json.loads(fake_redis.store[new_key])
    assert stored == {"user_id": 1}


@pytest.mark.anyio
async def test_clear_cookie_deletes_session_and_clears_cookie():
    app = FastAPI()
    app.add_middleware(RedisSessionMiddleware)
    fake_redis = FakeRedis()
    app.state.redis = fake_redis

    sid = "todelete"
    key = _session_key(sid)
    fake_redis.store[key] = json.dumps({"user_id": 5})

    @app.get("/logout")
    async def logout(request: Request):
        request.state._clear_cookie = True
        return JSONResponse({"ok": True})

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get(
            "/logout",
            cookies={settings.session_cookie_name: sid},
        )

    assert resp.status_code == 200
    assert key not in fake_redis.store
    set_cookie_header = resp.headers.get("set-cookie", "")
    assert settings.session_cookie_name in set_cookie_header
    assert "Max-Age=0" in set_cookie_header or "max-age=0" in set_cookie_header
