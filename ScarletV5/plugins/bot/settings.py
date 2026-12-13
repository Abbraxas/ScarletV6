import os
import re
import uuid
import random
from urllib.parse import quote_plus
from pyrogram import filters
from pyrogram.enums import ParseMode
from pyrogram.enums import ChatType
from pyrogram.errors import MessageNotModified
from pyrogram.types import InputMediaVideo, InputMediaPhoto
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from ScarletV5 import app
from ScarletV5.logging import LOGGER
from ScarletV5.utils.database import (
    add_nonadmin_chat,
    get_authuser,
    get_authuser_names,
    get_playmode,
    get_playtype,
    get_upvote_count,
    is_nonadmin_chat,
    is_skipmode,
    remove_nonadmin_chat,
    set_playmode,
    set_playtype,
    set_upvotes,
    skip_off,
    skip_on,
)
from ScarletV5.utils.decorators.admins import ActualAdminCB
from ScarletV5.utils.decorators.language import language, languageCB
from ScarletV5.utils.inline.settings import (
    auth_users_markup,
    playmode_users_markup,
    setting_markup,
    vote_mode_markup,
)
from ScarletV5.utils.inline.start import private_panel
import config
from config import BANNED_USERS, OWNER_ID
from strings import helpers # ⚠️ Make sure to import 'helpers' if CLONE_HELP is there
from pyrogram.enums import ButtonStyle

def random_style():
    return random.choice([
        ButtonStyle.SUCCESS,
        ButtonStyle.DANGER,
        ButtonStyle.PRIMARY
    ])

# ---------------------------------------------------
# Clone page ki tutorial video
# File ScarletV5/assets/clone_tutorial.mp4 me rakhni hai.
# Pehli baar upload hone ke baad Telegram ka file_id yahin cache ho jata hai.
# ---------------------------------------------------
CLONE_VIDEO_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "assets", "clone_tutorial.mp4")
)
CLONE_VIDEO_WIDTH, CLONE_VIDEO_HEIGHT, CLONE_VIDEO_DURATION = 1280, 720, 39
_clone_video_file_id = None

# ---------------------------------------------------
# Existing Callbacks (Unchanged)
# ---------------------------------------------------

@app.on_message(
    filters.command(["settings", "setting"]) & filters.group & ~BANNED_USERS
)
@language
async def settings_mar(client, message: Message, _):
    buttons = setting_markup(_)
    await message.reply_text(
        _["setting_1"].format(app.mention, message.chat.id, message.chat.title),
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@app.on_callback_query(filters.regex("settings_helper") & ~BANNED_USERS)
@languageCB
async def settings_cb(client, CallbackQuery, _):
    try:
        await CallbackQuery.answer(_["set_cb_5"])
    except:
        pass
    buttons = setting_markup(_)
    return await CallbackQuery.edit_message_text(
        _["setting_1"].format(
            app.mention,
            CallbackQuery.message.chat.id,
            CallbackQuery.message.chat.title,
        ),
        reply_markup=InlineKeyboardMarkup(buttons),
    )
    
@app.on_callback_query(filters.regex("Axiom_Back") & ~BANNED_USERS)
@languageCB
async def settings_back_markup(client, CallbackQuery: CallbackQuery, _):
    try:
        await CallbackQuery.answer()
    except:
        pass
    if CallbackQuery.message.chat.type == ChatType.PRIVATE:
        await app.resolve_peer(OWNER_ID)
        OWNER = OWNER_ID
        buttons = private_panel(_)
        text = _["start_2"].format(CallbackQuery.from_user.mention, app.mention)
        markup = InlineKeyboardMarkup(buttons)
        # Clone page par video lagi hoti hai -> Back par start wali image wapas lagao
        if CallbackQuery.message.video:
            try:
                return await CallbackQuery.edit_message_media(
                    media=InputMediaPhoto(random.choice(config.STREAMI_PICS), caption=text),
                    reply_markup=markup,
                )
            except MessageNotModified:
                return
            except Exception as e:
                LOGGER(__name__).warning(f"Start image wapas nahi lag payi: {e}")
        return await CallbackQuery.edit_message_text(text, reply_markup=markup)
    else:
        buttons = setting_markup(_)
        return await CallbackQuery.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(buttons)
        )


