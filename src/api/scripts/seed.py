from datetime import UTC, datetime

from sqlalchemy import delete, insert

from challenge.models import Challenge
from core.db import get_session

# TODO => small seed for now so its all fine in a single file
cur_date_timestamp = datetime.now(UTC)
chal_simple = {
    'name': "Simple challenge",
    'description': "Can you guess my name. Im a Leet Haxxor.",
    'visible': True,
    'tags': ["Simple", "Trivia", "ORLY?"],
    'flag': "FLAG-....-1337",
    'points': 65,
}


chal_hidden = {
    'name': "Ninja challenge",
    'description': "youll never find me",
    'visible': False,
    'tags': ["Simple", "Trivia"],
    'flag': "FLAG-SHORYUKEN",
    'points': 70,
}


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


# Keep in mind dependency order with foreign keys should be opposite of
# insert order when deleting everything
async def seed():
    """
    Seeds a minimal set of data for demo or dev purposes.
    Be wary of data here, it has to be production worthy.
    """
    print("Seeding database")
    print("Seeding challenges")
    async for session in get_session():
        result = await session.scalars(
            insert(Challenge).returning(Challenge),
            [
                chal_simple,
                chal_hidden
            ]
        )
        chals = result.all()
        await session.commit()
        chal_simple['id'] = next(c for c in chals if c.name == chal_simple['name']).id
        chal_hidden['id'] = next(c for c in chals if c.name == chal_hidden['name']).id


async def truncate_and_seed():
    """
    Performs both truncation and seeding at once
    """
    await truncate()
    await seed()
