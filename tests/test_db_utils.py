"""
Тесты утилит работы с БД (in-memory SQLite).
"""
from decimal import Decimal

from utils import db_utils


class TestUsers:
    async def test_create_and_get_user(self, session):
        created = await db_utils.create_user(
            session, telegram_id=111, username="bob", first_name="Bob"
        )
        assert created.id is not None
        fetched = await db_utils.get_user_by_telegram_id(session, 111)
        assert fetched.id == created.id
        assert fetched.username == "bob"

    async def test_get_user_missing_returns_none(self, session):
        assert await db_utils.get_user_by_telegram_id(session, 999) is None

    async def test_get_or_create_creates_once(self, session):
        first = await db_utils.get_or_create_user(session, 222, username="a")
        second = await db_utils.get_or_create_user(session, 222, username="ignored")
        assert first.id == second.id
        assert second.username == "a"


class TestOrders:
    async def _user(self, session):
        return await db_utils.create_user(session, telegram_id=1)

    async def test_create_order_generates_id(self, session):
        user = await self._user(session)
        order = await db_utils.create_order(session, user.telegram_id, "RUB", 1000, 1350)
        assert order.order_id
        assert len(order.order_id) == 12
        assert order.order_id == order.order_id.upper()
        assert order.status == "pending"

    async def test_get_order_by_id(self, session):
        user = await self._user(session)
        order = await db_utils.create_order(session, user.telegram_id, "USD", 10, 1200)
        found = await db_utils.get_order_by_id(session, order.order_id)
        assert found.id == order.id

    async def test_get_order_missing_returns_none(self, session):
        assert await db_utils.get_order_by_id(session, "NOPE") is None

    async def test_get_user_orders(self, session):
        user = await self._user(session)
        await db_utils.create_order(session, user.telegram_id, "RUB", 500, 750)
        await db_utils.create_order(session, user.telegram_id, "RUB", 1000, 1350)
        orders = await db_utils.get_user_orders(session, user.telegram_id)
        assert len(orders) == 2

    async def test_update_order_status_to_paid_sets_paid_at(self, session):
        user = await self._user(session)
        order = await db_utils.create_order(session, user.telegram_id, "RUB", 500, 750)
        updated = await db_utils.update_order_status(
            session, order.order_id, "paid", payment_id="PAY1"
        )
        assert updated.status == "paid"
        assert updated.payment_id == "PAY1"
        assert updated.paid_at is not None

    async def test_update_order_status_missing_returns_none(self, session):
        assert await db_utils.update_order_status(session, "NOPE", "paid") is None

    async def test_complete_order_sets_code(self, session):
        user = await self._user(session)
        order = await db_utils.create_order(session, user.telegram_id, "RUB", 500, 750)
        done = await db_utils.complete_order(session, order.order_id, "CODE-123")
        assert done.status == "completed"
        assert done.gift_card_code == "CODE-123"


class TestGiftCards:
    async def test_add_and_get_available_card(self, session):
        await db_utils.add_gift_card(session, "AAA", "RUB", 1000)
        card = await db_utils.get_available_card(session, "RUB", 1000)
        assert card.code == "AAA"
        assert card.is_sold is False

    async def test_get_available_card_none_when_wrong_amount(self, session):
        await db_utils.add_gift_card(session, "AAA", "RUB", 1000)
        assert await db_utils.get_available_card(session, "RUB", 500) is None

    async def test_mark_card_as_sold(self, session):
        card = await db_utils.add_gift_card(session, "BBB", "USD", 10)
        sold = await db_utils.mark_card_as_sold(session, card.id, "ORDER9")
        assert sold.is_sold is True
        assert sold.order_id == "ORDER9"
        assert sold.sold_at is not None
        # проданная карта больше не выдаётся как доступная
        assert await db_utils.get_available_card(session, "USD", 10) is None

    async def test_mark_card_missing_returns_none(self, session):
        assert await db_utils.mark_card_as_sold(session, 12345, "O") is None

    async def test_get_all_cards(self, session):
        await db_utils.add_gift_card(session, "A", "RUB", 1000)
        await db_utils.add_gift_card(session, "B", "USD", 10)
        assert len(await db_utils.get_all_cards(session)) == 2

    async def test_available_cards_count(self, session):
        await db_utils.add_gift_card(session, "A", "RUB", 1000)
        await db_utils.add_gift_card(session, "B", "RUB", 1000)
        sold = await db_utils.add_gift_card(session, "C", "RUB", 1000)
        await db_utils.mark_card_as_sold(session, sold.id, "O")
        assert await db_utils.get_available_cards_count(session, "RUB", 1000) == 2
        assert await db_utils.get_available_cards_count(session, "USD", 10) == 0

    async def test_amount_stored_as_numeric(self, session):
        card = await db_utils.add_gift_card(session, "D", "TRY", 100)
        assert Decimal(str(card.amount)) == Decimal("100")
