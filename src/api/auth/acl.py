from enum import Enum


class Action(str, Enum):
    READ = "READ"
    WRITE = "WRITE"
    DELETE = "DELETE"


HTTP_ACTION_MAP = {
    "GET": Action.READ,
    "POST": Action.WRITE,
    "PUT": Action.WRITE,
    "PATCH": Action.WRITE,
    "DELETE": Action.DELETE,
}


class CoarseRole(str, Enum):
    """
    Rough representation of a user's role when specifics are not needed
    """

    ADMIN = "admin"
    USER = "user"


class Role(str, Enum):
    """
    Detailed representation of a user's role for specific permissions
    """

    SUPER_ADMIN = "sa"
    ADMIN = "admin"
    TEAM_CAPTAIN = "team_captain"
    USER = "user"


COARSE_ROLE_MAP = {
    Role.SUPER_ADMIN: CoarseRole.ADMIN,
    Role.ADMIN: CoarseRole.ADMIN,
    Role.TEAM_CAPTAIN: CoarseRole.USER,
    Role.USER: CoarseRole.USER,
}
