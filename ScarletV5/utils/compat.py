"""Small compatibility helpers for different Pyrogram forks.

Different forks (Pyrogram / Pyrofork / Kurigram) name the "disable link preview"
option differently.  Use ``**NO_PREVIEW`` in send_message / reply_text /
edit_text calls instead of the Telethon-only ``link_preview=False``.
"""

try:  # Kurigram / newer forks
    from pyrogram.types import LinkPreviewOptions

    NO_PREVIEW = {"link_preview_options": LinkPreviewOptions(is_disabled=True)}
except Exception:  # older forks
    NO_PREVIEW = {"disable_web_page_preview": True}
