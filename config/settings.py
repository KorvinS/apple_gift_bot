"""
Конфигурация бота для продажи подарочных карт Apple ID
"""
from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List


class Settings(BaseSettings):
    # Telegram Bot
    BOT_TOKEN: str = "YOUR_BOT_TOKEN_HERE"
    ADMIN_IDS: str = "123456789"  # ID администраторов через запятую
    
    # Database
    DATABASE_URL: str = "sqlite:///database/bot.db"
    
    # Payment - ЮKassa (для примера, можно заменить на другую систему)
    YOOKASSA_SHOP_ID: str = ""
    YOOKASSA_SECRET_KEY: str = ""
    
    # Bot Info
    BOT_NAME: str = "AppleID Gift Cards"
    BOT_USERNAME: str = "@your_bot_username"
    SUPPORT_URL: str = "https://t.me/support_username"
    
    # Gift Card Settings
    CURRENCY_RUB: str = "RUB"
    CURRENCY_USD: str = "USD"
    CURRENCY_TRY: str = "TRY"
    
    @property
    def admin_ids_list(self) -> List[int]:
        """Преобразует строку ADMIN_IDS в список целых чисел"""
        if not self.ADMIN_IDS:
            return []
        try:
            return [int(x.strip()) for x in self.ADMIN_IDS.split(",") if x.strip()]
        except ValueError:
            return []
    
    class Config:
        env_file = ".env"


settings = Settings()

# Номиналы подарочных карт с ценами
GIFT_CARDS = {
    "RUB": {
        "name": "🇷🇺 Россия (RUB)",
        "cards": {
            500: {"price": 750, "name": "500 ₽"},
            1000: {"price": 1350, "name": "1000 ₽"},
            2000: {"price": 2690, "name": "2000 ₽"},
            3000: {"price": 3990, "name": "3000 ₽"},
            4000: {"price": 5190, "name": "4000 ₽"},
            5000: {"price": 6390, "name": "5000 ₽"},
            6000: {"price": 7590, "name": "6000 ₽"},
            7000: {"price": 8790, "name": "7000 ₽"},
            8000: {"price": 9990, "name": "8000 ₽"},
            9000: {"price": 11190, "name": "9000 ₽"},
        }
    },
    "USD": {
        "name": "🇺🇸 США (USD)",
        "cards": {
            5: {"price": 650, "name": "$5"},
            10: {"price": 1200, "name": "$10"},
            15: {"price": 1750, "name": "$15"},
            25: {"price": 2850, "name": "$25"},
            50: {"price": 5500, "name": "$50"},
            100: {"price": 10500, "name": "$100"},
        }
    },
    "TRY": {
        "name": "🇹🇷 Турция (TRY)",
        "cards": {
            25: {"price": 150, "name": "25 ₺"},
            50: {"price": 280, "name": "50 ₺"},
            100: {"price": 520, "name": "100 ₺"},
            250: {"price": 1200, "name": "250 ₺"},
            500: {"price": 2300, "name": "500 ₺"},
            1000: {"price": 4400, "name": "1000 ₺"},
        }
    }
}

# Тексты сообщений
MESSAGES = {
    "welcome": """
👋 Добро пожаловать в <b>{bot_name}</b>!

🎁 Здесь вы можете купить подарочные карты App Store & iTunes для пополнения баланса Apple ID.

📍 Доступные регионы:
🇷🇺 Россия (RUB)
🇺🇸 США (USD)  
🇹🇷 Турция (TRY)

⚡️ Оплата и получение кода — прямо в Telegram
⏱ Код приходит в течение минуты после оплаты

👇 Выберите действие:
""",
    "select_region": """
🌍 Выберите регион подарочной карты:

🇷🇺 <b>Россия (RUB)</b> — для российских Apple ID
🇺🇸 <b>США (USD)</b> — для американских Apple ID
🇹🇷 <b>Турция (TRY)</b> — для турецких Apple ID
""",
    "select_amount": """
💳 Выберите номинал карты для региона <b>{region}</b>:

ℹ️ После оплаты вы получите код активации мгновенно
""",
    "confirm_order": """
🛒 <b>Подтверждение заказа</b>

📍 Регион: <b>{region}</b>
💳 Номинал: <b>{amount}</b>
💰 Стоимость: <b>{price} ₽</b>

✅ Подтвердите заказ для перехода к оплате
""",
    "payment_success": """
✅ <b>Оплата прошла успешно!</b>

🎁 Ваш код подарочной карты:

<code>{code}</code>

📋 <b>Как активировать:</b>
1. Откройте App Store
2. Нажмите на аватар в правом верхнем углу
3. Выберите "Погасить подарочную карту или код"
4. Введите код выше

💾 Код также сохранён в разделе "Мои покупки"
""",
    "support": """
📞 <b>Служба поддержки</b>

Если у вас возникли вопросы или проблемы с активацией кода, напишите нам:
👉 {support_url}

⏰ Время ответа: от нескольких минут до 2 часов
""",
    "my_orders": """
📦 <b>Мои покупки</b>

Здесь отображаются все ваши заказы:
""",
    "no_orders": """
📭 У вас пока нет заказов.

Чтобы сделать покупку, нажмите "🛒 Купить карту"
"""
}
