"""Premium (custom) emoji ek hi jagah se.

- Har text/caption : jis emoji ka ID assets/premium_emojis.json me hai wo premium ban jata hai.
- Har inline button: label / callback ke hisaab se icon lagta hai.
- Premium ID na ho, ya PREMIUM_EMOJI=False ho, to normal emoji dikhta hai.

Note: premium emoji tabhi dikhenge jab bot ke OWNER (BotFather account) ke paas
Telegram Premium ho (ya bot ne Fragment username kharida ho).
Emoji badalna ho to neeche CALLBACK_RULES / KEY_RULES edit karo.
"""
import copy
import inspect
import json
import os
import re
import unicodedata

from pyrogram import Client
from pyrogram.parser import Parser
from pyrogram.types import InlineKeyboardButton

ENABLED = os.getenv("PREMIUM_EMOJI", "True").lower() not in ("false", "0", "no", "off")
MAX_PER_MESSAGE = 50  # Telegram ki total entity limit 100 hai
_blocked = set()  # jin bots par Telegram ne premium emoji mana kiya

with open(os.path.join(os.path.dirname(__file__), "assets", "premium_emojis.json"), encoding="utf-8") as f:
    _data = json.load(f)


def _norm(emoji):
    return emoji.replace("\ufe0f", "")


IDS = {}
for _pack in _data.values():  # pehla pack / pehla ID pehle
    for _emoji, _ids in _pack.items():
        IDS.setdefault(_norm(_emoji), int(_ids[0]))

# jo emoji pack me nahi: premium chalu ho to pack wala, warna yahi normal emoji
ALIAS = {"🤖": "👾", "🎶": "🎵", "🎧": "🎼", "🎤": "🎸"}
_PREMIUM = {**IDS, **{_norm(k): IDS[_norm(v)] for k, v in ALIAS.items()}}

SPECIAL = {}

# Text me sajawati symbols ko emoji banao
DECOR_IN_TEXT = {"✧": "✨", "✦": "✨", "⊚": "🌟", "✯": "🌟", "✫": "🌟", "➻": "💫", "❖": "💫", "侖": "🎵"}

# ---------------- TEXT ----------------
_alternatives = "|".join(
    "".join(re.escape(c) + "\ufe0f?" for c in k) for k in sorted(_PREMIUM, key=len, reverse=True)
)
_EMOJI_RX = re.compile(f"(?<!\u200d)(?:{_alternatives})(?!\ufe0f?\u200d)")
_DECOR_RX = re.compile("|".join(DECOR_IN_TEXT))
# in hisson ko haath nahi lagana: code, pre, pehle se premium emoji, HTML tags, markdown code
_SKIP_RX = re.compile(
    r"(<(?:code|pre|emoji|tg-emoji)\b[^>]*>.*?</(?:code|pre|emoji|tg-emoji)>|<[^>]*>|```.*?```|`[^`]*`)",
    re.S | re.I,
)


_SMALL = str.maketrans("ᴄʟᴏɴᴇєʌ", "cloneea")


