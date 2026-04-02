"""
Модель подарочной карты (доступные коды)
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Numeric
from sqlalchemy.sql import func
from database.database import Base


class GiftCard(Base):
    __tablename__ = "gift_cards"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, nullable=False)  # Код подарочной карты
    region = Column(String, nullable=False)  # RUB, USD, TRY
    amount = Column(Numeric(10, 2), nullable=False)  # Номинал
    
    # Статус
    is_sold = Column(Boolean, default=False)
    order_id = Column(String, nullable=True)  # ID заказа, в котором продана
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    sold_at = Column(DateTime(timezone=True), nullable=True)
    
    def __repr__(self):
        return f"<GiftCard {self.region} {self.amount} - {'sold' if self.is_sold else 'available'}>"
