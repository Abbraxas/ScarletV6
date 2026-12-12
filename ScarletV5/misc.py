
import socket
import time

try:
    import heroku3
except ImportError:
    heroku3 = None

from pyrogram import filters
import config
from ScarletV5.core.mongo import mongodb
from .logging import LOGGER

SUDOERS = filters.user()

HAPP = None
_boot_ = time.time()


def is_heroku():
    return "heroku" in socket.getfqdn()


XCB = [
    "/", "@", ".", "com", ":", "git", "heroku",
    "push", str(config.HEROKU_API_KEY),
    "https", str(config.HEROKU_APP_NAME),
    "HEAD", "master",
]


def dbb():
    global db, clonedb
    clonedb = {}
    db = {}
    LOGGER(__name__).info(
        "Axiom Clone Music database successfully loaded..."
    )


async def sudo():
    global SUDOERS

    SUDOERS.add(config.OWNER_ID)
    sudoersdb = mongodb.sudoers
    data = await sudoersdb.find_one({"sudo": "sudo"})

    sudoers = [] if not data else data.get("sudoers", [])

    if config.OWNER_ID not in sudoers:
        sudoers.append(config.OWNER_ID)
        await sudoersdb.update_one(
            {"sudo": "sudo"},
            {"$set": {"sudoers": sudoers}},
            upsert=True,
        )

    for user_id in sudoers:
        SUDOERS.add(user_id)

    LOGGER(__name__).info("Axiom Sudo Users data loaded successfully...")


def heroku():
    global HAPP

    if heroku3 is None:
        LOGGER(__name__).warning(
            "heroku3/six missing. Heroku features disabled."
        )
        return

    if config.HEROKU_API_KEY and config.HEROKU_APP_NAME:
        try:
            Heroku = heroku3.from_key(config.HEROKU_API_KEY)
            HAPP = Heroku.app(config.HEROKU_APP_NAME)
            LOGGER(__name__).info("Heroku app successfully loaded.")
        except Exception as e:
            LOGGER(__name__).warning(f"Heroku loading failed: {e}")