def _mark_clone(text):
    """Jis line me clone likha ho, us par bot emoji."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        plain = unicodedata.normalize("NFKC", re.sub(r"<[^>]*>", "", line)).translate(_SMALL).lower()
        if "clone" in plain and "🤖" not in line:
            tags = re.match(r"(?:<(?!code|pre)[^>]+>|\*\*)*", line).group(0)
            lines[i] = f"{tags}🤖 {line[len(tags):]}"
    return "\n".join(lines)


def premiumize(text, use_premium=True):
    if not text:
        return text
    text = _mark_clone(text)
    parts = _SKIP_RX.split(text)
    count = 0

    def wrap(match):
        nonlocal count
        if count >= MAX_PER_MESSAGE:
            return match.group(0)
        count += 1
        found = _norm(match.group(0))
        shown = ALIAS.get(found, match.group(0))
        return f'<emoji id="{_PREMIUM[found]}">{shown}</emoji>'

    for i in range(0, len(parts), 2):  # sirf saada text wale hisse
        parts[i] = _DECOR_RX.sub(lambda m: DECOR_IN_TEXT[m.group(0)], parts[i])
        if use_premium:
            parts[i] = _EMOJI_RX.sub(wrap, parts[i])
    return "".join(parts)


def _allowed(client):
    me = getattr(client, "me", None)
    # assistant (userbot) accounts ko nahi chhedna
    return me is None or bool(me.is_bot)


def _use_premium(client):
    me = getattr(client, "me", None)
    return ENABLED and getattr(me, "id", None) not in _blocked


# ---------------- BUTTONS ----------------
# (callback_data ka shuruaati hissa, emoji ya SPECIAL naam) - pehla match jeetta hai
CALLBACK_RULES = [
    ("close", "❌"), ("forceclose", "❌"), ("stop_downloading", "🚫"),
    ("ADMIN Pause", "🎵"), ("pause_cb", "🎵"),
    ("ADMIN Resume", "🎼"), ("resume_cb", "🎼"),
    ("ADMIN Skip", "🎸"), ("skip_cb", "🎸"),
    ("ADMIN Stop", "⏹"), ("end_cb", "⏹"),
    ("ADMIN Replay", "🎵"), ("ADMIN Loop", "🎵"), ("ADMIN Shuffle", "🎼"),
    ("ADMIN 1|", "⏰"), ("ADMIN 2|", "⏰"), ("ADMIN  UpVote", "👍"),
    ("MainMarkup", "🌟"), ("Pages Back", "🔝"), ("Pages Forw", "🎸"),
    ("PanelMarkup", "⚙"), ("SpeedUP", "⏰"),
    ("MusicStream", "🎵"), ("AxiomPlaylists", "🎵"), ("LiveStream", "🎥"),
    ("song_helper audio", "🎼"), ("song_helper video", "🎥"),
    ("GetQueued", "📌"), ("queue_back_timer", "🔝"),
    ("help_back", "🔝"), ("help_next", "⏫"), ("back_to_main", "🔝"),
    ("settings_helper", "🔝"), ("stats_back", "🔝"), ("mbot_cb", "🔝"), ("Axiom_Back", "🔝"),
    ("Axiom_Help", "✨"), ("the_maanav_help", "✨"), ("Axiom_Clone", "🤖"), ("Axiom_About", "🦋"),
    ("help_callback clone_start", "🌈"), ("help_callback chelp", "🤖"), ("help_callback cloghelp", "📌"),
    ("help_callback hb10", "⚡"), ("help_callback hb11", "🎵"), ("help_callback hb12", "🎼"),
    ("help_callback hb13", "⏰"), ("help_callback hb14", "🎼"), ("help_callback hb15", "✈️"),
    ("help_callback hb1", "⚙"), ("help_callback hb2", "🥷"), ("help_callback hb3", "🚨"),
    ("help_callback hb4", "🚫"), ("help_callback hb5", "💀"), ("help_callback hb6", "📞"),
    ("help_callback hb7", "🔥"), ("help_callback hb8", "🎵"), ("help_callback hb9", "📌"),
    ("check_sudo_list", "🥷"), ("languages:", "🌈"), ("unban_assistant", "✅"),
    ("AxiommousAdmin", "🚨"), ("runtime", "⏰"),
    ("FERRARIUDTI M", "👎"), ("FERRARIUDTI A", "👍"),
]

# strings/langs ke button keys
KEY_RULES = {
    "CLOSE_BUTTON": "❌", "CLOSEMENU_BUTTON": "❌", "BACK_BUTTON": "🔝", "BACK_PAGE": "🔝",
    "NEXT_PAGE": "⏫", "S_B_1": "🆕", "SO_B_1": "🆕", "S_B_3": "🆕", "S_B_16": "🆕",
    "S_B_2": "💬", "S_B_9": "💬", "S_B_13": "💬", "S_B_4": "✨", "S_B_15": "✨",
    "S_B_5": "👑", "C_B_2": "👑", "S_B_6": "🚨", "S_B_14": "🚨", "S_B_7": "📌", "S_B_8": "🎥",
    "S_B_10": "🦋", "S_B_11": "🥷", "S_B_12": "🤖", "S_B_17": "🤖", "C_B_3": "🤖", "C_B_1": "🌟",
    "P_B_1": "🎼", "P_B_2": "🎥", "P_B_3": "🔥", "P_B_4": "⏰",
    "ST_B_1": "🥷", "ST_B_2": "🎵", "ST_B_3": "🌈", "ST_B_4": "👍", "ST_B_5": "✅", "ST_B_6": "🚫",
    "ST_B_7": "🥷", "ST_B_8": "👑", "ST_B_9": "🌟", "ST_B_10": "👁", "ST_B_11": "⚡",
    "ST_B_12": "📌", "ST_B_13": "⚙", "ST_B_14": "🎵",
    "SA_B_1": "📶", "SA_B_2": "⚙", "SA_B_3": "📶", "QU_B_1": "📌",
    "SG_B_1": "✨", "SG_B_2": "🎼", "SG_B_3": "🎥",
}

_DECOR = "✯✧✫✦❖➜➻↬✰♫☊₊☏⎘⌫⟲↺↻☉๏▷◁▢\ufe0f\ufe0e "
_CONTROL_RX = re.compile(r"^(?:II|‣‣I)(?=\s|$)|(?<=\s)(?:II|‣‣I)$")
_LEADING_RX = re.compile(
    "^((?:[\U0001F1E6-\U0001F1FF]{2})|"
    "(?:[\U0001F000-\U0001FAFF\u23E9-\u23FA\u2705\u274C\u2795\u2796\u26A1\u26A0\u2699\u2728\u2744\u2764\u2B50\u2B55\u26D4\u2753]"
    "\ufe0f?(?:\u200d[^\\s]\ufe0f?)*))\\s*"
)
_labels = None


def _label_keys():
    global _labels
    if _labels is None:
        from strings import languages

        _labels = {
            str(data[key]).strip(): key for data in languages.values() for key in KEY_RULES if key in data
        }
    return _labels


def _clean(text):
    previous = None
    while previous != text:
        previous = text
        text = _CONTROL_RX.sub("", text.strip(_DECOR)).strip(_DECOR)
    return text


def _pick(button, text):
    """Button ke liye (emoji, special_id, saaf label) chuno."""
    data = button.callback_data if isinstance(button.callback_data, str) else ""
    if data == "GetTimer":
        return None

    leading = _LEADING_RX.match(text)
    if leading:
        return leading.group(1), None, text[leading.end():]

    choice = KEY_RULES.get(_label_keys().get(text.strip()))
    if not choice:
        choice = next((value for prefix, value in CALLBACK_RULES if data.startswith(prefix)), None)
    if not choice and data.startswith("slider"):
        choice = "⏰"
    if not choice and button.url:
        url = button.url
        if "startgroup" in url:
            choice = "🆕"
        elif "newbot" in url:
            choice = "🤖"
        elif "youtu" in url:
            choice = "🎥"
        elif "t.me/" in url:
            choice = "💬"
        else:
            choice = "📌"
    if not choice and button.user_id:
        choice = "👑"
    choice = choice or "✨"

    emoji, special_id = SPECIAL.get(choice, (choice, None))
    # player controls ke symbols (II, ▷, ‣‣I) rehne do
    control = data.startswith("ADMIN") or data in ("pause_cb", "resume_cb", "skip_cb", "end_cb")
    return emoji, special_id, text if control else _clean(text)


def decorate(button, use_premium=True):
    """Original button ko badle bina emoji wali copy do."""
    if getattr(button, "icon_custom_emoji_id", None) or not button.text:
        return button
    picked = _pick(button, button.text)
    if not picked:
        return button
    emoji, special_id, label = picked
    emoji_id = special_id or _PREMIUM.get(_norm(emoji))
    new = copy.copy(button)
    if use_premium and emoji_id and label:
        new.text, new.icon_custom_emoji_id = label, emoji_id
    else:
        new.text = f"{emoji} {label}".strip()
    return new


# ---------------- PATCHES ----------------
_original_parse = Parser.parse
_original_write = InlineKeyboardButton.write
_original_invoke = Client.invoke


async def _parse(self, text, mode=None):
    client = self.client
    effective = str(mode or getattr(client, "parse_mode", None) or "").lower()
    if text and "disabled" not in effective and _allowed(client):
        # strict MARKDOWN mode me HTML tags escape ho jate hain, wahan premium tag nahi
        if not effective.endswith("markdown"):
            text = premiumize(str(text), _use_premium(client))
    return await _original_parse(self, text, mode)


async def _write(self, client, *args, **kwargs):
    button = decorate(self, _use_premium(client)) if _allowed(client) else self
    result = _original_write(button, client, *args, **kwargs)
    return await result if inspect.isawaitable(result) else result


def _strip_premium(query):
    """Raw request se premium emoji hatao; kuch hata to True."""
    removed = False
    for row in getattr(getattr(query, "reply_markup", None), "rows", None) or []:
        for button in row.buttons:
            style = getattr(button, "style", None)
            if getattr(style, "icon", None):
                style.icon = None
                removed = True
    entities = getattr(query, "entities", None)
    if entities:
        kept = [e for e in entities if type(e).__name__ != "MessageEntityCustomEmoji"]
        if len(kept) != len(entities):
            query.entities = kept
            removed = True
    return removed


async def _invoke(self, query, *args, **kwargs):
    try:
        return await _original_invoke(self, query, *args, **kwargs)
    except Exception as error:
        name = f"{type(error).__name__} {error}".upper().replace("_", "")
        if not any(x in name for x in ("PREMIUMACCOUNT", "DOCUMENTINVALID", "EMOJIINVALID")):
            raise
        if not _strip_premium(query):
            raise
        if "PREMIUMACCOUNT" in name and getattr(self, "me", None):
            _blocked.add(self.me.id)  # aage se is bot par normal emoji
        return await _original_invoke(self, query, *args, **kwargs)


Parser.parse = _parse
InlineKeyboardButton.write = _write
Client.invoke = _invoke
