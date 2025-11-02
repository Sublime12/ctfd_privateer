from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

auth_router = APIRouter()


def require_user(request: Request):
    uid = request.state.session.get("uid")
    if not uid:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return uid


class LoginFormRequest(BaseModel):
    username: str
    password: str | None = None


@auth_router.post("/api/login")
async def login(request: Request, form: LoginFormRequest):
    if form.username != "admin" or form.password != "password":
        raise HTTPException(status_code=401, detail="Invalid authentication")
    request.state.session["uid"] = 1
    request.state.session["username"] = form.username
    request.state.mark_session_dirty()
    await request.state.rotate_sid()
    return {"ok": True}
