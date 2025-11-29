from functools import wraps


def with_acl(acl):
    """Attach ACL metadata to a route endpoint."""

    def decorator(func):
        func._acl = acl

        @wraps(func)
        async def wrapper(*args, **kwargs):
            return await func(*args, **kwargs)

        return wrapper

    return decorator
