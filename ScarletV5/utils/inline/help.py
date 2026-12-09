import random
from typing import Union
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from ScarletV5 import app
from pyrogram.enums import ButtonStyle
from ScarletV5.utils.pemoji import ibtn



def help_pannel(_, START: Union[bool, int] = None):
    first = [
        [ibtn(text=_["CLOSE_BUTTON"], emoji="❌", callback_data="close", style=ButtonStyle.DANGER)]
    ]

    second = [
        [ibtn(text=_["BACK_BUTTON"], emoji="⬅️", callback_data="Axiom_Back", style=ButtonStyle.PRIMARY)]
    ]

    mark = second if START else first

    upl = InlineKeyboardMarkup(
        [
            [
                ibtn(text=_["H_B_1"], emoji="👑", callback_data="help_callback hb1", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_2"], emoji="✅", callback_data="help_callback hb2", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_3"], emoji="📢", callback_data="help_callback hb3", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(text=_["H_B_4"], emoji="🚫", callback_data="help_callback hb4", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_5"], emoji="⛔", callback_data="help_callback hb5", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_6"], emoji="📡", callback_data="help_callback hb6", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(text=_["H_B_7"], emoji="🔨", callback_data="help_callback hb7", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_8"], emoji="🔁", callback_data="help_callback hb8", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_9"], emoji="📝", callback_data="help_callback hb9", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(text=_["H_B_10"], emoji="🏓", callback_data="help_callback hb10", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_11"], emoji="▶️", callback_data="help_callback hb11", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_12"], emoji="🔀", callback_data="help_callback hb12", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(text=_["H_B_13"], emoji="⏩", callback_data="help_callback hb13", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_14"], emoji="🎵", callback_data="help_callback hb14", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_15"], emoji="⚡", callback_data="help_callback hb15", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(
                    text="⏭ Next", emoji="➡️",
                    callback_data="help_next",
                ),
            ],
            *mark,
        ]
    )
    return upl


def help_back_markup(_):
    return InlineKeyboardMarkup(
        [
            [
                ibtn(
                    text=_["BACK_BUTTON"], emoji="⬅️",
                    callback_data="Axiom_Help", 
                    style=ButtonStyle.DANGER,
                )
            ]
        ]
    )


def private_help_panel(_):
    return InlineKeyboardMarkup(
        [
            [
                ibtn(
                    text=_["S_B_4"], emoji="✨",
                    url=f"https://t.me/{app.username}?start=help", 
                    style=ButtonStyle.PRIMARY,
                )
            ]
        ]
    )


def first_page(_):
    return InlineKeyboardMarkup(
        [
            [
                ibtn(text=_["H_B_1"], emoji="👑", callback_data="help_callback hb1", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_2"], emoji="✅", callback_data="help_callback hb2", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_3"], emoji="📢", callback_data="help_callback hb3", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(text=_["H_B_11"], emoji="▶️", callback_data="help_callback hb11", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_8"], emoji="🔁", callback_data="help_callback hb8", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_6"], emoji="📡", callback_data="help_callback hb6", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(text="𝐏‌єꝛsσηᴧʟɪᴢє 𝐅‌σꝛɢє", emoji="🔥", callback_data="help_callback clone_start", style=ButtonStyle.SUCCESS),
                ibtn(text="𝐂‌ʟσηє 𝐖‌σꝛᴋsᴘᴧᴄє", emoji="💻", callback_data="help_callback chelp", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(text=_["CLOSE_BUTTON"], emoji="❌", callback_data="close", style=ButtonStyle.DANGER),
                ibtn(text="⏭ 𝐍ᴇxᴛ", emoji="➡️", callback_data="help_next", style=ButtonStyle.PRIMARY),
            ],
        ]
    )


def second_page(_):
    return InlineKeyboardMarkup(
        [
            [
                ibtn(text=_["H_B_13"], emoji="⏩", callback_data="help_callback hb13", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_12"], emoji="🔀", callback_data="help_callback hb12", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_9"], emoji="📝", callback_data="help_callback cloghelp", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(text=_["H_B_10"], emoji="🏓", callback_data="help_callback hb10", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_14"], emoji="🎵", callback_data="help_callback hb14", style=ButtonStyle.SUCCESS),
                ibtn(text=_["H_B_15"], emoji="⚡", callback_data="help_callback hb15", style=ButtonStyle.SUCCESS),
            ],
            [
                ibtn(text="⏮ 𝐁ᴀᴄᴋ", emoji="⬅️", callback_data="help_back", style=ButtonStyle.PRIMARY),
                ibtn(
                    text=_["BACK_BUTTON"], emoji="⬅️",
                    callback_data="Axiom_Help", 
                    style=ButtonStyle.DANGER,
                )
            ],
        ]
    )
