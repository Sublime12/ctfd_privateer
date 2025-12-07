import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException, status

from core.settings import settings
from main import app
from setting.router import ChangePasswordRequest
from setting.router import password as password_endpoint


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
async def test_profile_updates_affiliation_same_username(async_client):
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "testpassword123"

    reg = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert reg.status_code == status.HTTP_201_CREATED
    cookie_name = settings.session_cookie_name
    sid = reg.cookies[cookie_name]

    resp = await async_client.post(
        "/settings/profile",
        json={"username": username, "affiliation": "Team A"},
        cookies={cookie_name: sid},
    )
    assert resp.status_code == status.HTTP_204_NO_CONTENT

    me_resp = await async_client.get(
        "/auth/me",
        cookies={cookie_name: sid},
    )
    assert me_resp.status_code == status.HTTP_200_OK
    body = me_resp.json()
    assert body.get("username") == username
    assert body.get("affiliation") == "Team A"


@pytest.mark.anyio
async def test_profile_updates_username_and_affiliation(async_client):
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "testpassword123"

    reg = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert reg.status_code == status.HTTP_201_CREATED
    cookie_name = settings.session_cookie_name
    sid = reg.cookies[cookie_name]

    new_username = f"user_{uuid.uuid4().hex[:8]}"

    resp = await async_client.post(
        "/settings/profile",
        json={"username": new_username, "affiliation": "Team B"},
        cookies={cookie_name: sid},
    )
    assert resp.status_code == status.HTTP_204_NO_CONTENT

    me_resp = await async_client.get(
        "/auth/me",
        cookies={cookie_name: sid},
    )
    assert me_resp.status_code == status.HTTP_200_OK
    body = me_resp.json()
    assert body.get("username") == new_username
    assert body.get("affiliation") == "Team B"


@pytest.mark.anyio
async def test_profile_rejects_taken_username(async_client):
    username1 = f"user_{uuid.uuid4().hex[:8]}"
    username2 = f"user_{uuid.uuid4().hex[:8]}"
    password = "testpassword123"

    reg1 = await async_client.post(
        "/auth/register",
        json={"username": username1, "password": password},
    )
    assert reg1.status_code == status.HTTP_201_CREATED
    cookie_name = settings.session_cookie_name
    sid1 = reg1.cookies[cookie_name]

    reg2 = await async_client.post(
        "/auth/register",
        json={"username": username2, "password": password},
    )
    assert reg2.status_code == status.HTTP_201_CREATED

    resp = await async_client.post(
        "/settings/profile",
        json={"username": username2, "affiliation": "X"},
        cookies={cookie_name: sid1},
    )
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert resp.json().get("detail") == "The username is taken."


@pytest.mark.anyio
async def test_password_change_success(async_client):
    username = f"user_{uuid.uuid4().hex[:8]}"
    old_password = "oldpassword123"
    new_password = "newpassword456"

    reg = await async_client.post(
        "/auth/register",
        json={"username": username, "password": old_password},
    )
    assert reg.status_code == status.HTTP_201_CREATED
    cookie_name = settings.session_cookie_name
    sid = reg.cookies[cookie_name]

    resp = await async_client.post(
        "/settings/password",
        json={"current_password": old_password, "new_password": new_password},
        cookies={cookie_name: sid},
    )
    assert resp.status_code == status.HTTP_204_NO_CONTENT

    bad_login = await async_client.post(
        "/auth/login",
        json={"username": username, "password": old_password},
    )
    assert bad_login.status_code == status.HTTP_401_UNAUTHORIZED

    good_login = await async_client.post(
        "/auth/login",
        json={"username": username, "password": new_password},
    )
    assert good_login.status_code == status.HTTP_200_OK


@pytest.mark.anyio
async def test_password_wrong_current_returns_400(async_client):
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "correctpassword123"

    reg = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert reg.status_code == status.HTTP_201_CREATED
    cookie_name = settings.session_cookie_name
    sid = reg.cookies[cookie_name]

    resp = await async_client.post(
        "/settings/password",
        json={"current_password": "wrongpassword", "new_password": "newpass1234"},
        cookies={cookie_name: sid},
    )
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    assert resp.json().get("detail") == "Current password is incorrect."


@pytest.mark.anyio
async def test_password_same_as_current_returns_400(async_client):
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "samepassword123"

    reg = await async_client.post(
        "/auth/register",
        json={"username": username, "password": password},
    )
    assert reg.status_code == status.HTTP_201_CREATED
    cookie_name = settings.session_cookie_name
    sid = reg.cookies[cookie_name]

    resp = await async_client.post(
        "/settings/password",
        json={"current_password": password, "new_password": password},
        cookies={cookie_name: sid},
    )
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    assert resp.json().get("detail") == "New password must be different from the current password."


@pytest.mark.anyio
async def test_password_user_missing_raises_401(monkeypatch):
    class DummyDb:
        async def get(self, model, pk):
            return None

        async def commit(self):
            pass

    class DummyState:
        def __init__(self):
            self.session = {}

        async def rotate_sid(self):
            self.session["rotated"] = True

    class DummyRequest:
        def __init__(self):
            self.state = DummyState()

    db = DummyDb()
    req = DummyRequest()
    data = ChangePasswordRequest(current_password="x", new_password="newpassword123")

    with pytest.raises(HTTPException) as exc:
        await password_endpoint(req, data, db, uid=123)

    assert exc.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert exc.value.detail == "Not authenticated"
