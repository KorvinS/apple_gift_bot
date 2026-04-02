"""
Модуль для работы с платёжной системой ЮKassa
"""
from yookassa import Configuration, Payment
from config.settings import settings
from typing import Optional, Dict, Any
import uuid

# Настройка ЮKassa
Configuration.account_id = settings.YOOKASSA_SHOP_ID
Configuration.secret_key = settings.YOOKASSA_SECRET_KEY


async def create_payment(
    amount: float,
    order_id: str,
    description: str = "Оплата подарочной карты"
) -> Optional[Dict[str, Any]]:
    """
    Создать платёж в ЮKassa
    
    Args:
        amount: Сумма платежа в рублях
        order_id: ID заказа
        description: Описание платежа
    
    Returns:
        Словарь с данными платежа или None в случае ошибки
    """
    try:
        idempotence_key = str(uuid.uuid4())
        
        payment = Payment.create({
            "amount": {
                "value": f"{amount:.2f}",
                "currency": "RUB"
            },
            "confirmation": {
                "type": "redirect",
                "return_url": f"https://t.me/{settings.BOT_USERNAME}"
            },
            "capture": True,
            "description": description,
            "metadata": {
                "order_id": order_id
            }
        }, idempotence_key)
        
        return {
            "payment_id": payment.id,
            "status": payment.status,
            "confirmation_url": payment.confirmation.confirmation_url if payment.confirmation else None
        }
    
    except Exception as e:
        print(f"Ошибка создания платежа: {e}")
        return None


async def check_payment(payment_id: str) -> Optional[Dict[str, Any]]:
    """
    Проверить статус платежа
    
    Args:
        payment_id: ID платежа в ЮKassa
    
    Returns:
        Словарь со статусом платежа или None в случае ошибки
    """
    try:
        payment = Payment.find_one(payment_id)
        
        return {
            "payment_id": payment.id,
            "status": payment.status,  # pending, waiting_for_capture, succeeded, canceled
            "paid": payment.paid,
            "amount": payment.amount.value if payment.amount else None,
            "metadata": payment.metadata
        }
    
    except Exception as e:
        print(f"Ошибка проверки платежа: {e}")
        return None


# ============ Альтернативная реализация без ЮKassa ============
# Если нет аккаунта ЮKassa, можно использовать заглушку для тестирования

class PaymentMock:
    """Заглушка для тестирования без реальной платёжной системы"""
    
    _payments = {}
    
    @classmethod
    async def create_payment_mock(
        cls,
        amount: float,
        order_id: str,
        description: str = "Оплата подарочной карты"
    ) -> Dict[str, Any]:
        """Создать тестовый платёж"""
        payment_id = str(uuid.uuid4())
        
        cls._payments[payment_id] = {
            "payment_id": payment_id,
            "order_id": order_id,
            "amount": amount,
            "status": "pending",
            "paid": False,
            "confirmation_url": f"https://t.me/{settings.BOT_USERNAME}"
        }
        
        return cls._payments[payment_id]
    
    @classmethod
    async def check_payment_mock(cls, payment_id: str) -> Optional[Dict[str, Any]]:
        """Проверить тестовый платёж"""
        payment = cls._payments.get(payment_id)
        if payment:
            # Для тестирования: симулируем успешную оплату
            # В реальности здесь была бы проверка с платёжной системой
            pass
        return payment
    
    @classmethod
    async def simulate_payment_success(cls, payment_id: str):
        """Симулировать успешную оплату (для тестирования)"""
        if payment_id in cls._payments:
            cls._payments[payment_id]["status"] = "succeeded"
            cls._payments[payment_id]["paid"] = True


# Используем реальную или тестовую платёжную систему
if settings.YOOKASSA_SHOP_ID and settings.YOOKASSA_SECRET_KEY:
    create_payment_func = create_payment
    check_payment_func = check_payment
else:
    # Используем заглушку если нет настроек ЮKassa
    create_payment_func = PaymentMock.create_payment_mock
    check_payment_func = PaymentMock.check_payment_mock
