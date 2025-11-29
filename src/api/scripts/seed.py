import os
from datetime import UTC, datetime

from passlib.context import CryptContext
from sqlalchemy import delete, insert

from auth.models import User
from challenge.models import Challenge
from core.db import get_session
from orchestration.models import Orchestration
from setup.models.setting import Setting

cur_date_timestamp = datetime.now(UTC)

chal_cookie_admin = {
    "name": "Cookie Wizard",
    "description": (
        "Deviens admin en manipulant les cookies.\n\n " + "http://chal-admin.ctfarena.net/admin"
    ),
    "visible": True,
    "tags": ["Web", "Auth Bypass", "Easy"],
    "flag": "FLAG-cookie-magic-1337",
    "points": 50,
    "max_submissions": 0,
}

chal_overflow = {
    "name": "Stack Smash Lite",
    "description": (
        "Envoie un input très long pour déclencher un comportement inattendu."
        "\n\nnc overflow.ctf-challs.net 4040"
    ),
    "visible": True,
    "tags": ["Pwn", "Overflow", "Easy"],
    "flag": "FLAG-smash-stack-beginner",
    "points": 75,
    "max_submissions": 5,
}

chal_base64 = {
    "name": "Base64ception",
    "description": (
        "On dirait que ce message a été encodé... plusieurs fois. Décoderas-tu "
        "jusqu'au bout?\n\nhttp://decode-me.ctflab.dev/msg"
    ),
    "visible": True,
    "tags": ["Crypto", "Encoding", "Easy"],
    "flag": "FLAG-many-layers-of-encoding",
    "points": 60,
    "max_submissions": 0,
}

chal_sql = {
    "name": "Blind Librarian",
    "description": (
        "Le moteur de recherche semble renvoyer des résultats étranges... "
        "une injection SQL aveugle peut-être?\n\n"
        "http://library-blind.ctfworld.app/search"
    ),
    "visible": True,
    "tags": ["Web", "SQLi"],
    "flag": "FLAG-blind-sql-l33t",
    "points": 200,
    "max_submissions": 3,
}

chal_rev = {
    "name": "Reverse Box",
    "description": (
        "On t'a laissé une fonction à analyser. Trouve la chaîne correcte "
        "pour qu'elle te révèle son secret.\n\nhttp://reversebox.ctfplanet.net/chal"
    ),
    "visible": True,
    "tags": ["Reverse", "Logic"],
    "flag": "FLAG-rev-me-if-u-can",
    "points": 180,
    "max_submissions": 3,
}

chal_math = {
    "name": "Fast Thinker",
    "description": (
        "Tu dois répondre à une série d'équations générées aléatoirement... "
        "très vite.\n\nnc fastmath.ctf-node.net 5051"
    ),
    "visible": True,
    "tags": ["Misc", "Automation"],
    "flag": "FLAG-robot-speed",
    "points": 150,
    "max_submissions": 0,
}

chal_crypto = {
    "name": "RSA Oddity",
    "description": (
        "Un système RSA a été mal configuré... peut-être un exposant étrange? "
        "À toi de jouer.\n\nhttp://rsa-oddity.ctfsec.dev/pubkey"
    ),
    "visible": True,
    "tags": ["Crypto", "RSA"],
    "flag": "FLAG-rsa-oops",
    "points": 250,
    "max_submissions": 7,
}

chal_pwn_format = {
    "name": "Format Me Not",
    "description": (
        "Le serveur répète tout ce que tu lui envoies, littéralement. Peut-être "
        "un format string vulnérable?\n\nnc formatstring.ctf-exploits.net 9007"
    ),
    "visible": True,
    "tags": ["Pwn", "Format String"],
    "flag": "FLAG-fmt-win",
    "points": 275,
    "max_submissions": 5,
}

chal_xss = {
    "name": "Reflected Chaos",
    "description": (
        "On dit que cet input n'est pas correctement échappé... À toi de tester.\n\n"
        "http://reflected-chaos.webctf.zone/search"
    ),
    "visible": True,
    "tags": ["Web", "XSS"],
    "flag": "FLAG-js-chaos",
    "points": 120,
    "max_submissions": 0,
}

chal_encoding_meme = {
    "name": "Weird Encoding",
    "description": (
        "Un texte mystérieux utilisant un encodage peu commun a été trouvé. Déchiffre-le.\n\n"
        + "http://weird-enc.ctfdecode.io/msg"
    ),
    "visible": False,
    "tags": ["Crypto", "Encoding"],
    "flag": "FLAG-super-weird-enc",
    "points": 130,
    "max_submissions": 6,
}

all_challenges = [
    chal_cookie_admin,
    chal_overflow,
    chal_base64,
    chal_sql,
    chal_rev,
    chal_math,
    chal_crypto,
    chal_pwn_format,
    chal_xss,
    chal_encoding_meme,
]

user_ultime_flagger = {"username": "ultimate_flagger", "administrator": False}
user_pwn_master = {"username": "pwn_master", "administrator": False}
user_just_for_fun = {"username": "just_for_fun", "administrator": False}
user_pirate_a = {
    "username": "Dread Pirate Roberts",
    "administrator": False,
    "team": "Terror on the high sea",
    "team_captain": True,
}
user_pirate_b = {"username": "grey_beard", "administrator": False, "team": "Terror on the high sea"}
user_pirate_c = {
    "username": "davey_jones",
    "administrator": False,
    "team": "Terror on the high sea",
}
user_dead_tech_a = {
    "username": "COBOL",
    "administrator": False,
    "team": "Zombie tech",
    "team_captain": True,
}
user_dead_tech_b = {"username": "XSLT", "administrator": False, "team": "Zombie tech"}
super_admins = os.getenv("SUPER_ADMINS", "").split(";")
all_users = [
    user_ultime_flagger,
    user_pwn_master,
    user_just_for_fun,
    user_pirate_a,
    user_pirate_b,
    user_pirate_c,
    user_dead_tech_a,
    user_dead_tech_b,
]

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
    print("Truncating orchestrations => challenges")
    async for session in get_session():
        await session.execute(delete(Orchestration))
        await session.commit()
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
