"""
Обработчики команд пользователя
"""
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import MESSAGES, GIFT_CARDS, settings
from keyboards import (
    get_main_keyboard,
    get_regions_keyboard,
    get_amounts_keyboard,
    get_confirm_keyboard,
    get_payment_keyboard,
    get_back_to_main_keyboard,
    get_support_keyboard
)
from utils import (
    get_or_create_user,
    create_order,
    get_order_by_id,
    get_user_orders,
    update_order_status,
    complete_order,
    get_available_card,
    mark_card_as_sold
)
from utils.payment import create_payment_func, check_payment_func

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession):
    """Обработчик команды /start"""
    # Создаём или получаем пользователя
    user = await get_or_create_user(
        session=session,
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )
    
    welcome_text = MESSAGES["welcome"].format(bot_name=settings.BOT_NAME)
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "main_menu")
async def main_menu(callback: CallbackQuery):
    """Возврат в главное меню"""
    await callback.message.edit_text(
        MESSAGES["welcome"].format(bot_name=settings.BOT_NAME),
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "buy_card")
async def buy_card(callback: CallbackQuery):
    """Начало покупки карты - выбор региона"""
    await callback.message.edit_text(
        MESSAGES["select_region"],
        reply_markup=get_regions_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("region:"))
async def select_region(callback: CallbackQuery):
    """Выбор региона - показ номиналов"""
    region = callback.data.split(":")[1]
    region_name = GIFT_CARDS.get(region, {}).get("name", region)
    
    await callback.message.edit_text(
        MESSAGES["select_amount"].format(region=region_name),
        reply_markup=get_amounts_keyboard(region),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("amount:"))
