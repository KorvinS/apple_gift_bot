# 🍎 Apple ID Gift Cards Bot

Telegram-бот для продажи подарочных карт App Store & iTunes (Apple ID) с автоматической выдачей кодов после оплаты.

## ✨ Возможности

- 🌍 **Три региона**: Россия (RUB), США (USD), Турция (TRY)
- 💳 **Автоматическая оплата** через ЮKassa
- ⚡ **Мгновенная выдача** кода после оплаты
- 📦 **История заказов** для пользователей
- 🔧 **Админ-панель** для управления
- 🗄 **База данных** SQLite

## 🚀 Быстрый старт

### 1. Клонирование и установка

```bash
cd apple_gift_bot
pip install -r requirements.txt
```

### 2. Настройка

Скопируйте файл `.env.example` в `.env`:

```bash
cp .env.example .env
```

Отредактируйте `.env`:

```env
# Обязательно:
BOT_TOKEN=your_bot_token_from_botfather
ADMIN_IDS=your_telegram_id

# Для приёма платежей:
YOOKASSA_SHOP_ID=your_shop_id
YOOKASSA_SECRET_KEY=your_secret_key

# Опционально:
SUPPORT_URL=https://t.me/your_support
```

### 3. Получение токена бота

1. Напишите [@BotFather](https://t.me/BotFather)
2. Создайте нового бота: `/newbot`
3. Скопируйте токен в `BOT_TOKEN`

### 4. Настройка ЮKassa (для приёма платежей)

1. Зарегистрируйтесь на [yookassa.ru](https://yookassa.ru)
2. Получите `shopId` и `secretKey`
3. Укажите их в `.env`
4. Настройте webhook для уведомлений (опционально)

### 5. Запуск

```bash
cd bot
python bot.py
```

## 📋 Команды

### Для пользователей:

| Команда | Описание |
|---------|----------|
| `/start` | Главное меню |

### Для администраторов:

| Команда | Описание | Пример |
|---------|----------|--------|
| `/admin` | Админ-панель | - |
| `/addcard` | Добавить карту | `/addcard RUB 1000 XXXX-XXXX-XXXX` |
| `/stats` | Статистика | - |
| `/checkcards` | Проверить наличие | - |
| `/orders` | Последние заказы | - |
| `/manualpay` | Ручная выдача | `/manualpay ABC123 XXXX-XXXX` |

## 🗂 Структура проекта

```
apple_gift_bot/
├── bot/
│   ├── bot.py              # Точка входа
│   ├── middleware.py       # Middleware для БД
│   └── __init__.py
├── config/
│   └── settings.py         # Настройки и конфигурация
├── database/
│   ├── database.py         # Подключение к БД
│   └── __init__.py
├── handlers/
│   ├── user_handlers.py    # Обработчики пользователя
│   ├── admin_handlers.py   # Обработчики админа
│   └── __init__.py
├── keyboards/
│   └── main_keyboard.py    # Клавиатуры
├── models/
│   ├── user.py             # Модель пользователя
│   ├── order.py            # Модель заказа
│   ├── gift_card.py        # Модель подарочной карты
│   └── __init__.py
├── utils/
│   ├── db_utils.py         # Работа с БД
│   └── payment.py          # Платёжная система
├── .env.example            # Пример переменных окружения
├── requirements.txt        # Зависимости
└── README.md               # Этот файл
```

## 💰 Номиналы и цены

### 🇷🇺 Россия (RUB)

| Номинал | Цена |
|---------|------|
| 500 ₽ | 750 ₽ |
| 1000 ₽ | 1350 ₽ |
| 2000 ₽ | 2690 ₽ |
| 3000 ₽ | 3990 ₽ |
| 5000 ₽ | 6390 ₽ |
| ... | ... |

### 🇺🇸 США (USD)

| Номинал | Цена |
|---------|------|
| $5 | 650 ₽ |
| $10 | 1200 ₽ |
| $25 | 2850 ₽ |
| $50 | 5500 ₽ |
| $100 | 10500 ₽ |

### 🇹🇷 Турция (TRY)

| Номинал | Цена |
|---------|------|
| 25 ₺ | 150 ₽ |
| 50 ₺ | 280 ₽ |
| 100 ₺ | 520 ₽ |
| 250 ₺ | 1200 ₽ |
| 500 ₺ | 2300 ₽ |

## 🔧 Добавление карт

Перед началом продаж необходимо добавить подарочные карты в базу:

```
/addcard RUB 1000 XXXX-XXXX-XXXX-XXXX
/addcard USD 10 YYYY-YYYY-YYYY-YYYY
/addcard TRY 100 ZZZZ-ZZZZ-ZZZZ-ZZZZ
```

## 🧪 Тестирование без ЮKassa

Если у вас нет аккаунта ЮKassa, бот автоматически переключится на тестовый режим. Для симуляции успешной оплаты используйте:

```python
from utils.payment import PaymentMock

# В коде обработчика
await PaymentMock.simulate_payment_success(payment_id)
```

## 📝 Лицензия

MIT License

## 🤝 Поддержка

По вопросам и предложениям обращайтесь в поддержку.
