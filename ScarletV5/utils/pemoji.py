"""Premium (custom) emoji support.

- Emoji packs neeche PACKS me diye hain. Bot start hone par un packs ke saare
  custom emoji IDs Telegram se khud load ho jaate hain (manual ID nahi dalni).
- Jab bot OWNER ke paas Telegram Premium ho -> premium emoji dikhte hain.
  Jab na ho -> normal emoji (jaise pehle the) dikhte hain.
- Text ke liye:   premiumize(text)           (HTML text me normal emoji -> premium)
- Button ke liye: ibtn("text", "🎵", ...)    (button ke aage premium icon)
"""
import asyncio
import re

from pyrogram.types import InlineKeyboardButton

import config

PACKS = [
    "HASHMAKVPNNNN",
    "SoLo_HaMiD",
    "WD_BESTIE_by_TgEmodziBot",
]

# Owner premium check kitne seconds baad dobara ho
RECHECK_EVERY = 600

_BY_EMOJI = {}      # "🎵" -> custom_emoji_id (str)
_ALL_IDS = []       # pack ke saare ids (fallback icon ke liye)
_RX = None
_OWNER_PREMIUM = False


def _norm(e: str) -> str:
    return (e or "").replace("\ufe0f", "")


def _build_regex():
    global _RX
    keys = sorted(_BY_EMOJI.keys(), key=len, reverse=True)
    if not keys:
        _RX = None
        return
    emo = "|".join(re.escape(k) + "\ufe0f?" for k in keys)
    _RX = re.compile(r"(<emoji\b[^>]*>.*?</emoji>)|(" + emo + ")", re.S)


async def load_packs(client):
    """Packs se custom emoji ids nikaalta hai (bot start par ek baar)."""
    from pyrogram.raw.functions.messages import GetStickerSet
    from pyrogram.raw.types import InputStickerSetShortName

    for name in PACKS:
        try:
            res = await client.invoke(
                GetStickerSet(stickerset=InputStickerSetShortName(short_name=name), hash=0)
            )
        except Exception as ex:
            print(f"[pemoji] pack '{name}' load nahi hua: {ex}")
            continue
        for pack in getattr(res, "packs", []):
            key = _norm(pack.emoticon)
            if pack.documents and key and key not in _BY_EMOJI:
                _BY_EMOJI[key] = str(pack.documents[0])
        for doc in getattr(res, "documents", []):
            if str(doc.id) not in _ALL_IDS:
                _ALL_IDS.append(str(doc.id))
    _build_regex()
    print(f"[pemoji] loaded: {len(_BY_EMOJI)} emoji mapped, {len(_ALL_IDS)} total")


async def refresh_owner(client):
    global _OWNER_PREMIUM
    try:
        u = await client.get_users(config.OWNER_ID)
        _OWNER_PREMIUM = bool(getattr(u, "is_premium", False))
    except Exception:
        pass  # purani value rehne do


async def _loop(client):
    while True:
        await refresh_owner(client)
        await asyncio.sleep(RECHECK_EVERY)


async def setup(client):
    """core/bot.py se start par call hota hai."""
    await load_packs(client)
    await refresh_owner(client)
    asyncio.create_task(_loop(client))


def is_active() -> bool:
    return _OWNER_PREMIUM and bool(_ALL_IDS)


def premiumize(text):
    """HTML text me normal emoji ko premium emoji se badalta hai (owner premium ho tab)."""
    if not text or not is_active() or _RX is None:
        return text

    def _rep(m):
        if m.group(1):
            return m.group(1)
        ch = m.group(2)
        eid = _BY_EMOJI.get(_norm(ch))
        return f'<emoji id="{eid}">{ch}</emoji>' if eid else ch

    return _RX.sub(_rep, text)


def icon_id(emoji: str = None):
    if not is_active():
        return None
    return _BY_EMOJI.get(_norm(emoji)) or (_ALL_IDS[0] if _ALL_IDS else None)


def ibtn(text, emoji=None, **kw):
    """InlineKeyboardButton jisme premium icon lagta hai. Premium na ho ya library
    icon_custom_emoji_id support na kare to bina icon ka normal button banta hai."""
    eid = icon_id(emoji)
    if eid:
        try:
            return InlineKeyboardButton(text, icon_custom_emoji_id=int(eid), **kw)
        except TypeError:
            pass
        except Exception:
            pass
    return InlineKeyboardButton(text, **kw)
