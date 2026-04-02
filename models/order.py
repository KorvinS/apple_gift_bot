"""
Модель заказа
"""
from sqlalchemy import Column, Integer, BigInteger, String, DateTime, ForeignKey, Numeric
from sqlalchemy.sql import func
from database.database import Base


class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String, unique=True, index=True, nullable=False)  # Уникальный ID заказа
    user_id = Column(BigInteger, ForeignKey("users.telegram_id"), nullable=False)
    
    # Информация о карте
    region = Column(String, nullable=False)  # RUB, USD, TRY
    amount = Column(Numeric(10, 2), nullable=False)  # Номинал карты
    price = Column(Numeric(10, 2), nullable=False)  # Цена в рублях
    
    # Статус заказа
    status = Column(String, default="pending")  # pending, paid, completed, cancelled
    
    # Платёжная информация
    payment_id = Column(String, nullable=True)  # ID платежа в платёжной системе
    payment_url = Column(String, nullable=True)  # URL для оплаты
    
    # Код карты (заполняется после оплаты)
    gift_card_code = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    paid_at = Column(DateTime(timezone=True), nullable=True)
    
    def __repr__(self):
        return f"<Order {self.order_id} - {self.status}>"
