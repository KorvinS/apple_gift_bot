import logging
from collections.abc import Iterable

from aiogram import Bot


logger = logging.getLogger(__name__)


async def send_message_to_users(
    bot: Bot,
    user_ids: Iterable[int],
    text: str,
) -> None:
    for user_id in user_ids:
        try:
            await bot.send_message(user_id, text, parse_mode="HTML")
        except Exception:
            logger.exception("Не удалось отправить сообщение пользователю %s", user_id)
