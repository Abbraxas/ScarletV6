from pyrogram import Client, errors
from pyrogram.enums import ChatMemberStatus, ParseMode

import config

from strings import set_bot_username

from ..logging import LOGGER


class Axiom(Client):
    def __init__(self):
        LOGGER(__name__).info(f"Starting Bot...")
        super().__init__(
            name="ScarletV5",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN,
            in_memory=True,
            max_concurrent_transmissions=7,
        )

    async def start(self):
        await super().start()
        self.id = self.me.id
        self.name = self.me.first_name + " " + (self.me.last_name or "")
        self.username = self.me.username
        self.mention = self.me.mention

        # .env wale BOT_TOKEN ka username: purane hardcoded clone-bot ki jagah
        # help text / descriptions / clone messages me yahi dikhega.
        set_bot_username(self.username)

        try:
            await self.send_message(
                chat_id=config.LOGGER_ID,
                text=f"<blockquote><b><u>✧ ᴛʜє ᴧxισϻ ᴄʟσηє ϻυsιᴄ ʙσᴛ sᴛᴧʀᴛєᴅ sυᴄᴄєssғυʟʟʏ.</u></b></blockquote><u>\n\n<blockquote expandable><b>✧ ηᴧϻє : {self.mention}\n✧ υsєʀηᴧϻє : @{self.username}\n✧ ɪᴅ : <code>{self.id}</code></b></blockquote>",
            )
        except (errors.ChannelInvalid, errors.PeerIdInvalid):
            LOGGER(__name__).error(
                "Bot has failed to access the log group/channel. Make sure that you have added your bot to your log group/channel."
            )
            exit()
        except Exception as ex:
            LOGGER(__name__).error(
                f"Bot has failed to access the log group/channel.\n  Reason : {type(ex).__name__}."
            )
            exit()

        a = await self.get_chat_member(config.LOGGER_ID, self.id)
        if a.status != ChatMemberStatus.ADMINISTRATOR:
            LOGGER(__name__).error(
                "Please Promote your bot as an admin in your log group/channel."
            )
            exit()
        try:
            from ScarletV5.utils.pemoji import setup as _pemoji_setup
            await _pemoji_setup(self)
        except Exception as ex:
            LOGGER(__name__).error(f"Premium emoji setup failed: {ex}")
        LOGGER(__name__).info(f"Music Bot Started as {self.name}")

    async def stop(self):
        await super().stop()
