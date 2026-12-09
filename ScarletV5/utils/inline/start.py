import random
from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, Message
import config
from pyrogram.enums import ButtonStyle
from ScarletV5 import app
from ScarletV5.utils.pemoji import ibtn

def random_style():
    return random.choice([
        ButtonStyle.SUCCESS,
        ButtonStyle.DANGER,
        ButtonStyle.PRIMARY
    ])


# Start panel for inline buttons (Group/Channel)
def start_panel(_):
    buttons = [
        [
            ibtn(
                text=_["SO_B_1"], emoji="❤️", 
                url=f"https://t.me/{app.username}?startgroup=true",
                style=random_style(),
            ),
            ibtn(text=_["S_B_2"], emoji="💬", url=config.SUPPORT_CHAT, style=random_style()),
        ],
    ]
    return buttons

# Private panel for inline buttons (Standard User)
def private_panel(_):
    buttons = [
        [
            ibtn(
                text=_["S_B_3"], emoji="❤️",
                url=f"https://t.me/{app.username}?startgroup=true",
                style=random_style(),
            )
        ],
        [
            ibtn(text=_["S_B_4"], emoji="✨", callback_data="Axiom_Help", style=random_style())
        ],
        [
            ibtn(text=_["S_B_5"], emoji="👑", user_id=config.OWNER_ID, style=ButtonStyle.PRIMARY),
            ibtn(text=_["S_B_12"], emoji="🔥", callback_data="Axiom_Clone", style=random_style()),
        ],
        [
            ibtn(text=_["S_B_10"], emoji="🌟", callback_data="Axiom_About", style=random_style()),
            ibtn(text=_["S_B_6"], emoji="📢", url=config.SUPPORT_CHANNEL, style=random_style()),
        ]
    ]
    return buttons

# About Panel
def about_panel(_):

    buttons = [
        [
            ibtn(text=_["S_B_5"], emoji="👑", user_id=config.OWNER_ID, style=ButtonStyle.SUCCESS),
            ibtn(text=_["S_B_11"], emoji="💻", url=config.GITHUB, style=random_style()),
        ],
        [
            ibtn(text=_["S_B_6"], emoji="📢", url=config.SUPPORT_CHANNEL, style=random_style()),
            ibtn(text=_["S_B_2"], emoji="💬", url=config.SUPPORT_CHAT, style=random_style()),
        ],
        [
            # FIXED: Changed 'Axiom_Back' to 'Axiom_Help' to match other panels
            ibtn(text=_["BACK_BUTTON"], emoji="⬅️", callback_data="Axiom_Back", style=ButtonStyle.DANGER)
        ]
    ]
    return buttons
