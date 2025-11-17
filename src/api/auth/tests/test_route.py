import types
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException, status
from httpx import ASGITransport, AsyncClient
from sqlalchemy.exc import IntegrityError

from auth.models.user import User
from auth.router import (
    register_user_and_login,
    require_user,
)
from main import app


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


def make_fake_request_with_session(session_dict):
    state = types.SimpleNamespace()
    state.session = session_dict
    req = types.SimpleNamespace()
    req.state = state
    return req


def test_require_user_ok_and_unauthenticated():
    req_ok = make_fake_request_with_session({"uid": 123})
    assert require_user(req_ok) == 123

    req_bad = make_fake_request_with_session({})
    with pytest.raises(HTTPException) as exc:
        require_user(req_bad)
    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc.value.detail == "Not authenticated"


@pytest.mark.anyio
async def test_register_username_taken_returns_409(async_client):
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "securepass123"

    first = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert first.status_code == status.HTTP_201_CREATED

    second = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert second.status_code == status.HTTP_409_CONFLICT
    assert second.json()["detail"] == "Username taken"


@pytest.mark.anyio
async def test_me_unauthenticated_returns_401():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/auth/me")
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED
    assert resp.json()["detail"] == "Not authenticated"


@pytest.mark.anyio
async def test_login_invalid_username_and_password(async_client):
    bad_user_resp = await async_client.post(
        "/auth/login",
        json={"username": "nonexistent", "password": "whateverpass"},
    )
    assert bad_user_resp.status_code == status.HTTP_401_UNAUTHORIZED
    assert bad_user_resp.json()["detail"] == "Invalid authentication"

    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "correctpass123"
    ok = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert ok.status_code == status.HTTP_201_CREATED

    bad_pw_resp = await async_client.post(
        "/auth/login",
        json={"username": username, "password": "wrongpass"},
    )
    assert bad_pw_resp.status_code == status.HTTP_401_UNAUTHORIZED
    assert bad_pw_resp.json()["detail"] == "Invalid authentication"


@pytest.mark.anyio
async def test_logout_clears_session(async_client):
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "logoutpass123"

    reg = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert reg.status_code == status.HTTP_201_CREATED

    await async_client.get("/auth/me")

    logout_resp = await async_client.post("/auth/logout")
    assert logout_resp.status_code == status.HTTP_204_NO_CONTENT

    me_after = await async_client.get("/auth/me")
    assert me_after.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.anyio
async def test_register_user_and_login_integrity_error(monkeypatch):
    calls = {}

    async def fake_get_user_by_username(db, username):
        calls["checked_username"] = username

    class DummyDb:
        def __init__(self):
            self.added = []
            self.rolled_back = False

        def add(self, obj):
            self.added.append(obj)

        async def commit(self):
            raise IntegrityError("stmt", "params", "orig")

        async def rollback(self):
            self.rolled_back = True

        async def refresh(self, obj):
            pass

    class DummyState:
        def __init__(self):
            self.session = {}

        def mark_session_dirty(self):
            self.session["dirty"] = True

        async def rotate_sid(self):
            self.session["rotated"] = True

    class DummyRequest:
        def __init__(self):
            self.state = DummyState()

    monkeypatch.setattr(User, "get_user_by_username", fake_get_user_by_username, raising=False)

    db = DummyDb()
    req = DummyRequest()

    with pytest.raises(HTTPException) as exc:
        await register_user_and_login(req, db, "dupuser", "secret", admin=False)

    assert exc.value.status_code == status.HTTP_409_CONFLICT
    assert exc.value.detail == "Username taken"
    assert db.rolled_back is True


@pytest.mark.anyio
async def test_register_creates_user_and_sets_session(async_client):
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "verysecurepass"

    resp = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert resp.status_code == status.HTTP_201_CREATED
    body = resp.json()
    assert body.get("username") == username
    assert "id" in body

    cookie_name = "sid"
    sid = resp.cookies[cookie_name]

    me_resp = await async_client.get(
        "/auth/me",
        cookies={cookie_name: sid},
    )
    assert me_resp.status_code == status.HTTP_200_OK
    me_body = me_resp.json()
    assert me_body.get("username") == username
    assert me_body.get("administrator") is False


@pytest.mark.anyio
async def test_login_success_and_me(async_client):
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "mypassword123"

    reg = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert reg.status_code == status.HTTP_201_CREATED

    cookie_name = "sid"
    reg_sid = reg.cookies[cookie_name]

    logout_resp = await async_client.post(
        "/auth/logout",
        cookies={cookie_name: reg_sid},
    )
    assert logout_resp.status_code == status.HTTP_204_NO_CONTENT

    login_resp = await async_client.post(
        "/auth/login",
        json={"username": username, "password": password},
    )
    assert login_resp.status_code == status.HTTP_200_OK
    login_body = login_resp.json()
    assert login_body.get("username") == username

    login_sid = login_resp.cookies[cookie_name]

    me_resp = await async_client.get(
        "/auth/me",
        cookies={cookie_name: login_sid},
    )
    assert me_resp.status_code == status.HTTP_200_OK
    me_body = me_resp.json()
    assert me_body.get("username") == username
