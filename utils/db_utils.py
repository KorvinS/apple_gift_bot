"""
Утилиты для работы с базой данных
"""
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from models import User, Order, GiftCard
from typing import Optional, List
import uuid
from datetime import datetime


async def _commit_and_refresh(session: AsyncSession, instance) -> None:
    await session.commit()
    await session.refresh(instance)


# ============ USERS ============

async def get_user_by_telegram_id(session: AsyncSession, telegram_id: int) -> Optional[User]:
    """Получить пользователя по Telegram ID"""
    result = await session.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    return result.scalar_one_or_none()


async def create_user(
    session: AsyncSession, 
    telegram_id: int, 
    username: str = None, 
    first_name: str = None, 
    last_name: str = None
) -> User:
    """Создать нового пользователя"""
    user = User(
        telegram_id=telegram_id,
        username=username,
        first_name=first_name,
        last_name=last_name
    )
    session.add(user)
    await _commit_and_refresh(session, user)
    return user


async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    username: str = None,
    first_name: str = None,
    last_name: str = None
) -> User:
    """Получить или создать пользователя"""
    user = await get_user_by_telegram_id(session, telegram_id)
    if not user:
        user = await create_user(session, telegram_id, username, first_name, last_name)
    return user


# ============ ORDERS ============

async def create_order(
    session: AsyncSession,
    user_id: int,
    region: str,
    amount: float,
    price: float
) -> Order:
    """Создать новый заказ"""
    order_id = str(uuid.uuid4())[:12].upper()
    
    order = Order(
        order_id=order_id,
        user_id=user_id,
        region=region,
        amount=amount,
        price=price,
        status="pending"
    )
    session.add(order)
    await _commit_and_refresh(session, order)
    return order


async def get_order_by_id(session: AsyncSession, order_id: str) -> Optional[Order]:
    """Получить заказ по ID"""
    result = await session.execute(
        select(Order).where(Order.order_id == order_id)
    )
    return result.scalar_one_or_none()


async def get_user_orders(session: AsyncSession, user_id: int) -> List[Order]:
    """Получить все заказы пользователя"""
    result = await session.execute(
        select(Order)
        .where(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
    )
    return result.scalars().all()


async def update_order_status(
    session: AsyncSession,
    order_id: str,
    status: str,
    payment_id: str = None
) -> Optional[Order]:
    """Обновить статус заказа"""
    order = await get_order_by_id(session, order_id)
    if order:
        order.status = status
        if payment_id:
            order.payment_id = payment_id
        if status == "paid":
            order.paid_at = datetime.now()
        await _commit_and_refresh(session, order)
    return order


async def complete_order(
    session: AsyncSession,
    order_id: str,
    gift_card_code: str
) -> Optional[Order]:
    """Завершить заказ и выдать код"""
    order = await get_order_by_id(session, order_id)
    if order:
        order.status = "completed"
        order.gift_card_code = gift_card_code
        await _commit_and_refresh(session, order)
    return order


# ============ GIFT CARDS ============

async def add_gift_card(
    session: AsyncSession,
    code: str,
    region: str,
    amount: float
) -> GiftCard:
    """Добавить новую подарочную карту в базу"""
    card = GiftCard(
        code=code,
        region=region,
        amount=amount,
        is_sold=False
    )
    session.add(card)
    await _commit_and_refresh(session, card)
    return card


async def get_available_card(
    session: AsyncSession,
    region: str,
    amount: float
) -> Optional[GiftCard]:
    """Получить доступную карту по региону и номиналу"""
    result = await session.execute(
        select(GiftCard).where(
            and_(
                GiftCard.region == region,
                GiftCard.amount == amount,
                GiftCard.is_sold.is_(False)
            )
        )
    )
    return result.scalar_one_or_none()


async def mark_card_as_sold(
    session: AsyncSession,
    card_id: int,
    order_id: str
) -> Optional[GiftCard]:
    """Отметить карту как проданную"""
    result = await session.execute(
        select(GiftCard).where(GiftCard.id == card_id)
    )
    card = result.scalar_one_or_none()
    if card:
        card.is_sold = True
        card.order_id = order_id
        card.sold_at = datetime.now()
        await _commit_and_refresh(session, card)
    return card


async def get_all_cards(session: AsyncSession) -> List[GiftCard]:
    """Получить все карты"""
    result = await session.execute(select(GiftCard))
    return result.scalars().all()


async def get_available_cards_count(
    session: AsyncSession,
    region: str,
    amount: float
) -> int:
    """Получить количество доступных карт"""
    result = await session.execute(
        select(GiftCard).where(
            and_(
                GiftCard.region == region,
                GiftCard.amount == amount,
                GiftCard.is_sold.is_(False)
            )
        )
    )
    return len(result.scalars().all())
