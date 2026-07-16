"""
Тесты моделей: значения по умолчанию и __repr__.
"""
from models import User, Order, GiftCard


class TestUserModel:
    async def test_defaults_after_persist(self, session):
        user = User(telegram_id=42, username="neo")
        session.add(user)
        await session.commit()
        await session.refresh(user)
        assert user.id is not None
        assert user.is_active is True
        assert user.is_admin is False

    def test_repr(self):
        assert repr(User(telegram_id=42, username="neo")) == "<User 42 - neo>"


class TestOrderModel:
    async def test_default_status(self, session):
        session.add(User(telegram_id=7))
        await session.commit()
        order = Order(order_id="ABC", user_id=7, region="RUB", amount=1000, price=1350)
        session.add(order)
        await session.commit()
        await session.refresh(order)
        assert order.status == "pending"

    def test_repr(self):
        order = Order(order_id="ABC", user_id=1, region="RUB", amount=1, price=1)
        order.status = "paid"
        assert repr(order) == "<Order ABC - paid>"


class TestGiftCardModel:
    async def test_default_is_sold(self, session):
        card = GiftCard(code="Z", region="USD", amount=10)
        session.add(card)
        await session.commit()
        await session.refresh(card)
        assert card.is_sold is False

    def test_repr_available(self):
        assert repr(GiftCard(code="Z", region="USD", amount=10)) == "<GiftCard USD 10 - available>"

    def test_repr_sold(self):
        card = GiftCard(code="Z", region="USD", amount=10)
        card.is_sold = True
        assert repr(card) == "<GiftCard USD 10 - sold>"
