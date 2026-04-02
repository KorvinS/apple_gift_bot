#!/usr/bin/env python3
"""
Скрипт для добавления тестовых подарочных карт
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db, async_session
from utils import add_gift_card
from config.settings import GIFT_CARDS


async def add_test_cards():
    """Добавление тестовых карт в базу"""
    print("🔄 Инициализация базы данных...")
    await init_db()
    
    print("📝 Добавление тестовых карт...\n")
    
    async with async_session() as session:
        # Добавляем карты для каждого региона и номинала
        for region, data in GIFT_CARDS.items():
            print(f"🌍 Регион: {data['name']}")
            
            for amount in data["cards"].keys():
                # Добавляем 5 тестовых карт для каждого номинала
                for i in range(1, 6):
                    code = f"TEST-{region}-{int(amount)}-{i:03d}"
                    
                    try:
                        await add_gift_card(session, code, region, amount)
                        print(f"  ✅ {region} {amount} - {code}")
                    except Exception as e:
                        print(f"  ❌ Ошибка добавления {code}: {e}")
            
            print()
    
    print("✅ Готово! Тестовые карты добавлены.")
    print("\n⚠️  ВНИМАНИЕ: Это тестовые коды, не для реальной продажи!")
    print("Для реальной работы замените их на настоящие коды подарочных карт.")


if __name__ == "__main__":
    try:
        asyncio.run(add_test_cards())
    except KeyboardInterrupt:
        print("\n\n👋 Отменено пользователем")
    except Exception as e:
        print(f"\n\n❌ Ошибка: {e}")
        sys.exit(1)
