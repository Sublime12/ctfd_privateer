import pytest
from fastapi import HTTPException, Request
from starlette.requests import Request

from auth.acl import Role, CoarseRole, Action
from auth.decorators import with_acl
from auth.dependencies import authorize


class DummyEndpoint:
    def __init__(self, acl=None):
        self._acl = acl

class DummyRoute:
    def __init__(self, acl=None):
        self.endpoint = DummyEndpoint(acl)

def make_request(method="GET", acl=None):
    request = Request({
        "type": "http",
        "method": method,
        "path": "/test",
        "headers": [],
        "query_string": b"",
    })

    # Inject a fake route
    request.scope["route"] = DummyRoute(acl)
    return request


@pytest.mark.anyio
async def test_authorize_without_decorator_is_true():
    request = make_request()
    result = await authorize(request, role=Role.SUPER_ADMIN, session={})
    assert result is True

@pytest.mark.anyio
async def test_no_route_returns_true():
    request = make_request()
    request.scope.pop("route")
    result = await authorize(request, role=Role.USER, session={})
    assert result is True

@pytest.mark.anyio
async def test_no_acl_returns_true():
    request = make_request(acl=None)
    result = await authorize(request, role=Role.USER, session={})
    assert result is True

@pytest.mark.anyio
async def test_unknown_method_returns_true():
    request = make_request(method="BREW", acl={"coarse": False})
    result = await authorize(request, role=Role.USER, session={})
    assert result is True

sample_acl = {
    "coarse": False,
    Role.USER: [Action.READ],
    Role.ADMIN: [Action.READ, Action.WRITE],
}
@pytest.mark.anyio
async def test_user_allowed_action():
    request = make_request(method="GET", acl=sample_acl)
    result = await authorize(request, role=Role.USER, session={})
    assert result is True

from fastapi import HTTPException

@pytest.mark.anyio
async def test_user_forbidden_action():
    request = make_request(method="POST", acl=sample_acl)

    with pytest.raises(HTTPException) as exc:
        await authorize(request, role=Role.USER, session={})

    assert exc.value.status_code == 403


sample_acl_coarse = {
    "coarse": True,
    CoarseRole.USER: [Action.READ]
}

@pytest.mark.anyio
async def test_coarse_role_mapping():
    request = make_request(method="GET", acl=sample_acl_coarse)
    result = await authorize(request, role=CoarseRole.USER, session={})
    assert result is True
