import logging
import os

from fastapi import Depends, HTTPException, Request, status

from auth.acl import HTTP_ACTION_MAP

SUPER_ADMINS = os.getenv("SUPER_ADMINS", "").split(";")


async def web_session(request: Request) -> dict:
    return request.state.session


async def get_user_role(session: dict = Depends(web_session)):
    user = session.get("username")
    if user in SUPER_ADMINS:
        return 'sa'
    if user is not None:
        is_admin = session.get("administrator", False)
        return 'admin' if is_admin else 'user'
    return None


async def authorize(request: Request, role: str = Depends(get_user_role), session: dict = Depends(web_session)):
    """Checks whether the current user can perform the action on this route."""

    if role == 'sa':
        return True

    # Retrieve metadata set on the route
    route = request.scope.get("route")
    if not route:
        return True  # fallback: no route info

    acl = getattr(route.endpoint, "_acl", None)
    if not acl:
        return True  # No ACL on this endpoint

    # Determine action from HTTP method
    action = HTTP_ACTION_MAP[request.method]
    if not action:
        return True  # skip unrecognized verbs
    print(f"user_role is {role}")

    allowed_actions = acl.get(role, [])
    print(f"allowed_actions is {allowed_actions}")
    if action not in allowed_actions:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Access denied")

    return True
