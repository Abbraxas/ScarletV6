from pyrogram.enums import ChatMembersFilter

from config import adminlist
from ScarletV5.utils.database import get_authuser_names
from ScarletV5.utils.formatters import alpha_to_int


async def get_admins(client, chat_id):
    """Cached admin list; khali ho to usi bot se load karo jise command mili."""
    if adminlist.get(chat_id):
        return adminlist[chat_id]
    admins = []
    try:
        async for member in client.get_chat_members(
            chat_id, filter=ChatMembersFilter.ADMINISTRATORS
        ):
            if member.privileges and member.privileges.can_manage_video_chats:
                admins.append(member.user.id)
        for token in await get_authuser_names(chat_id):
            admins.append(await alpha_to_int(token))
    except Exception:
        return admins
    adminlist[chat_id] = admins
    return admins
