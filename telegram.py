from typing import Any, Optional
from urllib.parse import urlparse

import telebot


def send_message(settings: dict[str, Any], message: str) -> dict[str, int]:
    """Send a message with the configured Telegram bot."""
    token = settings.get("telegram_bot_token")
    chat_id = settings.get("telegram_chat_id")
    if not token or not chat_id:
        raise ValueError("Configure the Telegram bot token and chat ID first.")
    if not message:
        raise ValueError("The Telegram message cannot be empty.")

    bot = telebot.TeleBot(token)
    sent_message = bot.send_message(chat_id, message)
    return {"message_id": sent_message.message_id}


def send_media(
    settings: dict[str, Any],
    photo_urls: Optional[list[str]] = None,
    video_urls: Optional[list[str]] = None,
    caption: str = "",
) -> dict[str, Any]:
    """Send photos and videos, including a mixed photo-video album."""
    token = settings.get("telegram_bot_token")
    chat_id = settings.get("telegram_chat_id")
    if not token or not chat_id:
        raise ValueError("Configure the Telegram bot token and chat ID first.")

    photos = photo_urls or []
    videos = video_urls or []
    media_items = [("photo", url) for url in photos]
    media_items.extend(("video", url) for url in videos)
    if not media_items:
        raise ValueError("Provide at least one photo or video URL.")
    if len(media_items) > 10:
        raise ValueError("A Telegram media album can contain no more than 10 items.")

    for _, media_url in media_items:
        parsed_url = urlparse(media_url)
        if (
            parsed_url.scheme != "https"
            or not parsed_url.hostname
            or parsed_url.username is not None
            or parsed_url.password is not None
        ):
            raise ValueError("Media URLs must be public HTTPS URLs.")

    bot = telebot.TeleBot(token)
    if len(media_items) == 1:
        media_type, media_url = media_items[0]
        if media_type == "photo":
            sent_messages = [bot.send_photo(chat_id, media_url, caption=caption or None)]
        else:
            sent_messages = [bot.send_video(chat_id, media_url, caption=caption or None)]
    else:
        album = []
        for index, (media_type, media_url) in enumerate(media_items):
            item_caption = caption if index == 0 and caption else None
            if media_type == "photo":
                album.append(
                    telebot.types.InputMediaPhoto(media_url, caption=item_caption)
                )
            else:
                album.append(
                    telebot.types.InputMediaVideo(media_url, caption=item_caption)
                )
        sent_messages = bot.send_media_group(chat_id, album)

    return {
        "message_ids": [sent_message.message_id for sent_message in sent_messages],
        "media_count": len(media_items),
    }
