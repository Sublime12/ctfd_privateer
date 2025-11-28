import os

from fastapi import Depends, HTTPException, Request, status
from starlette.middleware.base import BaseHTTPMiddleware

from auth.acl import HTTP_ACTION_MAP

SUPER_ADMINS = os.getenv("SUPER_ADMINS", "").split(";")


class TestSessionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        if not hasattr(request.state, "session"):
            request.state.session = {"uid": 1}
        return await call_next(request)


async def web_session(request: Request) -> dict:
    return request.state.session


async def get_user_role(session: dict = Depends(web_session)):
    user = session.get("username")
    if user in SUPER_ADMINS:
        return "sa"
    if user is not None:
        is_admin = session.get("administrator", False)
        return "admin" if is_admin else "user"
    return None


async def get_user_username(session: dict = Depends(web_session)):
    return session.get("username")


async def get_user_team(session: dict = Depends(web_session)):
    return session.get("team")


async def authorize(
    request: Request, role: str = Depends(get_user_role), session: dict = Depends(web_session)
):
    """
    Checks whether the current user can perform the action on this route.

    Authorization is granted for everything if you are a super admin (as defined in .env)

    If no route is recognized, or no ACL defined for the route there is no auth check either.

    If its a custom action not mapped from an HTTP verb as defined in auth.acl HTTP_ACTION_MAP
    it is also authorized.
    """

    if role == "sa":
        return True

    route = request.scope.get("route")
    if not route:
        return True

    acl = getattr(route.endpoint, "_acl", None)
    if not acl:
        return True

    action = HTTP_ACTION_MAP[request.method]
    if not action:
        return True

    allowed_actions = acl.get(role, [])
    if action not in allowed_actions:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Access denied")

    return True
