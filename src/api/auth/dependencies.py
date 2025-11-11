import os

from fastapi import Depends, HTTPException, Request, status

from auth.acl import HTTP_ACTION_MAP

SUPER_ADMINS = os.getenv("SUPER_ADMINS", "").split(";")


async def get_session(request: Request) -> dict:
    return request.state.session


async def authorize(request: Request, session: dict = Depends(get_session)):
    """Checks whether the current user can perform the action on this route."""

    user = session["username"]
    # Super admin override
    if user in SUPER_ADMINS:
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
    user_role = "user"

    allowed_actions = acl.get(user_role, [])
    if action not in allowed_actions:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Access denied")

    return True
