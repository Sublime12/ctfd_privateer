from types import SimpleNamespace

import pytest
from fastapi import HTTPException, Request
from starlette.datastructures import Headers

from setting.decorator import require_setting
from setting.dependencies import check_required_setting


class FakeRequest(Request):
    """A minimal Request object for dependency testing."""

    def __init__(self, endpoint):
        scope = {
            "type": "http",
            "method": "GET",
            "path": "/test",
            "headers": Headers({}).raw,
            "endpoint": endpoint,
            "state": {},
        }
        super().__init__(scope)
        self.scope["state"] = {}


class FakeSettingsService:
    def __init__(self, data):
        self.data = data

    async def get(self, key):
        return SimpleNamespace(value=self.data.get(key))


@pytest.mark.anyio
async def test_dependency_allows_without_decorator():
    async def endpoint():
        pass

    request = FakeRequest(endpoint)
    service = FakeSettingsService(data={})

    # Should not raise
    await check_required_setting(request, service)


@pytest.mark.anyio
async def test_dependency_allows_correct_setting():
    @require_setting("mode", "enabled")
    async def endpoint():
        pass

    request = FakeRequest(endpoint)
    service = FakeSettingsService(data={"mode": "enabled"})

    await check_required_setting(request, service)


@pytest.mark.anyio
async def test_dependency_rejects_wrong_value_with_default_error():
    @require_setting("mode", "enabled")
    async def endpoint():
        pass

    request = FakeRequest(endpoint)
    service = FakeSettingsService(data={"mode": "disabled"})

    with pytest.raises(HTTPException) as exc:
        await check_required_setting(request, service)

    assert exc.value.status_code == 403
    assert exc.value.detail == "Forbidden"


@pytest.mark.anyio
async def test_dependency_rejects_wrong_value_with_custom_error():
    @require_setting("mode", "enabled", "DO NOT PASS GO. DO NOT GET 200$")
    async def endpoint():
        pass

    request = FakeRequest(endpoint)
    service = FakeSettingsService(data={"mode": "disabled"})

    with pytest.raises(HTTPException) as exc:
        await check_required_setting(request, service)

    assert exc.value.status_code == 403
    assert exc.value.detail == "DO NOT PASS GO. DO NOT GET 200$"
