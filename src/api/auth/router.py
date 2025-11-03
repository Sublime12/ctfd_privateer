from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel

router = APIRouter(prefix="/api")


def require_user(request: Request):
    uid = request.state.session.get("uid")
    if not uid:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return uid


class LoginFormRequest(BaseModel):
    username: str
    password: str | None = None


@router.post("/login")
async def login(request: Request, form: LoginFormRequest):
    if form.username != "admin" or form.password != "password":
        raise HTTPException(status_code=401, detail="Invalid authentication")
    request.state.session["uid"] = 1
    request.state.session["username"] = form.username
    request.state.mark_session_dirty()
    await request.state.rotate_sid()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
