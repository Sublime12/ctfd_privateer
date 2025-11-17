import os
from datetime import UTC, datetime

from passlib.context import CryptContext
from sqlalchemy import delete, insert

from auth.models import User
from challenge.models import Challenge
from core.db import get_session
from setup.models.setting import Setting

cur_date_timestamp = datetime.now(UTC)
# basic challenge for tests and seed
chal_simple = {
    "name": "Simple challenge",
    "description": "Can you guess my name. Im a Leet Haxxor.",
    "visible": True,
    "tags": ["Simple", "Trivia", "ORLY?"],
    "flag": "FLAG-....-1337",
    "points": 65,
    "max_submissions": 3,
}


# not visible by default
chal_hidden = {
    "name": "Ninja challenge",
    "description": "youll never find me",
    "visible": False,
    "tags": ["Simple", "Trivia"],
    "flag": "FLAG-SHORYUKEN",
    "points": 70,
    "max_submissions": 4,
}


# just some more data
chal_complex = {
    "name": "WEB IS REALLY FUN",
    "description": "The web is an insecure platform by design and by operation",
    "visible": True,
    "tags": ["Advanced", "Web"],
    "flag": "FLAG-FOO-BAR",
    "points": 90,
    "max_submissions": 5,
}


# points is 3 digits, for now sole representant of PWN
chal_complex_2 = {
    "name": "PWN 2 WIN",
    "description": "This challenge does not require payment for victory. Or does it?",
    "visible": True,
    "tags": ["Advanced", "PWN"],
    "flag": "FLAG-FOO-BAZ-BAT",
    "points": 100,
    "max_submissions": 0,
}

all_challenges = [chal_simple, chal_hidden, chal_complex, chal_complex_2]

simple_admin = {"username": "simple.admin@privateer.localhost", "administrator": True}
user_joe_io = {"username": "joe@team_a.io", "administrator": False}
user_jill_io = {"username": "jill@team_a.io", "administrator": False}
super_admins = os.getenv("SUPER_ADMINS", "").split(";")
all_users = [simple_admin, user_joe_io, user_jill_io]

for sa in super_admins:
    all_users.append({"username": sa, "administrator": True})


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
for user in all_users:
    user["password_hash"] = pwd_context.hash("privateer")


async def truncate():
    """
    will truncate all of the tables in the database. Takes care
    of dependencies.
    """
    print("Truncating all tables")
    print("Truncating challenges")
    async for session in get_session():
        await session.execute(delete(Challenge))
        await session.commit()
    print("Truncating setting")
    async for session in get_session():
        await session.execute(delete(Setting))
        await session.commit()
    print("Truncating users")
    async for session in get_session():
        await session.execute(delete(User))
        await session.commit()


# Keep in mind dependency order with foreign keys should be opposite of
# insert order when deleting everything
async def seed():
    """
    Seeds a minimal set of data for demo or dev purposes.
    Be wary of data here, it has to be production worthy.
    """
    print("Seeding database")
    print("Seeding users")
    async for session in get_session():
        result = await session.scalars(insert(User).returning(User), all_users)
        users = result.all()
        await session.commit()
        for u in users:
            next(user for user in all_users if user["username"] == u.username)["id"] = u.id

    print("Seeding challenges")
    async for session in get_session():
        result = await session.scalars(insert(Challenge).returning(Challenge), all_challenges)
        chals = result.all()
        await session.commit()
        for c in chals:
            next(chal for chal in all_challenges if chal["name"] == c.name)["id"] = c.id


async def truncate_and_seed():
    """
    Performs both truncation and seeding at once
    """
    await truncate()
    await seed()
