def with_acl(acl):
    """Attach ACL metadata to a route endpoint."""

    def decorator(func):
        func._acl = acl
        return func

    return decorator