def _newbot_link():
    """'Create Own Bot' ka link: .env wale BOT_TOKEN ka bot manager hota hai.

    Telegram docs ka format:
        https://t.me/newbot/<manager_bot>/<suggested_username>?name=<suggested_name>
    suggested_username: letters/digits/underscore, 5-32 chars, 'bot' pe khatam.
    """
    manager = app.username or ""
    base = re.sub(r"(?i)_?bot$", "", manager)
    base = re.sub(r"[^A-Za-z0-9]", "", base)[:12] or "music"
    suggested = f"{base}_{uuid.uuid4().hex[:5]}_bot"
    return f"https://t.me/newbot/{manager}/{suggested}?name={quote_plus('My Music Bot')}"


CLONE_CAPTION = (
    "<b>ϻᴧᴋє ʏᴏᴜꝛ ᴏᴡη ϻᴜsιᴄ ʙᴏᴛ ɪη ᴊᴜsᴛ ᴧ ғєᴡ sєᴄᴏηᴅs.</b>\n\n"
    "<blockquote><b>ᴛᴧᴘ ᴄʀєᴧᴛє ᴏᴡη ʙᴏᴛ, ᴄʜᴏᴏsє ᴧ ηᴧϻє ᴧηᴅ ᴜsєꝛηᴧϻє, "
    "ᴧηᴅ ʏᴏυꝛ ʙᴏᴛ ɪs ꝛєᴧᴅʏ.</b></blockquote>"
)


def clone_keyboard():
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(text="ᴄʀᴇᴀᴛᴇ ᴏᴡɴ ʙᴏᴛ", url=_newbot_link(), style=ButtonStyle.SUCCESS)],
            [InlineKeyboardButton(text="ʜєʟᴘ", callback_data="the_maanav_help", style=ButtonStyle.PRIMARY)],
            [InlineKeyboardButton(text="𝐁‌ᴧᴄᴋ ⟲", callback_data="Axiom_Back", style=ButtonStyle.DANGER)],
        ]
    )


async def send_clone_page(message: Message):
    """/start clone (clone bot se redirect): video + caption + buttons naye message me."""
    global _clone_video_file_id
    sources = [_clone_video_file_id] if _clone_video_file_id else []
    if os.path.isfile(CLONE_VIDEO_PATH):
        sources.append(CLONE_VIDEO_PATH)
    for src in sources:
        try:
            msg = await message.reply_video(
                src,
                caption=CLONE_CAPTION,
                parse_mode=ParseMode.HTML,
                width=CLONE_VIDEO_WIDTH,
                height=CLONE_VIDEO_HEIGHT,
                duration=CLONE_VIDEO_DURATION,
                supports_streaming=True,
                reply_markup=clone_keyboard(),
            )
            if getattr(msg, "video", None):
                _clone_video_file_id = msg.video.file_id
            return
        except Exception as e:
            LOGGER(__name__).warning(f"Clone video bhejne me error: {e}")
            if src == _clone_video_file_id:
                _clone_video_file_id = None
    await message.reply_text(
        CLONE_CAPTION, parse_mode=ParseMode.HTML, reply_markup=clone_keyboard()
    )


