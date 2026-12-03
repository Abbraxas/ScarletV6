import os
import re
from typing import List

import yaml

languages = {}
languages_present = {}


def get_string(lang: str):
    return languages[lang]


for filename in os.listdir(r"./strings/langs/"):
    if "en" not in languages:
        languages["en"] = yaml.safe_load(
            open(r"./strings/langs/en.yml", encoding="utf8")
        )
        languages_present["en"] = languages["en"]["name"]
    if filename.endswith(".yml"):
        language_name = filename[:-4]
        if language_name == "en":
            continue
        languages[language_name] = yaml.safe_load(
            open(r"./strings/langs/" + filename, encoding="utf8")
        )
        for item in languages["en"]:
            if item not in languages[language_name]:
                languages[language_name][item] = languages["en"][item]
    try:
        languages_present[language_name] = languages[language_name]["name"]
    except:
        print("There is some issue with the language file inside bot.")
        exit()


# ---------------------------------------------------------------------------
# Purane hardcoded bot usernames ko .env wale BOT_TOKEN ke bot username se badalna
# ---------------------------------------------------------------------------
_OLD_BOT_NAMES = ("vcscclonebot", "ScarletCloneBot", "AR_MUSIC_69BOT")
_OLD_BOT_RX = re.compile("|".join(re.escape(n) for n in _OLD_BOT_NAMES), re.IGNORECASE)


def _swap(value, username):
    if isinstance(value, str):
        return _OLD_BOT_RX.sub(username, value)
    if isinstance(value, list):
        return [_swap(v, username) for v in value]
    if isinstance(value, dict):
        return {k: _swap(v, username) for k, v in value.items()}
    return value


def set_bot_username(username: str):
    """Saari language strings aur helpers me @vcscclonebot / @ScarletCloneBot
    ki jagah `username` (jo BOT_TOKEN wale bot ka hai) laga deta hai.
    Bot start hone ke baad ek baar call hota hai (core/bot.py)."""
    if not username:
        return
    username = username.lstrip("@")

    for data in languages.values():
        for key in list(data.keys()):
            data[key] = _swap(data[key], username)

    from . import helpers  # lazy import

    for attr in dir(helpers):
        if attr.startswith("__"):
            continue
        value = getattr(helpers, attr)
        if isinstance(value, (str, list, dict)):
            setattr(helpers, attr, _swap(value, username))
