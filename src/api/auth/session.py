import json
import secrets
from typing import Any

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from core.settings import settings


def _session_key(sid: str) -> str:
    return f"sess:{sid}"


# good entropy as per owasp
async def _new_sid() -> str:
    return secrets.token_urlsafe(32)


class RedisSessionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        redis = getattr(request.app.state, "redis", None)

        if redis is None:
            response = await call_next(request)
            return response

        sid = request.cookies.get(settings.session_cookie_name)
        session: dict[str, Any] = {}

        if sid:
            raw = await redis.get(_session_key(sid))
            if raw is not None:
                session = json.loads(raw)
                await redis.expire(_session_key(sid), settings.session_ttl_seconds)

        request.state.sid = sid
        request.state.session = session
        request.state._session_dirty = False
        request.state._set_cookie_sid = None
        request.state._clear_cookie = False
        request.state.redis = redis

        def mark_dirty():
            request.state._session_dirty = True

        request.state.mark_session_dirty = mark_dirty

        async def rotate_sid():
            new_sid = await _new_sid()
            pipe = redis.pipeline()
            if request.state.sid:
                pipe.delete(_session_key(request.state.sid))
            pipe.set(
                _session_key(new_sid),
                json.dumps(request.state.session),
                ex=settings.session_ttl_seconds,
            )
            await pipe.execute()
            request.state.sid = new_sid
            request.state._set_cookie_sid = new_sid

        request.state.rotate_sid = rotate_sid

        response: Response = await call_next(request)

        if request.state._clear_cookie:
            if request.state.sid:
                await redis.delete(_session_key(request.state.sid))
            response.delete_cookie(
                settings.session_cookie_name, domain=settings.cookie_domain, path="/"
            )
            return response

        if request.state._session_dirty:
            if not request.state.sid:
                request.state.sid = await _new_sid()
                request.state._set_cookie_sid = request.state.sid
            await redis.set(
                _session_key(request.state.sid),
                json.dumps(request.state.session),
                ex=settings.session_ttl_seconds,
            )

        if request.state._set_cookie_sid:
            secure_flag = settings.secure_cookies or (settings.cookie_samesite.lower() == "none")
            response.set_cookie(
                key=settings.session_cookie_name,
                value=request.state._set_cookie_sid,
                httponly=True,
                secure=secure_flag,
                samesite=settings.cookie_samesite,
                domain=settings.cookie_domain,
                path="/",
                max_age=settings.session_ttl_seconds,
            )

        return response