@app.on_callback_query(filters.regex("Axiom_Clone") & ~BANNED_USERS)
@languageCB
async def gib_repo(client, CallbackQuery, _):
    global _clone_video_file_id

    # Pehli baar video upload hoti hai (kuch second lagte hain) -> chhota sa toast dikhao
    first_upload = not _clone_video_file_id and not CallbackQuery.message.video
    try:
        await CallbackQuery.answer("ʟσᴧᴅɪηɢ ᴠɪᴅєσ..." if first_upload else None)
    except Exception:
        pass

    caption = CLONE_CAPTION
    keyboard = clone_keyboard()

    # Message me pehle se video hai (Help se Back dabaya) -> sirf caption + buttons badlo
    if CallbackQuery.message.video:
        try:
            await CallbackQuery.edit_message_caption(
                caption=caption, reply_markup=keyboard, parse_mode=ParseMode.HTML
            )
        except MessageNotModified:
            pass
        return

    # Start wali image ki jagah video lagao (pehle cached file_id, phir local file)
    sources = []
    if _clone_video_file_id:
        sources.append(_clone_video_file_id)
    if os.path.isfile(CLONE_VIDEO_PATH):
        sources.append(CLONE_VIDEO_PATH)
    else:
        LOGGER(__name__).warning(f"Clone video file nahi mili: {CLONE_VIDEO_PATH}")

    for src in sources:
        try:
            msg = await CallbackQuery.edit_message_media(
                media=InputMediaVideo(
                    media=src,
                    caption=caption,
                    parse_mode=ParseMode.HTML,
                    width=CLONE_VIDEO_WIDTH,
                    height=CLONE_VIDEO_HEIGHT,
                    duration=CLONE_VIDEO_DURATION,
                    supports_streaming=True,
                ),
                reply_markup=keyboard,
            )
            if msg is not None and getattr(msg, "video", None):
                _clone_video_file_id = msg.video.file_id
            return
        except MessageNotModified:
            return
        except Exception as e:
            LOGGER(__name__).warning(f"Clone video lagane me error ({'file_id' if src == _clone_video_file_id else 'file'}): {e}")
            if src == _clone_video_file_id:
                _clone_video_file_id = None  # kharab cache hata do, ab local file se try hoga

    # Video nahi lag payi to button phir bhi chale: sirf caption + buttons
    try:
        await CallbackQuery.edit_message_caption(
            caption=caption, reply_markup=keyboard, parse_mode=ParseMode.HTML
        )
    except MessageNotModified:
        pass


# ---------------------------------------------------
# 🚀 NEW: the_maanav_help_callback (To display CLONE_HELP)
# ---------------------------------------------------

@app.on_callback_query(filters.regex("the_maanav_help") & ~BANNED_USERS)
@languageCB
async def the_maanav_help_callback(client, CallbackQuery, _):
    try:
        await CallbackQuery.answer()
    except:
        pass
    
    # New keyboard to navigate back to the video/repo page
    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="𝐁‌ᴧᴄᴋ ⟲", 
                    callback_data="Axiom_Clone", style=random_style() # Clicking this will call gib_repo again
                )
            ]
        ]
    )

    # Edit the message to show the CLONE_HELP text
    await CallbackQuery.edit_message_caption(
        caption=helpers.CLONE_HELP,
        reply_markup=keyboard,
        parse_mode=ParseMode.HTML # Assuming CLONE_HELP uses HTML formatting (<b>, <u>, <code>)
    )


# ---------------------------------------------------
# Rest of the Callbacks (Unchanged)
# ---------------------------------------------------

@app.on_callback_query(
    filters.regex(
        pattern=r"^(SEARCHANSWER|PLAYMODEANSWER|PLAYTYPEANSWER|AUTHANSWER|ANSWERVOMODE|VOTEANSWER|PM|AU|VM)$"
    )
    & ~BANNED_USERS
)
@languageCB
async def without_Admin_rights(client, CallbackQuery, _):
    command = CallbackQuery.matches[0].group(1)
    if command == "SEARCHANSWER":
        try:
            return await CallbackQuery.answer(_["setting_2"], show_alert=True)
        except:
            return
    if command == "PLAYMODEANSWER":
        try:
            return await CallbackQuery.answer(_["setting_5"], show_alert=True)
        except:
            return
    if command == "PLAYTYPEANSWER":
        try:
            return await CallbackQuery.answer(_["setting_6"], show_alert=True)
        except:
            return
    if command == "AUTHANSWER":
        try:
            return await CallbackQuery.answer(_["setting_3"], show_alert=True)
        except:
            return
    if command == "VOTEANSWER":
        try:
            return await CallbackQuery.answer(
                _["setting_8"],
                show_alert=True,
            )
        except:
            return
    if command == "ANSWERVOMODE":
        current = await get_upvote_count(CallbackQuery.message.chat.id)
        try:
            return await CallbackQuery.answer(
                _["setting_9"].format(current),
                show_alert=True,
            )
        except:
            return
    if command == "PM":
        try:
            await CallbackQuery.answer(_["set_cb_2"], show_alert=True)
        except:
            pass
        playmode = await get_playmode(CallbackQuery.message.chat.id)
        if playmode == "Direct":
            Direct = True
        else:
            Direct = None
        is_non_admin = await is_nonadmin_chat(CallbackQuery.message.chat.id)
        if not is_non_admin:
            Group = True
        else:
            Group = None
        playty = await get_playtype(CallbackQuery.message.chat.id)
        if playty == "Everyone":
            Playtype = None
        else:
            Playtype = True
        buttons = playmode_users_markup(_, Direct, Group, Playtype)
    if command == "AU":
        try:
            await CallbackQuery.answer(_["set_cb_1"], show_alert=True)
        except:
            pass
        is_non_admin = await is_nonadmin_chat(CallbackQuery.message.chat.id)
        if not is_non_admin:
            buttons = auth_users_markup(_, True)
        else:
            buttons = auth_users_markup(_)
    if command == "VM":
        mode = await is_skipmode(CallbackQuery.message.chat.id)
        current = await get_upvote_count(CallbackQuery.message.chat.id)
        buttons = vote_mode_markup(_, current, mode)
    try:
        return await CallbackQuery.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    except MessageNotModified:
        return


