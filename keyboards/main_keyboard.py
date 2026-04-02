"""
Основные клавиатуры бота
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config.settings import GIFT_CARDS


def get_main_keyboard() -> InlineKeyboardMarkup:
    """Главное меню"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="🛒 Купить карту", callback_data="buy_card"),
    )
    builder.row(
        InlineKeyboardButton(text="📦 Мои покупки", callback_data="my_orders"),
        InlineKeyboardButton(text="❓ Помощь", callback_data="help")
    )
    builder.row(
        InlineKeyboardButton(text="📞 Поддержка", callback_data="support"),
    )
    
    return builder.as_markup()


def get_regions_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора региона"""
    builder = InlineKeyboardBuilder()
    
    for code, data in GIFT_CARDS.items():
        builder.row(
            InlineKeyboardButton(text=data["name"], callback_data=f"region:{code}")
        )
    
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="main_menu")
    )
    
    return builder.as_markup()


def get_amounts_keyboard(region: str) -> InlineKeyboardMarkup:
    """Клавиатура выбора номинала"""
    builder = InlineKeyboardBuilder()
    
    cards = GIFT_CARDS.get(region, {}).get("cards", {})
    
    # Создаём ряды по 2 кнопки
    buttons = []
    for amount, data in cards.items():
        btn_text = f"{data['name']} — {data['price']} ₽"
        buttons.append(
            InlineKeyboardButton(text=btn_text, callback_data=f"amount:{region}:{amount}")
        )
    
    # Группируем по 2 кнопки в ряд
    for i in range(0, len(buttons), 2):
        row_buttons = buttons[i:i+2]
        builder.row(*row_buttons)
    
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="buy_card")
    )
    
    return builder.as_markup()


def get_confirm_keyboard(order_id: str) -> InlineKeyboardMarkup:
    """Клавиатура подтверждения заказа"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="✅ Оплатить", callback_data=f"pay:{order_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="❌ Отменить", callback_data=f"cancel:{order_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="buy_card")
    )
    
    return builder.as_markup()


def get_payment_keyboard(payment_url: str, order_id: str) -> InlineKeyboardMarkup:
    """Клавиатура оплаты"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="💳 Перейти к оплате", url=payment_url),
    )
    builder.row(
        InlineKeyboardButton(text="🔄 Проверить оплату", callback_data=f"check:{order_id}"),
    )
    builder.row(
        InlineKeyboardButton(text="❌ Отменить заказ", callback_data=f"cancel:{order_id}"),
    )
    
    return builder.as_markup()


def get_back_to_main_keyboard() -> InlineKeyboardMarkup:
    """Кнопка возврата в главное меню"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="◀️ В главное меню", callback_data="main_menu")
    )
    
    return builder.as_markup()


def get_support_keyboard(support_url: str) -> InlineKeyboardMarkup:
    """Клавиатура поддержки"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="💬 Написать в поддержку", url=support_url)
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="main_menu")
    )
    
    return builder.as_markup()
