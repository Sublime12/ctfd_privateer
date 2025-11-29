from functools import wraps


def require_setting(key: str, value: str, error_message: str | None = None):
    def decorator(func):
        func._required_setting = key, value
        func._required_setting_error_message = error_message

        @wraps(func)
        async def wrapper(*args, **kwargs):
            return await func(*args, **kwargs)

        return wrapper

    return decorator