@app.on_callback_query(filters.regex("FERRARIUDTI") & ~BANNED_USERS)
@ActualAdminCB
async def addition(client, CallbackQuery, _):
    callback_data = CallbackQuery.data.strip()
    mode = callback_data.split(None, 1)[1]
    if not await is_skipmode(CallbackQuery.message.chat.id):
        return await CallbackQuery.answer(_["setting_10"], show_alert=True)
    current = await get_upvote_count(CallbackQuery.message.chat.id)
    if mode == "M":
        final = current - 2
        print(final)
        if final == 0:
            return await CallbackQuery.answer(
                _["setting_11"],
                show_alert=True,
            )
        if final <= 2:
            final = 2
        await set_upvotes(CallbackQuery.message.chat.id, final)
    else:
        final = current + 2
        print(final)
        if final == 17:
            return await CallbackQuery.answer(
                _["setting_12"],
                show_alert=True,
            )
        if final >= 15:
            final = 15
        await set_upvotes(CallbackQuery.message.chat.id, final)
    buttons = vote_mode_markup(_, final, True)
    try:
        return await CallbackQuery.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    except MessageNotModified:
        return


@app.on_callback_query(
    filters.regex(pattern=r"^(MODECHANGE|CHANNELMODECHANGE|PLAYTYPECHANGE)$")
    & ~BANNED_USERS
)
@ActualAdminCB
async def playmode_ans(client, CallbackQuery, _):
    command = CallbackQuery.matches[0].group(1)
    if command == "CHANNELMODECHANGE":
        is_non_admin = await is_nonadmin_chat(CallbackQuery.message.chat.id)
        if not is_non_admin:
            await add_nonadmin_chat(CallbackQuery.message.chat.id)
            Group = None
        else:
            await remove_nonadmin_chat(CallbackQuery.message.chat.id)
            Group = True
        playmode = await get_playmode(CallbackQuery.message.chat.id)
        if playmode == "Direct":
            Direct = True
        else:
            Direct = None
        playty = await get_playtype(CallbackQuery.message.chat.id)
        if playty == "Everyone":
            Playtype = None
        else:
            Playtype = True
        buttons = playmode_users_markup(_, Direct, Group, Playtype)
    if command == "MODECHANGE":
        try:
            await CallbackQuery.answer(_["set_cb_3"], show_alert=True)
        except:
            pass
        playmode = await get_playmode(CallbackQuery.message.chat.id)
        if playmode == "Direct":
            await set_playmode(CallbackQuery.message.chat.id, "Inline")
            Direct = None
        else:
            await set_playmode(CallbackQuery.message.chat.id, "Direct")
            Direct = True
        is_non_admin = await is_nonadmin_chat(CallbackQuery.message.chat.id)
        if not is_non_admin:
            Group = True
        else:
            Group = None
        playty = await get_playtype(CallbackQuery.message.chat.id)
        if playty == "Everyone":
            Playtype = False
        else:
            Playtype = True
        buttons = playmode_users_markup(_, Direct, Group, Playtype)
    if command == "PLAYTYPECHANGE":
        try:
            await CallbackQuery.answer(_["set_cb_3"], show_alert=True)
        except:
            pass
        playty = await get_playtype(CallbackQuery.message.chat.id)
        if playty == "Everyone":
            await set_playtype(CallbackQuery.message.chat.id, "Admin")
            Playtype = False
        else:
            await set_playtype(CallbackQuery.message.chat.id, "Everyone")
            Playtype = True
        playmode = await get_playmode(CallbackQuery.message.chat.id)
        if playmode == "Direct":
            Direct = True
        else:
            Direct = None
        is_non_admin = await is_nonadmin_chat(CallbackQuery.message.chat.id)
        if not is_non_admin:
            Group = True
        else:
            Group = None
        buttons = playmode_users_markup(_, Direct, Group, Playtype)
    try:
        return await CallbackQuery.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    except MessageNotModified:
        return


