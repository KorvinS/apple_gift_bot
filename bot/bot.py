"""
Основной файл бота
"""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode

from config.settings import settings
from database import init_db
from handlers import user_router, admin_router
from bot.middleware import DatabaseMiddleware, CallbackDatabaseMiddleware

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Главная функция запуска бота"""

    # Проверка обязательной конфигурации
    if not settings.BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN не задан. Укажите его в .env или переменных окружения."
        )
    if not settings.admin_ids_list:
        logger.warning(
            "ADMIN_IDS не заданы — админ-команды недоступны никому."
        )

    # Инициализация базы данных
    logger.info("Инициализация базы данных...")
    await init_db()
    logger.info("База данных инициализирована")
    
    # Создание бота и диспетчера
    bot = Bot(token=settings.BOT_TOKEN, parse_mode=ParseMode.HTML)
    dp = Dispatcher()
    
    # Регистрация middleware
    dp.message.middleware(DatabaseMiddleware())
    dp.callback_query.middleware(CallbackDatabaseMiddleware())
    
    # Регистрация роутеров
    dp.include_router(user_router)
    dp.include_router(admin_router)
    
    # Удаление вебхука и запуск polling
    logger.info("Запуск бота...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен")
    except Exception as e:
        logger.error(f"Ошибка: {e}")