async def select_amount(callback: CallbackQuery, session: AsyncSession):
    """Выбор номинала - создание заказа"""
    parts = callback.data.split(":")
    if len(parts) != 3:
        await callback.answer("❌ Некорректный запрос", show_alert=True)
        return
    _, region, amount_raw = parts
    try:
        amount = float(amount_raw)
    except ValueError:
        await callback.answer("❌ Некорректный номинал", show_alert=True)
        return
    
    # Получаем цену
    card_data = GIFT_CARDS.get(region, {}).get("cards", {}).get(amount)
    if not card_data:
        await callback.answer("❌ Ошибка: карта не найдена", show_alert=True)
        return
    
    price = card_data["price"]
    region_name = GIFT_CARDS.get(region, {}).get("name", region)
    
    # Проверяем наличие карт
    available_card = await get_available_card(session, region, amount)
    if not available_card:
        await callback.answer(
            "❌ К сожалению, данный номинал временно отсутствует. "
            "Пожалуйста, выберите другой или обратитесь в поддержку.",
            show_alert=True
        )
        return
    
    # Создаём заказ
    order = await create_order(
        session=session,
        user_id=callback.from_user.id,
        region=region,
        amount=amount,
        price=price
    )
    
    # Показываем подтверждение
    confirm_text = MESSAGES["confirm_order"].format(
        region=region_name,
        amount=card_data["name"],
        price=price
    )
    
    await callback.message.edit_text(
        confirm_text,
        reply_markup=get_confirm_keyboard(order.order_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("pay:"))
async def process_payment(callback: CallbackQuery, session: AsyncSession):
    """Обработка оплаты"""
    order_id = callback.data.split(":")[1]
    order = await get_order_by_id(session, order_id)
    
    if not order:
        await callback.answer("❌ Заказ не найден", show_alert=True)
        return
    
    if order.user_id != callback.from_user.id:
        await callback.answer("❌ Это не ваш заказ", show_alert=True)
        return
    
    # Создаём платёж
    payment_data = await create_payment_func(
        amount=float(order.price),
        order_id=order_id,
        description=f"Подарочная карта {order.region} {order.amount}"
    )
    
    if not payment_data:
        await callback.answer(
            "❌ Ошибка создания платежа. Попробуйте позже.",
            show_alert=True
        )
        return
    
    # Обновляем заказ
    await update_order_status(
        session=session,
        order_id=order_id,
        status="waiting_payment",
        payment_id=payment_data["payment_id"]
    )
    
    # Отправляем ссылку на оплату
    await callback.message.edit_text(
        f"💳 <b>Оплата заказа #{order_id}</b>\n\n",
        f"Сумма к оплате: <b>{order.price} ₽</b>\n\n",
        f"Нажмите кнопку ниже для перехода к оплате. ",
        f"После оплаты нажмите Проверить оплату.", # pyright: ignore[reportArgumentType]
        reply_markup=get_payment_keyboard(payment_data["confirmation_url"], order_id),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("check:"))
async def check_payment(callback: CallbackQuery, session: AsyncSession, bot: Bot):
    """Проверка статуса платежа"""
    order_id = callback.data.split(":")[1]
    order = await get_order_by_id(session, order_id)
    
    if not order:
        await callback.answer("❌ Заказ не найден", show_alert=True)
        return
    
    if not order.payment_id:
        await callback.answer("❌ Платёж не найден", show_alert=True)
        return
    
    # Проверяем статус платежа
    payment_info = await check_payment_func(order.payment_id)
    
    if not payment_info:
        await callback.answer(
            "❌ Ошибка проверки платежа. Попробуйте позже.",
            show_alert=True
        )
        return
    
    if payment_info.get("status") == "succeeded" or payment_info.get("paid"):
        # Платёж успешен - выдаём код
        if order.status != "completed":
            # Получаем доступную карту
            card = await get_available_card(session, order.region, order.amount)
            
            if card:
                # Отмечаем карту как проданную
                await mark_card_as_sold(session, card.id, order_id)
                
                # Завершаем заказ
                await complete_order(session, order_id, card.code)
                
                # Отправляем код пользователю
                success_text = MESSAGES["payment_success"].format(code=card.code)
                
                await callback.message.edit_text(
                    success_text,
                    reply_markup=get_back_to_main_keyboard(),
                    parse_mode="HTML"
                )
                
                # Уведомляем администратора
                for admin_id in settings.admin_ids_list:
                    try:
                        await bot.send_message(
                            admin_id,
                            f"✅ <b>Новая продажа!</b>\n\n"
                            f"Заказ: #{order_id}\n"
                            f"Пользователь: @{callback.from_user.username or callback.from_user.id}\n"
                            f"Сумма: {order.price} ₽",
                            parse_mode="HTML"
                        )
                    except Exception as e:
                        print(f"Ошибка отправки уведомления админу: {e}")
            else:
                # Карты закончились - отправляем в поддержку
                await callback.message.edit_text(
                    f"⚠️ <b>Оплата прошла успешно!</b>\n\n"
                    f"Ваш заказ #{order_id} оплачен. "
                    f"Код будет отправлен вам в ближайшее время службой поддержки.",
                    reply_markup=get_support_keyboard(settings.SUPPORT_URL),
                    parse_mode="HTML"
                )
                
                # Уведомляем администратора о необходимости выдачи кода
                for admin_id in settings.admin_ids_list:
                    try:
                        await bot.send_message(
                            admin_id,
                            f"⚠️ <b>Требуется выдача кода!</b>\n\n"
                            f"Заказ: #{order_id}\n"
                            f"Регион: {order.region}\n"
                            f"Номинал: {order.amount}\n"
                            f"Пользователь: @{callback.from_user.username or callback.from_user.id}",
                            parse_mode="HTML"
                        )
                    except Exception as e:
                        print(f"Ошибка отправки уведомления админу: {e}")
        else:
            # Заказ уже завершён - показываем код снова
            success_text = MESSAGES["payment_success"].format(code=order.gift_card_code)
            await callback.message.edit_text(
                success_text,
                reply_markup=get_back_to_main_keyboard(),
                parse_mode="HTML"
            )
    else:
        await callback.answer(
            f"⏳ Платёж ещё не завершён. Статус: {payment_info.get('status', 'unknown')}",
            show_alert=True
        )


@router.callback_query(F.data.startswith("cancel:"))
async def cancel_order(callback: CallbackQuery, session: AsyncSession):
    """Отмена заказа"""
    order_id = callback.data.split(":")[1]
    order = await get_order_by_id(session, order_id)
    
    if order and order.user_id == callback.from_user.id:
        await update_order_status(session, order_id, "cancelled")
    
    await callback.message.edit_text(
        "❌ Заказ отменён.",
        reply_markup=get_back_to_main_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "my_orders")
async def my_orders(callback: CallbackQuery, session: AsyncSession):
    """Показать историю заказов"""
    orders = await get_user_orders(session, callback.from_user.id)
    
    if not orders:
        await callback.message.edit_text(
            MESSAGES["no_orders"],
            reply_markup=get_back_to_main_keyboard()
        )
        await callback.answer()
        return
    
    orders_text = MESSAGES["my_orders"] + "\n"
    
    for order in orders[:10]:  # Показываем последние 10 заказов
        status_emoji = {
            "pending": "⏳",
            "waiting_payment": "💳",
            "paid": "✅",
            "completed": "🎁",
            "cancelled": "❌"
        }.get(order.status, "❓")
        
        region_name = GIFT_CARDS.get(order.region, {}).get("name", order.region)
        
        orders_text += (
            f"\n{status_emoji} <b>Заказ #{order.order_id}</b>\n"
            f"📍 {region_name} — {order.amount}\n"
            f"💰 {order.price} ₽\n"
        )
        
        if order.status == "completed" and order.gift_card_code:
            orders_text += f"🎁 Код: <code>{order.gift_card_code}</code>\n"
    
    await callback.message.edit_text(
        orders_text,
        reply_markup=get_back_to_main_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "support")
async def support(callback: CallbackQuery):
    """Показать контакты поддержки"""
    await callback.message.edit_text(
        MESSAGES["support"].format(support_url=settings.SUPPORT_URL),
        reply_markup=get_support_keyboard(settings.SUPPORT_URL),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "help")
async def help_command(callback: CallbackQuery):
    """Показать справку"""
    help_text = """
❓ <b>Помощь</b>

<b>Как купить подарочную карту:</b>
1. Нажмите "🛒 Купить карту"
2. Выберите регион (🇷🇺 Россия, 🇺🇸 США, 🇹🇷 Турция)
3. Выберите нужный номинал
4. Оплатите заказ
5. Получите код мгновенно!

<b>Как активировать код:</b>
1. Откройте App Store на устройстве
2. Нажмите на аватар в правом верхнем углу
3. Выберите "Погасить подарочную карту или код"
4. Введите полученный код

<b>Есть вопросы?</b>
Обратитесь в поддержку — мы всегда поможем!
"""
    
    await callback.message.edit_text(
        help_text,
        reply_markup=get_back_to_main_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()
