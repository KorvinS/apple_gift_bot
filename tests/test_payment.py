"""
Тесты заглушки платёжной системы PaymentMock.
"""
import uuid

import pytest

from utils.payment import PaymentMock


@pytest.fixture(autouse=True)
def clear_payments():
    PaymentMock._payments.clear()
    yield
    PaymentMock._payments.clear()


class TestCreatePaymentMock:
    async def test_returns_expected_fields(self):
        payment = await PaymentMock.create_payment_mock(1350.0, "ORDER1")
        assert payment["order_id"] == "ORDER1"
        assert payment["amount"] == 1350.0
        assert payment["status"] == "pending"
        assert payment["paid"] is False
        assert payment["confirmation_url"]

    async def test_payment_id_is_valid_uuid(self):
        payment = await PaymentMock.create_payment_mock(10.0, "O")
        uuid.UUID(payment["payment_id"])  # не должно бросить исключение

    async def test_payment_is_stored(self):
        payment = await PaymentMock.create_payment_mock(10.0, "O")
        assert PaymentMock._payments[payment["payment_id"]] == payment

    async def test_unique_ids(self):
        p1 = await PaymentMock.create_payment_mock(10.0, "A")
        p2 = await PaymentMock.create_payment_mock(10.0, "B")
        assert p1["payment_id"] != p2["payment_id"]


class TestCheckPaymentMock:
    async def test_returns_none_for_unknown(self):
        assert await PaymentMock.check_payment_mock("missing") is None

    async def test_returns_existing_payment(self):
        created = await PaymentMock.create_payment_mock(10.0, "O")
        found = await PaymentMock.check_payment_mock(created["payment_id"])
        assert found == created


class TestSimulatePaymentSuccess:
    async def test_marks_payment_paid(self):
        created = await PaymentMock.create_payment_mock(10.0, "O")
        pid = created["payment_id"]
        await PaymentMock.simulate_payment_success(pid)
        assert PaymentMock._payments[pid]["status"] == "succeeded"
        assert PaymentMock._payments[pid]["paid"] is True

    async def test_no_error_for_unknown_id(self):
        await PaymentMock.simulate_payment_success("missing")  # не должно бросить
