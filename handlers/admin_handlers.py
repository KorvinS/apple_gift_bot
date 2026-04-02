"""
Обработчики команд администратора
"""
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import settings, GIFT_CARDS
from utils import (
    add_gift_card,
    get_all_cards,
    get_available_cards_count,
    get_order_by_id,
    complete_order
)

router = Router()


def is_admin(user_id: int) -> bool:
    """Проверка, является ли пользователь администратором"""
    return user_id in settings.admin_ids_list


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Админ-панель"""
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет доступа к этой команде.")
        return
    
    admin_text = """
🔧 <b>Админ-панель</b>

<b>Доступные команды:</b>

/addcard [регион] [номинал] [код]
Добавить новую подарочную карту
Пример: <code>/addcard RUB 1000 XXXX-XXXX-XXXX-XXXX</code>

/stats
Показать статистику

/checkcards
Проверить наличие карт

/orders
Показать последние заказы

/manualpay [order_id] [код]
Ручная выдача кода после оплаты
"""
    
    await message.answer(admin_text, parse_mode="HTML")


@router.message(Command("addcard"))
async def cmd_add_card(message: Message, session: AsyncSession):
    """Добавить подарочную карту"""
    if not is_admin(message.from_user.id):
        return
    
    # Парсим аргументы
    args = message.text.split()[1:]
    
    if len(args) < 3:
        await message.answer(
            "❌ Неверный формат. Используйте:\n"
            "<code>/addcard [регион] [номинал] [код]</code>\n\n"
            "Пример: <code>/addcard RUB 1000 XXXX-XXXX-XXXX-XXXX</code>",
            parse_mode="HTML"
        )
        return
    
    region = args[0].upper()
    try:
        amount = float(args[1])
    except ValueError:
        await message.answer("❌ Номинал должен быть числом")
        return
    
    code = " ".join(args[2:])  # Код может содержать пробелы
    
    # Проверяем регион
    if region not in GIFT_CARDS:
        await message.answer(
            f"❌ Неверный регион. Доступные: {', '.join(GIFT_CARDS.keys())}"
        )
        return
    
    # Проверяем номинал
    if amount not in GIFT_CARDS[region]["cards"]:
        available = ", ".join([str(k) for k in GIFT_CARDS[region]["cards"].keys()])
        await message.answer(
            f"❌ Неверный номинал для {region}. Доступные: {available}"
        )
        return
    
    # Добавляем карту
    try:
        card = await add_gift_card(session, code, region, amount)
        await message.answer(
            f"✅ <b>Карта успешно добавлена!</b>\n\n"
            f"ID: <code>{card.id}</code>\n"
            f"Регион: {region}\n"
            f"Номинал: {amount}\n"
            f"Код: <code>{code}</code>",
            parse_mode="HTML"
        )
    except Exception as e:
        await message.answer(f"❌ Ошибка добавления карты: {e}")


@router.message(Command("stats"))
async def cmd_stats(message: Message, session: AsyncSession):
    """Показать статистику"""
    if not is_admin(message.from_user.id):
        return
    
    from utils import get_user_by_telegram_id
    from sqlalchemy import func, select
    from models import User, Order
    
    # Получаем статистику
    result = await session.execute(select(func.count()).select_from(User))
    total_users = result.scalar()
    
    result = await session.execute(select(func.count()).select_from(Order))
    total_orders = result.scalar()
    
    result = await session.execute(
        select(func.count()).select_from(Order).where(Order.status == "completed")
    )
    completed_orders = result.scalar()
    
    result = await session.execute(
        select(func.sum(Order.price)).where(Order.status == "completed")
    )
    total_revenue = result.scalar() or 0
    
    stats_text = f"""
📊 <b>Статистика бота</b>

👥 Пользователей: <b>{total_users}</b>
📦 Всего заказов: <b>{total_orders}</b>
✅ Выполнено заказов: <b>{completed_orders}</b>
💰 Общая выручка: <b>{total_revenue} ₽</b>
"""
    
    await message.answer(stats_text, parse_mode="HTML")


@router.message(Command("checkcards"))
async def cmd_check_cards(message: Message, session: AsyncSession):
    """Проверить наличие карт"""
    if not is_admin(message.from_user.id):
        return
    
    cards_text = "📦 <b>Наличие подарочных карт:</b>\n\n"
    
    for region_code, region_data in GIFT_CARDS.items():
        cards_text += f"<b>{region_data['name']}</b>\n"
        
        for amount in region_data["cards"].keys():
            count = await get_available_cards_count(session, region_code, amount)
            status = "✅" if count > 0 else "❌"
            cards_text += f"  {status} {amount}: <b>{count} шт.</b>\n"
        
        cards_text += "\n"
    
    await message.answer(cards_text, parse_mode="HTML")


@router.message(Command("orders"))
async def cmd_orders(message: Message, session: AsyncSession):
    """Показать последние заказы"""
    if not is_admin(message.from_user.id):
        return
    
    from sqlalchemy import select
    from models import Order
    
    result = await session.execute(
        select(Order).order_by(Order.created_at.desc()).limit(10)
    )
    orders = result.scalars().all()
    
    if not orders:
        await message.answer("📭 Заказов пока нет.")
        return
    
    orders_text = "📦 <b>Последние заказы:</b>\n\n"
    
    for order in orders:
        status_emoji = {
            "pending": "⏳",
            "waiting_payment": "💳",
            "paid": "✅",
            "completed": "🎁",
            "cancelled": "❌"
        }.get(order.status, "❓")
        
        orders_text += (
            f"{status_emoji} <b>#{order.order_id}</b>\n"
            f"👤 User: <code>{order.user_id}</code>\n"
            f"📍 {order.region} — {order.amount}\n"
            f"💰 {order.price} ₽\n"
            f"📅 {order.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
        )
    
    await message.answer(orders_text, parse_mode="HTML")


@router.message(Command("manualpay"))
async def cmd_manual_pay(message: Message, session: AsyncSession):
    """Ручная выдаска кода после оплаты"""
    if not is_admin(message.from_user.id):
        return
    
    args = message.text.split()[1:]
    
    if len(args) < 2:
        await message.answer(
            "❌ Неверный формат. Используйте:\n"
            "<code>/manualpay [order_id] [код]</code>\n\n"
            "Пример: <code>/manualpay ABC123 XXXX-XXXX-XXXX-XXXX</code>",
            parse_mode="HTML"
        )
        return
    
    order_id = args[0]
    code = " ".join(args[1:])
    
    order = await get_order_by_id(session, order_id)
    
    if not order:
        await message.answer(f"❌ Заказ #{order_id} не найден")
        return
    
    if order.status == "completed":
        await message.answer(f"⚠️ Заказ #{order_id} уже завершён")
        return
    
    # Завершаем заказ
    await complete_order(session, order_id, code)
    
    # Отправляем код пользователю
    from aiogram import Bot
    from config.settings import MESSAGES
    from keyboards import get_back_to_main_keyboard
    
    bot = Bot.get_current()
    
    try:
        await bot.send_message(
            order.user_id,
            MESSAGES["payment_success"].format(code=code),
            reply_markup=get_back_to_main_keyboard(),
            parse_mode="HTML"
        )
        await message.answer(
            f"✅ Код успешно отправлен пользователю <code>{order.user_id}</code>",
            parse_mode="HTML"
        )
    except Exception as e:
        await message.answer(
            f"⚠️ Заказ #{order_id} завершён, но не удалось отправить сообщение пользователю: {e}\n\n"
            f"Код: <code>{code}</code>",
            parse_mode="HTML"
        )