@app.on_callback_query(filters.regex(pattern=r"^(AUTH|AUTHLIST)$") & ~BANNED_USERS)
@ActualAdminCB
async def authusers_mar(client, CallbackQuery, _):
    command = CallbackQuery.matches[0].group(1)
    if command == "AUTHLIST":
        _authusers = await get_authuser_names(CallbackQuery.message.chat.id)
        if not _authusers:
            try:
                return await CallbackQuery.answer(_["setting_4"], show_alert=True)
            except:
                return
        else:
            try:
                await CallbackQuery.answer(_["set_cb_4"], show_alert=True)
            except:
                pass
            j = 0
            await CallbackQuery.edit_message_text(_["auth_6"])
            msg = _["auth_7"].format(CallbackQuery.message.chat.title)
            for note in _authusers:
                _note = await get_authuser(CallbackQuery.message.chat.id, note)
                user_id = _note["auth_user_id"]
                admin_id = _note["admin_id"]
                admin_name = _note["admin_name"]
                try:
                    user = await app.get_users(user_id)
                    user = user.first_name
                    j += 1
                except:
                    continue
                msg += f"{j}➤ {user}[<code>{user_id}</code>]\n"
                msg += f"   {_['auth_8']} {admin_name}[<code>{admin_id}</code>]\n\n"
            upl = InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            text=_["BACK_BUTTON"], callback_data=f"AU", style=random_style(),
                        ),
                        InlineKeyboardButton(
                            text=_["CLOSE_BUTTON"],
                            callback_data=f"close",
                            style=ButtonStyle.DANGER,
                        ),
                    ]
                ]
            )
            try:
                return await CallbackQuery.edit_message_text(msg, reply_markup=upl)
            except MessageNotModified:
                return
    try:
        await CallbackQuery.answer(_["set_cb_3"], show_alert=True)
    except:
        pass
    if command == "AUTH":
        is_non_admin = await is_nonadmin_chat(CallbackQuery.message.chat.id)
        if not is_non_admin:
            await add_nonadmin_chat(CallbackQuery.message.chat.id)
            buttons = auth_users_markup(_)
        else:
            await remove_nonadmin_chat(CallbackQuery.message.chat.id)
            buttons = auth_users_markup(_, True)
    try:
        return await CallbackQuery.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    except MessageNotModified:
        return


@app.on_callback_query(filters.regex("VOMODECHANGE") & ~BANNED_USERS)
@ActualAdminCB
async def vote_change(client, CallbackQuery, _):
    command = CallbackQuery.matches[0].group(1)
    try:
        await CallbackQuery.answer(_["set_cb_3"], show_alert=True)
    except:
        pass
    mod = None
    if await is_skipmode(CallbackQuery.message.chat.id):
        await skip_off(CallbackQuery.message.chat.id)
    else:
        mod = True
        await skip_on(CallbackQuery.message.chat.id)
    current = await get_upvote_count(CallbackQuery.message.chat.id)
    buttons = vote_mode_markup(_, current, mod)

    try:
        return await CallbackQuery.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    except MessageNotModified:
        return
